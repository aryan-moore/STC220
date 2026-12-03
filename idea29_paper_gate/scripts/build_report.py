from common import *
from scipy.stats import t

def read(p):return pd.read_csv(ROOT/p)
def write(p,s):
 f=OUT/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s.strip()+'\n')
def table(a,cols):return a[cols].to_markdown(index=False,floatfmt='.6g')
old=ROOT/'idea29_final_validation'
eq=read('idea29_final_validation/results/equivalence.csv')
eq['t_lower']=(eq.estimate+eq.bound)/eq.se;eq['t_upper']=(eq.estimate-eq.bound)/eq.se
save('tables/association_equivalence_reused.csv',eq)
primary=eq[eq.model.isin(['primary_Batter','primary_Defense'])].copy()
rd=pd.read_csv(OUT/'tables/standardized_risk_differences.csv')
req=pd.read_csv(OUT/'tables/standardized_equivalence_secondary.csv')
req['t_lower']=(req.rd+req.bound)/req.se;req['t_upper']=(req.rd-req.bound)/req.se
save('tables/standardized_equivalence_secondary.csv',req)
summary=[]
for r in primary[primary.margin_name.eq('original')].itertuples():
 summary.append(dict(estimand='Original adjusted LPM contrast',role=r.role,n=r.n,estimate_pp=100*r.estimate,low95_pp=100*r.ci_low,high95_pp=100*r.ci_high,per1000=1000*r.estimate,low95_per1000=1000*r.ci_low,high95_per1000=1000*r.ci_high))
for r in rd.itertuples():
 summary.append(dict(estimand='Secondary standardized ridge contrast',role=r.role,n=r.standardization_n,estimate_pp=100*r.standardized_RD,low95_pp=100*r.ci_low,high95_pp=100*r.ci_high,per1000=r.per1000,low95_per1000=1000*r.ci_low,high95_per1000=1000*r.ci_high))
summary=pd.DataFrame(summary);save('tables/risk_difference_summary.csv',summary)
for name in ['prediction_metrics','prediction_gains','prediction_refit_practical_scale','forecast_sample_counts','sample_flow','audit_PA_association_sensitivity','audit_PA_prediction_sensitivity']:
 save('tables/'+name+'_reused.csv',read('idea29_final_validation/results/'+name+'.csv'))
inv=read('results/abs_inventory_discovery_2026_12_01/challenge_models.csv')
inv=inv[(inv.model.eq('Challenge geometry')&inv.outcome.isin(['attempt','won_request']))|inv.model.eq('Selected request success')].copy()
ic=read('results/abs_inventory_discovery_2026_12_01/challenge_robustness.csv');ic=ic[ic.model.eq('Exact common contexts')&ic.outcome.eq('attempt')]
ir=read('results/abs_inventory_discovery_2026_12_01/accuracy_robustness.csv');ir=ir[ir.model.eq('Three-player FEs')&ir.role.eq('Defense')]
save('tables/inventory_comparison_reused.csv',pd.concat([inv,ic,ir],ignore_index=True))
comparison_sources=['results/abs_inventory_discovery_2026_12_01/'+n+'.csv' for n in ['challenge_models','challenge_robustness','accuracy_robustness']]
dump('logs/comparison_source_hashes.json',dict(hashes={p:sha(ROOT/p) for p in comparison_sources},timing='Recorded at report assembly; earlier metadata preservation snapshot also covers these unchanged files',new_models=False))
tests=pd.read_csv(OUT/'tables/interaction_family.csv');shown=tests.copy()
for c in ['estimate','ci_low','ci_high']:shown[c]*=100
shown=shown.rename(columns={'estimate':'difference_pp','ci_low':'low95_pp','ci_high':'high95_pp'})
save('tables/interaction_family_display_pp.csv',shown)

