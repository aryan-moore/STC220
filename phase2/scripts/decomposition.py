"""Prospective nuisance fitting and descriptive Shapley composition accounting.

Models use only pre-May training challenges; comparisons use May–September
exploration challenges. No official labels are fabricated on unreviewed pitches.
"""
import itertools, math
import numpy as np,pandas as pd
from scipy import sparse
from scipy.special import expit
from analysis import ROOT,T,sha,save,jsave,enrich,cluster_cov
from explore import fit_logistic
GROUPS=['location','inventory','count','game_state']
def blocks(f,med):
 a={};d=f.oriented_margin.fillna(med['oriented_margin']).clip(-8,8)/2
 a['location']=np.column_stack([d]+[np.maximum(d-k/2,0) for k in [-3,-1,0,1,3]]+[f.sector.eq(s) for s in ['left','right','top','corner']]+[f.geometry_missing])
 other=f.def_inventory.where(f.role.eq('Batter'),f.bat_inventory)
 a['inventory']=np.column_stack([f.own_inventory.eq(1),other.eq(0),other.eq(1)])
 a['count']=np.column_stack([f.balls.eq(b)&f.strikes.eq(s) for b in range(4) for s in range(3) if b or s])
 a['game_state']=np.column_stack([f.own_margin.clip(-5,5)/3,f.pre_own_wp,f.wp_stake/.03,f.run_stake/.3,f.outs_when_up/2]+[f.bases.eq(i) for i in range(1,8)]+[f.home,(f.release_speed.fillna(med['release_speed'])-90)/10,f.release_speed.isna()]+[f.pitch_family.eq(s) for s in ['Breaking','Offspeed','Other']]+[f.stand.eq('R'),f.p_throws.eq('R')])
 return {k:np.asarray(v,float) for k,v in a.items()}
def inference(frame,est,inf):
 v=float(cluster_cov(frame,inf)[0,0]);se=np.sqrt(v) if v>=0 else np.nan
 return dict(estimate=float(est),se=se,ci_low=float(est-1.96*se),ci_high=float(est+1.96*se))
