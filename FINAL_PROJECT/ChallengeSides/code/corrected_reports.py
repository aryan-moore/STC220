from core import *
import hashlib,zipfile,re

def read(n):return pd.read_csv(T/f'{n}.csv')
def row(z,q):return z[z.quantity.eq(q)].iloc[0]
def md(z):
 z=z.copy().astype(object).fillna('')
 for c in z:z[c]=z[c].map(lambda v:f'{v:.6g}' if isinstance(v,(float,np.floating)) else str(v))
 return '| '+' | '.join(z.columns)+' |\n|'+'|'.join(['---']*len(z.columns))+'|\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/') for v in r)+' |' for r in z.to_numpy())
def ci(r,m=1,d=3):return f'{m*r.estimate:.{d}f} [{m*r.low:.{d}f}, {m*r.high:.{d}f}]'
def write(name,text):
 def clean(z):
  z=re.sub(r'(March|September|October|December|August|July|June)(?=\d)',r'\1 ',z)
  z=re.sub(r'\b(all|both|only|with|in|for|at|through|of|to|and|the|no|same|prior|after|before|versus|than)(?=\d)',r'\1 ',z)
  z=re.sub(r'(\d)(calls|requests|games|teams|sign|draws|points|full|game|team|fielding|batting|genuine|observed|identified|position|outcomes|protected|unused|replicates|resamples|rows|cells|innings|records|frozen|real|fixed|independent|successes|samples|sources|pp|dpi)(?=\b|[A-Z])',r'\1 \2',z)
  z=re.sub(r'\bp(?=0\.)','p=',z);z=re.sub(r'\bHolm(?=\d)','Holm=',z)
  z=re.sub(r'\b(RR|OR|SE|CI|ratio|statistic|penalty|ridge)(?=\d)',r'\1 ',z)
  z=re.sub(r'\bstage(?=[12]\b)','stage ',z);z=z.replace('300 dpiPNG/SVGcompanions','300 dpi PNG/SVG companions').replace('STC220folders','STC220 folders').replace('6000replicates','6000 replicates')
  return z
 blocks=re.split(r'(```[\s\S]*?```|`[^`]+`)',text.strip());text=''.join(b if b.startswith('`') else clean(b) for b in blocks);(OUT/name).write_text(text+'\n')
HEADER='**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.\n'
HISTORY='This hypothesis was identified in exploration and re-tested on the same games. The subsequent plan designated the empirical smoother as primary frequentist H1; it was not significant (p=0.144291, seven-test Holm=0.865748). The model-based H2 was significant within that named family. H2 was also specified in that plan as an alternative primary test, rather than invented after H1 failed. Neither later Holm correction accounts for the full earlier search or converts these games into confirmation.'
CLAIM='In these previously explored regulation games, the one-versus-two inventory association is relatively more negative for fielding than batting on the reported raw and adjusted odds/risk-ratio scales. The within-role 21%/40% declines and similar absolute changes are model-adjusted descriptions. They are not directly observed changes, causal scarcity effects, or independently confirmed findings.'

