# ChallengeSides: statistical methods and how to defend them

Consolidated December 8, 2026. This report describes completed analyses. Consolidation fitted no models, opened no raw pitch database, and changed neither the corrected research package nor its frozen validation. The reserved test and its independent review are complete.

The question is whether the association between having one rather than two ABS challenges and requesting a review differs between batting and fielding. Our strongest validated result concerns a **conditional ratio of odds ratios**. It is an observational association. The probability summaries, smoother, and Bayesian analysis answer related but different questions.

## 1. The analysis map and the three populations

An observation is an adverse original human called pitch on which the challenging side has a recorded positive challenge bank. The response is whether that side requested an ABS review. We study requests, including unsuccessful ones; overturning a call is a different outcome.

| Analysis population | Games | Opportunities | Requests | Purpose |
|---|---:|---:|---:|---|
| Historical corrected development | 1,339 | 188,289 | 5,707 | Original corrected estimates, probability summaries, and most sensitivities |
| Matched development comparator | Same 1,339 | 188,046 | 5,707 | Pre-freeze cleanup and the same inference convention as validation |
| Reserved validation | 483 | 67,743 | 2,099 | One frozen primary regression test |

The two development rows overlap almost completely. They must never be added together. The holdout was fitted separately; no pooled development-plus-holdout primary estimate is reported. All three populations contain 30 teams. The original split also had 603 training games; those are not a third validation sample for this project.

The historical data cover March 26–September 27, 2026. Development outcomes were reused in several explorations. The reserved games were excluded from the targeted development fits after splitting, but had appeared in earlier aggregate/full-season summaries. Validation therefore adds a separated, prespecified regression test within the same season, with an imperfect historical information barrier.

The four requested numerical files are in [DATA](DATA/DATA_DICTIONARY.md). They identify sample, scale, interval type, and original source for each result.

## 2. Constructing opportunities and reconstructing inventory

### What entered the denominator

A batting opportunity is an original called strike; a fielding opportunity is an original called ball. The idea is that only an adverse call gives that side a reason to seek a reversal. A nonrequest remains in the denominator. Historical fielding requests include 3,006 catcher and 97 pitcher requests, for 3,103 in total. There are 2,604 batting requests.

The retained proxy uses regulation innings 1–9, ordinary stored descriptions ball, blocked ball, or called strike, a recovered original ball/strike call, a non-pitchout pitch type, usable location and strike-zone bounds, and own inventory 1 or 2. Swings, automatic calls, extras, and exhausted-bank observations are outside the analysis. A zero-bank call is not treated as a voluntary decision to abstain. Missing essential geometry is excluded rather than imputed into eligibility.

Reviewed pitches require special handling: the post-review Statcast description can reflect the corrected call. The pipeline restores the original human call using the review ledger before assigning a role. Otherwise a successful challenge could move its own opportunity into the wrong denominator.

This is a measurable **opportunity proxy**, not proof that every retained pitch was legally challengeable. Technical outages and exhaustive historical roster eligibility are not fully observed.

### The bank is measured before the decision

Reviews are ordered by game, plate appearance, and pitch. Each team begins regulation with two challenges. Both roles use that team's bank. A successful review retains the bank; an unsuccessful review reduces it after that pitch:

$$B_{\mathrm{after}}=B_{\mathrm{before}}-1\{\text{unsuccessful review}\}.$$

Thus the review that consumes the second challenge is still a two-remaining observation. Bank one means exactly one previous failed review during regulation, with any number of retained successes. It does not mean that the immediately preceding review failed. Extra-inning replenishment is avoided by excluding extras.

Prior own/opponent successes use strictly earlier review keys, including reviews outside geometry eligibility. Prior opportunities and the opportunity gap since the last review use the historical eligible adverse-call sequence for that team across roles. The gap is −1 before any own review; the inherited log transformation clips negatives to zero. This coding preserves the existing model but loses some distinction between no prior review and a zero gap. Review totals are omitted from the regression because, together with successes, they mechanically encode remaining inventory.

Chronological reconstruction prevents the current review outcome from leaking into its own predictors. Duplicate keys, impossible banks, unresolved reviews, and sequence inconsistencies were checked. Independent raw-data rebuilds verified development labels and the complete holdout cohort; the holdout rebuild found zero key, role, inventory, request, or history mismatches.

**Code and checks:** original lineage begins at STC220/Data/MLB.sqlite and cached pitch events in results/pitcher_location_abs/permitted_pitch_events.pkl.gz, then passes through the inventory/discovery caches to EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz. The inherited loader is EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/common.py. IndependentAudit/scripts/01_rebuild_from_raw.py and IndependentAudit/HoldoutReview/scripts/H01_rebuild_holdout.py provide independent reconstructions. The frozen pipeline is ChallengeSides/HoldoutValidation/code/pipeline.py. These paths are relative to the STC220 project root.

## 3. Raw rates: a necessary starting point

For role r and bank b, the observed rate is requests divided by opportunities:

$$\widehat p_{rb}=\frac{\sum_i1\{r_i=r,B_i=b\}Y_i}{n_{rb}}.$$

It describes what happened in the actual mix of pitches in that group. It does not balance inning, count, location, or previous review history.

| Historical group | Requests / opportunities | Rate |
|---|---:|---:|
| Batting, two | 1,849 / 41,936 | 4.4091% |
| Batting, one | 755 / 16,567 | 4.5573% |
| Fielding, two | 2,357 / 92,465 | 2.5491% |
| Fielding, one | 746 / 37,321 | 1.9989% |

The raw batting difference, one minus two, is +0.1482 percentage points, with working 95% interval [−0.2608, +0.5571]. Its risk ratio is 1.0336 [0.9439, 1.1318]. The positive point estimate is uncertain; the raw data do not establish a batting decline. The raw fielding difference is −0.5502 points and its risk ratio is 0.7842 [0.7111, 0.8647].

Raw uncertainty was computed from grouped row influences with the development cluster envelope described below, not from an independent-pitch binomial formula. The raw cross-role odds-ratio ratio is approximately 0.7532 [0.6544, 0.8670]. This relative comparison can be below one even while the batting change itself is positive.

**Outputs:** DATA/summary_statistics.csv and Raw_observed rows in DATA/primary_results.csv, traced to ChallengeSides/tables/cohort_counts.csv, raw_probability_effects.csv, and raw_conditional_effect.csv. Raw calculations and the adjustment diagnostics are in ChallengeSides/code/corrections.py.

## 4. The adjusted logistic regression

### Question and specification

We used logistic regression to compare inventory groups after accounting for recorded context while keeping fitted request probabilities between zero and one. Let L=1 for one challenge remaining and L=0 for two; let D=1 for fielding and D=0 for batting:

$$\operatorname{logit}(p_i)=\alpha_{r_i}+f_{r_i}(X_i)+\beta L_i+\gamma L_iD_i.$$

The logit is log[p/(1−p)], the logarithm of the odds. The nuisance function f is fully role-specific: batting and fielding have separate geometry and context coefficients. The exposure terms are a batting inventory coefficient and an additional fielding inventory coefficient.

Consequently:

$$OR_B=e^\beta,\quad OR_D=e^{\beta+\gamma},\quad R_{OR}=OR_D/OR_B=e^\gamma.$$

A ratio below one means the one-versus-two inventory odds association is more downward on defense than at bat, conditional on the model. It does not mean a corresponding percent reduction in request probability.

### Variables and transformations

| Component | Actual treatment |
|---|---|
| Geometry | Reconstructed signed distance to a 17-inch rectangular zone with rounded ball-contact boundary; subtract 1.45-inch ball radius; orient margin toward the challenging side |
| Margin M | Cubic B-spline, knots −3, −1, 0, 1, 3 inches; clip to [−12, 12] |
| Horizontal x | Mirror by batter stance; cubic spline knots −1, 0, 1; clip to [−2.5, 2.5] |
| Vertical z | (plate_z − bottom)/(top − bottom); cubic spline knots 0, 0.5, 1; clip to [−0.75, 1.75] |
| Further geometry | Clipped x×z product; nearest-edge category: corner, inside, outside, above, below |
| Categorical context | Count, inning, outs, occupied-base bitmask, team, batter stance, pitcher hand |
| Numeric context | Home indicator, own score difference clipped to ±5, days since March 25 divided by 100 |
| Opponent inventory | One-remaining and exhausted indicators |
| Strictly prior histories | Own successes, opponent successes, previous opportunities, gap since own review; log[1+max(value,0)] |

Splines represent curved associations through fixed basis functions. Knots and penalties were not selected to maximize the inventory result. One-hot categorical coding uses a reference category. Numeric missingness uses the inherited median/indicator design where applicable; core eligibility and essential holdout model fields must pass explicit completeness gates. Constant columns are removed. The full primary design has 190 retained columns.

### Fitting and penalty

The fitted coefficients minimize:

$$\sum_i\{\log(1+e^{x_i^\top b})-Y_ix_i^\top b\}+\tfrac12\sum_j\lambda_jb_j^2.$$

The first term is Bernoulli negative log likelihood. The second shrinks selected coefficients to stabilize nuisance adjustment. This is a fixed ridge penalty on the summed loss, not an average-loss penalty tuned by cross-validation.

Nuisance columns are centered and scaled; unpenalized columns retain their original scale. The exact six zero-penalty columns are Batter:intercept, Batter:exhausted, Defense:intercept, Defense:exhausted, last, and role_last. Every other retained coefficient has penalty 1. The opponent-exhausted exception matters: shorthand saying “all nuisance terms penalized” is incomplete. The separate participant-intercept sensitivity uses penalty 10 for those added effects.

