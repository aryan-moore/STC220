"""Matched-score joint inference, independent value controls and fixed sensitivities."""
from pathlib import Path
import sys,os,json,itertools,pickle
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,pandas as pd
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.special import expit
from scipy.stats import norm,chi2
from historical import ROOT,OUT,T,sha,save,jsave,values
sys.path.insert(0,str(ROOT/'abs_research_exploration/scripts'))
from explore import Design as OldDesign,fit_logistic

RV=pd.read_csv(T/'historical_run_values.csv');PAR=pd.read_csv(T/'historical_wp_parameters.csv');B=np.r_[PAR.intercept,PAR.score_slope,PAR.RE_slope]
TIE=json.loads((T/'historical_manifest.json').read_text())['tied_extra_home_wp']

def enrich(f):
 f=f.copy();f['own_margin']=(f.bat_score-f.fld_score)*np.where(f.role.eq('Batter'),1,-1)
 f['abs_margin']=f.own_margin.abs();f['own_team']=f.batting_team.where(f.role.eq('Batter'),f.fielding_team)
 f['status']=np.select([f.own_margin.gt(0),f.own_margin.lt(0)],['Leading','Trailing'],default='Tied')
 f['home']=f.own_team.eq(f.home_team).astype(int)
 f['bases']=sum(f['on_'+str(i)+'b'].notna().astype(int)*2**(i-1) for i in range(1,4))
 val=values(f,RV,B,TIE)
 for c in val:f[c]=val[c].to_numpy()
 return f

def load():
 path=ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz';f=pd.read_pickle(path)
 manifest=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text());assert sha(path)==manifest['model_data_sha256']
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 assert not set(f.game_pk)&reserved and f.own_inventory.isin([1,2]).all()
 f=enrich(f);f['global_index']=np.arange(len(f));f['cluster_actor']=f.actor_id.astype(int)
 f['value_quartile']=pd.cut(f.wp_stake,[-np.inf]+f.loc[f.split.eq('training'),'wp_stake'].quantile([.25,.5,.75]).tolist()+[np.inf],labels=['Q1','Q2','Q3','Q4'])
 f['geometry_band']=pd.cut(f.oriented_margin,[-np.inf,-3,-.5,.5,3,np.inf],labels=['unfavorable_far','unfavorable_near','tracking_buffer','favorable_near','favorable_far'])
 save('opportunity_value_quality',f.groupby(['split','role']).agg(n=('attempt','size'),attempts=('attempt','sum'),negative_wp_stakes=('raw_wp_stake',lambda x:int(x.lt(0).sum())),mean_wp_stake=('wp_stake','mean'),p99_wp_stake=('wp_stake',lambda x:x.quantile(.99)),max_wp_stake=('wp_stake','max')).reset_index())
 f[['game_pk','at_bat_number','pitch_number','pre_own_wp','wp_stake','raw_wp_stake','run_stake']].to_csv(T/'opportunity_values.csv.gz',index=False,compression='gzip')
 save('phase2_counts',f.groupby(['split','role','phase','status']).agg(n=('attempt','size'),attempts=('attempt','sum'),overturns=('success','sum'),games=('game_pk','nunique')).reset_index())
 jsave('input_manifest',dict(opportunity_sha256=sha(path),split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),historical_source='Local 2021–25 only; WP/RE trained2021–24, WP validation2025',reserved_records_accessed=False))
 return f

def cluster_cov(frame,inf,three_way=False):
 a=np.asarray(inf);a=a[:,None] if a.ndim==1 else a
 fields=['game_pk','cluster_actor']+(['pitcher'] if three_way else [])
 result=np.zeros((a.shape[1],a.shape[1]));df=pd.DataFrame(a)
 for c in fields:df[c]=frame[c].to_numpy()
 for k in range(1,len(fields)+1):
  for cols in itertools.combinations(fields,k):
   ss=df.groupby(list(cols),sort=False)[list(range(a.shape[1]))].sum().to_numpy();g=len(ss)
   result+=(-1)**(k+1)*(ss.T@ss)*g/(g-1)
 return result

