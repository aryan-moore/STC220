# Defensive vs. Batting ABS Challenge Conservation — corrected technical research report

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

**Recommendation: CONDITIONAL GO.** The project supports a narrowly worded exploratory comparison of relative inventory associations. It does not establish causal conservation, independent confirmation, or adjustment-invariant within-role magnitudes.

## A. Research question and motivation

Do MLB teams' request associations with one versus two remaining ABS challenges differ when batting and fielding? Both roles draw on the same team bank; successes preserve it and failures reduce it. Decisions face different adverse-call populations and information. Our outcome is requesting, not whether an abstention was mistaken, decision skill or optimal strategy. The fixed topic remains; the audit changes its presentation and evidential status.

## B. Data, denominators and exclusions

2026 regulation portions of 1,339 previously explored games, March 26–September 27, 30 teams, 188,289 pitch keys and 5,707 actual requests. Batting has 58,503 opportunities/2,604 requests; fielding 129,786/3,103 (3,006 catcher,97 pitcher initiated). Original calls are recovered from the review ledger where Statcast records the corrected call. A called strike creates a batting opportunity; a called ball a fielding opportunity. Each pitch is in one role, not both.

| role | own_inventory | opportunities | requests | games | official_overturns |
|---|---|---|---|---|---|
| Batter | 1 | 16567 | 755 | 1151 | 352 |
| Batter | 2 | 41936 | 1849 | 1339 | 942 |
| Defense | 1 | 37321 | 746 | 1175 | 435 |
| Defense | 2 | 92465 | 2357 | 1339 | 1364 |

Zero-bank calls, automatic calls, extras and missing geometry are excluded. The 390,457 parent regulation event rows contain 5,708 reviews: 3,094 successes and 2,614 failures. One successful batting review lacks usable geometry and is omitted. Pre-decision replay, role/request labels, prior histories and independent geometry calculations matched; this verifies code/ledger consistency, not all measurement truth. The independent auditor separately rebuilt all analytical labels without mismatch.

The source manifest also lists 603 training games, unused here, and 483 protected games whose outcomes remain unopened. Existing caches and code dependencies stay in place; detailed lineage is in [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md). These corrections read no raw database or new game outcomes.

Eligibility remains a tracked-call proxy. The historical same-game fielder exclusion missed 240 more identified position-player calls, all nonrequests. Removing them is a disclosed external-definition sensitivity (188,049 calls), rather than silently altering the discovered primary cohort. The 320-call low-speed screen also contains 80 legitimate pitcher calls and both flagged requests. Official identity evidence supports that separation. Savant's opportunity exclusions and its MLB rule explanation are distinct sources, both now checked; outages and exhaustive historical roster eligibility remain unresolved.

## C. Models, estimands and assumptions

Primary historical regression:

`logit P(request_i)=alpha_role+f_role(X_i)+beta*L_i+gamma*L_i*D_i`.

L=one versus two remaining, D=fielding. `exp(gamma)` is a conditional inventory OR ratio. Role-specific nuisance terms include fixed cubic reconstructed geometry, x*z/edge, count, inning, score/outs/bases, team/hands/home, continuous season time, opponent bank and strictly prior success/opportunity histories. Fixed ridge 1 on standardized nuisance coefficients stabilizes sparse categories; tested inventory terms/intercepts are unpenalized. No outcome-driven tuning. One fixed seven-step nested ladder measures adjustment dependence; it is not seven confirmations.

For named weights w: `p_r(l)=Σ w_ri logistic(eta_i with L=l)`; RD=p1−p2, RR=p1/p2, between-role RD difference=RD_D−RD_B, RR ratio=RR_D/RR_B. Conditional OR ratios, marginal OR ratios, marginal RRs and percentage-point changes differ. Noncollapsibility and target mixtures prevent treating them as interchangeable. Full-role targets differ by role; the shared count/score/inning/margin target preserves finer role-specific geometry and participants.

The standardization operation changes an inventory label inside the fitted prediction equation; it does not observe anyone under a different resource state. Structural history support is imperfect. We evaluate the auditor's existing prior-review target but do not call it fully feasible; see §G.

