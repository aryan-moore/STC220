"""Self-contained arithmetic, support and working-interval reconstruction.

Uses copied exploration-only data and ORIGINAL stored fitted-estimator
influences. It does not refit coefficients or open a raw database. Original
fitting code and coefficients are also supplied for deeper review.
"""
from pathlib import Path
import json,itertools
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import t

BASE=Path(__file__).resolve().parents[1];D=BASE/'data';KEY=['game_pk','at_bat_number','pitch_number']
def functions(v):
 r1,c1,r2,c2=v;q1=c1/r1;q2=c2/r2
 return np.array([r1*1000,r2*1000,q1*100,q2*100,c1*1000,c2*1000,(r1-r2)*1000,(q1-q2)*100,(c1-c2)*1000])
NAMES=['request_one','request_two','success_one','success_two','yield_one','yield_two','request_difference','success_difference','yield_difference']
def covariance(score,q):
 def meat(cols):
  v=pd.Index(q[cols[0]]) if len(cols)==1 else pd.MultiIndex.from_frame(q[cols]);c,ids=pd.factorize(v);n=len(ids)
  g=sparse.csr_matrix((np.ones(len(q)),(np.arange(len(q)),c)),shape=(len(q),n));s=g.T@score
  return s.T@s*n/(n-1) if n>1 else np.zeros((score.shape[1],score.shape[1]))
 a={c:meat([c]) for c in ['game_pk','actor','pitcher','batter','team']}
 a['game_actor']=a['game_pk']+a['actor']-meat(['game_pk','actor'])
 a['game_team']=a['game_pk']+a['team']-meat(['game_pk','team'])
 a['game_actor_pitcher']=a['game_pk']+a['actor']+a['pitcher']-meat(['game_pk','actor'])-meat(['game_pk','pitcher'])-meat(['actor','pitcher'])+meat(['game_pk','actor','pitcher'])
 return a
def interval(v,score,q):
 se=np.sqrt(np.maximum.reduce([np.diag(x) for x in covariance(score,q).values()]));c=t.ppf(.975,29)
 return np.column_stack([v,se,v-c*se,v+c*se])
def mask(q):
 f=pd.DataFrame(dict(inning=q.inning,count=3*q.balls+q.strikes,hand=q.stand,score=np.select([q.score.lt(-2),q.score.gt(2)],[-1,1],0),margin=pd.cut(q.margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False),bank=q.own_inventory.astype(int),game=q.game_pk))
 keys=['inning','count','hand','score','margin'];g=f.groupby(keys+['bank'],observed=True).agg(n=('game','size'),games=('game','nunique')).unstack('bank').fillna(0)
 good=(g['n'][1]>=5)&(g['n'][2]>=5)&(g['games'][1]>=3)&(g['games'][2]>=3)
 return pd.MultiIndex.from_frame(f[keys]).isin(g.index[good])
def main():
 expected=pd.read_csv(D/'all_original_rate_estimates.csv');rows=[];coverage=[];bridge=[]
 for role in ['Batter','Defense']:
  q=pd.read_pickle(D/f'eligible_opportunities_{role}.pkl.gz').reset_index(drop=True);w=pd.read_pickle(D/f'primary_weights_and_influences_{role}.pkl.gz')
  assert q[KEY].equals(w[KEY]) and not q.duplicated(KEY).any()
  assert q.own_inventory.isin([1,2]).all() and q.inning.between(1,9).all()
  assert np.array_equal(mask(q),q.retained)
  vals=[]
  for b in [1,2]:
   a=w[w.own_inventory.eq(b)];vals.extend([float(a.weight@a.attempt/a.weight.sum()),float(a.weight@a.won_request/a.weight.sum())])
  v=np.array(vals);jac=np.column_stack([np.imag(functions(v.astype(complex)+np.eye(4)[i]*1e-20j))/1e-20 for i in range(4)])
  inf=w[[f'influence_{i}' for i in range(4)]].to_numpy();out=interval(functions(v),inf@jac.T,q)
  for name,values in zip(NAMES,out):
   ref=expected[(expected.role==role)&(expected.method=='overlap_geometry')&(expected.outcome==name)].iloc[0]
   assert np.max(abs(values[[0,2,3]]-ref[['estimate','ci_low','ci_high']].to_numpy(float)))<1e-9
   rows.append(dict(role=role,outcome=name,estimate=values[0],se=values[1],ci_low=values[2],ci_high=values[3]))
  coverage.append(dict(role=role,n=len(q),requests=int(q.attempt.sum()),official_overturns=int(q.won_request.sum()),retained_n=int(q.retained.sum()),retained_requests=int(q.loc[q.retained,'attempt'].sum()),retained_overturns=int(q.loc[q.retained,'won_request'].sum())))
  restricted=pd.read_pickle(D/f'restricted_target_influences_{role}.pkl.gz');assert q[KEY].equals(restricted[KEY])
  sv=[]
  for b in [1,2]:
   a=q[q.retained&q.own_inventory.eq(b)];sv.extend([float(a.full_overlap_weight@a.attempt/a.full_overlap_weight.sum()),float(a.full_overlap_weight@a.won_request/a.full_overlap_weight.sum())])
  delta=1000*((sv[1]-sv[3])-(v[1]-v[3]));si=restricted[[f'influence_{i}' for i in range(4)]].to_numpy();paired=1000*((si[:,1]-si[:,3])-(inf[:,1]-inf[:,3]));ci=interval(np.array([delta]),paired[:,None],q)[0]
  bridge.append(dict(role=role,change=ci[0],se=ci[1],ci_low=ci[2],ci_high=ci[3]))
  if role=='Defense':assert np.allclose(ci[[0,2,3]],[4.9700519370254925,3.662025417300926,6.278078456750059],atol=1e-9,rtol=0)
 pd.DataFrame(rows).to_csv(D/'reproduced_primary_estimates.csv',index=False);pd.DataFrame(coverage).to_csv(D/'reproduced_retention_counts.csv',index=False);pd.DataFrame(bridge).to_csv(D/'reproduced_paired_target_changes.csv',index=False)
 (D/'reproduction_checks.json').write_text(json.dumps(dict(passed=True,original_saved_influences=True,no_refitting=True,reference_mask_independently_rebuilt=True,all_18_primary_means_and_contrasts_match=True,paired_defensive_change_matches=True,protected_outcomes_read=False),indent=2)+'\n')
 print('Reproduced all 18 primary estimates/intervals, reference masks and paired target change.')

if __name__=='__main__':main()