Newton updates solve with the penalized Hessian, and a line search checks descent. Fits allow at most 60 iterations and require maximum score gradient below 0.0002. The historical primary gradient was about 5.08×10⁻⁸. Existing checks refitted the same objective with a separate BFGS implementation, independently rebuilt the sandwich calculation, and checked nonlinear derivatives with finite differences. Those checks support numerical correctness; they do not establish that all relevant confounders were measured.

### Result and limitations

Historical adjusted R_OR=0.643458, working 95% CI [0.522724, 0.792078], p=0.000158. Conditional inventory ORs are 0.7221 for batting and 0.4646 for fielding. These are model coefficients rather than marginal probability ratios.

The regression assumes its specified conditional mean approximates the data adequately. Fixed splines, team/context alternatives, convergence checks, different implementations, and eligibility sensitivities examine some weaknesses. They cannot eliminate omitted perceptions of call correctness, confidence, communication, injury, tactical intent, or measurement error. The penalty and model bias are not removed by cluster-robust intervals.

**Code/output:** ChallengeSides/code/core.py and analysis.py; inherited geometry and optimizer in EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/analyze.py and EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/common.py; ChallengeSides/tables/primary_coefficients.csv and conditional_effect.csv; verification/primary_independent_checks.json. Consolidated headline: DATA/primary_results.csv.

## 5. From coefficients to adjusted probabilities

A coach or introductory statistics reader often understands probabilities more easily than odds. We therefore averaged model predictions over a stated covariate distribution:

$$p_r(l)=\sum_i w_{ri}\operatorname{logistic}(\widehat\eta_i\text{ with }L=l).$$

For the full-role target, each observed opportunity of that role receives equal weight. We substitute inventory one or two while retaining its recorded context and then average. This compares the two model predictions under the same within-role mix of contexts. Batting and fielding still use different role-specific populations.

Define RD_r=p_r(1)−p_r(0), RR_r=p_r(1)/p_r(0), Q=RR_D/RR_B, and Δ_RD=RD_D−RD_B. RD is an absolute probability difference; RR is a relative probability comparison.

| Historical full-role adjusted quantity | Estimate | 95% working interval |
|---|---:|---:|
| Batting, two | 4.7867% | 4.5334–5.0400% |
| Batting, one | 3.7697% | 3.4865–4.0529% |
| Fielding, two | 2.7563% | 2.6400–2.8725% |
| Fielding, one | 1.6447% | 1.5033–1.7860% |
| Batting RD | −1.0170 percentage points | −1.4037 to −0.6302 |
| Fielding RD | −1.1116 percentage points | −1.3010 to −0.9222 |
| Batting RR | 0.7875 | 0.7162–0.8659 |
| Fielding RR | 0.5967 | 0.5408–0.6584 |
| Q, ratio of RRs | 0.7577 | 0.6551–0.8763 |
| Δ_RD, fielding minus batting | −0.0946 percentage points | −0.5430 to +0.3538 |

The reductions relative to the two-remaining rate are 21.25% for batting and 40.33% for fielding. Both correspond to roughly 10–11 fewer requests per 1,000 modeled opportunities. The larger proportional defensive decline starts from a smaller baseline. The direct absolute-difference interval includes zero, so we do not establish a greater absolute defensive decline. Nor does that establish equivalence.

Uncertainty propagates coefficient influences through the analytic prediction gradients (the delta method). Positive ratios use log-scale intervals and exponentiation; probabilities and RDs use their direct scales. The main target weights are fixed. A saved empirical-target sensitivity adds uncertainty from the observed target composition.

Other saved targets restrict role distributions to a shared geometry mask or use the same pooled smoothed grid distribution for both roles. Merely changing averaging weights does not refit the primary coefficient. A separate common-mask regression refit is explicitly labeled as a changed fit sample.

**Why 0.643 and 0.758 differ:** the conditional coefficient ratio is 0.643. Averaging fitted probabilities yields a marginal OR ratio of 0.7571 and a marginal RR ratio of 0.7577. Most of that shift comes from averaging across heterogeneous opportunities and the noncollapsibility of logistic odds ratios, rather than the final OR-to-RR conversion. Noncollapsibility means an average-population odds comparison can differ from a within-context coefficient even without new confounding. Estimators sharing the same direction are not thereby formally equivalent.

Substituting inventory does not create an observed or necessarily feasible counterfactual history. These are adjusted associations. **Code/output:** ChallengeSides/code/core.py, functions components and summarize, and analysis.py, function targets; tables/regression_probability_effects.csv, scale_decomposition.csv, and empirical_target_variation_sensitivity.csv.

## 6. Why the batting association reverses after adjustment

This is central to interpretation. One-remaining and two-remaining batting opportunities occur at different points in games. Mean inning is 6.188 with one left and 4.109 with two. A later-inning mixture can have a higher overall request rate even if within-inning comparisons tend to be lower.

The correction used a fixed seven-step ladder. Feature bases, penalties, and step order were fixed before these audit-response fits; no favorable step was selected:

| Stage | Added adjustment | Batting RR | Fielding RR | Conditional R_OR |
|---|---|---:|---:|---:|
| L0 | Raw intercepts | 1.0336 | 0.7842 | 0.7532 |
| L1 | Geometry and edge | 1.0073 | 0.8277 | 0.7685 |
| L2 | Count | 0.9972 | 0.8164 | 0.7549 |
| L3 | Inning | 0.7913 | 0.6171 | 0.6824 |
| L4 | Other game context, team, time | 0.7575 | 0.5845 | 0.6582 |
| L5 | Opponent bank | 0.7568 | 0.5843 | 0.6587 |
| L6 | Prior histories | 0.7875 | 0.5967 | 0.6435 |

The largest batting shift occurs when inning enters. History adjustment later attenuates the modeled batting decline. All seven cross-role OR-ratio intervals remain below one, even though the within-batting conclusion changes.

A separate arithmetic decomposition requires no logistic model. Let w_lj be the share of inventory-l opportunities in inning j and r_lj their observed request rate:

$$p_1-p_2=\sum_j\frac{w_{1j}+w_{2j}}2(r_{1j}-r_{2j})+
\sum_j\frac{r_{1j}+r_{2j}}2(w_{1j}-w_{2j}).$$

The first term summarizes within-inning differences using average inning weights; the second summarizes different inning composition. For batting, in percentage points:

**−1.0812 within innings + 1.2294 composition = +0.1482 raw difference.**

Seven of nine innings have a lower batting rate with one left. Giving both inventory groups the pooled inning distribution yields 4.7657% with two versus 3.6975% with one, RR=0.7759. This simple calculation resembles the full adjustment without claiming to reproduce every part of it. For fielding, the corresponding decomposition is −0.9742 + 0.4240 = −0.5502 points; eight of nine innings have the lower one-remaining rate.

The adjusted batting two-remaining rate, 4.7867%, can exceed both raw rates because it is evaluated in a different pooled context mixture. The inning-only standardized two-remaining rate is already 4.7657%. An adjusted estimate is not constrained to lie between the two raw group averages.

This demonstrates a substantial composition explanation for the reversal. It does not prove that inning caused the behavior, that inning alone explains everything, or that the selected adjustment set is causally optimal. Contributions in a sequential ladder depend on order and correlated predictors.

**Code/output:** ChallengeSides/code/corrections.py; tables/adjustment_ladder_conditional.csv, adjustment_ladder_probability_effects.csv, inning_decomposition.csv, and history_composition.csv. New Figures 1, 2, and 5 illustrate these calculations. DATA/explanatory_details.csv preserves the decomposition.

## 7. Clustered uncertainty: why pitches are not independent

Pitches in the same game share conditions. Teams and participants also recur across games. Treating every pitch as independent would exaggerate the effective information.

For a scalar estimate with gradient g, the regression's row influence is the centered value of:

$$a_i=(x_i^\top H^{-1}g)(Y_i-\widehat p_i),$$

where H includes the fixed ridge penalty. Summing influences within a cluster allows its rows to move together. With C clusters and sums U_c:

$$V_C=\frac{C}{C-1}\sum_cU_c^2.$$

For two crossing cluster types, the working inclusion–exclusion variance is V_game+V_team−V_game,team. Subtracting the intersection avoids counting the same shared cell twice.

The historical development interval takes the **largest scalar variance** among game only, game+team, game+catcher, and game+pitcher, and uses t with 29 degrees of freedom. This is a scalar envelope, not a new jointly dominating covariance matrix. For the primary log OR ratio, SEs were 0.08852, 0.09315, 0.10160, and 0.08742, respectively; game+catcher dominates. Extra batter and actor checks did not exceed that envelope.

For a log contrast θ, a working interval is exp[θ±t₀.₉₇₅,₂₉ SE], and its two-sided p-value tests θ=0. Multiway sandwich methods assume adequate clusters and appropriate dependence structure. Thirty teams and recurring players make asymptotic coverage uncertain. Choosing the largest candidate does not guarantee coverage against every unmodeled dependence, penalty bias, selection, or misspecification.

Frozen validation instead uses the prespecified game-only convention and t(G−1), with the same convention applied to its cleaned development comparator. Its narrower development interval must not be mistaken for new evidence of a larger effect. Section 13 gives the exact rule.

**Code/output:** EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/common.py, functions influence, covariance, covariances, and interval; ChallengeSides/tables/uncertainty_components.csv; frozen code/inference.py. Figure 3 uses frozen inference, whereas the historical panels use the development envelope.

## 8. History support: an unresolved identification problem

Inventory is the result of previous reviews, not an independently assigned resource. About 64.6% of batting bank-two opportunities and 65.0% of fielding bank-two opportunities had never had a review; no bank-one opportunity can have that history. All bank-two regulation histories have no failed review. “No prior review” and “no prior failure” are different statements.

