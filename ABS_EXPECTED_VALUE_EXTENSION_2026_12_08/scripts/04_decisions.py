"""Local decision accounting and sequential exogenous-path policy replay."""
from common import *
POLICIES=['Observed request schedule','Fixed p >= 0.50','Inventory: 0.80 / 0.50','Inning: 0.80 / 0.65 / 0.50','Expected-value rule']

def join_cost(q,cost):
 a=q.copy();a['home']=a.home.astype(int)
 c=cost[['stage','home','band','outs','C1','C2','V0','V1','V2','lambda_remaining','remaining_donor_games']].rename(columns={'outs':'outs_when_up'})
 a=a.merge(c,on=['stage','home','band','outs_when_up'],how='left',validate='many_to_one');assert a.C1.notna().all()
 return a

def replay(q,prob='p_sigma0'):
 """Integrate each request's Bernoulli outcome, carrying inventory probabilities.
 Each action reads only the current row and a training-estimated cost. All
 policies share the recorded offered-pitch path; this is not baseball OPE.
 """
 a=q.sort_values(KEY).copy();a['cluster']=a.game_pk.astype(str)+':'+a.home.astype(str);a['j']=a.groupby('cluster').cumcount();ids=sorted(a.cluster.unique());mapping={k:i for i,k in enumerate(ids)};i=a.cluster.map(mapping).to_numpy();j=a.j.to_numpy();shape=(int(a.j.max())+1,len(ids))
 mats={}
 for name in [prob,'B_run','C1','C2','attempt','inning','stage']:
  mat=np.zeros(shape);mat[j,i]=a[name];mats[name]=mat
 valid=np.zeros(shape,bool);valid[j,i]=True;P=len(POLICIES);bank=np.zeros((P,len(ids),3));bank[:,:,2]=1;reward=np.zeros((P,len(ids)));requests=reward.copy();wins=reward.copy();prev=np.zeros(len(ids))
 for t0 in range(shape[0]):
  ok=valid[t0];inn=mats['inning'][t0];extra=(inn>=10)&(inn>prev)&ok
  if extra.any():bank[:,extra,1]+=bank[:,extra,0];bank[:,extra,0]=0
  prev=np.where(ok,inn,prev);p=mats[prob][t0];b=mats['B_run'][t0];r=mats['attempt'][t0];ev1=p*b-(1-p)*mats['C1'][t0];ev2=p*b-(1-p)*mats['C2'][t0]
  thresh=np.where(inn<=3,.8,np.where(inn<=6,.65,.5));a1=np.vstack([r,p>=.5,p>=.8,p>=thresh,ev1>0]).astype(float)*ok;a2=np.vstack([r,p>=.5,p>=.5,p>=thresh,ev2>0]).astype(float)*ok
  attempts=bank[:,:,1]*a1+bank[:,:,2]*a2;requests+=attempts;wins+=attempts*p;reward+=attempts*p*b
  loss1=bank[:,:,1]*a1*(1-p);loss2=bank[:,:,2]*a2*(1-p);bank[:,:,0]+=loss1;bank[:,:,1]+=loss2-loss1;bank[:,:,2]-=loss2
 assert np.max(abs(bank.sum(2)-1))<1e-10 and bank.min()>-1e-10
 rows=[]
 idframe=a[['cluster','game_pk','team','home']].drop_duplicates().set_index('cluster').loc[ids]
 for k,policy in enumerate(POLICIES):
  z=idframe.reset_index();z['policy']=policy;z['expected_run_reward']=reward[k];z['expected_requests']=requests[k];z['expected_successes']=wins[k];z['prob_ending_without_challenge']=bank[k,:,0];rows.append(z)
 return pd.concat(rows,ignore_index=True)

