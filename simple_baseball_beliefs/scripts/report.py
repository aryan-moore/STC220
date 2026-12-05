from common import *

def md(f):return f.to_markdown(index=False,floatfmt='.3f')
PRIMARY={'H1':'repeat','H2':'next_geo_zone','H3':'next_geo_zone'}
NAMES={'H1':'Hard-hit versus weak outs','H2':'Walks versus bases-empty singles','H3':'Infield errors versus infield singles'}
PER=['development_2021_2024','2025','2026']
def table(r,primary_only=False):
 a=r.copy();a['scale']=np.where(a.outcome.isin(['repeat','next_geo_zone','next_walk_y']),100,1)
 a['effect']=a.estimate*a.scale;a['low']=a.ci_low*a.scale;a['high']=a.ci_high*a.scale
 a['units']=np.where(a.scale.eq(100),'percentage points',np.where(a.outcome.eq('next_release_speed'),'mph','feet'))
 return a[['hypothesis','period','model','outcome','effect','low','high','units','n','exposed','comparison']]

def main():
 r=pd.read_csv(OUT/'results/estimates.csv');support=pd.read_csv(OUT/'results/sample_support.csv');q={h:pd.read_pickle(OUT/f'results/cohort_{h}.pkl.gz') for h in PRIMARY};aud=[json.loads((OUT/f'logs/audit_{year}.json').read_text()) for year in range(2021,2027)]
 counts=[];missing=[];retention=[];profiles=[]
 units=[]
 for h,f in q.items():
  for period,g in [('development_2021_2024',f[f.game_year.le(2024)]),('2025',f[f.game_year.eq(2025)]),('2026',f[f.game_year.eq(2026)])]:
   g=g[g[PRIMARY[h]].notna()]
   for name in ['pitcher_season','pitcher_game']:
    code=g[name].astype(str)+((':'+g.end_family.astype(str)) if h=='H1' else '')
    z=g.assign(unit=code).groupby('unit')[h+'_exposure'].agg(['size','sum']);mixed=(z['sum']>0)&(z['sum']<z['size'])
    units.append(dict(hypothesis=h,period=period,unit=name,units=len(z),mixed_units=int(mixed.sum()),observations_in_mixed_units=int(z.loc[mixed,'size'].sum()),total_n=len(g)))
 save('within_unit_support.csv',pd.DataFrame(units))

 for h,f in q.items():
  auth(f)
  for year,g in f.groupby('game_year'):
   counts.append(dict(hypothesis=h,year=year,pairs=len(g),games=g.game_pk.nunique(),pitchers=g.pitcher.nunique(),primary_n=int(g[PRIMARY[h]].notna().sum()),exposed=int(g[h+'_exposure'].sum()),comparison=int(g[h+'_exposure'].eq(0).sum())))
   for col in [PRIMARY[h],'next_walk_y','next_spread_y','end_launch_speed','end_launch_angle','prior10_zone','prior10_speed','temperature','wind_speed']:
    missing.append(dict(hypothesis=h,year=year,field=col,n=len(g),missing=int(g[col].isna().sum()),missing_fraction=g[col].isna().mean()))
  for col in ['end_bb_type','end_family','transition']:
   for (value,ex),g in f[f.game_year.le(2024)].groupby([col,h+'_exposure'],observed=True):profiles.append(dict(hypothesis=h,dimension=col,level=str(value),exposure=ex,n=len(g),primary_mean=g[PRIMARY[h]].mean()))
 raw=r[r.model.eq('raw')].copy();raw['scale']=np.where(raw.outcome.isin(['repeat','next_geo_zone','next_walk_y']),100,1);raw['exposed_rate']=raw.exposed_mean*raw.scale;raw['comparison_rate']=raw.comparison_mean*raw.scale;save('raw_group_rates.csv',raw[['hypothesis','period','outcome','exposed_rate','comparison_rate','n','exposed','comparison']])
 save('cohort_counts.csv',pd.DataFrame(counts));save('missingness.csv',pd.DataFrame(missing));save('development_composition.csv',pd.DataFrame(profiles))
 prim=r[((r.hypothesis=='H1')&(r.outcome=='repeat'))|((r.hypothesis!='H1')&(r.outcome=='next_geo_zone'))]
 save('primary_results_readable.csv',table(prim));save('all_results_readable.csv',table(r))
 # Exclusion/continuation profile is before outcome fitting, not inverse-probability correction.
 flows=pd.concat([pd.read_csv(OUT/f'results/flow_{year}.csv') for year in range(2021,2027)],ignore_index=True);save('initial_extraction_flow.csv',flows)
 dev=r[r.period.eq('development_2021_2024')&r.model.eq('main')]
 def effect(h,period,model='main'):
  a=prim[(prim.hypothesis==h)&(prim.period==period)&(prim.model==model)].iloc[0];return f"{a.estimate*100:+.2f} [{a.ci_low*100:+.2f}, {a.ci_high*100:+.2f}]"
 feasibility=f'''# Feasibility and estimands

## Data and sequencing

Read-only local Statcast regular seasons 2021–2025 plus the explicitly authorized 2026 IDs. SQL excludes the 483 protected games before loading outcome rows. We use actual events, tracking and text; no outcomes are simulated. All prior project files are preserved, with poster content hashes checked separately.

The source contains {sum(a['raw_rows'] for a in aud):,} pitch/event rows across these permitted years. Each season is processed independently. Duplicate pitch keys trigger exclusion of the entire affected game; {sum(a['duplicate_games_excluded'] for a in aud)} games fail that rule. Plate appearances are reconstructed from `(game_pk, at_bat_number)` and pitches sorted by pitch number. The terminal source row must contain a completed, nontruncated PA result and a delivered pitch. Anchor PAs must have one pitcher, one batter and no automatic-ball/strike award.

The response is the first delivered pitch of **the immediately next PA**, at-bat number exactly +1, same half-inning, different batter, same pitcher and a 0–0 starting count. We never jump over absent PAs, pitcher substitutions or inning endings. Primary first-pitch outcomes do **not** require that pitcher to survive the rest of the next PA. Complete next-PA secondaries additionally require unchanged pitcher and a completed endpoint. Location dispersion requires at least three jointly tracked next-PA pitches.

The state immediately before the terminal event (`end_bases`, `end_outs_when_up`) and the observed next-first-pitch state define the transition. They are not confused with the anchor PA's initial state. Extraction retains both, and `event_states()` harmonizes the event-based analysis definition. `event_state_flow_H*.csv` is the final pre-support cohort flow; `initial_extraction_flow.csv` retains the initial PA-start diagnostic. Selecting same-pitcher continuers, tracked contact and shared states defines the target, and can induce selection bias. The continuation tables are descriptive, not a correction for that selection.

An independent public-feed check covers six hypothesis/arm checks on five unique hash-selected anchors in five 2025 games (one single qualifies for both H2 and H3). Terminal event, pitcher, next hitter, next family, velocity and base-out state agree. This is a spot check, not proof of every historical feed or scorer decision. `sequence_validation.csv` preserves each check.

## Exact comparisons

| Hypothesis | Exposure and comparison | Primary estimand |
|---|---|---|
| H1 | Field outs with exit velocity ≥95 mph versus <80 mph, excluding bunts, scoring terminal outs and inning-ending outs; same next pitcher/hitter eligibility | Hard-minus-weak difference in first-pitch repetition of the terminal pitch's family, conditional on the fixed adjustment design. Predictor tendencies are held within pitcher-season × preceding family. The raw difference is also reported. |
| H2 | Nonintentional walk versus single from a PA beginning bases empty, leaving runner on first only, unchanged outs and no runs | Walk-minus-single difference in the following first pitch's geometric zone probability under the same observed state. |
| H3 | Ground-ball reach-on-error explicitly attributed to positions3–6 in text and matching hit_location, versus ground-ball single fielded by positions3–6 | Error-minus-single difference in the following first pitch's geometric zone probability within supported before/after base-out/run transitions. Excludes pitcher/catcher errors, bunts and multiple-error descriptions. It does not cover errors only advancing existing runners or errors attached to credited hits. |

H1's ≥95-mph cutoff follows the standard hard-hit definition; <80 mph is a fixed analyst definition of weak contact. The middle band is excluded from the binary contrast, then included in a prespecified continuous-EV sensitivity. No cutoff or pitch type is selected after seeing effects. Supported contact types and H3 transition cells require at least five observations per exposure arm in development and are frozen for later seasons. That minimum is a finite-sample rule, not proof of positivity.

Families are fastball (FF/SI/FC/FA), breaking (SL/ST/CU/KC/CS/SV/SW), offspeed (CH/FS/FO/SC), and other (KN/EP). Unknown families are unavailable for repetition. Geometric zone means plate center within ±17/24 ft horizontally and between recorded sz_bot/sz_top, when all inputs are valid. This is a rectangular tracking proxy, not a called-strike label or exact ABS verdict. Reference-plane/zone measurement changes across seasons are an additional limitation.

## Sample support

{md(pd.DataFrame(counts))}

`missingness.csv` reports missing primary/secondary fields and measured context by season. Different outcomes have different denominators. Missing measured adjustment covariates receive a median fill plus missingness flag; categorical unknowns are explicit. H3 contact estimates and weather are imperfect and their absence can be informative.

## Models, assumptions and precision

Primary estimates are ordinary linear adjusted associations, with pitcher-season and next-batter fixed effects; H1 uses pitcher-season × preceding-family effects. Controls: terminal family, observed pre/post state, inning, year, batting team-season, handedness, prior PA length and its square, score, workload, anchor first-pitch velocity, the pitcher's pre-anchor rolling10-pitch zone/speed, and prior outing PA walk fraction. H1 adds contact type and launch-angle terms; H3 adds contact speed/angle, venue, fielding team, recorded weather and fielding position. Prior10 values exclude the entire anchor PA. No elaborate predictive model is used.

Secondary velocity adjusts for the next pitch family, separating some pitch-mix change from within-family speed. Secondary next-PA walk outcomes count ordinary `walk` events, not intentional walks, and are selected on completed delivered-pitch PAs and continued pitcher presence. PAs ending on non-delivered awards are outside that secondary denominator. H2 dispersion is the root sum of x/z variances within the next PA (denominator n), requiring three tracked pitches. It mixes target choice, pitch mix, count and actual execution; it is **not command error** or intent accuracy. Zone rate likewise does not directly measure command.

Fixed robustness checks: pitcher-game instead of pitcher-season effects (crossed with preceding family for H1); add anchor-PA zone fraction for H2; continuous EV/10 for H1. These are reported regardless of direction. `within_unit_support.csv` reports units with both exposure conditions. Sparse within-outing H3 comparisons yield extremely wide linear-model intervals and should not be interpreted as physical probability changes. No alternate model was tuned to improve them.

Raw and adjusted 95% working intervals use game/pitcher two-way CR1 covariance, floored at each one-way variance, with t degrees of freedom from the smaller cluster count. They omit specification/selection uncertainty and covariate measurement bias. The three primary intervals are nominal exploratory intervals, not simultaneous familywise guarantees. No causal psychological response is identified: outcomes, exposure, base states, pitch selection and managerial continuation are interdependent.

Operational practical margins, fixed before fits: repetition ±3 percentage points; zone ±2 points; next-PA walk ±1 point; velocity ±0.5 mph; location spread ±0.1 ft. These are decision benchmarks, not validated coaching utilities. A meaningful-null statement is made only when the entire relevant95% interval lies inside its margin; otherwise failure to detect a difference is not evidence of equivalence. Reference80% MDE=2.8×SE is supplied as a precision descriptor, not observed power. The continuous-EV sensitivity has no redefined binary practical-null threshold.

## Chronology and validation status

Primary development: 2021–2024. The fixed design is repeated separately in each season, then in 2025 and authorized2026. These are chronological **exploratory replications**, not independent confirmation. Existing logs show pre-2026 querying, related walk carryover analyses in 2026, and broad 2026 postseason pitch-field loading. A genuinely unexamined chronological outcome sample cannot be established without using protected games or collecting future data. We do neither and do not advertise previously explored data as fresh validation.
'''
 write('feasibility.md',feasibility)
 results='# Three fixed hypotheses: results\n\nAll results are exploratory associations. Binary effects are percentage points; confidence intervals are95% working game/pitcher-clustered intervals. No p-value threshold determines the recommendation.\n\n'
 for h in PRIMARY:
  f=q[h];main=prim[(prim.hypothesis==h)&prim.period.isin(PER)&prim.model.isin(['raw','main'])]
  results+=f'''## {h}: {NAMES[h]}

Primary raw and adjusted estimates, on the same available-outcome rows:

{md(table(main))}

Annual primary estimates and fixed robustness checks:

{md(table(prim[(prim.hypothesis==h)]))}

Prespecified secondary outcomes:

{md(table(r[(r.hypothesis==h)&r.period.isin(PER)&r.model.eq('main')&~r.outcome.eq(PRIMARY[h])]))}

'''
  if h=='H1':
   results+=f'''The pooled raw repetition contrast is positive, while the adjusted development contrast is {effect(h,PER[0])} points. That adjusted direction does not persist in 2025 ({effect(h,'2025')}) or2026 ({effect(h,'2026')}). Repertoire composition, previous-family propensity, contact type and context matter collectively; this comparison does not identify which adjustment caused the reversal.

The development and both later **main-model** intervals lie inside ±3 points, supporting a bounded descriptive null for a large adjusted contrast under that design. The within-outing later intervals are wider and do not establish the same equivalence. The continuous-EV sensitivity also does not show a stable later avoidance pattern. Do not claim pitchers ignore contact quality, never adapt or respond optimally.

Major confounders: contact type/launch angle, terminal-family usage, batter quality and lineup transitions, situational pitch selection, evolving pitch quality, pitcher continuation and tracking coverage. Next-batter identity and pitcher-family tendencies are controlled; private pitch plans, catcher input and every aspect of preceding-hitter quality remain unmeasured. This is the most understandable and least directly duplicated exact question, but a stable directional response has not been established.

'''
  elif h=='H2':
   results+=f'''The adjusted first-pitch zone contrast is {effect(h,PER[0])} points in development, {effect(h,'2025')} in2025 and {effect(h,'2026')} in2026. The primary endpoint does not establish materially worse first-pitch zone rate after a walk. Development's interval lies inside ±2 points, but the later-season intervals do not both establish that two-sided practical null. The nominal positive development result is not a large or stable improvement.

Walks are longer and selected for outside pitches, batter patience, pitcher wildness and strategic avoidance. Same base-out state does not randomize how the runner reached first. The added anchor-zone model is a diagnostic for observed persistence, not a causal correction. Next-batter fixed effects, team-season and pre-anchor pitcher history address some lineup/quality differences, but not private intent or all time-varying skill. Zone rate and within-PA spread cannot establish true command accuracy. Any secondary next-PA walk association is modest, conditional on the pitcher remaining, and cannot replace the primary question.

'''
  else:
   results+=f'''The adjusted development zone contrast is {effect(h,PER[0])} points, with later estimates {effect(h,'2025')} and {effect(h,'2026')}. The development interval is not contained within ±2 points; it permits a meaningful decline as well as little difference. Later estimates are wider. The within-outing model has very little remaining comparison information; its extreme intervals diagnose sparsity, not extraordinary psychological effects.

Major confounders: scorer discretion, actual fielder skill, batted-ball difficulty and runner speed, weather/park, pitcher quality and recent control, following hitter, and selected same-pitcher continuation. Error text and first-fielding position improve classification but do not identify a mental shock. Direct post-error prior research already exists. This sample does not support either “errors unravel pitchers” or a precise denial of that claim.

'''
 results+='''## Decisions

| Project | Status | Reason |
|---|---|---|
| H1 | CONDITIONAL GO for a narrowly framed descriptive-null project; not a poster replacement now | Exact question is relatively distinct and the main models precisely bound a large repetition contrast. Direction changes across seasons, finer within-outing replication is less precise, and no fresh confirmation exists. |
| H2 | NO-GO | Primary first-pitch differences are small, later precision does not establish the prespecified two-sided null, and no true command/contagion mechanism is identified. Broad carryover claims have substantial prior art. |
| H3 | NO-GO | Sparse error exposure and unstable fine adjustment do not deliver a meaningful effect or a ±2-point null; generic post-error performance is already studied. |

H1 is easier to explain than the ABS poster, but none presently establishes a genuinely stronger empirical contribution. The conditions on H1 are unmet: a genuinely unexamined replication and adequate within-outing comparison precision. Do not try to meet them by selecting a favorable outcome, threshold or season before the deadline. Keep all six season results and all robustness checks visible.
'''
 write('three_hypotheses_results.md',results)
 decision=f'''# Final decision

**Retain the completed ABS poster unchanged.** These comparisons are simpler, but none establishes a sufficiently original, stable and practically important replacement before December6. No new poster was built.

| Hypothesis | Primary adjusted difference: 2021–24 | 2025 | Authorized2026 | Decision |
|---|---|---|---|---|
| Hard-hit vs weak out: next-family repetition | {effect('H1',PER[0])} pp | {effect('H1','2025')} pp | {effect('H1','2026')} pp | CONDITIONAL GO as a bounded descriptive-null project; not ready to replace poster |
| Walk vs single: next-first-pitch zone | {effect('H2',PER[0])} pp | {effect('H2','2025')} pp | {effect('H2','2026')} pp | NO-GO |
| Infield error vs infield single: next-first-pitch zone | {effect('H3',PER[0])} pp | {effect('H3','2025')} pp | {effect('H3','2026')} pp | NO-GO |

Brackets are95% working clustered intervals. Estimates are descriptive adjusted linear associations, not psychological or causal effects.

**H1 is the strongest of the three for clarity.** Its raw association reverses after adjustment, and its main-model intervals bound the contrast within the prespecified ±3-point practical margin in development and the two later seasons. That can support a narrow statement: this design does not show a large, reliable change in family repetition after hard contact that still became an out. It cannot support the broader claim that pitchers ignore hard contact. The sign changes, less precise within-outing replications and absence of genuinely fresh data keep this a conditional project rather than a stronger finished result.

**H2 does not demonstrate worse immediate zone rate after a walk.** Its main differences are about one point or less. Development supplies a bounded null at ±2 points; the later intervals do not both meet that criterion. A modest secondary walk association cannot be promoted into psychological contagion, and measured location spread is not intended-target command.

**H3 is inconclusive.** The development interval still allows a meaningful zone-rate decline. The number of errors is much smaller than the number of comparison singles, and within-outing models become too imprecise. Failure to obtain a clear effect is not proof pitchers do not unravel.

The closest literature already examines feedback-sensitive pitch allocation, walk/hit situation comparisons and post-error performance. H1's exact out-conditioned contact-quality comparison appears narrower, but no exhaustive originality or priority claim is established. All existing seasons are exploratory replications, not independent confirmation.

**Is anything stronger and more understandable than ABS?** H1 is more understandable; **none is demonstrably stronger overall** on originality, replication and practical usefulness. Keep the ABS poster. Archive these as transparent tests of three baseball beliefs, without a new search for favorable thresholds or subgroups.

See [literature](literature_review.md), [feasibility and exact estimands](feasibility.md), [full raw/adjusted/secondary results](three_hypotheses_results.md), and [verification](logs/verification.json). All483 protected games and all prior files are preserved.
'''
 write('final_decision.md',decision);print('Reports complete')
if __name__=='__main__':main()