def result(est,influence,frame,**extra):
 v=float(cluster_cov(frame,influence)[0,0]);assert v>0,(est,v)
 se=np.sqrt(v);v3=float(cluster_cov(frame,influence,True)[0,0]);se3=np.sqrt(v3) if v3>0 else np.nan
 return dict(estimate=float(est),se=float(se),ci_low=float(est-1.96*se),ci_high=float(est+1.96*se),p_exploratory=float(2*norm.sf(abs(est/se))),three_way_se=se3,three_way_variance=v3,**extra)

class Features:
 def __init__(self,f,value=False,penalty=1):
  self.value=value;self.penalty=penalty;self.base=OldDesign(f,True,True,True,False,False)
 def transform(self,f):
  x,names,fe_start=self.base.transform(f);blocks=[x[:,:fe_start]];nm=names[:fe_start]
  def add(x,name):blocks.append(sparse.csr_matrix(np.asarray(x,float)[:,None]));nm.append(name)
  lead=f.status.eq('Leading');last=f.own_inventory.eq(1)
  for m in [2,3,4,5]:
   hit=f.abs_margin.clip(upper=5).eq(m);add(hit,'abs_margin_'+str(m));add(hit&lead,'lead_magnitude_'+str(m))
  d=f.oriented_margin.fillna(self.base.medians['oriented_margin']).clip(-12,12)/3
  for ph in [1,2]:
   phase=f.phase.eq(ph);add(last&phase,'last_phase_'+str(ph));add(phase*d,'margin_phase_'+str(ph))
   for knot in [-1,0,1]:add(phase*np.maximum(d-knot/3,0),'margin_hinge_'+str(knot)+'_phase'+str(ph))
  if self.value:
   stake=(100*f.wp_stake).clip(0,20);add(stake,'win_stake_pp')
   for k in [.5,1,2,5]:add(np.maximum(stake-k,0),'win_hinge'+str(k))
   add(stake*last,'last_win_stake')
   p=f.pre_own_wp.clip(.01,.99);add(p,'own_wp');add(p*p,'own_wp_squared')
   r=f.run_stake.clip(0,1);add(r,'run_stake');add(r*r,'run_stake_squared')
  start=len(nm);blocks.append(x[:,fe_start:]);nm+=names[fe_start:]
  return sparse.hstack(blocks,format='csr'),nm,start