write('README.md', '''# Final paper gate for idea #29

**NO-GO as the main STC 220 paper. Recommend the inventory/selectivity project with a replication-and-extension framing.** No full #29 paper draft was created because the requested substantive gate was not met.

Read [decision_report.md](decision_report.md) first. [results.md](results.md) contains all headline results, including a tighter defensive standardized estimate that does not change the decision. [methods_and_audit.md](methods_and_audit.md) distinguishes estimands and documents unresolved eligibility limitations. [literature_matrix.md](literature_matrix.md) identifies the narrow provisional gap and substantial prior-art overlap. [reproduction.md](reproduction.md) explains exactly what was run and reused.

New work was limited to four joint interaction models and recovery of two unchanged extended forecast models for standardized risks. Existing prediction comparisons, bootstrap results, equivalence sensitivities and source audits were reused and checked. All observations remain exploratory. All 483 reserved games remain excluded.

Machine-readable results are in `tables/`; frozen scope, source hashes, preservation records and verification are in `logs/`. The two-panel [figure](figures/final_validation.png) separates the risk estimands from the new interaction contrasts. Earlier figures and the full 100-idea ranking remain in their original folders.
''')
write('decision_report.md', '''# Decision: NO-GO for #29 as the main paper

December 2, 2026

**Recommend switching to the inventory/selectivity project.** The completed validation supports a useful, narrow negative result about a coarse predictive feature. It does not provide the strongest substantive baseball contribution available for this STC 220 project. Preserve #29 as a short validation appendix or methods note. Do not continue testing new transitions until something becomes significant.

## What the evidence establishes

The original adjusted family-switch differences are +0.02 percentage points for batting (95% CI −0.60 to +0.64) and +0.13 for defense (−0.07 to +0.33). Both meet the original ±1/±0.5-point equivalence bounds. Batting does not meet ±0.5; neither primary adjusted estimate meets ±0.25. The original bounds permit changes of about 15% and 20% of the observed request rates, respectively, so they are too broad to equate automatically with practical irrelevance.

The new, explicitly standardized current-pitch forecast estimates are −0.14 points for batting (−0.75 to +0.47) and −0.024 for defense (−0.248 to +0.200). The defensive estimate meets ±0.25 in this particular model and target sample; batting still fails ±0.5. This strengthens the narrow defensive negative result. It does not replace the different original full-exploration adjusted estimand or establish equivalence in every subgroup. Ridge bias, fixed preprocessing and model-selection uncertainty limit this secondary inference.

Chronological evaluation of identical later observations finds no established log-loss or Brier improvement from adding the switch flag to a rich current-pitch baseline. Primary log-loss gains are 0.000023 batting and −0.0000035 defense, with both confidence intervals crossing zero. Even the wider paired model-refit bootstrap upper percentiles correspond to less than 0.10% of baseline log loss. That is a small measured increment, not a universal bound on sequencing information. Calibration remains imperfect and is scarcely changed by the flag.

Four missing tests now compare switch associations across one/two challenges and innings 1–3/7–9, separately by role. None gives clear evidence of interaction. Across these four plus the five earlier role, directional and late-close tests, no interaction survives Holm adjustment (minimum adjusted p ≈ 0.408). Wide intervals still allow meaningful subgroup differences.

## Is the null scientifically informative?

**Yes, within a limited claim; no, as a resolution of the broader sequencing/perception story.** It bounds average associations and suggests that analysts can deprioritize this binary flag in the tested request model. It does not demonstrate that prior pitches never affect perception, that tunneling is irrelevant, that every transition is negligible, or that a sequencing strategy changes challenge value. The flag measures a family-label change; it measures neither surprise nor trajectory similarity. Current-physics adjustment also changes the question from a total sequencing effect to a conditional association.

The precise potential contribution is: **a reproducible, opportunity-based test of whether an immediate within-PA family-switch indicator adds chronological ABS-request prediction beyond current pitch and game context, alongside explicit limits on average associations.** No exact matching analysis was located in the inspected primary literature. That gap is provisional and narrow, not independently established priority. Sequencing/expectation studies and ABS prediction/inventory analyses already exist; see the linked literature matrix.

## Comparison with inventory

|Criterion|#29 family transitions|Inventory/selectivity|
|---|---|---|
|Novelty|Specific link not located; small one-feature extension|Broad scarcity premise already studied; must be replication/extension|
|Statistical strength|Broad overall equivalence and tiny prediction increment; narrower/subgroup conclusions vary|Repeated request-frequency association; higher selected defensive success; context-overlap attenuation|
|Practical importance|Feature-screening guidance; no decision or run-value benefit shown|Directly relates a scarce team resource to request frequency, selected accuracy and observed correction frequency|
|Reliability|Audited transitions; imperfect legal proxy; coarse exposure|Audited banks; endogenous challenge history and selection remain major limits|
|Data/interpretation|Feasible now; no independent confirmation|Feasible now; no causal saving recommendation or optimal policy identified|
|Coherent course paper|Sound bounded-null methods note; motivating mechanism unresolved|Stronger baseball narrative if opportunity composition and selection are central|

Existing inventory estimates show about 1.55 points fewer batting requests and 1.30 fewer defensive requests with one versus two remaining. The strict common-context gaps shrink to about 0.37/0.45 points. Defensive selected success is about 9.49 points higher, while official corrections per opportunity are about 0.54 points lower. These are different denominators and descriptive associations. A higher success percentage alone does not establish better decisions. The comparison table retains the original and team-cluster intervals rather than implying both projects used identical uncertainty methods.

The recommended question is: **How does low inventory relate to defensive request selectivity, and what does selected challenge accuracy conceal about actual correction frequency and opportunity composition?** Its advantage is a more consequential measured tradeoff, not the amount of work already invested. The claim must remain a carefully audited replication/extension; originality of that exact joint comparison still needs explicit positioning against existing ABS work.

## Before submission

1. Develop the inventory paper around request frequency, selected accuracy and corrections per opportunity using existing results; reconcile denominators, cohort differences, common-context attenuation and uncertainty conventions in one main table.
2. Position that exact tradeoff against Lee et al., Pascal and Savant; do not claim a first discovery of inventory sensitivity or optimal conservation.
3. Retain the legal-opportunity proxy limitation, unresolved technical/position-player exclusions, endogeneity and unobserved player confidence prominently. Do not equate unchallenged estimated errors with bad decisions.
4. Have the course reviewer check whether a descriptive replication/extension meets STC 220 expectations. Independent confirmation would require newly permitted, genuinely unexamined data and a prospectively fixed design. The 483 reserved games remain unavailable to this project.

The conditional paper-writing stage was therefore not triggered: `abs_pitch_sequence_paper/` was not created. No new inventory modeling was launched.
''')

