"""Complete the prespecified retained/excluded rate comparison with working CIs."""
from common import *
rows=[]
for role in ['Batter','Defense']:
 s=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz').reset_index(drop=True);auth(s);y=s.won_request.to_numpy(float)
 scores=[];means=[]
 for rule in RULES:
  keep,_=support(s,rule);m1=y[keep].mean();m0=y[~keep].mean()
  i1=keep*(y-m1)/keep.sum();i0=(~keep)*(y-m0)/(~keep).sum()
  scores += [i1*1000,i0*1000,i1/m1-i0/m0]
  means.append((m1,m0))
 se,ci=interval(s,np.column_stack(scores))
 for j,(rule,(m1,m0)) in enumerate(zip(RULES,means)):
  rr=m1/m0
  rows.append(dict(role=role,rule=rule[0],retained_per1000=m1*1000,retained_ci_low=m1*1000-ci[3*j],retained_ci_high=m1*1000+ci[3*j],
                   excluded_per1000=m0*1000,excluded_ci_low=m0*1000-ci[3*j+1],excluded_ci_high=m0*1000+ci[3*j+1],
                   rate_ratio=rr,log_rate_ratio_se=se[3*j+2],rr_ci_low=np.exp(np.log(rr)-ci[3*j+2]),rr_ci_high=np.exp(np.log(rr)+ci[3*j+2])))
r=pd.DataFrame(rows);a=pd.read_csv(OUT/'results/matching_sensitivity.csv');m=r.merge(a,on=['role','rule'],validate='one_to_one')
assert abs(m.rate_ratio-m.retained_excluded_rate_ratio).max()<1e-12
save('retained_excluded_rate_intervals.csv',r)
dump('logs/rate_interval_verification.json',dict(rows=len(r),ratio_point_max_difference=float(abs(m.rate_ratio-m.retained_excluded_rate_ratio).max()),
      method='Joint raw-rate influences; clustered t29 and log-ratio intervals; support conditional; no fitted-model component needed',**preserved()))
print('Completed retained/excluded rate and log-ratio working intervals for all 18 prespecified comparisons.')
