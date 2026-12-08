"""Monotone calibration diagnostic after the raw logistic baseline.

The baseline's middle probability bins were underconfident. This bounded
addition uses actual reviewed training labels, preserves every baseline result,
and evaluates a monotone calibration curve, never geometry-assigned labels.
The same already explored evaluation games are not fresh confirmation.
"""
from common import *
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss,log_loss
from scipy.special import ndtr
from importlib import util
future=module('calibration_future',Path(__file__).parent.relative_to(ROOT)/'03_future.py');dec=module('calibration_decisions',Path(__file__).parent.relative_to(ROOT)/'04_decisions.py')

def fit(a,weight=None):return IsotonicRegression(increasing=True,out_of_bounds='clip').fit(a.M,a.official_success,sample_weight=weight)
def perceived(m,model,sigma=0):
 if sigma==0:return model.predict(m)
 # Exact Gaussian expectation of the piecewise-linear isotonic function.
 # This avoids quadrature artifacts when the calibrated curve is very steep.
 knots=model.X_thresholds_;levels=model.y_thresholds_;p=np.full(len(m),levels[0],float)
 def h(d):return d*ndtr(d/sigma)+sigma*np.exp(-.5*(d/sigma)**2)/np.sqrt(2*np.pi)
 for lo,hi,y0,y1 in zip(knots[:-1],knots[1:],levels[:-1],levels[1:]):
  if y1!=y0:p+=(y1-y0)/(hi-lo)*(h(m-lo)-h(m-hi))
 return np.clip(p,0,1)