The full-model sensitivity averaging only over rows with a prior review retains 101,078 opportunities and 3,252 requests. It produces Q=0.7637 [0.6635, 0.8790], a **marginal risk-ratio ratio**, not an OR ratio. The independent auditor's nearby 0.766 uses a slightly different model and the same effect scale.

That restriction removes one structural mismatch but is insufficient for complete support. A reviewed, zero-success, bank-one history cannot also be bank two with the same review history. The common geometry mask likewise retains many never-reviewed bank-two observations; geometry overlap is not history overlap.

No new restriction was selected to make this issue disappear. Our adjustments cannot isolate resource scarcity from feedback, confidence, or learning after an unsuccessful challenge. The conditional regression and substituted predictions remain model-based associations.

**Outputs:** ChallengeSides/tables/prior_review_target_effects.csv, prior_review_target_retention.csv, history_composition.csv, grid_history_overlap.csv; ChallengeSides/code/corrections.py. DATA/robustness_results.csv labels the target sensitivity separately from refits.

## 9. Empirical smoothing: a less parametric probability comparison

### Estimator and population

The smoother asks whether the relative inventory comparison persists when request rates are estimated locally in margin and inning, within exact count and three score bands. It imposes a different set of structural assumptions from the full logistic regression, so it is a sensitivity comparison, not a gold standard.

There are four groups ordered batting-two, batting-one, fielding-two, fielding-one. Margin is binned at 0.5 inch from −12 to +6, clipping tails. Fixed Gaussian smoothing has standard deviations 1 inch and 1.5 innings and truncates at approximately 2.5 standard deviations. Counts and score bands are not smoothed together.

If N_kc and Y_kc are opportunity and request counts and K is the smoothing operator:

$$\widehat p_{kc}=(KY_k)_c/(KN_k)_c,\qquad r_k=\sum_cw_c\widehat p_{kc}.$$

We average local rates over the same pooled supported target, then calculate Q=(r_D1/r_D2)/(r_B1/r_B2). The common support mask uses opportunities only: effective N at least 30 and effective games at least 10 in every group. It retains 117,671 target opportunities and 3,755 requests, or 62.5% and 65.8% of historical development. About 86–88% of batting calls but only 51–52% of fielding calls remain. Neighboring calls outside the target can still contribute to its kernel rate estimates.

The shared-target smoother Q is 0.82348. The shared-grid regression probability ratio is 0.72717 [0.61777, 0.85595]. Matching targets and scales narrows the interpretive comparison but does not remove differences in fine adjustment or model assumptions. Agreement in direction or overlapping intervals is not a paired test of estimator agreement.

### Uncertainty dispute and its correction

The original designated empirical H1 was not significant: p=0.144291, seven-test Holm p=0.865748, interval approximately [0.632, 1.073]. It used resampled target weights and a game/crossed uncertainty envelope. It remains the historical H1 result.

The corrected analysis retained the point estimate, bandwidth, and mask and compared variance procedures:

| Fixed-target procedure | SE of log Q | 95% working interval for Q |
|---|---:|---:|
| Game linearization | 0.07231 | 0.7103–0.9547 |
| Team linearization | 0.07910 | 0.7005–0.9681 |
| Two-way inclusion–exclusion | 0.07800 | 0.7021–0.9659 |
| Crossed product bootstrap | 0.13161 | 0.6291–1.0778 |
| Bootstrap component combination | 0.07701 | 0.7035–0.9639 |

The two-way post-audit p is 0.01876; the crossed post-audit p is 0.15081. These are sensitivities, not permission to retrospectively replace H1.

Why the difference? The crossed procedure multiplies independent game multinomial weights A_g by team Poisson(1) weights B_t. For W_gt=A_gB_t:

$$\operatorname{Cov}(W_{gt},W_{hs})=1\{g=h\}-1/G+(1-1/G)1\{t=s\}+1\{g=h,t=s\}.$$

Its first-order variance therefore approximately **adds** the game/team intersection component. Inclusion–exclusion subtracts it. The product procedure contains roughly two additional intersection terms relative to two-way clustering. It can be conservative when intersection noise matters; it is not universally invalid. The earlier explanation that “team clustering widens the interval” was withdrawn. Team-only uncertainty is close to game-only uncertainty here.

Analytic derivatives separate fixed target weights from estimated target weights. With coefficient vector c=(1/r_B2,−1/r_B1,−1/r_D2,1/r_D1), the fixed-target derivatives for log Q are hY_k=c_k K′(w/n_k) and hN_k=−c_k K′(w p_k/n_k). Each row contributes hN plus Y times hY. Estimating pooled target weights adds their direct derivative. Finite-difference checks had errors below 3×10⁻¹². Allowing target weights to vary barely changes the two-way SE (0.07833), so double-counted target estimation is not the explanation.

