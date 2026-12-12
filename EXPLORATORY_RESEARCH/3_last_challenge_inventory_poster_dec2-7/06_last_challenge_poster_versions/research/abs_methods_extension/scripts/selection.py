from common import *
from scipy.stats import t

def main():
 summaries=[];profiles=[];reasons=[]
 for role in ['Batter','Defense']:
  s=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz');auth(s)
  for keep,g in s.groupby('retained'):
   for bank,gg in [('all',g)]+[(str(b),f) for b,f in g.groupby('own_inventory')]:
    summaries.append(dict(role=role,retained=keep,bank=bank,n=len(gg),games=gg.game_pk.nunique(),requests=int(gg.attempt.sum()),corrections=int(gg.won_request.sum()),request_per1000=gg.attempt.mean()*1000,correction_per1000=gg.won_request.mean()*1000,success_given_request=gg.won_request.sum()/gg.attempt.sum()))
  for col in ['geometry_side','margin_band','count_stand','inning','own_inventory','score_band','sector','pitch_type','team']:
   for level,g in s.groupby(col,observed=True,dropna=False):
    profiles.append(dict(role=role,covariate=col,level=level,n=len(g),retained=int(g.retained.sum()),retention=g.retained.mean(),requests=int(g.attempt.sum()),corrections=int(g.won_request.sum()),corrections_retained=int(g.loc[g.retained,'won_request'].sum())))
  for reason,g in s.groupby('reason'):
   reasons.append(dict(role=role,reason=reason,n=len(g),requests=int(g.attempt.sum()),corrections=int(g.won_request.sum())))
  # Joint game cluster intervals for retained-minus-excluded event rates.
  for outcome in ['attempt','won_request']:
   mask=s.retained.to_numpy();y=s[outcome].to_numpy();m1=y[mask].mean();m0=y[~mask].mean();ii=mask*(y-m1)/mask.sum()-(~mask)*(y-m0)/(~mask).sum();cov=C.covariance(ii[:,None],s,1);se=np.sqrt(max(c[0,0] for c in cov.values()))*1000;v=(m1-m0)*1000
   summaries.append(dict(role=role,retained='difference',bank='all',outcome=outcome,estimate=v,se=se,ci_low=v-t.ppf(.975,29)*se,ci_high=v+t.ppf(.975,29)*se))
 save('retained_excluded_rates.csv',pd.DataFrame(summaries));save('exclusion_profiles.csv',pd.DataFrame(profiles));save('exclusion_reasons.csv',pd.DataFrame(reasons))
if __name__=='__main__':main()