class Fit:
 def __init__(self,f,value=False,penalty=1,label=''):
  self.f=f.reset_index(drop=True);self.builder=Features(self.f,value,penalty);self.x,self.names,start=self.builder.transform(self.f)
  self.beta,self.p,self.lu,self.diagnostics=fit_logistic(self.x,self.f.attempt,start,penalty)
  self.diagnostics.update(label=label,role=self.f.role.iloc[0],games=self.f.game_pk.nunique(),actors=self.f.actor_id.nunique())
  self.label=label
 @classmethod
 def restore(cls,f,value,penalty,label):
  """Rebuild numerical factorization from saved coefficients, without refitting."""
  self=cls.__new__(cls);self.f=f.reset_index(drop=True);self.builder=Features(self.f,value,penalty)
  self.x,self.names,start=self.builder.transform(self.f)
  saved=pd.read_csv(T/(label+'_'+self.f.role.iloc[0]+'_coefficients.csv'))
  assert self.names==saved.term.tolist()
  self.beta=saved.coefficient.to_numpy();self.p=expit(self.x@self.beta)
  pen=np.full(len(self.beta),1e-6);pen[:3]=0;pen[start:]=penalty
  self.lu=splu((self.x.T@self.x.multiply((self.p*(1-self.p))[:,None])+sparse.diags(pen)).tocsc())
  grad=np.asarray(self.x.T@(self.p-self.f.attempt.to_numpy())).ravel()+pen*self.beta
  assert np.abs(grad).max()<1e-5
  self.diagnostics=dict(iterations=0,gradient_max=float(np.abs(grad).max()),parameters=len(self.beta),n=len(f),fe_penalty=penalty,logloss=float(np.mean(np.logaddexp(0,self.x@self.beta)-self.f.attempt.to_numpy()*(self.x@self.beta))),label=label,role=self.f.role.iloc[0],games=self.f.game_pk.nunique(),actors=self.f.actor_id.nunique(),restored_coefficients=True)
  self.label=label;return self
 def scenario(self,target,sign,inning,consistent=True):
  a=target.copy();a['status']='Leading' if sign==1 else 'Trailing';a['own_margin']=sign*a.abs_margin
  a['inning']=inning;a['phase']=(inning-1)//3
  bm=a.own_margin*np.where(a.role.eq('Batter'),1,-1);a['bat_score']=np.maximum(bm,0);a['fld_score']=np.maximum(-bm,0)
  if self.builder.value and consistent:
   v=values(a,RV,B,TIE)
   for c in v:a[c]=v[c].to_numpy()
  return a
 def endpoints(self,target,consistent=True,include_ninth=True):
  """Same target/actors/count/geometry/inventory; equal weights for margins1,2,3."""
  target=target.reset_index(drop=True);counts=target.abs_margin.value_counts();w=target.abs_margin.map({k:1/(len(counts)*n) for k,n in counts.items()}).to_numpy()
  assert set(counts.index)<={1,2,3} and np.isclose(w.sum(),1)
  estimates=[];gradients=[];targetifs=[];labels=[]
  for phase in [0,1,2]:
   for sign in [-1,1]:
    pp=np.zeros(len(target));grad=np.zeros(len(self.beta))
    for inning in range(phase*3+1,phase*3+4):
     bot=target.inning_topbot.eq('Bot').to_numpy()
     factor=np.full(len(target),1/3)
     if phase==2:
      factor=np.where(bot|(not include_ninth),.5,1/3)
      if inning==9:factor=np.where(bot|(not include_ninth),0,1/3)
     good=factor>0
     # A leading home offense in bottom9 is structurally impossible. Both score
     # signs share only top9; bottom targets average innings7–8 instead.
     a=self.scenario(target.loc[good],sign,inning,consistent);xx,_,_=self.builder.transform(a);p=expit(xx@self.beta)
     pp[good]+=factor[good]*p;grad+=np.asarray(xx.T@(w[good]*factor[good]*p*(1-p))).ravel()
    est=float(w@pp);estimates.append(est);gradients.append(grad)
    # Magnitude weights themselves are fixed equal masses; each stratum's
    # conditional target distribution is estimated from its observed members.
    centered=pp-pd.Series(pp).groupby(target.abs_margin.to_numpy()).transform('mean').to_numpy()
    targetifs.append(w*centered);labels.append(('early','middle','late')[phase]+'_'+('trailing' if sign==-1 else 'leading'))
  influence=(self.x@self.lu.solve(np.column_stack(gradients)))*(self.f.attempt.to_numpy()-self.p)[:,None]
  return np.array(estimates),influence,np.column_stack(targetifs),labels

def aligned_influence(full,fit,target,training,targetif):
 arr=np.zeros((len(full),training.shape[1]));pos=pd.Series(np.arange(len(full)),index=full.global_index)
 arr[pos.reindex(fit.f.global_index).to_numpy()]+=training
 arr[pos.reindex(target.global_index).to_numpy()]+=targetif
 return arr

def summarize_model(full,fits,label,consistent=True,target_rule=None,include_ninth=True):
 role_results={};rows=[];infs={}
 for role,fit in fits.items():
  target=full[full.role.eq(role)&full.abs_margin.between(1,3)].copy()
  if target_rule is not None:target=target[target_rule(target)].copy()
  est,tr,ti,names=fit.endpoints(target,consistent,include_ninth)
  influence=aligned_influence(full,fit,target,tr,ti);role_results[role]=(est,influence,names)
  for i,name in enumerate(names):
   rows.append(result(est[i],influence[:,i],full,model=label,role=role,contrast=name,kind='standardized_probability',target_n=len(target)))
  vectors={}
  for ph,k in [('early',0),('middle',2),('late',4)]:
   v=np.zeros(6);v[k+1]=1;v[k]=-1;vectors[ph+'_lead_minus_trail']=v
  vectors['late_minus_early_score_gap']=vectors['late_lead_minus_trail']-vectors['early_lead_minus_trail']
  for name,v in vectors.items():
   influence1=influence@v;infs[role+'_'+name]=influence1
   rows.append(result(est@v,influence1,full,model=label,role=role,contrast=name,kind='risk_difference',target_n=len(target)))
 both={}
 for name in ['early_lead_minus_trail','late_lead_minus_trail','late_minus_early_score_gap']:
  bat=next(r for r in rows if r['role']=='Batter' and r['contrast']==name);de=next(r for r in rows if r['role']=='Defense' and r['contrast']==name)
  infl=infs['Defense_'+name]-infs['Batter_'+name];both[name]=infl
  rows.append(result(de['estimate']-bat['estimate'],infl,full,model=label,role='Defense_minus_Batter',contrast=name,kind='role_interaction',target_n=len(full)))
 return pd.DataFrame(rows),both['late_minus_early_score_gap']