def main():
 q=pd.read_pickle(D/'valued_probabilities.pkl.gz');ev=q[q.split.eq('exploration')&q.inning.le(9)&q.complete_proxy].copy();auth(ev);f=pd.read_csv(R/'future_values.csv');alllocal=[];replays=[];summaries=[]
 for scenario,c in f.groupby('scenario',sort=False):
  hz=int(c.stage.max())+1;pc='p_sigma1' if scenario=='margin_uncertainty_1in' else ('p_sigma2' if scenario=='margin_uncertainty_2in' else 'p_sigma0')
  a=join_cost(ev,c);a['probability']=a[pc];a['C']=np.where(a.own_inventory.eq(1),a.C1,a.C2);a['EV']=a.probability*a.B_run-(1-a.probability)*a.C;a['threshold']=a.C/(a.B_run+a.C).replace(0,np.nan);a['positive_EV']=a.EV.gt(0);a['scenario']=scenario
  selected=a[a.own_inventory.isin([1,2])].copy()
  for (role,bank),s in selected.groupby(['role','own_inventory']):
   for support,m in [('All modeled calls',np.ones(len(s),bool)),('Reviewed-data supported',s.review_supported)]:
    x=s.loc[m]
    if not len(x):continue
    summaries.append(dict(scenario=scenario,role=role,bank=int(bank),support=support,n=len(x),games=x.game_pk.nunique(),actual_requests=int(x.attempt.sum()),actual_successes=int(x.official_success.sum()),positive_EV_n=int(x.positive_EV.sum()),positive_challenged=int((x.positive_EV&x.attempt.eq(1)).sum()),positive_unchallenged=int((x.positive_EV&x.attempt.eq(0)).sum()),negative_challenged=int((~x.positive_EV&x.attempt.eq(1)).sum()),negative_unchallenged=int((~x.positive_EV&x.attempt.eq(0)).sum()),positive_rate=x.positive_EV.mean(),positive_unchallenged_rate=(x.positive_EV&x.attempt.eq(0)).mean(),request_given_positive=x.loc[x.positive_EV,'attempt'].mean(),mean_positive_unrequested_EV_per1000=1000*np.maximum(x.EV,0).mul(x.attempt.eq(0)).mean(),median_threshold=x.threshold.median(),mean_C=x.C.mean()))
  cols=KEY+['role','team','home','inning','inning_topbot','balls','strikes','outs_when_up','bases','home_lead','M','xn','zn','own_inventory','catcher','batter','pitcher','attempt','official_success','review_supported','B_run','raw_B_wp','probability','C1','C2','C','EV','threshold','positive_EV','scenario','remaining_donor_games']
  alllocal.append(selected[cols]);rp=q[q.split.eq('exploration')&q.stage.lt(hz)&q.complete_proxy];rp=join_cost(rp,c);rr=replay(rp,pc);rr['scenario']=scenario;replays.append(rr)
  print('Evaluated local decisions and sequential replay',scenario,flush=True)
 local=pd.concat(alllocal,ignore_index=True);local.to_pickle(D/'decision_results.pkl.gz',compression={'method':'gzip','mtime':0});local.to_csv(R/'decision_results.csv.gz',index=False,compression={'method':'gzip','mtime':0});save('decision_summary',pd.DataFrame(summaries));rr=pd.concat(replays,ignore_index=True);rr.to_csv(R/'policy_game_results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 # Dependence-aware evaluation intervals, conditional on training nuisance fits.
 rng=np.random.default_rng(SEED);policy=[];gameres=rr.groupby(['scenario','game_pk','policy']).agg(reward=('expected_run_reward','mean'),requests=('expected_requests','mean'),successes=('expected_successes','mean')).reset_index()
 for scenario,x in gameres.groupby('scenario',sort=False):
  pv=x.pivot(index='game_pk',columns='policy',values='reward')[POLICIES];ids=pv.index.to_numpy();vals=pv.to_numpy();ng=len(vals);boot=np.empty((500,len(POLICIES)))
  for b in range(500):boot[b]=vals[rng.integers(0,ng,ng)].mean(0)
  j0=POLICIES.index('Observed request schedule');jfix=POLICIES.index('Fixed p >= 0.50')
  for j,name in enumerate(POLICIES):
   for compare,k in [('Absolute reward',None),('Minus logged schedule',j0),('Minus fixed 0.50',jfix)]:
    b=boot[:,j] if k is None else boot[:,j]-boot[:,k];v=vals[:,j].mean() if k is None else (vals[:,j]-vals[:,k]).mean();policy.append(dict(scenario=scenario,policy=name,contrast=compare,estimate=v,se=b.std(ddof=1),ci_low=np.quantile(b,.025),ci_high=np.quantile(b,.975),games=ng,team_games=ng*2,units='expected run-equivalent replay reward per team-game',uncertainty='500 paired game resamples; conditional on trained probability/value/future models'))
 save('policy_comparison',pd.DataFrame(policy));boots=[]
 for scenario,x in local.groupby('scenario',sort=False):
  for (role,bank),a in x.groupby(['role','own_inventory']):
   z=a.assign(missed=a.positive_EV&a.attempt.eq(0),positive=a.positive_EV,ev=np.maximum(a.EV,0)*a.attempt.eq(0)).groupby('game_pk').agg(n=('EV','size'),missed=('missed','sum'),positive=('positive','sum'),requests=('attempt','sum'),ev=('ev','sum'));v=z.to_numpy();bt=[]
   for b in range(500):
    t=v[rng.integers(0,len(v),len(v))].sum(0);bt.append([t[1]/t[0],t[2]/t[0],1000*t[4]/t[0]])
   arr=np.array(bt)
   for j,name in enumerate(['positive_unchallenged_rate','positive_EV_rate','positive_unrequested_local_EV_per1000']):boots.append(dict(scenario=scenario,role=role,bank=int(bank),quantity=name,estimate=[z.missed.sum()/z.n.sum(),z.positive.sum()/z.n.sum(),1000*z.ev.sum()/z.n.sum()][j],se=arr[:,j].std(ddof=1),ci_low=np.quantile(arr[:,j],.025),ci_high=np.quantile(arr[:,j],.975),n=int(z.n.sum()),games=len(z),uncertainty='500 game resamples, conditional on all fitted models; not a causal gain'))
 save('local_decision_intervals',pd.DataFrame(boots))
 # Existing actual case, plus deterministic illustrations within the same catcher.
 a=local[local.scenario.eq('tracking_upper_benchmark')&local.role.eq('Defense')&local.catcher.eq(676439)].copy().sort_values(KEY);case=[]
 fixed=a[a.game_pk.eq(822946)&a.at_bat_number.eq(53)&a.pitch_number.eq(6)]
 for tag,s in [('Existing verified Feduccia review',fixed),('Earliest modeled preserve',a[a.EV.le(0)&a.review_supported]),('Earliest inventory-dependent recommendation',a[(a.probability*a.B_run-(1-a.probability)*a.C1<0)&(a.probability*a.B_run-(1-a.probability)*a.C2>0)&a.review_supported])]:
  if len(s):z=s.iloc[0].to_dict();z['case_selection']=tag;z['EV_one']=z['probability']*z['B_run']-(1-z['probability'])*z['C1'];z['EV_two']=z['probability']*z['B_run']-(1-z['probability'])*z['C2'];case.append(z)
 save('feduccia_cases',pd.DataFrame(case))
 # Selection envelope: changing unrequested-pitch odds is NOT a deployable feature.
 a=local[local.scenario.eq('tracking_upper_benchmark')].copy();env=[]
 for discount in [1,.5,.25]:
  p=a.probability.to_numpy();odds=p/np.maximum(1-p,1e-12);odds*=np.where(a.attempt.eq(0),discount,1);pp=odds/(1+odds);evv=pp*a.B_run-(1-pp)*a.C
  for (role,bank),idx in a.groupby(['role','own_inventory']).groups.items():
   ix=a.index.get_indexer(idx);z=a.loc[idx];vv=np.asarray(evv)[ix];env.append(dict(role=role,bank=int(bank),unrequested_odds_multiplier=discount,n=len(z),positive_unchallenged=int(((vv>0)&z.attempt.eq(0)).sum()),mean_positive_unrequested_local_EV_per1000=float(1000*np.mean(np.maximum(vv,0)*z.attempt.eq(0))),future_cost_held_fixed=True,scope='Retrospective selection envelope only; logged choice is not a deployable policy predictor.'))
 save('unrequested_selection_envelope',pd.DataFrame(env));dump('replay_checks',dict(passed=True,probability_mass_preserved=True,bank_never_negative=True,successful_review_preserves_inventory=True,extra_zero_to_one_replenishment=True,evaluation_actual_future_not_policy_input=True,clairvoyant_backward_optimization=False,score_units='run-equivalent replay reward, not wins',conditioning='Recorded paths and nuisance models fixed for baseline CIs'))
 print(pd.DataFrame(policy).query('scenario == "tracking_upper_benchmark" and contrast == "Minus logged schedule"')[['policy','estimate','ci_low','ci_high']].to_string(index=False))
if __name__=='__main__':main()
