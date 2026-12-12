"""Official-counter pretrends and precision; descriptive contrasts, no causal tests."""
from common import *
from scipy.stats import t
plan=pd.read_csv(OUT/'tables/compact_sample_plan.csv').set_index('game_pk')
parsed=pd.read_csv(OUT/'tables/pilot_team_games.csv')
rows=[];missing=[]
for gid,s in plan.iterrows():
 path=OUT/'sources/summaries'/f'aaa2024_summary_{gid}.json'
 if not path.exists():missing.append(int(gid));continue
 d=json.loads(path.read_text());a=d['gameData'].get('absChallenges')
 if not a:missing.append(int(gid));continue
 for side in ['home','away']:
  v=a.get(side,{})
  if not all(isinstance(v.get(k),int) for k in ['usedSuccessful','usedFailed','remaining']):raise ValueError((gid,side,v))
  team=int(s[side+'_id']);post=s.date>='2024-06-25';allowance=2 if post and s.home_league==117 else 3
  old=parsed[parsed.game_pk.eq(gid)&parsed.team.eq(team)].iloc[0]
  rows.append(dict(game_pk=gid,team=team,date=s.date,league=int(s.home_league),post=post,home=side=='home',
   requests=v['usedSuccessful']+v['usedFailed'],corrections=v['usedSuccessful'],failures=v['usedFailed'],remaining=v['remaining'],
   policy_allowance=allowance,remaining_plus_failed=v['usedFailed']+v['remaining'],source_has_challenges=a.get('hasChallenges'),
   current_inning=d['liveData']['linescore'].get('currentInning'),
   parsed_regulation_requests=int(old.requests),parsed_regulation_corrections=int(old.corrections),
   parsed_terminal_play_only=int(old.terminal_play_only),adverse_takes_proxy=int(old.adverse_takes),bank_eligible_proxy=int(old.bank_eligible_proxy)))
q=pd.DataFrame(rows).sort_values(['date','league','game_pk','team']);q['week']=(pd.to_datetime(q.date)-pd.Timestamp('2024-05-03')).dt.days/7
q['counter_budget_mismatch']=q.remaining_plus_failed.ne(q.policy_allowance)
save('tables/did_official_team_games.csv',q)
save('tables/did_counter_accounting_flags.csv',q[q.counter_budget_mismatch])
g=q.groupby(['date','league','game_pk','post','week']).agg(requests=('requests','sum'),corrections=('corrections','sum'),teams=('team','size')).reset_index()
assert g.teams.eq(2).all();g['requests_per_team_game']=g.requests/2;g['corrections_per_team_game']=g.corrections/2
def groupmetrics(s):
 r=s.requests.sum();c=s.corrections.sum();n=len(s)
 return dict(games=n,team_games=2*n,requests=r,corrections=c,requests_per_team_game=r/(2*n),corrections_per_team_game=c/(2*n),success_percent=100*c/r,
  request_sampling_se=s.requests_per_team_game.std(ddof=1)/np.sqrt(n),correction_sampling_se=s.corrections_per_team_game.std(ddof=1)/np.sqrt(n),
  success_sampling_se=100*np.sqrt(n/(n-1)*np.sum((s.corrections-(c/r)*s.requests)**2))/r)
weekly=pd.DataFrame([dict(date=k[0],league=k[1],**groupmetrics(s)) for k,s in g.groupby(['date','league'])]);weekly['post']=weekly.date.ge('2024-06-25');weekly['week']=(pd.to_datetime(weekly.date)-pd.Timestamp('2024-05-03')).dt.days/7
period=pd.DataFrame([dict(league=k[0],post=k[1],**groupmetrics(s)) for k,s in g.groupby(['league','post'])])
save('tables/did_weekly_outcomes.csv',weekly);save('tables/did_period_outcomes.csv',period)
# Diagnose changes in the IL-minus-PCL gap over the eight pre-policy Fridays.
# Intervals condition on a short time-series error model; not assignment-based.
def ols_hac(x,y,lag=1):
 bread=np.linalg.pinv(x.T@x);beta=bread@(x.T@y);score=x*(y-x@beta)[:,None];meat=score.T@score
 for k in range(1,lag+1):
  cross=score[k:].T@score[:-k];meat+=(1-k/(lag+1))*(cross+cross.T)
 return beta,bread@meat@bread*len(y)/(len(y)-x.shape[1])