Completed diagnostics used 1,000 resamples per game, team, intersection, and crossed scheme, under both targets. Their inclusion–exclusion combination agrees with analytic linearization and with the auditor's approximately 0.076 result from 600 resamples. Four linear-score simulation scenarios used the observed 1,339-game, 30-team, 2,678-cell incidence and 6,000 replicates per scenario. With independent cell noise, crossed variance averaged about 2.96 times truth; with strong shared-team variation it was much closer. These diagnose the algebra, not coverage of the full nonlinear estimator.

Remaining assumptions include smoothness across nearby margins/innings, adequate local support, and a chosen dependence structure. Intervals condition on the support mask and do not remove kernel bias or fully account for participant dependence across teams.

**Code/output:** EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/grids.py; ChallengeSides/code/reconciliation.py and correction_variance.py; tables/empirical_probability_effects.csv, smoothing_variance_comparison.csv, smoothing_variance_components.csv, and historical_test_families.csv; verification/smoothing_variance_diagnostics.json. Historical H1 and all 20 saved variance comparisons are retained in DATA/robustness_results.csv. Figure 6 uses the corrected interpretation.

## 10. Bayesian team hierarchy: the same outcomes under partial pooling

The Bayesian analysis asks how the team-specific role/inventory log-odds contrasts vary and what their common mean might be. It supplies partial pooling across noisy team contrasts and a probability distribution conditional on stated priors. It supplies no independent sample.

Stage one fits 60 team×role inventory slopes with overlapping context/geometry adjustment on the same development outcomes. Thirty fielding-minus-batting log-OR contrasts form vector b; their full game-cluster covariance is S. Stage two is:

$$b\mid\theta\sim N(\theta,S),\quad\theta_j\mid\mu,\tau\sim N(\mu,\tau^2),$$
$$\mu\sim N(0,1),\qquad\tau\sim\operatorname{HalfNormal}(0.5).$$

The first normal distribution approximates first-stage sampling error, including covariance among contrasts. The second shrinks team contrasts toward a common log-scale mean; τ describes team heterogeneity. Prior sensitivity checks examine the consequences of changing prior strength.

Computation used an 801-point τ grid from 0 to 2, analytic integration for μ, and 8,000 direct draws. This is quadrature and direct sampling, not MCMC; R-hat is inapplicable. The median of exp(μ) was 0.62193 with approximate 95% credible interval [0.51248, 0.75364]. It is the exponentiated mean log contrast, not an arithmetic mean of team OR ratios. The independent auditor's quadrature gave a nearby value around 0.624.

A credible interval assigns posterior probability under this approximate likelihood and these priors. A frequentist confidence interval describes a repeated-sampling procedure under its assumptions; it is not literally a 95% probability statement about a fixed parameter. Both can be misleading if their underlying model is wrong.

An optional Gaussian completion translated the hierarchy into marginal predictions. For contrast matrix G and first-stage covariance V:

$$A=VG(G^\top VG)^{-1},$$
$$b_{\rm coef}\mid\theta\sim N(\widehat b+A(\theta-G^\top\widehat b),\,V-A(G^\top VG)A^\top).$$

The completion shifts the coefficient vector to match hierarchical contrasts and leaves orthogonal directions approximately flat. With 1,200 draws, the shared-target marginal RR ratio was 0.7110 [0.6168, 0.8185]. This is optional approximate support, not an exact pitch-level posterior; the independent audit did not verify this completion. It cannot be promoted over the frozen endpoint.

**Code/output:** EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/role_models.py; ChallengeSides/code/reconciliation.py; verification/independent_bayesian_headline.json; tables/bayesian_probability_effects.csv; IndependentAudit/scripts/05_bayes_independent.py. Consolidated credible intervals are explicitly labeled in DATA/robustness_results.csv.

## 11. Wild-score testing, Monte Carlo precision, and multiplicity

The regression wild-score test provides a repeated-cluster sensitivity to its interaction test. It fits the restricted null model, projects nuisance scores out, sums and centers efficient scores by game (and separately team), then applies independent Rademacher signs, +1 or −1, to clusters. It does not shuffle inventory labels and does not make the observed inventory assignment random.

There were 3,999 sign draws and zero exceedances at either clustering unit. The plus-one Monte Carlo statistic is:

$$p_{\rm MC}=(K+1)/(B+1)=1/4000=0.00025.$$

That is also the simulation's resolution floor. It is neither zero nor a deterministic upper bound on the underlying conditional tail probability. With zero successes, an independent-draw one-sided 95% binomial upper limit is 1−0.05^(1/3999)=0.00074884. The corresponding sevenfold value is 0.00524188. This bound describes Monte Carlo uncertainty, not validity of the statistical model.

Holm correction orders m p-values and compares each with α/(m−j+1), or reports their monotone adjusted values. It controls familywise error for a specified family with valid input p-values, without requiring independent tests.

Two historical families must remain visible. The original five-investigation family gave a role-interaction working p=0.00016146 and Holm p=0.00080729 under a categorical-month predecessor (OR ratio about 0.64390). The subsequent seven-test exploratory reanalysis designated the empirical H1 and model-based H2 as primary alternatives; H1 did not reject, whereas H2's wild-score p=0.00025 and named-family Holm p=0.00175 did. H2 was not invented after H1 failed, but both followed earlier exploration on the same games.

