"""100 joint training/evaluation game resamples for the baseline.

Probability coefficients and empirical future process are refitted together.
Historical run ruler, pool/support definitions and model choices stay fixed.
No uncertainty claim covers unobserved review outcomes or player information.
"""
from common import *
from importlib import import_module
from pathlib import Path
probmod=module('expected_probability',Path(__file__).parent.relative_to(ROOT)/'02_probability.py')
future=module('expected_future',Path(__file__).parent.relative_to(ROOT)/'03_future.py')
decision=module('expected_decision',Path(__file__).parent.relative_to(ROOT)/'04_decisions.py')

def main():
 q=pd.read_pickle(D/'valued_probabilities.pkl.gz');tr=q[q.split.eq('training')];fittr=tr[tr.complete_proxy];ev=q[q.split.eq('exploration')&q.inning.le(9)&q.complete_proxy].copy();half=pd.read_csv(D/'half_innings.csv');train_ids=tr.game_pk.unique();eval_ids=ev.game_pk.unique();rng=np.random.default_rng(SEED+1);draws=[];costs=[];case=[]
 for rep in range(100):
  counts=np.bincount(rng.integers(0,len(train_ids),len(train_ids)),minlength=len(train_ids));tw=dict(zip(train_ids,counts));te=tr.copy();ee=ev.copy()
  for role in ROLES:
   a=tr[tr.role.eq(role)&tr.attempt.eq(1)];fit=probmod.fit(a,False,a.game_pk.map(tw).to_numpy());m=te.role.eq(role);te.loc[m,'p_boot']=probmod.predict(te.loc[m],fit);m=ee.role.eq(role);ee.loc[m,'p_boot']=probmod.predict(ee.loc[m],fit)
  f,_=future.build(te[te.complete_proxy],half,'p_boot',game_weights=tw);a=decision.join_cost(ee,f);a['C']=np.where(a.own_inventory.eq(1),a.C1,a.C2);a['EV']=a.p_boot*a.B_run-(1-a.p_boot)*a.C
  ecount=np.bincount(rng.integers(0,len(eval_ids),len(eval_ids)),minlength=len(eval_ids));ew=dict(zip(eval_ids,ecount));a['ew']=a.game_pk.map(ew);s=a[a.own_inventory.isin([1,2])]
  for (role,bank),x in s.groupby(['role','own_inventory']):
   w=x.ew.to_numpy();n=w.sum();miss=(x.EV.gt(0)&x.attempt.eq(0)).to_numpy();draws.append(dict(replicate=rep,kind='positive_unrequested_rate',role=role,bank=int(bank),value=float(w@miss/n)))
  rp=decision.replay(a,'p_boot');g=rp.groupby(['game_pk','policy']).expected_run_reward.mean().unstack('policy');w=np.array([ew[i] for i in g.index]);v=np.average(g,weights=w,axis=0);lookup=dict(zip(g.columns,v))
  for name in decision.POLICIES:
   draws.append(dict(replicate=rep,kind='policy_minus_logged',role=name,bank=0,value=lookup[name]-lookup['Observed request schedule']))
  draws.append(dict(replicate=rep,kind='EV_minus_fixed',role='Expected-value rule',bank=0,value=lookup['Expected-value rule']-lookup['Fixed p >= 0.50']))
  z=f[f.home.eq(1)&f.band.eq(0)&f.outs.eq(1)].copy();z['replicate']=rep;costs.append(z)
  z=s[s.game_pk.eq(822946)&s.at_bat_number.eq(53)&s.pitch_number.eq(6)]
  if len(z):case.append(dict(replicate=rep,probability=float(z.p_boot.iloc[0]),C=float(z.C.iloc[0]),EV=float(z.EV.iloc[0]),threshold=float(z.C.iloc[0]/(z.C.iloc[0]+z.B_run.iloc[0]))))
  if (rep+1)%10==0:print('Joint game resamples',rep+1,'/100',flush=True)
 d=pd.DataFrame(draws);save('joint_bootstrap_draws',d);out=d.groupby(['kind','role','bank']).value.agg(bootstrap_mean='mean',se='std',ci_low=lambda x:x.quantile(.025),ci_high=lambda x:x.quantile(.975)).reset_index();save('joint_bootstrap_intervals',out)
 c=pd.concat(costs,ignore_index=True);save('future_value_bootstrap_draws',c);c=c.groupby(['inning','role'])[['C1','C2']].agg(['mean',lambda x:x.quantile(.025),lambda x:x.quantile(.975)]);c.columns=['_'.join(col).replace('<lambda_0>','ci_low').replace('<lambda_1>','ci_high') for col in c.columns];save('future_value_intervals',c.reset_index());save('feduccia_joint_uncertainty',pd.DataFrame(case))
 dump('joint_uncertainty_scope',dict(replicates=100,training_resampling=f'{len(train_ids)} game clusters; refit role-specific probability coefficients and entire empirical future process jointly',evaluation_resampling=f'{len(eval_ids)} game clusters, paired policies',fixed=['Historical RE ruler','Features and scales','pool/fallback/support rules','protocol and exploratory choices','observed game paths'],uncovered=['selection transport','private player information','historical valuation uncertainty','unrecorded outages','counterfactual game paths','team dependence across games'],not_actual_win_gain=True))
if __name__=='__main__':main()