trends=[]
for metric,tolerance in [('requests_per_team_game',.05),('corrections_per_team_game',.025),('success_percent',1.)]:
 pre=weekly[~weekly.post].pivot(index='week',columns='league',values=metric).dropna();gap=pre[117]-pre[112];x=np.column_stack([np.ones(len(gap)),gap.index.to_numpy()]);beta,cov=ols_hac(x,gap.to_numpy());se=np.sqrt(cov[1,1]);crit=t.ppf(.975,len(gap)-2)
 trends.append(dict(outcome=metric,pre_weeks=len(gap),gap_slope_per_week=beta[1],time_series_se=se,ci_low=beta[1]-crit*se,ci_high=beta[1]+crit*se,
  descriptive_p=2*t.sf(abs(beta[1]/se),len(gap)-2),drift_resolution_per_week=tolerance,
  within_resolution=bool(beta[1]-crit*se>-tolerance and beta[1]+crit*se<tolerance),
  uncertainty='HAC lag1 and t6 working time-series interval; 8 weeks; not league-assignment-valid inference'))
save('tables/did_pretrend_diagnostics.csv',pd.DataFrame(trends))
# Report the arithmetic contrast and modest FE sensitivity without attaching a
# causal p-value or an invalid team-clustered confidence interval.
contrasts=[];power=[]
for metric,source_y in [('requests_per_team_game','requests'),('corrections_per_team_game','corrections'),('success_percent',None)]:
 z=period.set_index(['league','post']);diff=(z.loc[(117,True),metric]-z.loc[(117,False),metric])-(z.loc[(112,True),metric]-z.loc[(112,False),metric])
 term=dict(outcome=metric,arithmetic_did=diff,causal_estimate=False,assignment_valid_ci_available=False)
 if source_y:
  team=pd.get_dummies(q.team.astype(str),drop_first=True,dtype=float);date=pd.get_dummies(q.date,drop_first=True,dtype=float)
  treatment=q.league.eq(117).to_numpy()*q.post.to_numpy();x=np.column_stack([np.ones(len(q)),team,date,q.home.to_numpy(float),treatment]);beta=np.linalg.lstsq(x,q[source_y].to_numpy(),rcond=None)[0]
  term['team_and_calendar_FE_did']=beta[-1]
  se_field='request_sampling_se' if source_y=='requests' else 'correction_sampling_se'
 else:se_field='success_sampling_se'
 optimistic_se=np.sqrt(np.sum(period[se_field].to_numpy()**2))
 power.append(dict(outcome=metric,pilot_games=len(g),pilot_team_games=len(q),idealized_independent_game_se=optimistic_se,
  idealized_80pct_mde=2.8*optimistic_se,assignment_level_mde='Not estimable credibly from one treated and one control league',
  warning='Optimistic sampling calculation only; ignores league shocks, serial dependence, policy selection, counter error and pretrend uncertainty'))
 contrasts.append(term)
save('tables/did_descriptive_contrasts.csv',pd.DataFrame(contrasts));save('tables/did_precision.csv',pd.DataFrame(power))
# Metadata-only season counts are upper bounds, not verified season coverage.
s=pd.read_csv(OUT/'tables/aaa_schedule.csv');s=s[s.status.eq('Final')&s.game_type.eq('R')].drop_duplicates('game_pk');date=pd.to_datetime(s.date);s['post']=date.ge('2024-06-25');s['weekday']=date.dt.day_name();s['scheduled_challenge_mode']=s.post|s.weekday.isin(['Friday','Saturday','Sunday']);s['weekend']=s.weekday.isin(['Friday','Saturday','Sunday'])
counts=s.groupby(['home_league','post','scheduled_challenge_mode','weekend']).agg(games=('game_pk','size'),teams_home=('home_id','nunique')).reset_index();save('tables/did_season_schedule_support.csv',counts)
extended=[]
for metric,field in [('requests_per_team_game','requests_per_team_game'),('corrections_per_team_game','corrections_per_team_game')]:
 variance=0.;total=0
 for (league,post),f in g.groupby(['league','post']):
  capacity=int(counts.loc[counts.home_league.eq(league)&counts.post.eq(post)&counts.weekend,'games'].sum())
  variance+=f[field].var(ddof=1)/capacity;total+=capacity
 extended.append(dict(outcome=metric,schedule_weekend_games_upper_bound=total,idealized_full_weekend_mde=2.8*np.sqrt(variance),
  interpretation='Hypothetical independent-game extrapolation from pilot variance, not causal power; outcomes, mode exceptions and complete season coverage not verified.'))