Neither family correction accounts for the unknown full historical search. Same-data wild scores, Bayesian summaries, and regression robustness are not independent confirmations. Two later contextual extensions—progression/late-close modification and distance modification—were inconclusive (p approximately 0.588 and 0.752; separate two-test Holm values 1). No new hypothesis search was conducted for this consolidation.

**Code/output:** ChallengeSides/code/corrections.py, function wild; EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/role_models.py; tables/wild_score_resolution_audit.csv, historical_test_families.csv, and extension_tests.csv. Historical H1 remains explicitly recorded in DATA/robustness_results.csv.

## 12. Robustness, eligibility, and deletion diagnostics

### Fixed alternative models

The saved specification set varies histories, categorical month versus continuous day, quadratic time, score bands, progression context, common-mask refitting, eligibility, count anomalies, and participant intercepts. Ten historical conditional OR ratios range from 0.6369 to 0.6735, with working intervals below one. The progression-context coefficient is evaluated at inning 5 outside late-close context; it is not an invariant all-game contrast.

This shows stability within a documented model set, not across every plausible model or target. The two role-specific probability changes are more adjustment-sensitive than the cross-role direction. DATA/robustness_results.csv includes all fixed rows, ladder stages, and named target changes rather than selecting the strongest estimate.

### Position-player and count checks

The historical screen excluded a pitcher appearing as a fielder at positions 2–9 anywhere in the same game; it removed 328 calls. An additional screen of appearances with median pitch speed below 75 mph identified 320 retained calls: development evidence and official identity metadata classified 240 as position-player pitching and 80 as genuine-pitcher calls. The genuine-pitcher calls contained two requests. Velocity alone therefore made an imperfect eligibility rule.

The identified-position sensitivity removes only the 240 calls and no requests: n=188,049, R_OR=0.639625704 [0.521416, 0.784635]. The earlier 320-call low-speed screen remains labeled as a screen, not as a certified legal correction.

Three known nonrequest keys in game 824212, plate appearance 43, pitches 5, 7, and 9 have questionable count continuity. Excluding them alone changes 0.643457742 to 0.643457776. The source miscoding explanation is plausible but not certified; no count was silently rewritten and no missing pitch was fabricated.

Before holdout access, the policy was fixed to exclude the same-game fielder proxy plus the 30 development-verified position-player identities at any speed and the three exact keys. The matched development sample is 188,046. The known cleanup does not certify that all remaining calls were legally reviewable.

### Team and participant influence

Each of the 30 teams was removed once and the model refitted using the fixed full-cohort feature basis and penalty. Every team-deletion point estimate remained below one, ranging from 0.6243 to 0.6658. Exact deletions of three influential games ranged from 0.6374 to 0.6513; two catcher deletions ranged from 0.6179 to 0.6662.

These are point diagnostics: no deletion confidence intervals are supplied. They ask whether a single named cluster drives the point estimate; they do not establish simultaneous uncertainty or justify deleting an inconvenient cluster from the primary analysis. The auditor did not independently rerun all 35 deletions or seven of the ten historical robustness specifications.

**Code/output:** ChallengeSides/code/robustness.py and corrections.py; tables/robustness_conditional.csv, verified_position_player_sensitivity.csv, eligibility_identity_evidence.csv, position_player_excluded_records.csv, legitimate_pitcher_screen_records.csv, and cluster_deletion_refits.csv. Figure 4 shows the complete team-deletion set and distinguishes the 240-call exclusion from the 320-call screen.

## 13. Exactly what was frozen and tested in the holdout

The pre-analysis seal was saved at **December 8, 2026, 8:37:38.057540 p.m. EST**, equivalent to 2026-12-09T01:37:38.057540 UTC. Its SHA-256 is:

    ec01d9541905e0de91201cc522223473eb2f247e986ca4488197610460d2771a

Before access, the package saved the full 1,339/603/483 game split, permitted/protected IDs, fixed population and exclusion rules, history definitions, primary estimand, inference method, success criterion, code hashes, and specification-consistency checks. Twelve executable files and eighteen pre-analysis artifacts were hashed. The independent audit places the first reserved query 13 seconds after sealing.

The 190-column design was learned from the cleaned 188,046-row development comparator: categories, reference levels, medians, centering, scales, spline bases, and constant-column mask were serialized. Reserved observations did not refit preprocessing. The fixed transformations and six zero-penalty columns are those in Section 4. Histories were formed before the extra identity/key exclusions, preserving inherited conditioning.

The executable required all 483 games to have source pitches and ABS metadata, no duplicate or inconsistent review records, finite design values and variance, at least 50 contributing games, and at least 100 opportunities and 20 requests in each role/inventory group. An exclusive unlock marker preceded queries; an exclusive fit marker blocked repeat primary optimization. Failure would have been reported without changing exclusions or selecting another model.

