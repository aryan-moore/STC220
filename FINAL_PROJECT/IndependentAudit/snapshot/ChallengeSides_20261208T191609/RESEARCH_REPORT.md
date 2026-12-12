# ChallengeSides: Defensive versus Batting ABS Challenge Conservation

Technical research report for review · December 8, 2026 · **CONDITIONAL GO**

## A. Research question and motivation

Do MLB teams' request associations with one versus two remaining ABS challenges differ between batting and fielding? Both sides use the same team's bank. A successful review preserves inventory, and an unsuccessful one consumes a unit. “Conservation” here is a descriptive label for adjusted request behavior; intent and causal scarcity effects are not observed.

The selected topic is fixed. Existing research already examines geometry, remaining inventory and shared future review value. The present contribution is a direct relative/absolute comparison with transparent standardization, dependence and support auditing. This is exploratory reanalysis of previously studied games, not independent replication. No poster, slides, layout or final submitted course prose were produced.

## B. Data

The unit is an adverse original called pitch in the existing 2026 regulation exploration cohort. Batting opportunities are called strikes; fielding opportunities are called balls. Initial calls are recovered from the review ledger where post-review pitch descriptions changed. Outcome is an actual request by the eligible side; fielding includes 3,006 catcher and 97 pitcher initiations. Unchallenged pitches have no official ABS verdict.

| role | own_inventory | opportunities | requests | games | official_overturns |
|---|---|---|---|---|---|
| Batter | 1 | 16567 | 755 | 1151 | 352 |
| Batter | 2 | 41936 | 1849 | 1339 | 942 |
| Defense | 1 | 37321 | 746 | 1175 | 435 |
| Defense | 2 | 92465 | 2357 | 1339 | 1364 |

There are 30 teams, 110 catchers and 812 pitchers with repeated observations. Dates run March 26–September 27. The source is cached authorized MLB/Statcast-style pitch and review records from earlier validated project extracts; no new database query or outcome download was used. All 483 reserved games remain excluded. Independent replay of a separate authorized review ledger matched all 390,457 parent regulation event rows, role/call assignments, request indicators and both pre-pitch banks. Strict history and rounded-geometry recalculations also matched.

The target is an **audited tracked-call eligibility proxy**, not a fully authenticated legal-opportunity census. The original same-game fielding-position proxy can miss nonpitcher appearances; a separate low-speed proxy flags 320 analytical calls/2 requests. Its exclusion barely affects the primary estimate. Technical outages and exceptional rules are not independently certified for every abstention. One legal review with missing location/zone geometry is excluded from modeling. Zero-bank and extra-inning calls are outside the target; regulation calls from games later entering extras remain eligible for this study. There are three previously documented count-anomaly nonrequests, retained in reproduction and excluded in a sensitivity check.

Geometry is physical distance to the rectangle expanded by a 1.45-inch ball radius, including rounded corners. Margin M is positive toward an overturn for each role. Mirrored horizontal and normalized vertical coordinates remain jointly attached to each actual pitch. Their reconstruction is not official ground truth on unreviewed pitches.

## C. Methods and assumptions

### Primary adjusted regression and estimands

For one-remaining indicator L and fielding indicator D:

`logit P(request)=alpha_role + f_role(geometry, context, history) + beta*L + gamma*L*D`.

The primary effect is `exp(gamma)`, the **conditional fielding/batting inventory odds-ratio ratio**. `f_role` uses fixed cubic bases for signed margin, horizontal/vertical coordinates, x*z and edge, and role-specific count, inning, outs, bases, clipped score, team, handedness, home status, season time, opponent bank, and strictly prior success/opportunity histories. Current review outcomes and future history are excluded. Review totals are not simultaneously conditioned on because they and successes mechanically determine bank. Nuisance coefficients receive fixed ridge penalty 1 after training/design standardization; tested inventory terms and intercepts are unpenalized. No tuning by significance occurs.

For a stated role target with weights w, compute `p_r(l)=sum_i w_ri * logistic(eta_i with L=l)`. Then `RD_r=p_r(1)-p_r(0)`, `RR_r=p_r(1)/p_r(0)`, `Delta_RD=RD_D-RD_B`, and `Q=RR_D/RR_B`. These are companion marginal estimands, not synonyms for `exp(gamma)`. Odds-ratio noncollapsibility and covariate mixtures can change conditional and marginal effects even without a model contradiction.