rdtable=table(summary,['estimand','role','n','estimate_pp','low95_pp','high95_pp','per1000','low95_per1000','high95_per1000'])
eqshow=primary[['role','margin_name','bound','t_lower','t_upper','tost_p','equivalent_05']]
met=read('idea29_final_validation/results/prediction_metrics.csv');met=met[met.variant.eq('current_pitch_baseline')]
g=read('idea29_final_validation/results/prediction_gains.csv');g=g[g.variant.eq('current_pitch_baseline')]
write('results.md',f'''# Completed validation results

All findings are exploratory. Intervals below are 95% unless labeled otherwise. Probability differences are switch minus repeat. Positive prediction gains favor the extension.

## Two different probability contrasts

{rdtable}

The LPM estimates use the original 31,246/93,900 exploration opportunities and adjust for current and previous family/physics plus player/context controls. The secondary ridge contrasts use models fit before July 1 and standardized to the identical 14,574/44,062 later evaluation covariates, with current-pitch predictors only. Differences in signs are not an inconsistency: samples, conditioning, regularization and estimands differ. Neither contrast is causal.

## Equivalence

Primary adjusted-association TOST, with original bounds unchanged (bounds are probability units):

{table(eqshow,list(eqshow.columns))}

Secondary standardized-ridge TOST:

{table(req,['role','margin','bound','t_lower','t_upper','tost_p','equivalent_05'])}

Here t_lower=(estimate+bound)/SE and t_upper=(estimate−bound)/SE. TOST p is the larger one-sided p using t(29); equivalence at α=.05 corresponds to a 90% interval strictly within the bounds. This is separate from the 95% intervals used to describe estimate uncertainty. The secondary defensive ±0.25 result (p≈.0243) is model-specific and is reported even though it does not change the NO-GO recommendation.

Observed full-exploration frequencies are 67.91 batting and 24.63 defensive requests per 1,000. Bounds of 10/5 per 1,000 equal 14.72%/20.30% of those rates. A 2.5-per-1,000 bound still equals 3.68%/10.15%. These are interpretable scales, not externally validated coaching thresholds. Existing boundary-buffer, pitcher-game, no-physics and exact-overlap checks all meet the original role-specific bounds. Tighter defensive conclusions vary by specification; tighter batting equivalence is not established. See all 30 retained rows in `association_equivalence_reused.csv`.

## Chronological prediction, reused and numerically checked

Fit: 24,156 batting and 72,173 defensive opportunities before July 1. Evaluate: 14,574/44,062 exploration opportunities July 1–September 27, across the same 632 later games. No fitting/evaluation game overlaps. No reserved outcomes. This date split is not independent confirmation.

{table(met,['role','model','log_loss','brier','mean_prediction','observed_rate','calibration_slope'])}

{table(g,['role','metric','gain_baseline_minus_extended','ci_low','ci_high','relative_upper95_percent'])}

Gain intervals condition on fitted models and account for clustered loss differences. The separate 100 paired training/evaluation game-refit bootstrap per role has log-loss gain percentile ranges [−0.00024049,+0.00016136] batting and [−0.00012919,+0.00003822] defense. Their upper percentiles are 0.0941%/0.0610% of baseline log loss. Full calibration intercept/slope intervals, Brier refit ranges and the prior-context sensitivity remain in the reused tables and earlier package. Baseline slopes around .8 and average underprediction mean these are not established operational models. The flag scarcely changes calibration. No new score-equivalence threshold or policy value was inferred.

## Focused interactions

All nine formal tests in the complete family, expressed in percentage points:

{table(shown,['test','role','difference_pp','low95_pp','high95_pp','p_value','holm_p9'])}

Inventory contrasts compare switch associations at bank1 versus bank2; inning contrasts compare late7–9 versus early1–3. Main effects are included. Middle innings are excluded only for the phase comparison. No corrected interaction is established; this is not equivalence of every subgroup. Pointwise subgroup estimates and information/support diagnostics are separately retained. Directional comparisons use Fastball/Offspeed combinations only, exclude Breaking, and compare each cross-family direction against repeated current-family references. Late-close is a score/inning proxy, not a measured leverage index.

## Audit discrepancies

The prior audit found one inconsistency among 425,819 count-timing checks: a foul recorded after a prior apparently terminal swinging strike, game824212/PA43. The anomalous current row is not modeled, but three later defensive nonrequests enter early fitting/exploration. The already-completed whole-PA omission sensitivity leaves rounded adjusted results unchanged and forecast gains within 10⁻⁶ on exactly the same evaluation rows. The primary cohort is retained for exact comparison; no anomaly was silently repaired. Technical outages and all exceptional eligibility restrictions remain incompletely authenticated.
''')