Coefficients were fitted to reserved outcomes alone. This is association replication with a frozen model design, not evaluation of unchanged development coefficients as forecasts. Its influence formula used the penalized Hessian and centered row influences; with G=483:

$$V=\frac{G}{G-1}\sum_gU_g^2,\quad CI=\exp(\widehat\gamma\pm t_{0.975,G-1}\sqrt V).$$

The two-sided p-value is 2t-tail(|γ/SE|). **Reproduction required the entire two-sided 95% interval below one.** Magnitude compatibility required that the holdout interval contain the matched development point. That second rule is descriptive; it is not an equality or equivalence test.

| Frozen result | Matched development | Reserved holdout |
|---|---:|---:|
| Opportunities / requests | 188,046 / 5,707 | 67,743 / 2,099 |
| Games | 1,339 | 483 |
| Conditional OR-ratio ratio | 0.639625737 | 0.665698302 |
| 95% game-cluster CI | 0.537613–0.760995 | 0.501669–0.883360 |
| Two-sided p | 5.14204×10⁻⁷ | 0.00490432 |

The holdout log contrast is −0.406918711, SE=0.143974992, df=482; the accepted fit gradient is about 1.08×10⁻⁸. All four cells passed adequacy gates:

| Reserved group | Opportunities | Requests |
|---|---:|---:|
| Batting, two | 14,787 | 672 |
| Batting, one | 5,996 | 277 |
| Fielding, two | 33,173 | 868 |
| Fielding, one | 13,787 | 282 |

The primary criterion was met, and the interval contains 0.639626. Magnitude is compatible under the frozen rule, but the interval permits materially weaker associations. No holdout standardized-probability validation was designated; the development 21% and 40% probability reductions were not independently established by this test. The raw holdout batting rate is again slightly higher with one remaining.

The independent review rebuilt all 67,743 opportunities with no substantive mismatches and reproduced the frozen estimate, interval, and p-value to numerical precision using its own optimizer/Hessian/influence code. Its verdict was **conditional pass**, with no detected retuning, repeated analyst primary test, pooling, or post-result exclusion. Auditor reproduction on these same games is a computational check, not another sample.

A post hoc auditor uncertainty sensitivity kept the point at 0.665698 and applied the development-style multiway/t29 envelope: CI [0.481243, 0.920852], p=0.015757. It remains below one but is wider. It does not replace the frozen primary. A separate natural-spline/unpenalized design gave a similar direction but reported nuisance nonconvergence; that is an implementation sensitivity, not a preferred validation model.

The self-sealed protocol was not externally registered or held by a third party. Repeated teams and players across samples limit independence, and the earlier aggregate exposure remains. The reserve is now consumed. Statements in older preserved reports that it remained closed describe the earlier release state.

**Code/output:** ChallengeSides/HoldoutValidation/pre_analysis/PROTOCOL.md, FREEZE.json, frozen_design.json, specification_consistency.json; code/execute_once.py, pipeline.py, and inference.py; tables/holdout_primary.csv, development_comparator.csv, and role_inventory_counts files; audit/events.jsonl and final_verification.json. IndependentAudit/HoldoutReview contains the completed review and scripts H01/H02. DATA/holdout_results.csv contains the primary results and counts; auditor sensitivities remain separate in DATA/robustness_results.csv.

## 14. What the evidence warrants

Statistical significance asks whether a specified interval/test excludes its null under working assumptions. It does not measure strategic value, establish cause, or account for an unrecorded exploratory search. Practical importance would require consequences such as run or win value; we analyzed request propensity, not those consequences.

The cross-role conditional regression association reproduced in the reserved test, with a magnitude compatible with development under the prespecified descriptive rule. Raw and adjusted development cross-role comparisons point in the same relative direction. The stronger statement that both roles conserve challenges is model-dependent, especially for batting; the claim that defense has a larger absolute probability decline is not established.

The main unresolved issues are history feasibility, latent player beliefs and other confounding, imperfect eligibility/outage measurement, model and uncertainty dependence, exploratory selection, same-season repeated participants, imperfect historical holdout isolation, and imprecise magnitude. The Bayesian completion, all deletion refits, seven of ten historical robustness rows, and shared-grid regression intervals do not all have a complete independent numerical rerun. These limitations remain even after exact holdout reproduction.

For reproduction, the original code and raw/cached data remain in their existing STC220 locations; this folder deliberately omits large databases. [DATA/source_manifest.csv](DATA/source_manifest.csv) records exact source hashes, [DATA/figure_manifest.csv](DATA/figure_manifest.csv) identifies byte-for-byte copied figures, and [DATA/assembly_verification.json](DATA/assembly_verification.json) records table/figure checks and preservation. The consolidation script only reads saved results, converts units, and copies figures. **Do not rerun the one-time holdout executable.** Its markers and audit trail are historical evidence, not instructions to spend the reserve again.