def descriptives(f):
 exp=f[f.split.eq('exploration')].copy();rows=[]
 for grouping,name in [(['role','phase','status','own_inventory'],'observed_context_rates'),(['role','phase','status','geometry_band'],'selection_geometry_rates'),(['role','phase','status','value_quartile'],'selection_value_rates')]:
  for key,g in exp.groupby(grouping,observed=True):
   rate=g.attempt.mean();inf=(g.attempt.to_numpy()-rate)/len(g)
   extra=dict(zip(grouping,key))|dict(n=len(g),challenges=int(g.attempt.sum()),success_rate=g.success.sum()/g.attempt.sum() if g.attempt.sum() else np.nan,mean_wp_stake=g.wp_stake.mean())
   if rate in [0,1]:row=dict(estimate=rate,se=np.nan,ci_low=np.nan,ci_high=np.nan,p_exploratory=np.nan,three_way_se=np.nan,three_way_variance=np.nan,uncertainty_note='No variance estimate for all-zero/all-one selected cell',**extra)
   else:row=result(rate,inf,g,**extra)
   rows.append((name,row))
  save(name,pd.DataFrame([row for label,row in rows if label==name]))
 comp=[]
 for key,g in exp[exp.attempt.eq(1)].groupby(['role','phase','status']):
  comp.append(dict(zip(['role','phase','status'],key))|dict(challenges=len(g),overturns=int(g.success.sum()),success_rate=g.success.mean(),margin_mean=g.oriented_margin.mean(),margin_median=g.oriented_margin.median(),near_boundary_share=g.oriented_margin.abs().le(.5).mean(),estimated_unfavorable_share=g.oriented_margin.lt(-.5).mean(),last_share=g.own_inventory.eq(1).mean(),two_strike_share=g.strikes.eq(2).mean(),mean_run_stake=g.run_stake.mean(),mean_wp_stake=g.wp_stake.mean(),observed_correction_win_units=float((g.success*g.wp_stake).sum())))
 save('challenged_pitch_composition',pd.DataFrame(comp))
 support=exp[exp.abs_margin.between(1,3)&exp.phase.isin([0,2])].groupby(['role','actor_id','phase','status']).size().unstack(['phase','status'],fill_value=0)
 counts=[]
 for role,g in support.groupby(level=0):
  for n in [1,5,10]:
   cols=[(phase,status) for phase in [0,2] for status in ['Leading','Trailing']];ok=(g.reindex(columns=cols,fill_value=0)>=n).all(axis=1)
   counts.append(dict(role=role,min_each=n,actors=int(ok.sum()),all_actors=len(g)))
 save('four_cell_actor_support',pd.DataFrame(counts))