def main():
 path=ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz';f=enrich(pd.read_pickle(path));f['global_index']=np.arange(len(f));f['cluster_actor']=f.actor_id.astype(int)
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');assert not set(f.game_pk)&set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 results=[];orderrows=[];diagnostics=[];calibration=[]
 for role in ['Batter','Defense']:
  train=f[f.role.eq(role)&f.split.eq('training')&f.date.lt('2026-05-01')&f.attempt.eq(1)&~f.catcher_mismatch].copy().reset_index(drop=True)
  test=f[f.role.eq(role)&f.split.eq('exploration')&f.date.ge('2026-05-01')&f.attempt.eq(1)&f.phase.isin([0,2])].copy().reset_index(drop=True)
  med={v:train[v].median() for v in ['oriented_margin','release_speed']};trblocks=blocks(train,med);teblocks=blocks(test,med)
  populations={'All':np.ones(len(test),bool),'Leading':test.status.eq('Leading').to_numpy(),'Trailing':test.status.eq('Trailing').to_numpy(),'Tied':test.status.eq('Tied').to_numpy()}
  definitions={};raw={}
  for pop,mask in populations.items():
   early=mask&test.phase.eq(0).to_numpy();late=mask&test.phase.eq(2).to_numpy();n0,n1=early.sum(),late.sum();assert min(n0,n1)>30
   y=test.success.to_numpy();p0=y[early].mean();p1=y[late].mean();ii=np.zeros(len(f));ii[test.global_index]=late*(y-p1)/n1-early*(y-p0)/n0
   raw[pop]=(p1-p0,ii);definitions[pop]=(early,late)
   results.append(dict(role=role,population=pop,component='Observed late-minus-early success',**inference(f,p1-p0,ii),early_n=int(n0),late_n=int(n1),early_rate=p0,late_rate=p1,training_challenges=len(train)))
  diffs={frozenset():{p:(0.,np.zeros(len(f))) for p in populations}}
  for count in range(1,5):
   for sub in itertools.combinations(GROUPS,count):
    columns=[trblocks[s] for s in sub];xt=np.column_stack([np.ones(len(train))]+columns);xe=np.column_stack([np.ones(len(test))]+[teblocks[s] for s in sub])
    means=xt[:,1:].mean(axis=0);sd=xt[:,1:].std(axis=0);sd=np.maximum(sd,1e-5);xt[:,1:]=(xt[:,1:]-means)/sd;xe[:,1:]=(xe[:,1:]-means)/sd
    x=sparse.csr_matrix(xt);beta,phat,lu,diag=fit_logistic(x,train.success,1,5);pred=expit(xe@beta)
    diagnostics.append(dict(role=role,groups='+'.join(sub),training_challenges=len(train),training_end=train.date.max(),evaluation_start=test.date.min(),**diag))
    entry={}
    for pop,(early,late) in definitions.items():
     e0,e1=pred[early].mean(),pred[late].mean();grad=xe[late].mean(axis=0)-xe[early].mean(axis=0) # replaced below with logistic derivative
     grad=(xe[late].T@(pred[late]*(1-pred[late])))/late.sum()-(xe[early].T@(pred[early]*(1-pred[early])))/early.sum()
     inf=np.zeros(len(f));inf[train.global_index]+=(xt@lu.solve(grad))*(train.success.to_numpy()-phat)
     inf[test.global_index]+=late*(pred-e1)/late.sum()-early*(pred-e0)/early.sum()
     entry[pop]=(e1-e0,inf)
    diffs[frozenset(sub)]=entry
    if count==4:
     yy=test.success.to_numpy();calibration.append(dict(role=role,training_challenges=len(train),evaluation_challenges=len(test),logloss=float(np.mean(-yy*np.log(np.clip(pred,1e-8,1))-(1-yy)*np.log(np.clip(1-pred,1e-8,1)))),brier=float(np.mean((yy-pred)**2)),mean_prediction=pred.mean(),observed_success=yy.mean()))
  full=frozenset(GROUPS)
  for pop in populations:
   total,totalif=diffs[full][pop];results.append(dict(role=role,population=pop,component='All measured composition',**inference(f,total,totalif)))
   observed,rawif=raw[pop];results.append(dict(role=role,population=pop,component='Residual association / model error',**inference(f,observed-total,rawif-totalif)))
   components={}
   for group in GROUPS:
    est=0.;inf=np.zeros(len(f));other=[g for g in GROUPS if g!=group]
    for k in range(4):
     weight=math.factorial(k)*math.factorial(3-k)/math.factorial(4)
     for sub in itertools.combinations(other,k):
      s=frozenset(sub);v0,i0=diffs[s][pop];v1,i1=diffs[s|{group}][pop];est+=weight*(v1-v0);inf+=weight*(i1-i0)
    results.append(dict(role=role,population=pop,component=group,**inference(f,est,inf)));components[group]=est
   assert abs(sum(components.values())-total)<1e-10
   for order in itertools.permutations(GROUPS):
    have=frozenset()
    for group in order:
     e0=diffs[have][pop][0];have=have|{group};e1=diffs[have][pop][0]
     orderrows.append(dict(role=role,population=pop,order=' > '.join(order),component=group,estimate=e1-e0))
  print('Decomposition done',role,'training',len(train),'evaluation',len(test),flush=True)
 save('success_decomposition',pd.DataFrame(results));save('decomposition_order_sensitivity',pd.DataFrame(orderrows));save('decomposition_model_diagnostics',pd.DataFrame(diagnostics));save('decomposition_calibration',pd.DataFrame(calibration))
 jsave('decomposition_manifest',dict(status='completed',training_cutoff='2026-05-01',evaluation='May–September exploration only; challenge-conditioned early1–3 versus late7–9',groups=GROUPS,method='Shapley allocation across all16 subsets of fixed working success models, averaging24 inclusion orders; predictions differ because measured composition differs. Not causal mediation.',penalty=5,uncertainty='Joint nuisance-fit and target-distribution influence, game/actor clustered; conditional on historical rulers and ridge penalty; shrinkage bias not covered',reserved_records_accessed=False,script_sha256=sha(__file__)))
 print(pd.DataFrame(results).query("population=='All'").to_string(index=False),flush=True)
if __name__=='__main__':main()