def main():
 q=pd.read_pickle(D/'valued_probabilities.pkl.gz');tr=q[q.split.eq('training')];ev=q[q.split.eq('exploration')&q.complete_proxy&q.inning.le(9)];half=pd.read_csv(D/'half_innings.csv');metrics=[];pred=[];params={}
 for role in ROLES:
  a=tr[tr.role.eq(role)&tr.attempt.eq(1)];model=fit(a);params[role]=dict(margin_knots=model.X_thresholds_.tolist(),probabilities=model.y_thresholds_.tolist());validation=q[q.split.eq('exploration')&q.role.eq(role)&q.attempt.eq(1)];p=model.predict(validation.M);metrics.append(dict(role=role,evaluation='Previously explored evaluation',n=len(validation),games=validation.game_pk.nunique(),brier=brier_score_loss(validation.official_success,p),logloss=log_loss(validation.official_success,p,labels=[0,1])));z=validation[KEY+['role','M','official_success']].copy();z['probability']=p;z['evaluation']='Previously explored evaluation';pred.append(z)
  for k in range(3):
   train=a[(a.game_pk%3)!=k];test=a[(a.game_pk%3)==k];f=fit(train);pp=f.predict(test.M);metrics.append(dict(role=role,evaluation='Training game-fold '+str(k),n=len(test),games=test.game_pk.nunique(),brier=brier_score_loss(test.official_success,pp),logloss=log_loss(test.official_success,pp,labels=[0,1])));z=test[KEY+['role','M','official_success']].copy();z['probability']=pp;z['evaluation']='Training out-of-fold';pred.append(z)
  mask=q.role.eq(role)
  for sig in [0,1,2]:q.loc[mask,'p_iso'+str(sig)]=perceived(q.loc[mask,'M'].to_numpy(),model,sig)
 save('calibrated_overturn_metrics',pd.DataFrame(metrics));pd.concat(pred,ignore_index=True).to_csv(R/'calibrated_overturn_predictions.csv.gz',index=False,compression={'method':'gzip','mtime':0});dump('monotone_calibration_parameters',params);q.to_pickle(D/'calibrated_probabilities.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':3});ev=q[q.split.eq('exploration')&q.complete_proxy&q.inning.le(9)]
 scenarios=[('calibrated_tracking','p_iso0',18,1,1),('calibrated_uncertainty_1in','p_iso1',18,1,1),('calibrated_uncertainty_2in','p_iso2',18,1,1),('calibrated_half_frequency','p_iso0',18,.5,1),('calibrated_higher_frequency','p_iso0',18,1.5,1),('calibrated_half_future_value','p_iso0',18,1,.5),('calibrated_higher_future_value','p_iso0',18,1,1.5),('calibrated_extra_continuation','p_iso0',22,1,1)];allcost=[];summary=[];replay=[];cases=[]
 fixed_cases=pd.read_csv(R/'feduccia_cases.csv')
 for label,pc,hz,fr,bv in scenarios:
  c,d=future.build(q[q.split.eq('training')&q.complete_proxy],half,pc,hz,fr,bv);c['scenario']=label;allcost.append(c);a=dec.join_cost(ev,c);a['C']=np.maximum(np.where(a.own_inventory.eq(1),a.C1,a.C2),0);a['p']=a[pc];a['EV']=a.p*a.B_run-(1-a.p)*a.C;a['threshold']=a.C/(a.B_run+a.C).replace(0,np.nan);a['positive']=a.EV.gt(1e-12);sel=a[a.own_inventory.isin([1,2])]
  for (role,bank),s in sel.groupby(['role','own_inventory']):
   summary.append(dict(scenario=label,role=role,bank=int(bank),n=len(s),games=s.game_pk.nunique(),requests=int(s.attempt.sum()),positive=int(s.positive.sum()),positive_unchallenged=int((s.positive&s.attempt.eq(0)).sum()),positive_challenged=int((s.positive&s.attempt.eq(1)).sum()),nonpositive_challenged=int((~s.positive&s.attempt.eq(1)).sum()),nonpositive_unchallenged=int((~s.positive&s.attempt.eq(0)).sum()),request_given_positive=s.loc[s.positive,'attempt'].mean(),mean_C=s.C.mean(),mean_unrequested_positive_local_EV_per1000=float(1000*np.mean(np.maximum(s.EV,0)*s.attempt.eq(0)))))
  rr=dec.replay(dec.join_cost(q[q.split.eq('exploration')&q.complete_proxy&q.stage.lt(hz)],c),pc);rr['scenario']=label;replay.append(rr)
  for case in fixed_cases.itertuples():
   s=sel[sel.game_pk.eq(case.game_pk)&sel.at_bat_number.eq(case.at_bat_number)&sel.pitch_number.eq(case.pitch_number)]
   if len(s):
    z=s.iloc[0];cases.append(dict(scenario=label,game_pk=case.game_pk,at_bat_number=case.at_bat_number,pitch_number=case.pitch_number,p=z.p,C1=z.C1,C2=z.C2,B_run=z.B_run,EV_one=z.p*z.B_run-(1-z.p)*z.C1,EV_two=z.p*z.B_run-(1-z.p)*z.C2))
  if label=='calibrated_tracking':sel[KEY+['role','own_inventory','attempt','official_success','M','B_run','p','C','C1','C2','EV','threshold','review_supported']].to_csv(R/'calibrated_primary_decisions.csv.gz',index=False,compression={'method':'gzip','mtime':0})
  print('Calibrated policy replay',label,flush=True)
 save('calibrated_future_values',pd.concat(allcost,ignore_index=True));save('calibrated_decision_summary',pd.DataFrame(summary));save('calibrated_case_comparison',pd.DataFrame(cases));rr=pd.concat(replay,ignore_index=True);rr.to_csv(R/'calibrated_policy_games.csv.gz',index=False,compression={'method':'gzip','mtime':0});out=[];rng=np.random.default_rng(SEED+3)
 for scenario,s in rr.groupby('scenario',sort=False):
  g=s.groupby(['game_pk','policy']).expected_run_reward.mean().unstack('policy');v=g.to_numpy();cols=list(g.columns);obs=cols.index('Observed request schedule');fix=cols.index('Fixed p >= 0.50');ng=len(v);boot=np.array([v[rng.integers(0,ng,ng)].mean(0) for _ in range(500)])
  for j,policy in enumerate(cols):
   for label,k in [('Absolute reward',None),('Minus logged schedule',obs),('Minus fixed 0.50',fix)]:
    vv=boot[:,j] if k is None else boot[:,j]-boot[:,k];est=v[:,j].mean() if k is None else (v[:,j]-v[:,k]).mean();out.append(dict(scenario=scenario,policy=policy,contrast=label,estimate=est,se=vv.std(ddof=1),ci_low=np.quantile(vv,.025),ci_high=np.quantile(vv,.975),games=ng,team_games=2*ng,units='run-equivalent replay reward per team-game',scope='Conditional fitted-model game intervals; calibration/future uncertainty separate.'))
 save('calibrated_policy_comparison',pd.DataFrame(out));dump('calibration_revision',dict(reason='Raw logistic probability bins substantially underconfident despite low aggregate Brier; monotone calibration tested to meet probability-fitness requirement.',chosen_after_diagnostics=True,all_raw_baseline_results_preserved=True,calibration_labels='Actual requested-review outcomes in original603 training games only',future_and_evaluation_models_recomputed=True,evaluation_is_previously_explored_not_fresh=True,protected_outcomes_read=False))
 print(pd.DataFrame(metrics).to_string(index=False));print(pd.DataFrame(out).query('policy == "Expected-value rule" and contrast == "Minus fixed 0.50"')[['scenario','estimate','ci_low','ci_high']].to_string(index=False))
if __name__=='__main__':main()