def main():
 raw=read('raw_probability_effects');full=read('regression_probability_effects');full=full[full.method.eq('Regression_full_role')];cond=read('conditional_effect').iloc[0];rawor=read('raw_conditional_effect').iloc[0];lad=read('adjustment_ladder_conditional');lp=read('adjustment_ladder_probability_effects');var=read('smoothing_variance_comparison');fixed=var[var.target.eq('fixed_target')];review=read('prior_review_target_effects');ret=read('prior_review_target_retention');identity=read('verified_position_player_sensitivity').iloc[0];wild=read('wild_score_resolution_audit');support=read('support_retention');history=read('history_composition');decomp=read('inning_decomposition');sim=read('smoothing_variance_simulation');ex=read('extension_tests');rs=read('robustness_conditional');delete=read('cluster_deletion_refits');two=fixed[fixed.method.eq('two_way_linearized')].iloc[0];cross=fixed[fixed.method.eq('crossed_bootstrap')].iloc[0];counts=read('cohort_counts')
 ladder=[]
 for r in lad.itertuples():
  z=lp[lp.method.eq(r.specification)];ladder.append(dict(adjustment=r.label,bat_RR=ci(row(z,'bat_RR')),def_RR=ci(row(z,'def_RR')),conditional_OR_ratio=f'{r.OR_ratio:.3f} [{r.low:.3f}, {r.high:.3f}]'))
 ladder=pd.DataFrame(ladder);save('adjustment_ladder_display',ladder)
 comparison=[]
 for label,z in [('Raw observed groups',raw),('Full model, role-specific targets',full)]:
  for role,prefix in [('Batting','bat'),('Fielding','def')]:comparison.append(dict(analysis=label,role=role,two_percent=ci(row(z,prefix+'_two'),100,3),one_percent=ci(row(z,prefix+'_one'),100,3),RD_pp=ci(row(z,prefix+'_RD'),100,3),RR=ci(row(z,prefix+'_RR'))))
 comparison=pd.DataFrame(comparison);save('raw_adjusted_comparison',comparison)
 write('RESULTS_SUMMARY.md',f'''# Results summary — raw, adjusted and historically selected evidence

{HEADER}
**Decision: CONDITIONAL GO for a narrowly framed exploratory association project and TA review.**

## Directly observed versus adjusted

{md(comparison)}

The raw batting point estimate is an **increase**, +0.148 percentage points (RR={ci(row(raw,'bat_RR'))}); its interval includes no difference. Fielding is −0.550 pp. The adjusted batting decrease is not a raw fact. Inning composition explains much of the sign reversal: symmetric decomposition gives batting **−1.081 pp within-inning association +1.229 pp composition =+0.148 pp raw difference**. These are descriptive accounting terms, not causal effects. Figure 1 makes the reversal visible; Figure 4 shows the fixed adjustment ladder.

The relative role contrast exists before adjustment: raw conditional OR ratio **{rawor.OR_ratio:.3f} [{rawor.low:.3f},{rawor.high:.3f}]**; full adjusted conditional OR ratio **{cond.OR_ratio:.3f} [{cond.low:.3f},{cond.high:.3f}]**. All seven fixed ladder estimates remain below one. Adjusted relative decreases of 21.2%/40.3% and ~1 pp absolute declines are context/model-dependent. Adjusted fielding-minus-batting RD difference={ci(row(full,'RD_difference'),100)} pp; no larger absolute fielding decline is established. Raw RD difference is {ci(row(raw,'RD_difference'),100)} pp, a different description.

## Historical test status and corrected uncertainty explanation

{HISTORY}

Empirical point RR ratio remains 0.823480. Historical H1 interval is [0.632,1.073], with estimated target weights and its prespecified crossed envelope. The earlier ChallengeSides fixed-target envelope was [0.635,1.067]. Post-audit **two-way fixed-target** SE={two.se_log:.6f}, interval **{ci(two)}**, working p={two.working_p:.6f}; new crossed SE={cross.se_log:.6f}, interval **{ci(cross)}**. The latter is a fresh-seed reproduction, not a change in point estimator. The major width difference is the variance procedure's intersection contribution, not evidence that repeated teams themselves materially widen uncertainty. These post-audit sensitivities do not retrospectively make H1 significant.

Bayesian 0.622 [0.512,0.754] is a two-stage team-contrast summary from the same observations and regression family. It adds no independent sample. Wild scores had zero exceedances in 3,999 game sign draws: plus-one p_MC=0.00025 (resolution floor), corresponding named-family Holm statistic=0.00175. These are not deterministic upper bounds for the underlying tail; see the methods.

## History and eligibility sensitivity

Prior-review target RR ratio={ci(row(review,'RR_ratio'))}; the auditor's 0.766 was a marginal RR ratio from a slightly different model, not an OR ratio. This target retains {int(ret.retained_n.sum()):,} calls / {int(ret.retained_requests.sum()):,} requests. It removes never-reviewed rows but does not establish complete history feasibility: reviewed bank-one rows with zero prior successes still lack a bank-two analogue with the same recorded history. The old geometry-grid mask also retains never-reviewed bank-two histories.

Excluding only the **240 identified position-player calls** (0 requests), retaining 80 low-speed genuine-pitcher calls (2 requests), gives OR ratio **{identity.OR_ratio:.6f} [{identity.low:.6f},{identity.high:.6f}]**. Historical primary sample remains labeled for reproduction; its denominator is not a certified legal-opportunity census. Count-anomaly exclusion is negligible. Both contextual extensions remain inconclusive, with Holm=1.

**Narrow conclusion:** {CLAIM}

Read [TA_REVIEW.md](TA_REVIEW.md), [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md), [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md), then the [technical report](RESEARCH_REPORT.md). No poster or slides were created; all 483 protected games remain closed.
''')
 write('TA_REVIEW.md',f'''# Defensive vs. Batting ABS Challenge Conservation — corrected TA brief

{HEADER}
**Question:** Does the request association with one versus two remaining ABS challenges differ between batting and fielding? **Recommendation: CONDITIONAL GO**, as exploratory observational research.

**Data:** 188,289 tracked adverse called-pitch proxies / 5,707 requests in regulation portions of 1,339 previously explored 2026 games, 30 teams. Batting: 58,503 calls / 2,604 requests; fielding: 129,786 / 3,103. Batting faces called strikes; fielding faces called balls. The 603 training games are not added to this analysis. The 483 protected games remain unopened. The independent audit rebuilt all analytical records with no label mismatch.

## Five results that determine interpretation

1. **Observed batting sign differs from adjusted:** raw batting is 1,849/41,936=4.409% at two left, 755/16,567=4.557% at one. Raw RR=1.034 [0.944,1.132]; the positive point association is uncertain. Fielding is 2,357/92,465=2.549% versus 746/37,321=1.999% (RR=0.784 [0.711,0.865]).
2. **Relative role contrast exists raw and adjusted:** raw conditional OR ratio={rawor.OR_ratio:.3f} [{rawor.low:.3f},{rawor.high:.3f}]; adjusted={cond.OR_ratio:.3f} [{cond.low:.3f},{cond.high:.3f}]. The seven fixed adjustment steps retain this direction. Batting RR changes 1.034 raw →0.997 after geometry/count →0.791 after adding inning →0.788 full. Inning composition accounts for most of the reversal; adjustment is not proof of causal validity.
3. **Adjusted magnitudes are descriptive:** batting 4.787%→3.770%, fielding 2.756%→1.645%, or 21%/40% relative reductions. Adjusted RDs are −1.017/−1.112 pp; their difference −0.095 [−0.543,+0.354] pp is inconclusive. These are predictions with substituted inventory labels on role-specific covariate targets, partly outside feasible recorded histories.
4. **The planned empirical H1 was nonsignificant:** p=0.144291, seven-test Holm=0.865748. It followed an exploratory positive finding and reused the same games. H2 was also planned as a model-based alternative and was significant within that family; no later family correction covers the entire earlier search. Bayesian analysis re-summarizes the same data/regression family, not independent evidence.
5. **Variance method matters:** empirical RR ratio=0.823. Historical H1 interval [0.632,1.073] uses its prespecified crossed envelope. Post-audit fixed-target two-way interval={ci(two)}, crossed reproduction={ci(cross)}. The product bootstrap adds intersection variability; “team dependence makes the interval wider” was an incorrect explanation. The narrower sensitivity does not rescue H1 retrospectively.

**Methods:** role-specific geometry/context ridge logistic, a fixed nested adjustment ladder, clustered working intervals, empirical neighborhood rates, two-stage normal Bayesian team summary, and restricted-null wild-score signs. Game wild score: 0/3,999 exceedances, plus-one p_MC=0.00025; Holm statistic=0.00175 is at the Monte Carlo floor, not a precise population-tail bound.

## Main claim and contribution

The relative inventory association is more negative for fielding on the stated raw and adjusted scales. Within-role conservation magnitudes are adjustment-dependent. Existing papers already study role-specific decisions and conservation; our narrower contribution is an explicit role × inventory comparison with transparent scale/composition/method sensitivity. This is not confirmation or a strategy recommendation.

## Three vulnerabilities and concrete checks

- **Selection:** substantial earlier exploration, reused games, and nonsignificant planned H1. No fresh confirmation has been performed.
- **History/selection:** ~65% of bank-two rows have no prior review; none of bank-one do. Prior-review-target RR ratio={row(review,'RR_ratio').estimate:.3f}, but that restriction still does not guarantee fully feasible histories. Bank one follows a failure, so resource scarcity cannot be separated from feedback/learning.
- **Eligibility/inference:** excluding 240 identified position-player calls gives OR ratio={identity.OR_ratio:.3f}; the 320-call screen incorrectly also removes 80 real-pitcher calls. Outages remain unidentified. Two-way and crossed uncertainty require different assumptions; only 30 teams are available.

Neither contextual extension is convincing (Holm=1). No secondary discovery is promoted.

**Questions for the TA:** Is the cross-role association meaningful despite distinct adverse-call populations? Are the adjusted estimand and extrapolation acceptable with explicit raw/history sensitivities? Is the two-way variance diagnostic convincing, and how should the historical H1 status constrain wording? Is the narrow interaction contribution worthwhile and practically meaningful? Which claims or figures need further qualification?

**Review first:** Figures 1 (raw reversal), 4 (adjustment ladder), 3 (methods/H1), and 6 (variance estimators). Figure 2 separates signed absolute/relative effects; Figure 5 records robustness. Full details: [RESEARCH_REPORT.md](RESEARCH_REPORT.md), [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md). No poster or slides were produced.
''')
 # Revised methods supersede interpretation, while the original frozen text remains byte-identical in the backup.
 write('METHODS_AND_ASSUMPTIONS.md',f'''# Methods and assumptions — audit-corrected specification and scope

{HEADER}
The original frozen specification is preserved verbatim in the backup, with its original hash in `verification/frozen_specification_sha256.txt`. This corrected document is not retroactive preregistration. The audit-driven comparisons were fixed before their fits in [sources/corrections_analysis_plan.md](sources/corrections_analysis_plan.md), with a separate SHA-256 record. Original analysis choices remain historical; the new ladder, variance diagnostics and identity exclusion are labeled post-audit sensitivities.

## Data, scope and lineage

2026, March 26–September 27, regulation only; unit=original adverse called pitch with recorded positive bank and usable reconstructed geometry. Called strike→batting; called ball→fielding; defense includes 3,006 catcher and 97 pitcher requests. Source split: 1,339 exploration / 603 training / 483 reserved. Only exploration games enter this study. The 603 were reserved for earlier training purposes and are not a new validation sample here. Reserved outcomes remain closed; identifiers are read only to gate exclusion. Existing authorized caches may include training records, which are filtered to the exploration game IDs before correction calculations.

Lineage: `Data/MLB.sqlite` → `results/pitcher_location_abs/permitted_pitch_events.pkl.gz` → the inventory/four-candidate/discovery caches → `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/logs/analysis_rows.pkl.gz` → `abs_poster_final/logs/audited_rows_*.pkl.gz` → `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/07_abs_spatial_challenge_extension/data/*.pkl.gz` → `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz`. Code reuses `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/common.py`, `grids.py`, `role_models.py`, and the original `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/analyze.py`; the environment is `analysis/.venv`. These dependencies stay in place. No large dataset is duplicated or raw database opened by these corrections. The independent auditor's rebuild is separate evidence of label consistency, not a fresh sample.

Historical cohort: 188,289 calls / 5,707 requests. One regulation review lacks geometry and is omitted; zero-bank calls, extras and automatic calls are outside scope. The upstream same-game fielder screen removed 328 position-player calls. Our correction identifies 240 more using cached appearances, official MLB player positions and permitted-game batting evidence; its sensitivity retains 188,049 calls and all 5,707 requests. Official Savant metric exclusions and MLB's explanatory rule statement both exclude position-player pitching, but current identity metadata do not certify every historical roster designation or every outage.

## Estimands and original model

`logit P(Y_i=1)=alpha_role+f_role(X_i)+beta L_i+gamma L_i D_i`.

L=one remaining versus two; D=fielding. Primary historical model estimand=`exp(gamma)`, a conditional OR ratio. Role-specific f includes fixed cubic reconstructed-margin/x/z bases, x*z, edge, count, inning, outs, bases, clipped score ±5, team, handedness, home, continuous days since March 25 /100, opponent bank, and strictly prior success/opportunity histories. Standardized nuisance ridge penalty=1; intercepts and tested inventory terms unpenalized; no tuning. Review totals are omitted because together with successes they mechanically determine bank. Participant sensitivity uses fixed penalty10.

Probability summaries: `p_r(l)=Σ w_ri logistic(eta_i with L=l)`; `RD_r=p_r(1)-p_r(0)`; `RR_r=p_r(1)/p_r(0)`; `Delta_RD=RD_D-RD_B`; `Q=RR_D/RR_B`. No odds ratio is relabeled as a risk ratio. Original role-specific targets, common-mask role targets and shared-grid targets remain distinct. Within-role target weights are fixed for primary intervals; a saved sensitivity allows target composition to vary.

Substitution of L in a fitted model does not create observed behavior or establish feasible causal counterfactuals. ~65% of bank-two rows have no prior review. The auditor's existing prior-review target (`since_review_opportunities>=0`) is evaluated without refitting the full model, with separate retention and intervals. It removes the never-reviewed violation but is insufficient for complete support: reviewed bank-one rows with zero successes have no bank-two counterpart with that same history. The geometry common mask does not remove this structural history issue. No newly selected restriction is used to hide it.

## Fixed adjustment and raw decomposition

Seven steps: raw role intercepts/exposures; +geometry/edge; +count; +inning; +remaining context/team/time; +opponent bank; +four success/opportunity histories. Same full-design feature bases and penalties; no order search. All stages and intervals are reported, not treated as independent tests. A stage's attribution depends on this order and correlated variables.

For inning weights w_lj and observed rates r_lj, exact symmetric decomposition is `p1-p2=Σ[(w1+w2)/2]*(r1-r2)+Σ[(r1+r2)/2]*(w1-w2)`. This separates within-inning association and composition arithmetically. Also report pooled-opportunity direct inning standardization. Neither is a causal explanation or proof that adjustment is superior.

## Smoother estimand, conditioning and variance

Keep the original four-group kernel estimator, Gaussian SD 1 inch and 1.5 innings, .5-inch margin bins, −12/+6 tails clipped; exact count×three score bands. Opportunity-only support requires effective N≥30 and effective games≥10 in all groups. The mask is fixed, not reselected per bootstrap. `n_kc=K N_kc`, `a_kc=K Y_kc`, `p_kc=a_kc/n_kc`, `r_k=Σ w_c p_kc`, `psi=log(r3/r2)-log(r1/r0)`. With groups B2,B1,D2,D1, derivative coefficients are c=(1/r0,−1/r1,−1/r2,1/r3).

For fixed weights: `hY_k=c_k K'[w/n_k]`; `hN_k=−c_k K'[w*p_k/n_k]`. Row influence is `u_i=hN[group,cell]+Y_i*hY[group,cell]`. For estimated pooled weights `w=mask*Σ_k N_k / S`, add to every group's hN the direct target term `mask*Σ_k c_k(p_k-r_k)/S`. Numerical finite differences verify both derivatives. Conditioning on the mask omits mask-selection uncertainty; kernel bias is not removed.

Let U_g, U_t, U_gt sum row influences by game, team, intersection. Finite-cluster corrected components: `V_g=G/(G−1) ΣU_g²`, analogously V_t and V_gt. The two-way working estimate is **V_g+V_t−V_gt**, allowing dependence through either shared game or shared team and treating distinct game/team intersections as otherwise uncorrelated asymptotically. Here G=1,339, T=30, intersections=2,678. Catcher/pitcher dependence crossing teams is not fully covered by this smoother comparison. Use t29 as a sensitivity, not a guaranteed coverage theorem.

The original product weights are `W_gt=A_g B_t`, A~Multinomial(G,1/G), independent B_t~Poisson(1). Their exact conditional covariance is `Cov(W_gt,W_hs)=1[g=h]−1/G+(1−1/G)1[t=s]+1[g=h,t=s]`. Thus linearized conditional variance is `ΣU_g²+(1−1/G)ΣU_t²+ΣU_gt²−(ΣU)²/G`. It approximately **adds** the intersection; inclusion-exclusion subtracts it. Relative to two-way it includes roughly two extra intersection terms. This can be conservative where cell noise dominates; product resampling is not universally mathematically invalid or “counting target-weight variation twice.” Fixed and estimated targets are compared separately.

Post-audit runs use 1,000 resamples of each of game, team, intersection and crossed schemes, same point/mask/bandwidth, and compare the bootstrap-combination Vg+Vt−Vgt to the analytic result. The auditor's B=600 variance combination has additional simulation error. A fixed 4-scenario diagnostic uses the observed two-team-per-game incidence, 6,000 replicates/scenario, `cell score=a_game+b_team+noise`, to compare estimated and known variance. It is not a full nonlinear-estimator coverage proof. Detailed results: [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md).

## Regression, Bayesian and wild-score uncertainty

Regression working variance is the largest scalar candidate among game, two-way game/team, game/catcher, game/pitcher; t29. Raw effects use the same grouped-influence envelope. Fixed robustness and complete 30-team deletions are retained; three influential game/two catcher exact deletions are diagnostics. No primary cluster is discarded. Shrinkage, model bias, confounding and selection remain outside the interval calculation.

Bayesian stage1 fits 60 team×role inventory slopes with overlapping geometry/context on the same data; stage2 uses `b~N(theta,S)`, `theta_j~N(mu,tau²)`, `mu~N(0,1)`, `tau~HalfNormal(.5)`, game covariance S. Quadrature and direct draws, not MCMC; R-hat/ESS are inapplicable. It is a related regression summary, not independent corroboration. The probability completion uses `A=V G(G'VG)^−1` and `beta|theta~N(beta_hat+A(theta−G'beta_hat),V−A(G'VG)A')`, with flat orthogonal directions and 1,200 draws. This is optional approximate supporting information, not an exact trial-level posterior.

Restricted-null wild scores project nuisance scores out, sum by game (and team sensitivity), center cluster scores, and use 3,999 independent Rademacher sign draws. Inventory labels are not shuffled. For K exceedances, report **p_MC=(K+1)/(B+1)** and resolution 1/(B+1). With K=0, p_MC=0.00025 and historical Holm statistic=0.00175. These are finite Monte Carlo statistics, not deterministic bounds on the underlying conditional tail q. Under independent simulation, one-sided 95% binomial upper limit is `q<=1−0.05^(1/3999)=0.000748840`; scaling by seven gives an upper limit 0.005241879 for this named-family comparison, not a full-search correction. This bound addresses simulation error only, not statistical model validity or cluster independence.

## Historical selection and conclusions

{HISTORY}

Keep original H1 p/interval prominently unchanged; all post-audit variance/adjustment/population checks are sensitivities. There is no valid numerical global correction with an unknown historical search. Bayesian/wild/regression reanalyses share data and substantial modeling assumptions. Reserved games remain closed; independent evidence would require separately authorized fresh outcomes. No further hypothesis search, alternative cutoffs, new ML models or poster creation is performed. Both contextual extensions remain exploratory with a separate two-test Holm family and inconclusive results.
''')
 write('ROBUSTNESS_AUDIT.md',f'''# Robustness and statistical audit — corrected release

{HEADER}
## Raw reversal and exact fixed-model ladder

{md(ladder)}

The geometry/count model has batting RR≈0.997, not the unadjusted 1.034 or full 0.788. Adding inning shifts it to 0.791. Histories subsequently move ~0.757 to 0.788, attenuating the decline. The role OR ratio stays below one throughout. All gradients are <2e−4. This ladder uses the original ridge basis; the auditor's natural-spline/unpenalized model yields close but not identical numbers and reported some nuisance convergence issues. They must not be combined as exact reproductions.

{md(decomp)}

Bank-one batting mean inning is 6.188 versus 4.109 at bank two; fielding 6.094 versus 4.117. Batting one-bank raw rates are below two-bank rates in 7 of 9 innings. The direct pooled-inning standardization gives batting 4.766%→3.697%, explaining why an adjusted two-bank risk can exceed both raw group means: it applies the later pooled opportunity mix to the two-bank rate function. Full adjustment also changes geometry/context weighting. Decomposition is exact arithmetic, not causal mediation or a uniquely attributable confounder effect.

## Original test and hypothesis-selection history

{HISTORY}

Source evidence: `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/Protocol.txt` and test3 in its `results/primary_tests.csv`; `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/hypotheses_and_analysis_plan.md` §§1/3 and `scripts/reports.py` primary-test assembly; its saved `grid_results.csv`, `primary_tests.csv`. Only the role interaction survived the original five-test family; H1 did not reject in the subsequent seven-test family, while H2 did. The record supports post-selection status, not an inference about the user's sole motive for selecting the topic. No claim of global multiplicity control or multiple independent confirmations remains.

## Smoother variance derivation and numerical comparison

See the exact derivative and multiplier formulas in [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md). Same smoother point=0.823480, unchanged bandwidth and mask. Results below are **post-audit sensitivities**, not rerun H1 decisions.

{md(var[['target','method','se_log','low','high','working_p']])}

Fixed-target analytic game/team/intersection SEs are 0.072306/0.079102/0.073491; two-way SE=0.078001. Estimated-target two-way SE=0.078335. Target-weight variation changes little. The independent bootstrap combination is ~0.0770 fixed/~0.0768 estimated, close to Claude's B=600 ~0.0764. Our crossed SD~0.1316/0.1323 is close to Claude's ~0.1335. Kernel nonlinearities and finite resampling explain remaining small discrepancies; no estimator was selected by its p-value.

The difference is principally +intersection versus −intersection, not direct evidence of large team effects. It is more precise to say the product procedure overweights intersection noise for the present two-way target than to declare every crossed bootstrap invalid. Centering/finite-G corrections matter slightly. Its conditional variance is a property of chosen weights, not automatically the sampling variance of all possible data-generating processes. Multiway sandwich validity itself requires sufficiently many effective clusters and no unmodeled cross-cluster dependence; T=30 is limited.

Derivative finite-difference error is <3e−12 for both targets. All two-way scalar variances in this comparison are positive; none was silently truncated. B=1,000 each; approximate relative SE simulation error for a near-normal variance SD is ~1/sqrt(2(B−1))≈2.2%, not proof of exact precision. The raw 1,000-draw arrays are retained.

## Fixed simulation check

{md(sim[['scenario','method','ratio_to_truth','coverage_normal','negative_variance_fraction']])}

6,000 replicates per scenario using the observed 1,339-game/30-team/2,678-cell incidence. Under independent cell noise, mean crossed variance is ~2.96× true variance versus ~1.00× for two-way. Under strong team effects the crossed ratio is ~1.01× and two-way ~1.00×; with both effects ~1.03×/~1.00×. This shows why product weighting can be conservative rather than universally invalid. Normal 95% coverage is ~94% under team effects with only 30 teams, so the diagnostic does not certify asymptotic coverage; t29 is the reported working interval convention. This linear random-effects experiment does not address nonlinear kernel bias, rare cells, history endogeneity or the full dependence network.

## Prior-review target and support limits

{md(ret)}

The target retains {int(ret.retained_n.sum()):,}/188,289 calls ({ret.retained_n.sum()/188289:.1%}) and {int(ret.retained_requests.sum()):,}/5,707 requests ({ret.retained_requests.sum()/5707:.1%}). Probabilities/effects:

{md(review[['quantity','estimate','low','high']])}

The conditional coefficient remains the full-model 0.643 because this is a **standardization target change**, not a refit. RR ratio={ci(row(review,'RR_ratio'))}, compared with Claude's independently fitted ~0.766. Calling 0.766 an odds ratio is incorrect. Removing never-reviewed rows is necessary but insufficient to prove joint feasibility: 8,736 batting and 20,153 fielding bank-one rows have prior review(s) but zero successes; no bank-two prior-reviewed row has zero successes. The old grid mask retains 23,019 batting and 30,672 fielding never-reviewed bank-two rows. Geometry overlap is not history positivity. No extra post-hoc restriction was chosen.

Bank two in regulation means no prior failed review; bank one means exactly one prior failure, with any number of successes. It is false that bank one's **last** review necessarily failed: later successes may have occurred. Resource scarcity and feedback after failure remain inseparable in this design.

## Eligibility and count anomalies

Official MLB player-position metadata agrees with all 33 classifications: 30 position players, three pitchers (Carson Palmquist, Tom Cosgrove, Ryan Yarbrough). Cached exploration batting appearances independently support the position-player identities; the auditor's PA evidence additionally uses permitted training games. Appearance-median speed was recomputed from cached exploration events; it exactly flags 320 calls. Of these, 240 calls/0 requests involve identified position players; 80 calls/2 requests involve the three genuine pitchers. Identity response and exclusion pitch keys are saved; current primary-position metadata are not a complete historical roster audit and screen recall above 75 mph is unknown.

Excluding only the 240 gives n=188,049, requests=5,707, OR ratio **{identity.OR_ratio:.6f} [{identity.low:.6f},{identity.high:.6f}]**; all convergence checks pass. Keep the historical 320-call exclusion as a mislabeled-screen sensitivity, not an eligibility correction. The original primary cohort is retained explicitly to avoid silently changing the target after observing results.

Savant's metric definition excludes position-player pitching; its official dashboard separately states that MLB challenges are unavailable in that situation. This directly supports the substantive restriction beyond a mere metric convention. The 2026 rulebook PDF search did not locate an ABS appendix; cite the official explanatory page rather than invent a rule number. Pitch-level outages remain unavailable.

Three analytic records, game824212/PA43/pitches5,7,9, are nonrequest fielding calls. Source context suggests pitch3 was mislabeled as a swinging strike, creating later counts one ball short; this is a plausible source-error diagnosis, not a verified corrected feed. All three are tabulated. Excluding them changes OR ratio only from 0.643457742 to 0.643457776. No source record is rewritten or missing opportunity invented.

## Wild-score precision and Bayesian overlap

{md(wild)}

Both game and team score sensitivities had zero exceedances in B=3,999 signs. A plus-one MC statistic at its floor is not a deterministic upper bound; the binomial upper limits above describe Monte Carlo uncertainty in the conditional sign-tail probability. The auditor's 99,999-draw results use a different model, so they are neither extra draws from this test nor independent scientific evidence. Thirty team clusters and game/team non-independence remain assumptions; no exact randomization interpretation is warranted.

Bayesian stage1/2 and probability completion use the same games and related regression design; the team slope extension is not literally the same fit as the common-slope primary. The posterior summarizes team contrasts/heterogeneity, not corroboration from new outcomes. Direct-draw quadrature has no MCMC convergence statistic to report. Approximate Gaussian likelihood and game-only first-stage covariance remain limitations.

## Other robustness, extensions and computation

All ten historical fixed specifications and all 35 deletion refits remain stored unchanged. The corrected seven-step ladder and identified exclusion are additional audit sensitivities, not a new family of selected discoveries. The independent auditor did not independently rerun all of those historical checks; our previous numerical checks and source tables remain the evidence for them. Progression p=0.588 and distance-region p=0.752 (Holm1) remain inconclusive. The first boundary implementation omitted region terms; the prior release already corrected that, and its execution history remains archived.

Correction execution encountered an over-restrictive cache-membership assertion: the authorized parent cache includes training as well as exploration games. It was fixed by checking reserved exclusion then filtering exploration IDs, as the original audit pipeline did. No protected outcomes were accessed. A simulation-output `abs(list)` error was fixed to operate on arrays and the complete variance script was rerun successfully; the diagnostic results above come from that successful run. No specification or cutoff changed.

[verification/final_checks.json](verification/final_checks.json) records the completed corrected checks. Preservation includes the pre-audit archive plus external-file metadata/content hashes. Numerical consistency is not causal validation or resolution of the remaining scientific assumptions.
''')
 write('LITERATURE_REVIEW.md',f'''# Literature and originality — corrected primary-source review

{HEADER}
Primary sources re-read directly on December 8, 2026. This is a focused comparison, not an exhaustive novelty or priority claim. Overlapping 2026 source data do not provide an independent replication sample.

## Lee, Han, Lee and Ko (2026), preprint

[*When the Strike Zone Becomes Algorithmic*, §§6.2.1–6.3.3 and Figure9](https://arxiv.org/html/2609.25525v1#S6), arXiv2609.25525v1, September22. Their player-decision sample has 146,725 opportunities/7,381 requests through August24. Methods include oriented .3-inch geometry bins (±4.2, N≥50) and walk-forward overturn predictions. Role-specific rates appear in Figure9a; one/two-inventory curves in 9b/c are not a role×inventory comparison. The text describes modest inventory differences, chiefly at high predicted success. No standardized role×inventory coefficient, OR-ratio or RR-ratio test was located in Section6. ChallengeSides adds that direct contrast; its larger adjusted within-role percentages cannot simply be equated with their curves. Both analyses are observational, and tracked geometry is not players' information. Learner details not stated in that section must not be invented.

## Pipping-Gamón, Sissman, Dodson and Wyner (2026), preprint

[*Challenge or Pass?*, §§2–3, AppendixA.4](https://arxiv.org/html/2610.39452v1), arXiv2610.39452v1, October29. It develops a run-value dynamic policy with Bayesian location impressions and separate offense/defense probit calibration, including inventory/context. Development: 1,442 games/211,596 opportunities/6,042 requests; evaluation: 983 later games/143,126 opportunities/4,516 requests. Role-specific behavior and inventory already enter the model; the inspected specification does not directly test our role×inventory behavioral contrast. Policy value and observed requesting are different estimands. Its evaluation depends on reconstructed outcomes, perception/policy assumptions and recorded sequences; it cannot validate our causal interpretation or vice versa.

## Official MLB/Savant definitions and rule explanation

[ABS metric definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) exclude position-player pitching and technical unavailability from opportunity counts. Separately, the [official ABS dashboard explanation](https://baseballsavant.mlb.com/abs?gameType=regular&level=mlb&year=2026) explicitly says MLB disallows challenges during position-player pitching. This resolves the audit's lack of direct explanatory-rule evidence, without inventing a rulebook paragraph. The [2026 official rulebook PDF](https://mktg.mlbstatic.com/mlb/official-information/2026-official-baseball-rules.pdf) was searched; an ABS section was not located there. Neither definition authenticates pitch-level outages or every roster designation in our caches. Official performance/value metrics differ from our request-association estimand.

## Pascal Institute, public hitter analysis

[*The Challenge Threshold*](https://www.pascalinitiative.com/insights/the-challenge-threshold/) and [methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) study hitters with geometry/context/inventory logistic models and chronological evaluation. The September9 snapshot distinguishes 96,486 descriptive legal/classifiable called strikes from 10,755 reconstructed incorrect calls in the primary modeled population. A hitter-only, incorrect-call target cannot supply our cross-role interaction or be directly compared to all adverse calls. Its uncertain inventory evidence tempers claims that conservation is uniformly established. This is existing modeling practice, not a novel method introduced here.

## Narrow contribution

An explicit **role × inventory association** in previously explored 2026 regulation games, with transparent sensitivity to effect scale, opportunity/inning composition and statistical method. Raw and adjusted relative contrasts point the same way, but within-role magnitudes change with adjustment and the historical empirical H1 was nonsignificant. Robustness checks, Bayesian re-summaries and verification are supporting analysis hygiene; they do not independently create originality or confirmation.

Prior studies already address conservation and role-specific behavior. We do not claim first discovery, exhaustive absence of prior interactions, a new scarcity theory, perception measurement, an optimal policy, or independent validation.

## References for manual citation

1. Lee, K., Han, G., Lee, S., & Ko, J. (2026). *When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*. arXiv:2609.25525v1. [Primary source](https://arxiv.org/abs/2609.25525).
2. Pipping-Gamón, J., Sissman, Z., Dodson, L., & Wyner, A.J. (2026). *Challenge or Pass? A Dynamic Policy for MLB’s Automated Ball-Strike System*. arXiv:2610.39452v1. [Primary source](https://arxiv.org/abs/2610.39452).
3. Baseball Savant/MLB. (2026). *ABS Metrics Documentation* and *ABS Dashboard*, accessed December8. Links above.
4. Office of the Commissioner of Baseball. (2026). *Official Baseball Rules*, 2026edition. Linked above; not the source used to establish the ABS exception.
5. Pascal Institute. (2026). *The Challenge Threshold: What Makes a Hitter Ask ABS?*, article/methodology linked above.
''')
 write('RESEARCH_REPORT.md',f'''# Defensive vs. Batting ABS Challenge Conservation — corrected technical research report

{HEADER}
**Recommendation: CONDITIONAL GO.** The project supports a narrowly worded exploratory comparison of relative inventory associations. It does not establish causal conservation, independent confirmation, or adjustment-invariant within-role magnitudes.

## A. Research question and motivation

Do MLB teams' request associations with one versus two remaining ABS challenges differ when batting and fielding? Both roles draw on the same team bank; successes preserve it and failures reduce it. Decisions face different adverse-call populations and information. Our outcome is requesting, not whether an abstention was mistaken, decision skill or optimal strategy. The fixed topic remains; the audit changes its presentation and evidential status.

## B. Data, denominators and exclusions

2026 regulation portions of 1,339 previously explored games, March26–September27, 30 teams, 188,289 pitch keys and 5,707 actual requests. Batting has 58,503 opportunities/2,604 requests; fielding 129,786/3,103 (3,006 catcher,97 pitcher initiated). Original calls are recovered from the review ledger where Statcast records the corrected call. A called strike creates a batting opportunity; a called ball a fielding opportunity. Each pitch is in one role, not both.

{md(counts)}

Zero-bank calls, automatic calls, extras and missing geometry are excluded. The 390,457 parent regulation event rows contain 5,708 reviews: 3,094 successes and 2,614 failures. One successful batting review lacks usable geometry and is omitted. Pre-decision replay, role/request labels, prior histories and independent geometry calculations matched; this verifies code/ledger consistency, not all measurement truth. The independent auditor separately rebuilt all analytical labels without mismatch.

The source manifest also lists 603 training games, unused here, and 483 protected games whose outcomes remain unopened. Existing caches and code dependencies stay in place; detailed lineage is in [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md). These corrections read no raw database or new game outcomes.

Eligibility remains a tracked-call proxy. The historical same-game fielder exclusion missed 240 more identified position-player calls, all nonrequests. Removing them is a disclosed external-definition sensitivity (188,049 calls), rather than silently altering the discovered primary cohort. The 320-call low-speed screen also contains 80 legitimate pitcher calls and both flagged requests. Official identity evidence supports that separation. Savant's opportunity exclusions and its MLB rule explanation are distinct sources, both now checked; outages and exhaustive historical roster eligibility remain unresolved.

## C. Models, estimands and assumptions

Primary historical regression:

`logit P(request_i)=alpha_role+f_role(X_i)+beta*L_i+gamma*L_i*D_i`.

L=one versus two remaining, D=fielding. `exp(gamma)` is a conditional inventory OR ratio. Role-specific nuisance terms include fixed cubic reconstructed geometry, x*z/edge, count, inning, score/outs/bases, team/hands/home, continuous season time, opponent bank and strictly prior success/opportunity histories. Fixed ridge1 on standardized nuisance coefficients stabilizes sparse categories; tested inventory terms/intercepts are unpenalized. No outcome-driven tuning. One fixed seven-step nested ladder measures adjustment dependence; it is not seven confirmations.

For named weights w: `p_r(l)=Σ w_ri logistic(eta_i with L=l)`; RD=p1−p2, RR=p1/p2, between-role RD difference=RD_D−RD_B, RR ratio=RR_D/RR_B. Conditional OR ratios, marginal OR ratios, marginal RRs and percentage-point changes differ. Noncollapsibility and target mixtures prevent treating them as interchangeable. Full-role targets differ by role; the shared count/score/inning/margin target preserves finer role-specific geometry and participants.

The standardization operation changes an inventory label inside the fitted prediction equation; it does not observe anyone under a different resource state. Structural history support is imperfect. We evaluate the auditor's existing prior-review target but do not call it fully feasible; see §G.

Empirical smoother: fixed Gaussian SD1 inch/1.5innings, exact count/score strata, fixed opportunity-only all-four-group support (effective calls≥30, effective games≥10). Shared target=117,671 observed calls/3,755 requests; excluded neighboring observations may still enter kernel rates. Historical H1 recomputed target weights per resample; ChallengeSides also supplied fixed-target comparisons. The corrected variance comparison retains both targets, same point/bandwidth/mask, and derives row influence before game/team/intersection aggregation. Two-way variance=`V_game+V_team−V_intersection`; original product weights approximately use plus intersection. Exact formulas and 1,000-per-scheme resampling are in the methods/audit.

Regression/raw intervals are working score/delta intervals using the largest specified game/two-way game-team/catcher/pitcher scalar variance and t29. Smoother alternatives have their own assumptions; all are pointwise, not post-selection guarantees. Only30 teams, model bias, kernel bias, incomplete support and unmeasured dependence remain limitations.

Bayesian analysis fits team×role slopes on these same observations, then models 30 contrasts with a normal hierarchy and priors mu~N(0,1),tau~HalfNormal(.5). It is a two-stage approximate regression summary, not independent data or exact pitch-level Bayes. Its optional Gaussian probability completion supplies1,200 coherent coefficient draws with flat orthogonal directions; nonlinear summaries are computed drawwise. Quadrature/direct draws are not MCMC. Wild-score inference fits the restricted null, projects nuisance scores, and applies3,999 game signs; a team sensitivity is reported. Labels are not randomized, and the result is conditional model-based inference.

## D. Main results: what is observed and what is adjusted

{md(comparison)}

**Raw batting is slightly higher at one left**, not21% lower; its RR interval includes1. Raw fielding is lower. The relative role contrast nevertheless exists raw: conditional OR ratio={rawor.OR_ratio:.6f} [{rawor.low:.6f},{rawor.high:.6f}], raw marginal RR ratio={ci(row(raw,'RR_ratio'))}. The adjusted conditional OR ratio is **{cond.OR_ratio:.6f} [{cond.low:.6f},{cond.high:.6f}]**.

The adjusted within-role RRs imply21.2%/40.3% relative declines. Their absolute changes −1.017/−1.112pp are similar as point estimates, with between-role difference {ci(row(full,'RD_difference'),100)}pp. Failure to detect a difference is not proof of equivalence. In raw data the absolute associations are +0.148/−0.550pp and their difference is {ci(row(raw,'RD_difference'),100)}pp. “Similar absolute declines” must always be qualified as a full-model result. No run/win or decision-value gain follows from either scale.

**Figures1–2** display raw and adjusted estimates together, uncertainty and observed denominators, signed effects and direct between-role contrasts.

![Raw versus adjusted probabilities](figures/01_challenge_probabilities.png)

![Signed absolute and relative associations](figures/02_absolute_relative_scales.png)

### Quantifying the sign reversal

{md(ladder)}

Batting RR1.034→1.007 after geometry→0.997 after count→0.791 after inning→0.788 full. Adding inning accounts for most of this fixed-order change; histories partly attenuate it. Every conditional role OR-ratio interval remains below1. The auditor's separate spline/MLE ladder is close, but is not numerically identical to this fixed-ridge ladder.

Bank-one opportunities occur later: batting mean inning6.188 versus4.109, fielding6.094 versus4.117. The exact batting decomposition is **−1.081pp within-inning +1.229pp composition =+0.148pp raw**; fielding −0.974+0.424=−0.550pp. Pooled inning standardization alone gives batting4.766%→3.697%, illustrating why the adjusted two-bank risk can exceed both raw rates: it gives greater weight to later high-rate circumstances than the observed two-bank group. These accounting terms do not establish that the adjusted effect is causal or uniquely valid. Covariates are correlated and ladder attribution depends on order.

**Figure4** is now the adjustment ladder. Descriptive geometry curves move to SupplementS2, with separate labeled y-axes, the shared-target denominator and historical crossed-band caveat.

![Fixed adjustment sequence](figures/04_adjustment_ladder.png)

## E. Historical selection and methodological comparison

{HISTORY}

The first five-test analysis named this role interaction as test3 and it alone survived that family correction. The subsequent seven-test plan explicitly labeled empirical H1 and model-based alternative H2. Those were reanalyses after earlier results were known. The archive does not quantify every historical look. We cannot infer a valid global post-selection p-value from either Holm family, and cannot infer the user's sole selection motive from the file record. No unused game becomes independent merely because a new method is fitted.

At the shared marginal probability scale, regression RR ratio0.727 [0.618,0.856], Bayesian completion0.711 [0.617,0.818], empirical0.823. All points have the same direction; this is **same-data directional consistency**, not independent corroboration or proof of equally strong evidence. The regression-to-smoother gap remains after aligning scale/target and can reflect adjustment, functional form and sampling variability. No paired estimator-difference test was performed, so overlapping intervals alone are not a test that the estimates are equal.

Historical H1: interval[0.632,1.073], p0.144291, Holm0.865748. It remains nonsignificant. Original ChallengeSides fixed-target envelope:[0.635,1.067]. Post-audit fixed-target two-way analytic interval={ci(two)}, working p={two.working_p:.6f}; new crossed interval={ci(cross)}. Estimated-target two-way is[0.702,0.967], similar. These changes diagnose uncertainty assumptions, not successful confirmation or a repaired H1 declaration.

The former claim that repeated teams explain the width is withdrawn. Product weights add an intersection contribution rather than subtract it; fixed-target SEs0.0723game/0.0791team/0.0780two-way versus0.1316crossed show the procedure dominates the widening. Simulations on the observed incidence show conservative product behavior when cell noise dominates, but not universal invalidity. The two-way estimate likewise requires assumptions and sufficient cluster information. Figure3 shows both empirical intervals and original H1 status; Figure6 compares the procedures explicitly.

![Marginal methods and historical H1](figures/03_method_reconciliation.png)

![Support and variance estimators](figures/06_support_dependence.png)

The historical Bayesian exp(mu)=0.622 [0.512,0.754] is a team-average log-contrast summary, not a marginal RR ratio; it is close to a GLS summary of stage1 and adds no independent outcome information. On the primary model, marginalizing changes conditional OR ratio0.643 to marginal OR ratio0.757; marginal RR ratio0.758 is then very close. This explains one numerical scale difference, **not** the shared-grid regression-versus-smoother interval discrepancy.

Wild-score game statistic24.793111, zero exceedances in3,999sign draws. The plus-one statistic p_MC=0.00025 has resolution0.00025; historical seven-test Holm statistic0.00175. Neither is a deterministic upper bound on the true sign-tail probability. A one-sided95% binomial MC upper limit is0.000748840 (scaled sevenfold0.005241879), conditional on the fitted score experiment and independent simulation draws. This concerns Monte Carlo error only. Team-score sensitivity also has0/3,999; game/team dependence and the mean model remain assumptions.

## F. Additional analyses and robustness

All ten historical fixed specifications retain conditional OR-ratio direction, estimates0.637–0.674. Complete30-team deletion refits give0.624–0.666; the selected exact game/catcher deletions retain direction. The new identity exclusion gives **{identity.OR_ratio:.6f} [{identity.low:.6f},{identity.high:.6f}]**. Figure5 shows every historical row plus this audit-driven sensitivity. The low-speed screen remains explicitly labeled as including80genuine-pitcher calls; no primary cluster is discarded.

{md(ex)}

Neither game progression nor the two-df distance modification supplies convincing additional evidence. All specified regional summaries remain in S1 with the conditional-test versus marginal-display distinction. No new threshold, phase or subgroup search was run.

![Robustness and influence](figures/05_robustness_influence.png)

## G. Scientific limitations and feasible-history sensitivity

The proposed prior-review target retains101,078calls/3,252requests (53.7%/57.0%), with batting31,422 and fielding69,656calls. Standardizing the full model there gives battingRR={ci(row(review,'bat_RR'))}, fieldingRR={ci(row(review,'def_RR'))}, RR ratio={ci(row(review,'RR_ratio'))}. The auditor's~0.766 is a **risk-ratio ratio**, not an odds-ratio ratio. The unchanged conditional coefficient is0.643 because only the prediction target changed.

This screen does not fully solve feasibility. ~65% of bank-two rows have no prior review; none of bank-one do. After excluding those, bank-one rows with a review but zero successes still cannot be assigned bank two while holding that recorded history fixed. The old common grid also retains~64% never-reviewed bank-two rows. History overlap and geometric support are separate issues. No new arbitrary filter was introduced to obtain a preferred answer.

Bank one identifies one prior failure; bank two no failures, with possible successful reviews in either. A bank-one team's latest review need not have failed if a later success occurred. The comparison cannot separate remaining resources from failure feedback, learning or confidence. Model standardization is descriptive extrapolation, not observed counterfactual behavior.

Other limits: different call populations/decision-makers; unmeasured perception/context; modeled constant conditional inventory effects; incomplete position-player/outage identification; missing geometry including one request; kernel/support/penalty bias; only30teams and potentially crossed participant dependence; substantial prior exploration. Numerical reproducibility does not remove these. The raw comparison avoids model-standardization extrapolation but still has composition/endogeneity and exploratory-inference limitations.

## H. Existing research

[Lee et al., §6](https://arxiv.org/html/2609.25525v1#S6) already compare role-specific rates and modest inventory-related behavior. [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452v1) model role-specific decisions and dynamic inventory value. Neither inspected analysis directly establishes this role×inventory contrast. See the [primary-source literature review](LITERATURE_REVIEW.md); absence in inspected sections is not exhaustive novelty evidence.

## I. Scientific contribution

A direct relative role×inventory association, including its raw-versus-adjusted sensitivity, rather than a new conservation theory. The comparison shows that a raw/adjusted relative contrast can persist while within-role signs and absolute descriptions change. Bayesian extensions and reproducibility checks support interpretation, not independent originality or confirmation.

## J. Decision and defensible conclusion

{CLAIM}

**CONDITIONAL GO** for a transparent exploratory project and TA scientific review. Any later presentation must show the raw reversal, historical H1 result, adjustment/history extrapolation and variance-method sensitivity. Conditions remain scientific wording and assumption review, not permission to create a poster. No poster, slides or final submitted course prose were produced.

Full issue responses: [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md). Exact changes: [CORRECTION_LOG.md](CORRECTION_LOG.md). Open disputes: [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md). Reproduction and verification: [START_HERE.md](START_HERE.md).
''')
 responses=[
 ('H1 / user Issue2','Accepted, with historical clarification','H1 was a designated primary frequentist test and did not reject: p0.144291, Holm0.865748. The question followed exploratory screening and uses the same games. The same frozen plan also designated H2 as an alternative primary, so it was not created only after H1 failed. We cannot infer the user\'s sole motive from file history. Global search correction and independent confirmation are absent.','sources/corrections_analysis_plan.md; original five/seven plans and test tables; TA_REVIEW.md; RESEARCH_REPORT.md §E'),
 ('H2 / user Issue1','Accepted','Raw batting has a positive, uncertain point association; adjusted batting is negative. Independently recounted requests/denominators, fit one seven-stage fixed-basis ladder, and calculated exact inning decomposition. The major shift is on adding inning; histories attenuate the full decline. All stage role OR ratios remain below1. Adjustment is not automatically causally valid.','tables/raw_probability_effects.csv; raw_adjusted_comparison.csv; adjustment_ladder_*.csv; inning_decomposition.csv; Figures1,2,4'),
 ('H3 / user Issue3','Partially accepted; original explanation withdrawn','The product bootstrap adds intersection variability and the old Figure6 interpretation was wrong. Analytic two-way SE0.0780 and independent bootstrap-combination0.0770 match the auditor\'s~0.076 in kind; crossed~0.132. We dispute the blanket claim that crossed resampling is always invalid: formulas and fixed simulations show conservatism depends on variance structure. This is not double-counting target-weight estimation. Historical H1 remains nonsignificant; narrower intervals are post-audit sensitivities.','code/correction_variance.py; tables/smoothing_variance_*.csv; verification/smoothing_variance_diagnostics.json; METHODS_AND_ASSUMPTIONS.md; Figures3,6'),
 ('M1 / user Issue4','Partially accepted; feasibility remains unresolved','Verified~65% of bank-two rows had no prior review; none of bank-one did. All bank-two regulation histories have no failure, so 65% specifically describes no review, not no failure. The auditor\'s0.766 is marginal RR ratio; our original-model target sensitivity gives0.763704 [0.663537,0.878991]. It retains101,078calls/3,252requests. A prior-review screen is insufficient for full feasibility because reviewed zero-success bank-one histories cannot also be bank-two histories. Nor does the old geometry common mask fix history support. We do not introduce another selected restriction.','tables/prior_review_target_*.csv; history_composition.csv; grid_history_overlap.csv; RESEARCH_REPORT.md §G'),
 ('M2 / user Issue5 Bayesian','Accepted, with model distinction','Bayesian results use the same outcomes and an overlapping regression family. Stage1 has team-specific slopes, so it is not literally the common-slope primary fit, but does not supply independent evidence. Reworded all comparisons as same-data summaries; completion remains explicitly approximate and optional. Direct quadrature/draws are not MCMC.','METHODS_AND_ASSUMPTIONS.md; RESEARCH_REPORT.md §§C,E; corrected Figure3'),
 ('M3 / user Issue6 position players','Accepted; identity check strengthened','Recomputed320 low-speed calls; official MLB identity metadata agrees with30 position-player and3 pitcher classifications, with permitted-game batting evidence. Only240 identified position-player calls are removed in the added sensitivity: OR0.639626 [0.521416,0.784635], n188,049/all5,707requests. The80 genuine-pitcher calls contain both flagged requests and remain. Original full cohort and320-screen sensitivity stay transparently historical; no silent primary-sample replacement.','sources/mlb_player_identity_response.json; tables/eligibility_identity_evidence.csv; position_player_excluded_records.csv; legitimate_pitcher_screen_records.csv; verified_position_player_sensitivity.csv'),
 ('M4 / user Issue5 wild precision','Partially accepted; bound claim disputed','Verified0 exceedances in3,999draws at both game and team units. Plus-one p_MC0.00025 and named-family Holm statistic0.00175 are resolution-limited statistics, not deterministic upper bounds. A one-sided95% binomial conditional-tail bound is0.000748840; scaled sevenfold0.005241879. The auditor\'s different-model99,999draw experiment is reported separately, not pooled as additional draws or confirmation.','tables/wild_score_resolution_audit.csv; code/corrections.py wild(); METHODS_AND_ASSUMPTIONS.md'),
 ('L1 / user Issue7 Figure4','Accepted','Geometry curves moved to SupplementS2, with explicit separate0–30%/0–75% axes,117,671-call/3,755-request target, and historical crossed-band caveat. Replaced main Figure4 with the more relevant adjustment ladder.','figures/04_adjustment_ladder.*; figures/supplementary/S2_geometry_curves.*; FIGURE_GUIDE.md'),
 ('L2 / user Issue7 Figures1–2','Accepted','Figure1 now displays raw and adjusted four probabilities, observed request/call denominators and uncertainty, with associational wording. Figure2 shows signed raw/adjusted effects and direct between-role contrasts, rather than inferring a difference from separate intervals.','figures/01_challenge_probabilities.*; 02_absolute_relative_scales.*; tables/corrected_figure_plot_values.csv'),
 ('L3 / user Issue7 lineage','Accepted','Documented exploration-only scope,603 unused training games,483 protected outcomes, all cached data/code dependencies and the separate correction plan. No new raw-data rebuild was necessary or performed.','METHODS_AND_ASSUMPTIONS.md; START_HERE.md; sources/input_hashes.json'),
 ('L4 / user Issue8 literature','Accepted; direct source review completed','Re-read Lee §6 directly in the primary full-text HTML (not a summary): it reports146,725/7,381, role-specific geometry rates and modest pooled inventory differences, without our direct interaction test in that section. Re-read Pipping-Gamón\'s model/calibration. Contribution is narrow; no first-discovery claim.','LITERATURE_REVIEW.md; linked primary sections'),
 ('L5 / user Issue6 outages/rules','Partially resolved','Pitch-level outages and exhaustive roster eligibility remain unresolved. Beyond Savant\'s analytical definition, the official MLB/Savant dashboard explicitly states challenges are unavailable while a position player pitches; the audit had not found this source. Rulebook PDF search did not locate ABS text, so no rule number is invented.','LITERATURE_REVIEW.md; ROBUSTNESS_AUDIT.md; official dashboard and metric links'),
 ('User Issue6 count anomalies','Accepted','Rechecked the audit\'s context and three nonrequest rows at824212/PA43/pitches5,7,9. Source miscoding is plausible but not rewritten as certified truth. Exclusion changes0.643457742 to0.643457776. No missing record is fabricated.','tables/excluded_regulation_reviews.csv; original robustness_conditional.csv anomaly row; IndependentAudit/results/count_anomaly_*.csv'),
 ('User Issue7 remaining figures','Accepted','Figure3 shows historical H1 status, same-data Bayesian labels and both empirical procedures; Figure5 adds identified240-call exclusion and labels the320-call screen; Figure6 is fully replaced. S1 keeps conditional-test/marginal-estimate distinction. Every numeric plot value is logged and checked; all eight rendered figures are inspected.','FIGURE_GUIDE.md; sources/figure_manifest.csv; tables/corrected_figure_plot_values.csv; verification/visual_inspection.json')]
 response=pd.DataFrame(responses,columns=['finding','decision','evidence_and_action','locations']);save('audit_response_register',response)
 write('AUDIT_RESPONSE.md',f'''# Response to the independent audit

{HEADER}
The audit's data rebuild and conceptual reproduction are valuable checks on implementation, not independent outcome confirmation. We read the scientific, statistical, data/eligibility, figure, literature, reproducibility and issue reports, plus scripts02/03/04/06/07 and the cited historical plans/results. Original files, including unsuccessful execution history, remain archived. No protected outcomes were opened.

## Finding-by-finding decisions

'''+ '\n\n'.join(f'### {a} — {b}\n\n{c}\n\n**Evidence:** `{d}`.' for a,b,c,d in responses)+f'''

## Additional mathematical clarifications

- A conditional OR interaction is a useful specified estimand, not the only “clean” comparative scale. Marginal RR and RD contrasts are also meaningful when their populations/targets are stated; no scale is immune to selection/confounding or makes two role populations exchangeable.
- In regulation, all bank-two rows have no failed review. The~65% number is specifically no prior review. Bank one does not imply the last review failed, because later retained successes can occur.
- The original two-stage Bayesian exp(mu) is the exponentiated **mean log-OR contrast**, not an arithmetic mean of team OR ratios. It remains a same-data model summary.
- Matching point directions or overlapping intervals is not a formal test of estimator agreement. No paired estimator-difference test or independent replication is claimed.

## Decision

**CONDITIONAL GO** for the corrected narrow exploratory project and TA review, with remaining issues in [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md). The raw reversal, historical H1 failure and uncertainty-method sensitivity are now central, not hidden in a supplement. Neither significance nor the selected topic was optimized during these corrections. No poster or slides were created.
''')
 write('CORRECTION_LOG.md',f'''# Correction log — exact consequences

{HEADER}
## Preservation and scope

All100 pre-correction files are in `releases/pre_audit_corrections_2026-12-08.zip`; hashes are in `verification/pre_corrections_manifest.json`. The original frozen methods remain there; the original specification hash remains recorded. `sources/corrections_analysis_plan.md` fixed the correction comparisons before their fits. No protected outcomes, new game outcomes, additional hypothesis screen, or poster work occurred. External files, including IndependentAudit, were left unchanged.

## Numerical changes and retained results

|Item|Pre-audit presentation|Corrected result/status|
|---|---|---|
|Primary conditional OR ratio|0.643458 [0.522724,0.792078]|Unchanged|
|Raw batting|Text-only4.41%→4.56%|Exact counts/rates and interval prominent in Figures1–2/report; RR1.033602 [0.943894,1.131835]|
|Within-role21%/40%,~1pp each|Adjusted label present but visually isolated|Explicitly adjustment-dependent; raw RDs+0.148/−0.550pp shown alongside adjusted−1.017/−1.112pp|
|Adjustment explanation|No quantitative main decomposition|Seven fixed stages; batting RR0.997 geometry/count→0.791+inning→0.788full; exact−1.081+1.229=+0.148pp decomposition|
|Historical empirical H1|“Less conclusive” method|Designated primary H1 p0.144291, Holm0.865748 explicitly nonsignificant, unchanged|
|Smoother point|0.823480|Unchanged mask/bandwidth/point; original H1 and fixed-target envelope retained|
|Smoother width explanation|Repeated teams widen uncertainty|Withdrawn; product weights add intersection noise. Fixed-target two-way SE{two.se_log:.6f}, CI{ci(two)}; new crossed SE{cross.se_log:.6f}, CI{ci(cross)}. Post-audit sensitivities, not new H1 decision|
|Prior-review target|Not reported with uncertainty|RR ratio{ci(row(review,'RR_ratio'))};101,078calls/3,252requests. Not an OR ratio or proof of fully feasible histories|
|Low-speed screen|320calls/2requests, potential false positives|240identified position-player calls/0requests;80real-pitcher calls/2requests. Added exclusion OR{identity.OR_ratio:.6f} [{identity.low:.6f},{identity.high:.6f}]|
|Count anomalies|Three-row exclusion|Unchanged0.643457776 versus primary0.643457742; plausible source error distinguished from certified repair|
|Wild p/Holm|0.00025/0.00175 at MC floor|Same plus-one statistics,0/3,999exceedances; not deterministic bounds. One-sided95%MC tail bound0.000748840, sevenfold0.005241879|
|Bayesian0.622|Approximate but framed with method agreement|Numerically unchanged; same-data related-regression summary, not independent confirmation|
|Contextual extensions|Both inconclusive|Unchanged p0.588/0.752; Holm1|

## Figure replacement map

1. Four adjusted probabilities → raw and adjusted probabilities, denominators and intervals.
2. Positive adjusted reductions → signed raw/adjusted RD and RR plus direct between-role contrasts.
3. Method comparison → same marginal scale, raw reference, explicit Bayesian overlap and both empirical intervals/H1 status.
4. Geometry main figure → fixed adjustment ladder. Corrected geometry is SupplementS2.
5. Historical sensitivities → all ten retained plus240-call identified exclusion; low-speed screen clarified.
6. Incorrect team-dependence explanation → game/team/two-way/crossed uncertainty comparison.
S1 remains exploratory with scale distinction; S2 has separate axes, shared-target population and historical-band label. PNG300dpi/SVG retained.

## Execution corrections and reproducibility

The first variance script failed while formatting simulation coverage (`abs` on a Python list); corrected array conversion and reran the entire fixed script. The exact finite-G product-variance expression was also checked algebraically before the successful rerun. A first eligibility phase stopped at an over-restrictive assertion that the authorized parent cache contained only exploration games; the cache also contains permitted training games. Corrected to gate reserved IDs and explicitly filter exploration before calculation, then resumed the completed ladder outputs and completed the remaining fits. These are recorded implementation fixes, not model-selection changes. Reproduction without resume runs the complete fixed script.

A strict cross-release metadata check initially failed on the root `.DS_Store`. Its current metadata exactly match the correction-start snapshot, proving the Finder metadata change predates this correction task. The historical metadata check records that drift and uses the correction-start baseline only for that known nonresearch file; all research files retain the original check, and every external file is also checked against the correction-start snapshot.

Figures were regenerated from machine-readable tables. Numerical, backup, source-preservation, protected-game, figure/table and document-link checks are in [verification/final_checks.json](verification/final_checks.json); rendering inspection is in [verification/visual_inspection.json](verification/visual_inspection.json). Passing them does not remove the scientific limits below.
''')
 write('UNRESOLVED_ISSUES.md',f'''# Unresolved issues and limits after correction

{HEADER}
## Still unresolved

1. **Selection and confirmation.** The selected question followed extensive same-data exploration. H1 was nonsignificant. Named five/seven/two-test corrections do not cover the unknown complete search; no global adjusted p-value or independent confirmation exists. The483protected games remain closed.
2. **Joint history feasibility.** Removing never-reviewed rows does not establish overlap in all recorded histories. The prior-review-target RR ratio0.764 is a descriptive sensitivity, not an identified resource intervention. Bank one is entangled with prior failed-review feedback; no current analysis separates scarcity, confidence or learning.
3. **Variance assumptions.** The original width explanation is corrected, and analytic/two-way resampling agree approximately. Crossed product resampling can be conservative, not universally invalid; two-way sandwich also needs sufficient clusters and limited dependence beyond game/team. Thirty teams, crossing players/catchers, rare cells, fixed support and nonlinear smoothing bias remain. No finite-sample coverage guarantee or automatic superiority of the narrower interval is established.
4. **Eligibility.** The240identified calls have adequate identity evidence for a sensitivity and match official exclusion guidance. Current primary-position metadata and a speed screen are not a full historical roster census; screen recall above75mph and pitch-level outages are unknown. The historical primary cohort remains a transparent proxy rather than silently relabeled as certified eligibility.
5. **Adjusted magnitudes.** The21%/40% and similar~1pp statements depend on the model/target. Raw batting's positive point association is uncertain, and raw absolute role differences differ materially from adjusted ones. Correlated adjustments prevent a unique causal decomposition.
6. **Bayesian and strategic limits.** Same outcomes and overlapping models do not add independent evidence. Gaussian completion is approximate. No forgone-request correctness, optimal strategy, perception, intent, run/win benefit or leverage mechanism is identified.
7. **Literature coverage.** Direct primary sections support the narrow comparison, but the search is not exhaustive. The standalone2026rulebook did not locate ABS text; the official explanatory dashboard supplies the position-player prohibition. Do not invent a rule citation or first-discovery claim.

## Disputes that should remain visible to the TA

- Claude's blanket “invalid/double-counted bootstrap” diagnosis is stronger than the mathematics supports. Its variance-procedure criticism is accepted; fixed/estimated-target derivatives, product-weight covariance and simulations show the precise extra intersection contribution and when conservatism is large.
- A Monte Carlo plus-one floor is not a deterministic p-value upper bound. The corrected package distinguishes the finite statistic from a95%conditional-tail bound.
- The reported feasible-support~0.766 is a marginal RR ratio from another fitted model, and the prior-review screen is not sufficient for full feasibility. Our comparable target sensitivity is{ci(row(review,'RR_ratio'))}.
- H1 was an explicitly designated primary empirical test; H2 was also a planned alternative primary. The history is exploratory and selected, but does not demonstrate that H2 was invented after H1 failed or establish the user's sole motive.

These are qualifications, not reasons to run another broad search. The corrected narrow association project is ready for TA review; stronger confirmation or eligibility claims remain unsupported.
''')
 write('FINAL_ASSESSMENT.md',f'''# Final assessment — corrected evidence categories

{HEADER}
## Recommendation: CONDITIONAL GO

Ready for TA scientific review and a narrowly framed exploratory project, subject to carrying the qualifications into any later presentation. No poster or slides are created or authorized by this assessment.

1. **Directly observed:** batting4.409%→4.557% (positive uncertain association), fielding2.549%→1.999%; raw OR ratio0.753 [0.654,0.867], raw RR ratio0.759 [0.662,0.869].
2. **Model-adjusted:** conditional OR ratio0.643 [0.523,0.792]; role-target RRs0.788/0.597. The21%/40% and~1pp magnitudes require adjustment; inning composition accounts for most of the batting reversal in the fixed ladder/decomposition.
3. **Statistically supported within stated working models:** raw and adjusted relative contrasts below1, all seven ladder steps, stable historical sensitivities/deletions. None is post-selection-valid independent confirmation. Historical empirical H1 did not reject (p0.144291, Holm0.865748).
4. **Sensitive to method:** empirical0.823 with the historical nonsignificant crossed envelope versus post-audit two-way interval{ci(two)}. The latter is a sensitivity, not retrospectively successful H1. Bayesian0.622 re-summarizes the same data/regression family. No independent evidence is counted.
5. **Cannot conclude:** causal scarcity/conservation, intent, optimality, perceptual skill, equal absolute changes, a larger absolute adjusted fielding drop, a validated contextual mechanism or complete legal eligibility.

## Remaining assessment questions

- **Strongest finding:** relative role contrast exists raw and under the fixed adjusted models; within-role magnitude is less stable.
- **Does it survive methods?** Directional same-data consistency, with differing inferential strength and historical H1 failure. It is not universally confirmed.
- **Why the old smoother was wider:** product-weight intersection contribution, not a demonstrated large team effect. Kernel/adjustment/target differences still affect point estimates.
- **Robustness:** all disclosed checks retain direction, including240-call identified exclusion0.640. Feasibility, bias and unmeasured confounding remain.
- **Absolute meaning:** adjusted~10–11fewer requests per1,000standardized calls describes frequency only. Similar adjusted absolute point changes do not prove equivalence or strategic importance; raw signs differ.
- **Contextual extensions:** no convincing additional evidence; retain both inconclusive results.
- **Most interesting result:** the relative contrast is more stable than within-role sign/absolute descriptions, and the apparent method disagreement depends strongly on variance choice.
- **Contribution:** explicit role×inventory comparison and transparent composition/scale/method sensitivity beyond the inspected literature, without claiming first conservation discovery.
- **TA priorities:** selection/H1 status; distinct role populations; history extrapolation; variance assumptions; whether the narrow comparison is worthwhile and practically meaningful.
- **Best figures:**1raw/adjusted;4adjustment ladder;3method/H1 comparison;6uncertainty procedure. Figures2and5support scale and robustness; geometry is optionalS2.
- **Ready for later assembly?** The corrected research materials are reviewable. Any later assembly should retain all five evidence categories above and the unresolved-issues link; stronger wording requires further justification and separately authorized independent evidence.
''')
 write('START_HERE.md',f'''# ChallengeSides — audit-corrected research release

{HEADER}
**CONDITIONAL GO for TA review.** Read the raw batting reversal, historical nonsignificant empirical H1, and uncertainty-method correction before using any figure. The selected topic remains **Defensive vs. Batting ABS Challenge Conservation**. All483protected outcomes remain closed; no poster/slides were created.

## Review order

1. [TA_REVIEW.md](TA_REVIEW.md), then [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md).
2. Main Figures1,4,3,6 in [figures/](figures/) and [FIGURE_GUIDE.md](FIGURE_GUIDE.md).
3. [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md), [CORRECTION_LOG.md](CORRECTION_LOG.md), [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md).
4. [RESEARCH_REPORT.md](RESEARCH_REPORT.md), [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md), [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md), [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md), [FINAL_ASSESSMENT.md](FINAL_ASSESSMENT.md).

## Versions and files

The root is the corrected release. The100-file original is preserved, not overwritten without recovery, in [releases/pre_audit_corrections_2026-12-08.zip](releases/pre_audit_corrections_2026-12-08.zip), with hashes in `verification/pre_corrections_manifest.json`. Original primary estimates and historical tests remain in their numerical tables. Added correction tables have explicit raw/adjustment/variance/history/identity names. Six main figures have300dpiPNG/SVGcompanions; two supplements preserve all inconclusive contextual summaries and corrected descriptive geometry. Machine-readable plotted values: `tables/corrected_figure_plot_values.csv`.

No large dataset was copied. Code/data imports depend on the existing STC220folders identified in the methods; this folder is a review hub, not a self-contained raw-data distribution. `IndependentAudit/` is read-only evidence; its source records/scripts are unchanged.

## Reproduce the audit corrections

From `~/Documents/Classes/STC220`, using the existing environment:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/corrections.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/correction_variance.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/reports.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/figures.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/verify.py
```

The correction plan was frozen separately before the new fits: [sources/corrections_analysis_plan.md](sources/corrections_analysis_plan.md). `corrections.py --finish-only` resumes an already completed immutable-input ladder, not selected statistical results. Full historical analysis scripts remain in `code/` and the pre-correction archive; regenerating old tables must not be confused with new confirmation. Identity evidence is saved from the official MLB people API, so numerical reproduction needs no new outcome download or protected query. Environment versions are in the existing `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/environment.json`.

Verification: [verification/README.md](verification/README.md), [verification/final_checks.json](verification/final_checks.json). Passing numerical/rendering/preservation checks does not resolve confounding, incomplete eligibility, cluster assumptions, selection or full-history positivity.
''')
 print('Corrected reports, response register, change log and unresolved issues written.',flush=True)
if __name__=='__main__':main()