Empirical smoother: fixed Gaussian SD1 inch/1.5 innings, exact count/score strata, fixed opportunity-only all-four-group support (effective calls≥30, effective games≥10). Shared target=117,671 observed calls/3,755 requests; excluded neighboring observations may still enter kernel rates. Historical H1 recomputed target weights per resample; ChallengeSides also supplied fixed-target comparisons. The corrected variance comparison retains both targets, same point/bandwidth/mask, and derives row influence before game/team/intersection aggregation. Two-way variance=`V_game+V_team−V_intersection`; original product weights approximately use plus intersection. Exact formulas and 1,000-per-scheme resampling are in the methods/audit.

Regression/raw intervals are working score/delta intervals using the largest specified game/two-way game-team/catcher/pitcher scalar variance and t29. Smoother alternatives have their own assumptions; all are pointwise, not post-selection guarantees. Only30 teams, model bias, kernel bias, incomplete support and unmeasured dependence remain limitations.

Bayesian analysis fits team×role slopes on these same observations, then models 30 contrasts with a normal hierarchy and priors mu~N(0,1),tau~HalfNormal(.5). It is a two-stage approximate regression summary, not independent data or exact pitch-level Bayes. Its optional Gaussian probability completion supplies1,200 coherent coefficient draws with flat orthogonal directions; nonlinear summaries are computed drawwise. Quadrature/direct draws are not MCMC. Wild-score inference fits the restricted null, projects nuisance scores, and applies3,999 game signs; a team sensitivity is reported. Labels are not randomized, and the result is conditional model-based inference.

## D. Main results: what is observed and what is adjusted

| analysis | role | two_percent | one_percent | RD_pp | RR |
|---|---|---|---|---|---|
| Raw observed groups | Batting | 4.409 [4.070, 4.748] | 4.557 [4.147, 4.967] | 0.148 [-0.261, 0.557] | 1.034 [0.944, 1.132] |
| Raw observed groups | Fielding | 2.549 [2.375, 2.723] | 1.999 [1.752, 2.245] | -0.550 [-0.749, -0.351] | 0.784 [0.711, 0.865] |
| Full model, role-specific targets | Batting | 4.787 [4.533, 5.040] | 3.770 [3.487, 4.053] | -1.017 [-1.404, -0.630] | 0.788 [0.716, 0.866] |
| Full model, role-specific targets | Fielding | 2.756 [2.640, 2.872] | 1.645 [1.503, 1.786] | -1.112 [-1.301, -0.922] | 0.597 [0.541, 0.658] |

**Raw batting is slightly higher at one left**, not21% lower; its RR interval includes1. Raw fielding is lower. The relative role contrast nevertheless exists raw: conditional OR ratio=0.753237 [0.654398,0.867003], raw marginal RR ratio=0.759 [0.662, 0.869]. The adjusted conditional OR ratio is **0.643458 [0.522724,0.792078]**.

The adjusted within-role RRs imply21.2%/40.3% relative declines. Their absolute changes −1.017/−1.112 pp are similar as point estimates, with between-role difference -0.095 [-0.543, 0.354]pp. Failure to detect a difference is not proof of equivalence. In raw data the absolute associations are +0.148/−0.550 pp and their difference is -0.698 [-1.154, -0.242]pp. “Similar absolute declines” must always be qualified as a full-model result. No run/win or decision-value gain follows from either scale.

**Figures1–2** display raw and adjusted estimates together, uncertainty and observed denominators, signed effects and direct between-role contrasts.

![Raw versus adjusted probabilities](figures/01_challenge_probabilities.png)

![Signed absolute and relative associations](figures/02_absolute_relative_scales.png)

### Quantifying the sign reversal

| adjustment | bat_RR | def_RR | conditional_OR_ratio |
|---|---|---|---|
| Raw intercepts | 1.034 [0.944, 1.132] | 0.784 [0.711, 0.865] | 0.753 [0.654, 0.867] |
| Geometry + edge | 1.007 [0.919, 1.104] | 0.828 [0.755, 0.907] | 0.769 [0.651, 0.907] |
| Plus count | 0.997 [0.914, 1.087] | 0.816 [0.745, 0.895] | 0.755 [0.635, 0.897] |
| Plus inning | 0.791 [0.724, 0.865] | 0.617 [0.562, 0.678] | 0.682 [0.566, 0.823] |
| Plus game/team/time context | 0.758 [0.691, 0.831] | 0.585 [0.535, 0.639] | 0.658 [0.546, 0.794] |
| Plus opponent bank | 0.757 [0.689, 0.831] | 0.584 [0.535, 0.638] | 0.659 [0.546, 0.795] |
| Plus prior histories (full) | 0.788 [0.716, 0.866] | 0.597 [0.541, 0.658] | 0.643 [0.523, 0.792] |