The main probability target is each role's fixed empirical covariate distribution, containing both inventories. Batting and fielding calls are inherently different; a pitch is not recoded into an incompatible role. A second target retains the old empirical common mask within each role. A third aligns count, three score bands, inning and oriented-margin grid weights across roles while preserving each role's finer actual geometry/participant mixtures. It is not exact pitch matching.

### Bayesian hierarchy and its probability completion

The earlier Bayesian analysis models 30 team log-OR contrasts `b ~ N(theta,S)`, `theta_j ~ N(mu,tau^2)`, `mu ~ N(0,1)`, `tau ~ HalfNormal(.5)`, with full first-stage game covariance. It estimates team-mean conditional contrast uncertainty and partial pooling, not a full pitch-level Bernoulli posterior. Tighter/wider priors were previously checked and retain the direction.

Its mean contrast alone does not determine four probabilities. The explicit completion uses joint first-stage coefficient Gaussian covariance V and contrast matrix G. Conditional on a hierarchy draw theta:

`A=V G (G' V G)^(-1)`

`beta_draw | theta ~ N(beta_hat + A(theta-G' beta_hat), V-A(G' V G)A')`.

Flat priors are assigned to the orthogonal coefficient directions. This produces coherent 1,200 joint draws whose team contrasts match the saved hierarchy to numerical tolerance, and propagates the associated approximate nuisance covariance into standardized probabilities. It remains a **normal-likelihood completion**, not exact trial-level Bayesian inference. Nonlinear probabilities/effects are calculated per draw before summarizing; differences/ratios of displayed posterior medians need not equal median differences/ratios.

### Empirical smoothing and wild-score inference

Empirical requests/opportunities are smoothed using fixed 1-inch margin and 1.5-inning neighborhoods, exact count/score strata and an all-four-group opportunity-only common mask (effective N≥30 and effective game N≥10). The fixed shared grid target is identical to the adjusted-model probability target. It omits finer outcome-model adjustments and relies on local smoothness. Game and crossed game/team resampling estimate uncertainty; the larger working envelope is retained. Historical smoothing also resampled target weights; its original interval is retained separately.

The wild-score test fits a restricted role-interaction null, removes nuisance-score dependence through the information projection and perturbs game scores with 3,999 fixed-seed Rademacher signs. Inventory labels are not exchangeable and are not shuffled. This is a conditional model-based asymptotic test, not random assignment inference. Its game result is checked against repeated-unit working inference.

### Dependence, robustness and testing history

Working intervals use game and two-way game/team, game/catcher and game/pitcher sandwich candidates, retaining the largest scalar variance with t29; additional batter/participant checks are documented. These are sensitivity procedures, not guaranteed finite-sample coverage. Primary probability intervals condition on fixed target weights; a separate empirical-target-variation sensitivity is saved. Bayesian and empirical uncertainty have their own conditioning assumptions. Penalty, smoothing bias, model selection and historical exploration are not eliminated by these intervals.

The frozen specification lists ten fixed model/data sensitivities, all 30 team deletions, all-game/player first-order influence and selected exact game/catcher deletions. Two exploratory extensions test progression and three broad margin regions. They have a separate two-test Holm family. The original five- and later seven-test Holm families are independently recalculated and remain historical families; neither accounts for the project's hundreds of explored questions. No new ML algorithm is introduced.

## D. Main statistical results

The primary conditional OR ratio is **0.643458 [0.522724,0.792078]**. Conditional inventory ORs are about 0.722 batting and 0.465 fielding. The independently reproduced wild-score statistic is 24.793111, p=0.00025 at its Monte Carlo resolution floor. Historical seven-test Holm p=0.00175; the corresponding original five-test result was 0.000807.

|Quantity|Estimate [95% working interval]|
|---|---|
|Batting, two remaining (%)|4.787 [4.533, 5.040]|
|Batting, one remaining (%)|3.770 [3.487, 4.053]|
|Fielding, two remaining (%)|2.756 [2.640, 2.872]|
|Fielding, one remaining (%)|1.645 [1.503, 1.786]|
|Batting change (pp)|-1.017 [-1.404, -0.630]|
|Fielding change (pp)|-1.112 [-1.301, -0.922]|
|Batting RR, one/two|0.788 [0.716, 0.866]|
|Fielding RR, one/two|0.597 [0.541, 0.658]|
|Fielding-minus-batting absolute change (pp)|-0.095 [-0.543, 0.354]|
|Fielding/batting marginal RR ratio|0.758 [0.655, 0.876]|

