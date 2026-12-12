"""Independent arithmetic, paired covariance, derivative and preservation checks."""
from common import *
from audit import recover
from scipy.special import expit

def grouped_variance(scores,s,cols):
 frame=s[cols].copy()
 for j in range(scores.shape[1]):frame['v'+str(j)]=scores[:,j]
 agg=frame.groupby(cols,dropna=False)[['v'+str(j) for j in range(scores.shape[1])]].sum().to_numpy()
 return (agg*agg).sum(axis=0)*len(agg)/(len(agg)-1)

def main():
 verify_inputs();a=pd.read_csv(OUT/'results/matching_sensitivity.csv');checks=[]
 for role in ['Batter','Defense']:
  s=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz').reset_index(drop=True);auth(s)
  f=pd.read_pickle(OUT/f'logs/sensitivity_influences_{role}.pkl.gz');assert s[KEY].equals(f[KEY])
  w=s.full_overlap_weight.to_numpy();z=s.own_inventory.eq(1).to_numpy();y=s.won_request.to_numpy(float)
  old=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz')
  fullscore=1000*(old.influence_1-old.influence_3).to_numpy()
  scores=f[[r[0]+'_influence' for r in RULES]].to_numpy();pair=scores-fullscore[:,None]
  for sc,kind in [(scores,'contrast'),(pair,'paired')]:
   v={c:grouped_variance(sc,s,[c]) for c in ['game_pk','actor','pitcher','batter','team']}
   va=v['game_pk']+v['actor']-grouped_variance(sc,s,['game_pk','actor'])
   vt=v['game_pk']+v['team']-grouped_variance(sc,s,['game_pk','team'])
   candidates=list(v.values())+[va,vt]
   if not s.actor.equals(s.pitcher):
    candidates.append(v['game_pk']+v['actor']+v['pitcher']-grouped_variance(sc,s,['game_pk','actor'])-grouped_variance(sc,s,['game_pk','pitcher'])-grouped_variance(sc,s,['actor','pitcher'])+grouped_variance(sc,s,['game_pk','actor','pitcher']))
   se=np.sqrt(np.max(np.stack(candidates),axis=0))
   target=a[a.role.eq(role)].set_index('rule').loc[[r[0] for r in RULES], 'se' if kind=='contrast' else 'paired_se'].to_numpy()
   err=float(abs(se-target).max());assert err<1e-10;checks.append(dict(role=role,check='independent '+kind+' covariance',max_error=err))
  for rule in RULES:
   mask,_=support(s,rule);r=a[a.role.eq(role)&a.rule.eq(rule[0])].iloc[0]
   v=[np.average(y[mask&bs],weights=w[mask&bs]) for bs in [z,~z]]
   assert abs(1000*(v[0]-v[1])-r.contrast)<1e-10
   assert int(y[mask].sum())==r.retained_corrections and int(mask.sum())==r.retained_n
  # Independent directional finite differences, using archived coefficients.
  x,names,z,w,e,co,h,old=recover(s,role)
  beta=np.array(json.loads((ROOT/f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text())['beta'])
  errs=[]
  for name in ['F3','M5','IM5']:
   rule=next(r for r in RULES if r[0]==name);mask,_=support(s,rule)
   grad=np.zeros(x.shape[1])
   for bank,bs,sign in [(1,z,1),(2,~z,-1)]:
    ww=w*mask*bs;den=ww.sum();mu=ww@y/den
    dw=mask*bs*e*co*(-1 if bank==1 else 1)
    grad+=sign*np.asarray(x.T@(dw*(y-mu))).ravel()/den*1000
   def at(b):
    eta=x@b;ww=np.where(z,expit(-eta),expit(eta));means=[np.average(y[mask&bs],weights=ww[mask&bs]) for bs in [z,~z]]
    return 1000*(means[0]-means[1])
   for j in [0,x.shape[1]//2,x.shape[1]-1]:
    step=np.zeros(len(beta));step[j]=1e-5
    err=abs((at(beta+step)-at(beta-step))/2e-5-grad[j]);assert err<1e-6;errs.append(err)
  checks.append(dict(role=role,check='alternative-mask derivative finite differences',max_error=max(errs)))
 d=pd.read_csv(OUT/'results/composition_decompositions.csv');assert abs(d.identity_error).max()<1e-10
 inf=pd.read_csv(OUT/'results/cluster_influence.csv')
 for (role,unit),g in inf.groupby(['role','unit']):
  r=a[a.role.eq(role)&a.rule.eq('F5')].iloc[0]
  assert abs(g.full_contribution.sum()-r.full_contrast)<1e-10
  assert abs(g.change_contribution.sum()-r.paired_change)<1e-10
 assert len(a)==18 and all(a.majority_opportunities) and all(a.majority_corrections_excluded)
 dump('logs/final_numerical_verification.json',dict(checks=checks,composition_max_identity_error=float(abs(d.identity_error).max()),
       all_18_rules_reported=True,all_prespecified_rules_used=True,new_models_fit=0,**preserved()))
 print('Independent paired covariance, derivatives, point identities, all rules, and preservation passed.')

if __name__=='__main__':main()