Batting RR 1.034→1.007 after geometry→0.997 after count→0.791 after inning→0.788 full. Adding inning accounts for most of this fixed-order change; histories partly attenuate it. Every conditional role OR-ratio interval remains below1. The auditor's separate spline/MLE ladder is close, but is not numerically identical to this fixed-ridge ladder.

Bank-one opportunities occur later: batting mean inning6.188 versus 4.109, fielding6.094 versus 4.117. The exact batting decomposition is **−1.081 pp within-inning +1.229 pp composition =+0.148 pp raw**; fielding −0.974+0.424=−0.550 pp. Pooled inning standardization alone gives batting4.766%→3.697%, illustrating why the adjusted two-bank risk can exceed both raw rates: it gives greater weight to later high-rate circumstances than the observed two-bank group. These accounting terms do not establish that the adjusted effect is causal or uniquely valid. Covariates are correlated and ladder attribution depends on order.

**Figure4** is now the adjustment ladder. Descriptive geometry curves move to SupplementS2, with separate labeled y-axes, the shared-target denominator and historical crossed-band caveat.

![Fixed adjustment sequence](figures/04_adjustment_ladder.png)

## E. Historical selection and methodological comparison

This hypothesis was identified in exploration and re-tested on the same games. The subsequent plan designated the empirical smoother as primary frequentist H1; it was not significant (p=0.144291, seven-test Holm=0.865748). The model-based H2 was significant within that named family. H2 was also specified in that plan as an alternative primary test, rather than invented after H1 failed. Neither later Holm correction accounts for the full earlier search or converts these games into confirmation.

The first five-test analysis named this role interaction as test3 and it alone survived that family correction. The subsequent seven-test plan explicitly labeled empirical H1 and model-based alternative H2. Those were reanalyses after earlier results were known. The archive does not quantify every historical look. We cannot infer a valid global post-selection p-value from either Holm family, and cannot infer the user's sole selection motive from the file record. No unused game becomes independent merely because a new method is fitted.

At the shared marginal probability scale, regression RR ratio 0.727 [0.618,0.856], Bayesian completion0.711 [0.617,0.818], empirical0.823. All points have the same direction; this is **same-data directional consistency**, not independent corroboration or proof of equally strong evidence. The regression-to-smoother gap remains after aligning scale/target and can reflect adjustment, functional form and sampling variability. No paired estimator-difference test was performed, so overlapping intervals alone are not a test that the estimates are equal.

Historical H1: interval[0.632,1.073], p=0.144291, Holm=0.865748. It remains nonsignificant. Original ChallengeSides fixed-target envelope:[0.635,1.067]. Post-audit fixed-target two-way analytic interval=0.823 [0.702, 0.966], working p=0.018757; new crossed interval=0.823 [0.629, 1.078]. Estimated-target two-way is[0.702,0.967], similar. These changes diagnose uncertainty assumptions, not successful confirmation or a repaired H1 declaration.

The former claim that repeated teams explain the width is withdrawn. Product weights add an intersection contribution rather than subtract it; fixed-target SEs0.0723 game/0.0791 team/0.0780two-way versus 0.1316crossed show the procedure dominates the widening. Simulations on the observed incidence show conservative product behavior when cell noise dominates, but not universal invalidity. The two-way estimate likewise requires assumptions and sufficient cluster information. Figure3 shows both empirical intervals and original H1 status; Figure6 compares the procedures explicitly.

![Marginal methods and historical H1](figures/03_method_reconciliation.png)

![Support and variance estimators](figures/06_support_dependence.png)

The historical Bayesian exp(mu)=0.622 [0.512,0.754] is a team-average log-contrast summary, not a marginal RR ratio; it is close to a GLS summary of stage 1 and adds no independent outcome information. On the primary model, marginalizing changes conditional OR ratio 0.643 to marginal OR ratio 0.757; marginal RR ratio 0.758 is then very close. This explains one numerical scale difference, **not** the shared-grid regression-versus-smoother interval discrepancy.

Wild-score game statistic 24.793111, zero exceedances in 3,999 sign draws. The plus-one statistic p_MC=0.00025 has resolution0.00025; historical seven-test Holm statistic 0.00175. Neither is a deterministic upper bound on the true sign-tail probability. A one-sided95% binomial MC upper limit is0.000748840 (scaled sevenfold0.005241879), conditional on the fitted score experiment and independent simulation draws. This concerns Monte Carlo error only. Team-score sensitivity also has0/3,999; game/team dependence and the mean model remain assumptions.