The relative decreases are approximately 21.2% batting and 40.3% fielding. Absolute changes are about one point in both roles; a larger absolute fielding decline is not established. Approximately 10–11 fewer requests per 1,000 standardized opportunities may matter descriptively, but it does not demonstrate a coaching benefit, better judgment, or run/win value. Raw batting request rate is slightly higher at one remaining; the headline decrease is specifically adjusted for measured opportunity context.

**Figure 1** shows the four adjusted probabilities and their intervals. **Figure 2** separates the percentage-point and percent changes so the relative difference cannot be mistaken for an absolute one.

![Four adjusted probabilities](figures/01_challenge_probabilities.png)

![Absolute and relative changes](figures/02_absolute_relative_scales.png)

## E. Resolving the methodological discrepancy

| method | bat_two_percent | bat_one_percent | def_two_percent | def_one_percent | RD_difference_pp | risk_ratio_ratio |
|---|---|---|---|---|---|---|
| Regression_full_role | 4.79 [4.53,5.04] | 3.77 [3.49,4.05] | 2.76 [2.64,2.87] | 1.64 [1.50,1.79] | -0.09 [-0.54,0.35] | 0.758 [0.655,0.876] |
| Regression_common_mask_role | 3.64 [3.42,3.87] | 2.79 [2.56,3.03] | 3.58 [3.39,3.76] | 2.01 [1.81,2.20] | -0.72 [-1.17,-0.27] | 0.732 [0.622,0.861] |
| Regression_shared_grid | 3.28 [3.08,3.48] | 2.52 [2.31,2.73] | 3.73 [3.53,3.93] | 2.08 [1.87,2.29] | -0.88 [-1.32,-0.45] | 0.727 [0.618,0.856] |
| Bayesian_completion_full_role | 4.85 [4.64,5.06] | 3.91 [3.64,4.17] | 2.78 [2.69,2.88] | 1.66 [1.56,1.78] | -0.17 [-0.57,0.24] | 0.742 [0.654,0.841] |
| Bayesian_completion_shared_grid | 3.34 [3.16,3.50] | 2.63 [2.42,2.84] | 3.77 [3.63,3.92] | 2.11 [1.96,2.29] | -0.95 [-1.33,-0.57] | 0.711 [0.617,0.818] |
| Empirical_shared_fixed | 3.24 [2.89,3.59] | 2.62 [2.19,3.06] | 3.57 [3.19,3.95] | 2.38 [1.93,2.83] | -0.57 [-1.29,0.14] | 0.823 [0.635,1.067] |

The important sequence is numerical, not a claim that every step is the same estimand:

- Primary conditional OR ratio: 0.643.
- Same model, full-role standardized **marginal OR ratio: 0.757**.
- Same probabilities, **marginal RR ratio: 0.758**.
- Same model, common-mask role distributions: RR ratio 0.732.
- Same model, shared grid: RR ratio 0.727.
- Bayesian probability completion, shared grid: RR ratio 0.711.
- Empirical smoothing, same shared fixed grid: RR ratio 0.823.

Thus most of the conditional-to-probability numerical movement happens on marginalization/mixing; changing marginal OR to marginal RR adds little at these rare probabilities. Target restriction alone does not explain the smoother's attenuation toward one: it strengthens the adjusted probability contrast. Finer covariate adjustment, local functional form, pooling and sampling uncertainty also differ. Partial pooling shifts the completed shared-grid point only modestly compared with the broad empirical uncertainty.

All methods point toward a stronger relative fielding association, with overlapping intervals on the common marginal scale. The smoother's interval includes one after repeated-team uncertainty. That is a limitation on breadth/precision, not evidence of a reversal or proof that the model effect is false. Nor does agreement prove that every shared modeling assumption is correct. Bayesian credible intervals are not frequentist confidence guarantees.

**Figure 3** compares marginal RR ratios only, with fixed targets and explicit Bayesian-completion labels. It does not plot the historical 0.622 OR ratio as if it were a risk ratio.

![Comparable marginal method effects](figures/03_method_reconciliation.png)

## F. Geometry and two contextual extensions

The empirical curves in **Figure 4** show how requests rise across challenger-oriented geometry, with pointwise game/team uncertainty and supported comparison regions. Positive M is reconstructed overturn-favoring geometry, not a verified ABS outcome for an unreviewed pitch. Sparse regions and local uncertainty prohibit precise perceptual thresholds or optimization rules.

