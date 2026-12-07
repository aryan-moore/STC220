"""Known-zero counterfactual for focal tenth-inning request eligibility only."""
from common import *
from scipy.stats import t
q=pd.read_csv(OUT/'results/extra_entry_team_games.csv');q=q[q.receives_at10].copy()
assert len(q)==112 and q.game_pk.nunique()==92 and q.end9_inventory.eq(0).all()
rows=[]
def variance(score,keys):
 grouped=pd.Series(score).groupby(keys,sort=False).sum();g=len(grouped)
 return float(grouped.to_numpy()@grouped.to_numpy())*g/(g-1),g
for outcome in ['requests','corrections']:
 y=q[outcome].to_numpy(float);mu=y.mean();score=(y-mu)/len(q)
 vg,ng=variance(score,q.game_pk.to_numpy());vt,nt=variance(score,q.team.to_numpy());vi,ni=variance(score,np.arange(len(q)))
 candidates={'game':vg,'team':vt,'game_plus_team':vg+vt-vi};se=np.sqrt(max(candidates.values()));df=min(ng,nt)-1;crit=t.ppf(.975,df)
 rows.append(dict(outcome=outcome,total=int(y.sum()),recipient_team_games=len(q),recipient_games=ng,recipient_teams=nt,
  mean_enabled_per_recipient=mu,known_no_grant_counterfactual=0,working_cluster_se=se,working_ci_low=mu-crit*se,working_ci_high=mu+crit*se,
  df=df,variance_rule='Maximum of game, team and game+team-minus-intersection cluster candidates; t(min clusters-1)',
  estimand='Conditional tenth-inning own-team review-count effect for actual exhausted entrants of granting eligibility versus keeping focal team ineligible throughout that inning.',
  identification='By legal impossibility of own-team ABS requests under no grant; no randomization or behavioral exchangeability claimed.',
  limits='Requires correct logs/rule compliance, no alternative within-inning restoration, consistency and focal intervention after observed eligibility. CI only sampling/cluster approximation; no p-value or policy-optimality inference.'))
save('results/extra_known_zero_accounting.csv',pd.DataFrame(rows))
dump('results/accounting_scope.json',dict(narrow_quantity_identified_under_stated_rule=True,strategic_behavior_identified=False,
  no_grant_legal_opportunity_rate_defined=False,accuracy_difference_defined=False,
  net_call_correctness_or_run_effect_identified=False,
  novel_causal_design=False,causal_regression_models_fit=0,
  warning='Known-zero count accounting does not validate RDiT, difference-in-discontinuities or comparison with nonexhausted teams.'))
print(pd.DataFrame(rows)[['outcome','total','mean_enabled_per_recipient','working_ci_low','working_ci_high','recipient_games','recipient_teams']].to_string(index=False))
