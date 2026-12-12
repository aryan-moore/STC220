"""Joint game resampling of the calibrated baseline; paired with raw-model draws."""
from common import *
from sklearn.isotonic import IsotonicRegression
future=module('iso_joint_future',Path(__file__).parent.relative_to(ROOT)/'03_future.py');dec=module('iso_joint_decision',Path(__file__).parent.relative_to(ROOT)/'04_decisions.py')
def main():
 q=pd.read_pickle(D/'calibrated_probabilities.pkl.gz');tr=q[q.split.eq('training')];ev=q[q.split.eq('exploration')&q.complete_proxy&q.inning.le(9)];half=pd.read_csv(D/'half_innings.csv');train_ids=tr.game_pk.unique();eval_ids=ev.game_pk.unique();rng=np.random.default_rng(SEED+1);draws=[];curves=[];costs=[];cases=[];grid=np.linspace(-1,1,201)
 for rep in range(100):
  cnt=np.bincount(rng.integers(0,len(train_ids),len(train_ids)),minlength=len(train_ids));tw=dict(zip(train_ids,cnt));te=tr.copy();ee=ev.copy()
  for role in ROLES:
   a=tr[tr.role.eq(role)&tr.attempt.eq(1)];model=IsotonicRegression(increasing=True,out_of_bounds='clip').fit(a.M,a.official_success,sample_weight=a.game_pk.map(tw));mask=te.role.eq(role);te.loc[mask,'p_boot']=model.predict(te.loc[mask,'M']);mask=ee.role.eq(role);ee.loc[mask,'p_boot']=model.predict(ee.loc[mask,'M']);curves.append(pd.DataFrame(dict(replicate=rep,role=role,M=grid,probability=model.predict(grid))))
  c,_=future.build(te[te.complete_proxy],half,'p_boot',game_weights=tw);a=dec.join_cost(ee,c);ecnt=np.bincount(rng.integers(0,len(eval_ids),len(eval_ids)),minlength=len(eval_ids));ew=dict(zip(eval_ids,ecnt));a['w']=a.game_pk.map(ew);a['C']=np.maximum(np.where(a.own_inventory.eq(1),a.C1,a.C2),0);a['EV']=a.p_boot*a.B_run-(1-a.p_boot)*a.C
  for (role,bank),x in a[a.own_inventory.isin([1,2])].groupby(['role','own_inventory']):draws.append(dict(replicate=rep,kind='positive_unrequested_rate',role=role,bank=int(bank),value=float(np.average(x.EV.gt(1e-12)&x.attempt.eq(0),weights=x.w))))
  r=dec.replay(a,'p_boot');g=r.groupby(['game_pk','policy']).expected_run_reward.mean().unstack('policy');v=dict(zip(g.columns,np.average(g,weights=[ew[i] for i in g.index],axis=0)))
  for policy in dec.POLICIES:draws.append(dict(replicate=rep,kind='policy_minus_logged',role=policy,bank=0,value=v[policy]-v['Observed request schedule']))
  draws.append(dict(replicate=rep,kind='EV_minus_fixed',role='Expected-value rule',bank=0,value=v['Expected-value rule']-v['Fixed p >= 0.50']))
  x=c[c.home.eq(1)&c.band.eq(0)&c.outs.eq(1)].copy();x['replicate']=rep;costs.append(x)
  x=a[a.game_pk.eq(822946)&a.at_bat_number.eq(53)&a.pitch_number.eq(6)]
  if len(x):cases.append(dict(replicate=rep,p=float(x.p_boot.iloc[0]),C=float(x.C.iloc[0]),EV=float(x.EV.iloc[0])))
  if (rep+1)%20==0:print('Calibrated joint resamples',rep+1,'/100',flush=True)
 d=pd.DataFrame(draws);save('calibrated_joint_draws',d);out=d.groupby(['kind','role','bank']).value.agg(bootstrap_mean='mean',se='std',ci_low=lambda x:x.quantile(.025),ci_high=lambda x:x.quantile(.975)).reset_index();save('calibrated_joint_intervals',out);save('calibrated_case_joint_draws',pd.DataFrame(cases));cur=pd.concat(curves,ignore_index=True);save('calibrated_curve_intervals',cur.groupby(['role','M']).probability.agg(bootstrap_mean='mean',ci_low=lambda x:x.quantile(.025),ci_high=lambda x:x.quantile(.975)).reset_index());cost=pd.concat(costs,ignore_index=True);save('calibrated_cost_draws',cost);z=cost.groupby(['inning','role'])[['C1','C2']].agg(['mean',lambda x:x.quantile(.025),lambda x:x.quantile(.975)]);z.columns=['_'.join(c).replace('<lambda_0>','ci_low').replace('<lambda_1>','ci_high') for c in z.columns];save('calibrated_cost_intervals',z.reset_index())
 old=pd.read_csv(R/'joint_bootstrap_draws.csv');a=old[old.kind.eq('EV_minus_fixed')].set_index('replicate').value;b=d[d.kind.eq('EV_minus_fixed')].set_index('replicate').value;diff=b-a;save('paired_calibration_change',pd.DataFrame([dict(contrast='Calibrated-minus-raw advantage of EV over fixed0.5',bootstrap_mean=diff.mean(),se=diff.std(ddof=1),ci_low=diff.quantile(.025),ci_high=diff.quantile(.975),replicates=len(diff),scope='Paired identical game-resample seeds; ruler and model-choice uncertainty excluded.')]))
 print(out.to_string(index=False))
if __name__=='__main__':main()