| extension | df | estimate | low | high | p | holm_p |
|---|---|---|---|---|---|---|
| A progression | 1 | 0.100426 | -0.274267 | 0.475119 | 0.587772 | 1 |
| B distance regions | 2 |  |  |  | 0.752099 | 1 |

The progression coefficient is +0.100 [−0.274,+0.475], with p=0.588. The joint boundary-region extension has p=0.752. Both Holm-adjust to 1. There is no credible new early/late or boundary-specific explanation. Supplement S1 shows all specified regional probability summaries. Marginal risk ratios and absolute gaps may vary by region solely because baseline probabilities differ; that does not override the null interaction results. No new secondary mechanism is selected for the main figures.

![Geometry and uncertainty](figures/04_geometry_curves.png)

## G. Robustness, support, influence and limitations

All ten fixed specifications retain conditional OR ratios below one, with point estimates 0.637–0.674. Categorical month, quadratic season time, coarse score, histories, participant intercepts, common-mask refitting and the two data-audit exclusions are all displayed in **Figure 5**. Some specifications condition on different information or targets; this is sensitivity evidence, not ten independent replications. All team deletion estimates are 0.624–0.666; exact influential game and catcher deletions retain direction. These checks do not establish invariance to unmeasured confounding.

The shared target retains 117,671 calls and 3,755 requests (~62.5% and ~65.8%), and disproportionately loses favorable-margin request information. It cannot represent every opportunity in the original cohort. **Figure 6** pairs opportunity/event retention with the uncertainty increase from repeated teams. Fine geometry, team, catcher, batter and history distributions are not identical across roles even under shared grid weights.

Bank one is endogenous to a previous failure. Unobserved confidence, umpire differences, coaching, participants and game dynamics remain possible explanations. Conditioning on geometry answers a within-measured-opportunity question, not the total effect of any resource policy. Eligibility is proxied; missing location removes a known review; extra innings and bank replenishment are outside the target. The source measurement and historical hypothesis-selection problems are not solved by successful software checks.

Forecasting audit confirms training-only preprocessing and June/July tuning before the August test, but those later games were already explored scientifically. The calendar representation change improves saved log loss from 0.061209 to 0.059833; it changes a model's extrapolation behavior and is not a nonlinear-learner improvement. No prediction-based operational claim is needed for this project.

![Complete robustness and influence](figures/05_robustness_influence.png)

![Support and dependence](figures/06_support_dependence.png)

## H. Existing research

[Lee et al., Section 6](https://arxiv.org/html/2609.25525v1#S6) already examine role-specific geometry and inventory-associated challenge use. [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452v1) already model shared future review value with separate role calibration. [Official Baseball Savant definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) distinguish legal opportunities, selected overturn performance and value. These sources motivate the comparison without identifying our causal mechanism. The full source-specific questions, samples, methods, limits and contribution audit are in [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md).

## I. Scientific contribution

The contribution is an explicit, uncertainty-aware cross-role comparison that reconciles conditional versus marginal effects, relative versus absolute scales, target composition, partial pooling, and event retention. It supports a model-adjusted relative fielding association while showing why empirical support gives less precision and why similar absolute decreases are compatible with different relative reductions. This is a methodological refinement on explored data, not first discovery of ABS conservation, a new Bayesian technique, independent replication, or evidence for a particular strategic mechanism.

## J. Conclusions and review recommendation

**Narrowest supported conclusion:** In this audited tracked-call proxy cohort, adjusted models associate the last remaining challenge with a stronger relative reduction in fielding requests than batting requests. Absolute declines are similar. Empirical smoothing agrees directionally but leaves the magnitude and generality less certain.

**CONDITIONAL GO for TA review.** Six standalone main figures and one transparent exploratory supplement are supplied; they have not been assembled into a poster. The TA should evaluate the role-specific opportunity comparison, eligibility qualification, conditional/marginal estimands and working inference. If the TA requires certified legal eligibility or a different dependence model, those are concrete remaining requirements before a stronger public claim. No figure or p-value licenses causal wording, an optimal conservation rule, a player-skill inference or a run-value recommendation.

Reproduction and exact numerical source tables are linked in [START_HERE.md](START_HERE.md). [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md) documents unfavorable checks and unresolved assumptions. [FINAL_ASSESSMENT.md](FINAL_ASSESSMENT.md) answers all thirteen requested assessment questions.