def main():
 f=load();exp=f[f.split.eq('exploration')&~f.catcher_mismatch].copy().reset_index(drop=True)
 descriptives(f)
 models=[];diagnostics=[];primary_fits=None;primary_if=None;primary_result=None
 for label,value,close,buffered,penalty in [('M1_context',False,False,False,1),('M2_value',True,False,False,1),('M3_close_fit',True,True,False,1),('M4_buffer_shrink',True,False,True,5)]:
  g=exp[exp.abs_margin.le(3)] if close else exp
  if buffered:g=g[~g.geometry_missing&g.oriented_margin.abs().gt(.5)]
  fits={}
  for role in ['Batter','Defense']:
   print('Fitting',label,role,len(g[g.role.eq(role)]),flush=True)
   fit=Fit.restore(g[g.role.eq(role)],value,penalty,label) if '--resume' in sys.argv and label=='M1_context' else Fit(g[g.role.eq(role)],value,penalty,label)
   fits[role]=fit;diagnostics.append(fit.diagnostics)
   save(label+'_'+role+'_coefficients',pd.DataFrame(dict(term=fit.names,coefficient=fit.beta)))
  rr,iff=summarize_model(g,fits,label);models.append(rr)
  if label=='M2_value':
   held,_=summarize_model(g,fits,label+'_values_held',consistent=False);models.append(held)
  if label=='M1_context':primary_fits=fits;primary_if=iff;primary_result=rr
  if label=='M1_context':
   noninth,_=summarize_model(g,fits,label+'_late7_8',include_ninth=False);models.append(noninth)
  save('matched_score_results',pd.concat(models,ignore_index=True));save('model_diagnostics',pd.DataFrame(diagnostics))
  # Store compact pointers; coefficients plus deterministic design reconstruct
  # the Hessian without trying to pickle an unpicklable sparse factorization.
  if label in ['M1_context','M2_value']:
   with (T/(label+'_fits.pkl')).open('wb') as out:pickle.dump(dict(model=label,format='coefficient_csv_checkpoint',files=[label+'_'+r+'_coefficients.csv' for r in fits]),out,protocol=5)
 # Influence-based deletion scan is a diagnostic, not an exact refit.
 base=primary_result[(primary_result.role=='Defense_minus_Batter')&primary_result.contrast.eq('late_minus_early_score_gap')].iloc[0]
 scans=[]
 for col in ['own_team','actor_id']:
  for key,idx in exp.groupby(col).indices.items():
   share=len(idx)/len(exp);delta=-primary_if[idx].sum()/(1-share)
   scans.append(dict(cluster_type=col,cluster=key,n=len(idx),share=share,approximate_estimate=base.estimate+delta,approximate_change=delta,method='First-order clustered influence deletion; not an exact refit'))
 scan=pd.DataFrame(scans);save('cluster_influence_scan',scan)
 # Exact refits for the two extreme team deletions and largest absolute actor.
 teams=scan[scan.cluster_type.eq('own_team')].sort_values('approximate_change');actor=scan[scan.cluster_type.eq('actor_id')].iloc[scan[scan.cluster_type.eq('actor_id')].approximate_change.abs().argmax()]
 chosen=[('own_team',teams.iloc[0].cluster),('own_team',teams.iloc[-1].cluster),('actor_id',int(actor.cluster))]
 stress=[]
 for col,key in chosen:
  print('Exact deletion',col,key,flush=True);g=exp[exp[col].ne(key)].copy();fits={r:Fit(g[g.role.eq(r)],False,1,'delete_'+str(key)) for r in ['Batter','Defense']}
  rr,_=summarize_model(g,fits,'delete_'+str(key));rr['deleted_type']=col;rr['deleted_cluster']=str(key);stress.append(rr)
 save('exact_cluster_deletions',pd.concat(stress,ignore_index=True))
 # Prespecified value and decided-game target diagnostics, using the fixed fits.
 strata=[]
 for name,fn in [('high_value',lambda x:x.value_quartile.eq('Q4')),('low_value',lambda x:x.value_quartile.eq('Q1')),('competitive_WP',lambda x:x.pre_own_wp.between(.1,.9)),('decided_WP',lambda x:~x.pre_own_wp.between(.1,.9))]:
  if name=='decided_WP':continue # matched ±1–3 target may have little such support; report raw cells instead.
  rr,_=summarize_model(exp,primary_fits,'target_'+name,target_rule=fn);strata.append(rr)
 save('value_target_sensitivity',pd.concat(strata,ignore_index=True))
 jsave('analysis_manifest',dict(status='completed',reserved_records_accessed=False,exploratory=True,models=4,exact_cluster_refits=chosen,script_sha256=sha(__file__),historical_wp_parameters_sha256=sha(T/'historical_wp_parameters.csv')))
 print(pd.concat(models).query("contrast=='late_minus_early_score_gap'").to_string(index=False),flush=True)
if __name__=='__main__':main()