## F. Additional analyses and robustness

All ten historical fixed specifications retain conditional OR-ratio direction, estimates0.637–0.674. Complete30-team deletion refits give0.624–0.666; the selected exact game/catcher deletions retain direction. The new identity exclusion gives **0.639626 [0.521416,0.784635]**. Figure5 shows every historical row plus this audit-driven sensitivity. The low-speed screen remains explicitly labeled as including80 genuine-pitcher calls; no primary cluster is discarded.

| extension | df | estimate | low | high | p | holm_p |
|---|---|---|---|---|---|---|
| A progression | 1 | 0.100426 | -0.274267 | 0.475119 | 0.587772 | 1 |
| B distance regions | 2 |  |  |  | 0.752099 | 1 |

Neither game progression nor the two-df distance modification supplies convincing additional evidence. All specified regional summaries remain in S1 with the conditional-test versus marginal-display distinction. No new threshold, phase or subgroup search was run.

![Robustness and influence](figures/05_robustness_influence.png)

## G. Scientific limitations and feasible-history sensitivity

The proposed prior-review target retains101,078 calls/3,252 requests (53.7%/57.0%), with batting31,422 and fielding69,656 calls. Standardizing the full model there gives battingRR=0.793 [0.723, 0.869], fieldingRR=0.605 [0.550, 0.666], RR ratio=0.764 [0.664, 0.879]. The auditor's~0.766 is a **risk-ratio ratio**, not an odds-ratio ratio. The unchanged conditional coefficient is0.643 because only the prediction target changed.

This screen does not fully solve feasibility. ~65% of bank-two rows have no prior review; none of bank-one do. After excluding those, bank-one rows with a review but zero successes still cannot be assigned bank two while holding that recorded history fixed. The old common grid also retains~64% never-reviewed bank-two rows. History overlap and geometric support are separate issues. No new arbitrary filter was introduced to obtain a preferred answer.

Bank one identifies one prior failure; bank two no failures, with possible successful reviews in either. A bank-one team's latest review need not have failed if a later success occurred. The comparison cannot separate remaining resources from failure feedback, learning or confidence. Model standardization is descriptive extrapolation, not observed counterfactual behavior.

Other limits: different call populations/decision-makers; unmeasured perception/context; modeled constant conditional inventory effects; incomplete position-player/outage identification; missing geometry including one request; kernel/support/penalty bias; only 30 teams and potentially crossed participant dependence; substantial prior exploration. Numerical reproducibility does not remove these. The raw comparison avoids model-standardization extrapolation but still has composition/endogeneity and exploratory-inference limitations.

## H. Existing research

[Lee et al., §6](https://arxiv.org/html/2609.25525v1#S6) already compare role-specific rates and modest inventory-related behavior. [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452v1) model role-specific decisions and dynamic inventory value. Neither inspected analysis directly establishes this role×inventory contrast. See the [primary-source literature review](LITERATURE_REVIEW.md); absence in inspected sections is not exhaustive novelty evidence.

## I. Scientific contribution

A direct relative role×inventory association, including its raw-versus-adjusted sensitivity, rather than a new conservation theory. The comparison shows that a raw/adjusted relative contrast can persist while within-role signs and absolute descriptions change. Bayesian extensions and reproducibility checks support interpretation, not independent originality or confirmation.

## J. Decision and defensible conclusion

In these previously explored regulation games, the one-versus-two inventory association is relatively more negative for fielding than batting on the reported raw and adjusted odds/risk-ratio scales. The within-role 21%/40% declines and similar absolute changes are model-adjusted descriptions. They are not directly observed changes, causal scarcity effects, or independently confirmed findings.

**CONDITIONAL GO** for a transparent exploratory project and TA scientific review. Any later presentation must show the raw reversal, historical H1 result, adjustment/history extrapolation and variance-method sensitivity. Conditions remain scientific wording and assumption review, not permission to create a poster. No poster, slides or final submitted course prose were produced.

Full issue responses: [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md). Exact changes: [CORRECTION_LOG.md](CORRECTION_LOG.md). Open disputes: [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md). Reproduction and verification: [START_HERE.md](START_HERE.md).