save('tables/did_full_schedule_precision_scenario.csv',pd.DataFrame(extended))
coverage=q.groupby(['league','post']).agg(team_games=('game_pk','size'),teams=('team','nunique'),counter_budget_flags=('counter_budget_mismatch','sum')).reset_index()
audit=q[q.current_inning.le(9)].copy();audit['request_difference']=audit.requests-audit.parsed_regulation_requests;audit['correction_difference']=audit.corrections-audit.parsed_regulation_corrections
save('tables/did_measurement_comparison.csv',audit)
measurement=audit.groupby(['league','post']).agg(team_games=('team','size'),counter_requests=('requests','sum'),parsed_requests=('parsed_regulation_requests','sum'),counter_corrections=('corrections','sum'),parsed_corrections=('parsed_regulation_corrections','sum'),mismatched_requests=('request_difference',lambda z:int(z.ne(0).sum())),mismatched_corrections=('correction_difference',lambda z:int(z.ne(0).sum()))).reset_index();save('tables/did_measurement_summary.csv',measurement)
mm=measurement.set_index(['league','post']);sens=[]
for metric in ['requests','corrections']:
 for source in ['counter','parsed']:
  rates=mm[source+'_'+metric]/mm.team_games
  contrast=rates.loc[(117,True)]-rates.loc[(117,False)]-rates.loc[(112,True)]+rates.loc[(112,False)]
  sens.append(dict(outcome=metric,source=source,nonextra_team_games=len(audit),descriptive_did=contrast,causal_estimate=False))
save('tables/did_measurement_contrast_sensitivity.csv',pd.DataFrame(sens))
dump('logs/did_gate.json',dict(planned_games=len(plan),observed_games=len(g),missing_summary_games=missing,team_games=len(q),teams=q.team.nunique(),pre_weeks=int(weekly.loc[~weekly.post,'date'].nunique()),post_weeks=int(weekly.loc[weekly.post,'date'].nunique()),
 official_summary_fields_verified=True,exact_legal_opportunities_verified=False,
 nonextra_counter_budget_flags=int(q.loc[q.current_inning.le(9),'counter_budget_mismatch'].sum()),
 nonextra_team_games=len(audit),nonextra_request_counter_parser_disagreements=int(audit.request_difference.ne(0).sum()),
 nonextra_correction_counter_parser_disagreements=int(audit.correction_difference.ne(0).sum()),
 independently_verified_summary_accuracy=False,
 pretrend_resolution_all_pass=bool(pd.DataFrame(trends).within_resolution.all()),
 treatment_assignment_clusters=2,treated_clusters=1,control_clusters=1,
 causal_models_fit=0,descriptive_FE_count_models=2,
 decision='NO-GO for replacing fallback with a causal DiD now. GO for bounded official-counter data feasibility; cautious descriptive policy comparison only.',
 counterinterpretation='usedSuccessful/usedFailed are source counters, not independently established ground truth. Flags and parser disagreement require reconciliation, not automatic exclusion of unusual games.'))
print(period.to_string(index=False));print(pd.DataFrame(trends).to_string(index=False));print(pd.DataFrame(contrasts).to_string(index=False));print(pd.DataFrame(power).to_string(index=False));print(coverage.to_string(index=False));print((OUT/'logs/did_gate.json').read_text())