write('methods_and_audit.md', '''# Methods, estimands and audit record

## Reuse and scope

The 100-idea screen and focused finalist work were already complete. The newest package, `idea29_final_validation/`, had already changed the recommendation to return to inventory. Its 144-check record, source inputs and deliverable hashes were checked before reuse. This addition freezes only missing inventory/inning interactions and standardized risk differences. Four joint association models and two exact recoveries of existing extended forecast fits were run. Baselines were not refit, hyperparameters were not changed, and the completed bootstrap was not repeated.

The whitelist is 603 training plus 1,339 exploration games. The split file contains reserved IDs for exclusion checking only. New analyses open the existing whitelisted analysis/prediction caches; no full-season cache, reserved outcome or new data download is used. Every older file is covered by a size/mtime preservation snapshot; critical inputs and the previous package's published artifacts are additionally SHA256 checked.

## Ten requested design checks

|Check|Evidence and conclusion|
|---|---|
|Consecutive pitches within PA|Prior audit rebuilt immediate delivered predecessors on the complete permitted stream before requiring the same pitcher/batter; exact cohort keys match the original validation. Current verification checks predecessor IDs, ordering and family-switch coding.|
|Chronology|Current delivery follows the predecessor; no PA crossing. Forecast fitting dates strictly precede evaluation dates; no shared game. All current data were previously explored.|
|Eligibility|Ordinary tracked adverse called pitches, positive pre-pitch bank and regulation play. This is a proxy; technical outages and all exceptional position-player/legal exclusions are not completely authenticated.|
|Inventory timing|Prior independent imperative replay gives zero discrepancies. A losing review decrements the shared team bank after the current decision; a successful review retains it.|
|Unique reviewed pitches|Prior raw and review keys unique; unique key is game_pk/at_bat_number/pitch_number. Current analysis and paired predictions have no duplicate study pitches.|
|Predecision predictors|Original call, pre-pitch count/score/banks and delivered pitch characteristics; no current review result or future count/score. Exact physics is analyst information, not assumed exact player knowledge.|
|Classification|Fastball FF/SI/FC; Breaking SL/ST/CU/KC/CS/SV; Offspeed CH/FS/FO/SC. Unknown/Other excluded. FA remains Other as in the actual #29 source, despite another older project's broader map.|
|Linkage|Same pitcher and batter across immediate deliveries; receiver linked to current pitch. Defensive requests are team actions, not presumed catcher-only initiations.|
|Repeated observations|Existing participant FE and game/player/team clustered score methods retained. New standardized contrasts use joint training/target influences including shared player/team clusters. Cluster approximations are not exact finite-sample guarantees.|
|Sizes/results|31,246 batting/2,122 requests and93,900 defensive/2,313 exploration. Forecast fit24,156/72,173; evaluate14,574/44,062. Saved metrics and prediction differences independently recomputed.|

The known count anomaly and whole-PA sensitivity are retained in results. Source audits are reused with matching hashes, not misrepresented as another independent data collection or a new exhaustive legal audit.

## Association and prediction models

The original association model is an additive LPM with exact catcher/pitcher/batter fixed effects, current type, prior family, current/prior physics, signed rounded-zone geometry with hinges/cubic location, count, inning, outs, bases, score, banks, hands, workload, team and park. Its switch coefficient is a working adjusted association. Because the flag is determined by the two actual families, holding both fixed and treating the flag as a physical intervention is impossible. Identification uses cross-family structure and model restrictions; causality is not claimed.

The chronological forecast baseline is a fixed C=1 ridge logistic model with current type, rich geometry, current velocity/movement, count×stance, inning, score, outs, bases, banks, hands, workload, PA order and penalized participant/team/park intercepts. Medians, one-hot categories and scales are fit on early data only. The extension adds exactly one standardized switch column. A reused sensitivity gives both models prior-family/physics inputs. Existing 1,000 paired evaluation-game resamples and 100 paired train/evaluation game-refits per role remain the uncertainty sensitivity; fixed preprocessing and shared actors across periods are limitations. Calibration diagnostics never recalibrate the scored predictions on evaluation outcomes.

## New standardized risk contrast

For each role, recover the unchanged early-fitted current-pitch extended ridge model. Its later predictions exactly reproduce saved probabilities. Let h be the switch flag and X the current-only predictors. Compute mean_i[p(h=1,X_i)−p(h=0,X_i)] over that role's identical later evaluation rows. This summarizes the fitted model across a common covariate distribution, rather than comparing two differently composed observed groups. Current-only X avoids pretending a switch can change while both actual families remain fixed. Even so, it is a model-based descriptive contrast; it requires support/model assumptions and is not an identified causal intervention.

Use a first-order joint fitting/target sandwich. For augmented sparse design Z including an unpenalized intercept, H=Z'WZ+diag(1,…,1,0), corresponding to fixed C=1. Let g be the gradient of the standardized contrast. Training contributions are (y−p)Z H⁻¹g, centered to remove the nonzero mean penalized score; target contributions are (individual contrast−mean)/N_target. Combine them before clustering so shared participants/teams across time contribute covariance. Take the largest candidate variance among game, actor, pitcher, batter, team and selected crossed-cluster estimates, with t(29). Numerical gradients and saved predictions are checked. Evaluation-target-only uncertainty is explicitly insufficient: it omits the fitted switch coefficient's uncertainty.

This is an approximate, model-specific interval. Preprocessing is held fixed; regularization bias, hyperparameter/model selection and future drift are not included. Centering penalized scores does not remove ridge bias. These intervals supplement the original LPM inference and cannot be used to replace it merely because a tighter equivalence test passes.

## New interactions and multiplicity

Per role, fit the original full-exploration model with switch and switch×I(ownbank=1), retaining bank main effects. Separately restrict to innings1–3 or7–9 and add switch×late, retaining inning main effects. Four coefficient-difference tests are combined with the five existing role, Fastball/Offspeed direction and late-close tests in one Holm family of nine. The prior five-test adjusted p-values are superseded for this expanded family. Subgroup intervals are pointwise; nonsignificant differences do not establish subgroup equivalence. No additional transitions or cutpoints were searched.

TOST retains the original ±1 point batting and ±0.5 defense and reports ±0.5/±0.25 sensitivities. Statistical equivalence refers to the declared working estimand and margin. No forecast-score equivalence margin was invented. All selection and analysis remain exploratory despite frozen local code and chronological separation.
''')
write('reproduction.md', '''# Reproduction and preservation

From `/Users/aryanmoore/Documents/Classes/STC220`, use the existing `analysis/.venv`. New scripts import the already-validated model functions; those source files are hashed and unmodified.

```sh
# Fresh package only: refuses to overwrite the frozen protocol.
analysis/.venv/bin/python idea29_paper_gate/scripts/freeze.py
analysis/.venv/bin/python idea29_paper_gate/scripts/remaining_interactions.py
analysis/.venv/bin/python idea29_paper_gate/scripts/standardized_rd.py
analysis/.venv/bin/python idea29_paper_gate/scripts/build_report.py
MPLCONFIGDIR=/private/tmp/stc220_idea29_gate_mpl analysis/.venv/bin/python idea29_paper_gate/scripts/figure.py
analysis/.venv/bin/python idea29_paper_gate/scripts/verify.py
```

For the existing frozen package, skip `freeze.py`; it intentionally refuses a second freeze. The other scripts deterministically replace files only within this package. The literature matrix is a manually reviewed reference document; it is not generated from outcome data. Logs record source hashes, frozen scope, numerical recovery diagnostics, old-file preservation and verification checks.

Only four missing joint interaction models were fitted. Two existing extended ridge fits were recovered once, with no retuning, solely to obtain coefficients/Hessians for standardized contrasts; saved evaluation probabilities matched exactly. The two baselines were not refit. No new inventory model, bootstrap loop, sequence definition or all-idea screen was run.

Reused inputs: `idea29_final_validation/logs/analysis_rows.pkl.gz`, `evaluation_predictions.pkl.gz`, prediction metadata, all prediction/equivalence/audit CSVs, and validated fitting functions. Existing inventory coefficient tables were copied for comparison only. Source hashes and the 144-check prior verification record are checked without rerunning its destructive/output-writing verifier. The prior package's audit and bootstraps remain available through `../idea29_final_validation/`.

All source observations are positively whitelisted. The 483 reserved game IDs are used only to verify exclusion, never to open their outcomes. The current package does not contain reserved outcomes and does not repurpose the reserved set. All results remain exploratory. `logs/final_verification.json` records preservation of the 3,015 earlier files covered by the snapshot, plus input and deliverable hashes. This verifies the declared workflow; it is not a sandbox-level audit of every possible file access.

The plot and Markdown tables are produced from CSVs. Reproduction requires the preserved source packages and existing software environment; it does not fetch new MLB data. Exact numerical compatibility is checked against saved predictions. No process automatically proceeds to a paper or future analysis after the final gate.
''')
dump('logs/decision.json',dict(decision='NO-GO',scope='Main STC220 paper for idea29',recommendation='RETURN_TO_INVENTORY',paper_drafted=False,inventory_models_run=0,standardized_defensive_quarter_point_equivalence=True,reason='Narrow feature-validation contribution; negligible demonstrated predictive increment; batting and subgroup limits remain; inventory tradeoff more consequential but prior-art overlap explicit'))
print('Wrote final gate report and retained comparison tables; prior files',preserve())
