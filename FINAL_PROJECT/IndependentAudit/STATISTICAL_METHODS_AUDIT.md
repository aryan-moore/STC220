# STATISTICAL METHODS AUDIT

Scripts: `03_exact_reproduction.py` (Codex's code, imported read-only), `04_independent_regression.py` (my own GLM, sandwich and wild bootstrap), `05_bayes_independent.py`, `06_smoothing_independent.py`, `07_smoother_variance_parity.py`.

## A. Estimands: what each number actually is

| Reported number | Estimand | Population / target | Comparable to? |
|---|---|---|---|
| OR ratio **0.643** [0.523, 0.792] | **Conditional** ratio of within-role one-vs-two odds ratios, exp(γ) in a role-specific ridge logistic model. Constant across all covariate cells *by assumption* | All 188,289 rows; identified mainly from 1,501 bank-1 requests | Only to other conditional OR ratios from similar models |
| Batting −21%, fielding −40% | **Marginal risk ratios** from g-computation: set L=0/1 for every row of a role, average predictions | Each role's own empirical covariate distribution, which differ by role | Not to the OR ratio |
| −1.02 pp, −1.11 pp | Marginal risk differences, same targets | Same | Difference −0.095 pp [−0.54, 0.35], not distinguishable |
| Marginal RR ratio 0.758 [0.655, 0.876] | Ratio of the two marginal RRs | Different targets per role | To 0.727 / 0.711 / 0.823 only approximately (different target) |
| Bayesian **0.622** [0.512, 0.754] | Posterior median of exp(μ), the **mean of 30 team-specific conditional OR ratios** in a normal–normal meta-analysis of stage-1 estimates | Team-level average, not pitch-level | Closest to the OR ratio, but a different weighting (teams vs. information) |
| Empirical **0.823** [0.632, 1.073] | Ratio of kernel-smoothed **marginal RRs**, standardized to a *shared* four-group grid (count×score band×inning×margin) | Shared-support target: 117,671 calls (62.5%), 3,755 requests (65.8%) | To regression shared-grid RR ratio 0.727 and Bayesian completion 0.711 |

Codex's reconciliation table and Figure 3 compare only marginal RR ratios. This is correct and is handled better than in most student work. **Codex does not equate the OR and RR scales.**

## B. Regression implementation

**Exact reproduction:** OR ratio 0.6434577 [0.5227236, 0.7920779]; all four standardized probabilities, RDs and RRs match the tables to full precision. 190 features, gradient 5e-8.

**Independent replication** (my own design, unpenalized MLE via statsmodels): OR ratio **0.646**, batting OR 0.721, fielding OR 0.466, marginal RRs 0.786 / 0.598, RR ratio 0.760. This is a conceptual replication on the same data, not independent evidence. My unpenalized fit reported non-convergence by statsmodels' parameter-change criterion (max raw-scale gradient 0.013 over 188k rows), consistent with quasi-separation in some sparse nuisance categories. The target coefficients are stable, and Codex's fixed ridge (penalty 1 on standardized nuisance terms; L and L×D unpenalized) is a reasonable way to avoid this.

| Check | Finding |
|---|---|
| Formula / interaction | All nuisance terms are role-specific (pooled design multiplied by role indicators), plus `last` and `last×Defense`. Equivalent to separate role models with a common-likelihood interaction test. ✔ |
| Reference categories | One-hot with first level dropped; L reference = bank 2; role reference = batting. ✔ |
| Season time | Primary uses continuous days/100. Categorical month is a sensitivity only (`core.py` `Design.cats`). **The calendar-month encoding problem is corrected.** It was a prediction issue (unseen test months → baseline), and the estimation model no longer uses month. ✔ |
| Missing data | Median imputation plus missingness indicators for numeric covariates. Histories and geometry have no missingness in the cohort. ✔ |
| Standardization | Design columns centered/scaled; penalties fixed before fitting, no tuning. ✔ |
| Variance | Delta/influence sandwich; reports the **maximum** of game, game+team, game+catcher, game+pitcher two-way SEs with t₂₉. Components (log OR-ratio SE): game 0.0885, game+team 0.0932, **game+catcher 0.1016 (used)**, game+pitcher 0.0874; team-only (30 clusters) 0.0946; naive iid 0.0882. **Dependence barely inflates uncertainty here**, so the interval is credible and, if anything, slightly conservative. |
| **Adjustment dependence (not disclosed clearly)** | See the ladder below. The role contrast is stable, but the within-role effects are created by inning adjustment. |

### Adjustment ladder (my independent model, `results/indep_regression_ladder.csv`)
| Adjustment set | Batting RR | Fielding RR | RR ratio | Conditional OR ratio [max-SE t₂₉] |
|---|---|---|---|---|
| None (raw) | **1.034** | 0.784 | 0.759 | 0.753 [0.652, 0.871] |
| + geometry | 1.002 | 0.828 | 0.826 | 0.774 [0.654, 0.917] |
| + count | 0.993 | 0.817 | 0.823 | 0.760 [0.638, 0.906] |
| **+ inning** | **0.789** | 0.617 | 0.783 | 0.685 [0.569, 0.825] |
| + outs, bases, score, home, team, hands, season day | 0.754 | 0.585 | 0.776 | 0.663 |
| + opponent bank | 0.754 | 0.585 | 0.776 | 0.663 |
| + histories (full) | 0.786 | 0.598 | 0.760 | 0.646 [0.526, 0.794] |

Interpretation:
- **The role difference (OR ratio 0.65–0.77, all intervals below 1) is robust to every adjustment set**, including none. This is the strongest evidence in the project.
- **The "21% batting decline" does not exist without inning adjustment.** Bank-1 opportunities are concentrated late: 1.4% of batting bank-1 opportunities fall in inning 1 (vs. 17.4% of bank-2), and 18.4% fall in inning 8 (vs. 7.3%). Raw request rates rise steeply late in games; batting bank-2 runs from 3.1% in inning 1 to 9.3% in inning 9 (`results/raw_rate_by_inning_group.csv`). Within innings, the raw bank-1 rate is below the bank-2 rate in 7 of 9 innings for batting and 8 of 9 for fielding, which is Simpson's paradox in the raw batting comparison. Adjusting for inning is defensible because inning precedes both inventory and request, so it is a confounder. But the headline within-role magnitudes ("40% vs 21%", "~1 pp each") are model-adjusted quantities that do not appear in raw data, and the figures do not show that.
- The "similar absolute changes" conclusion is also adjustment-dependent. Raw absolute changes are +0.15 pp (batting) vs. −0.55 pp (fielding).

### Structural positivity problem in the g-computation (new)
`since_review_opportunities`, `own_successes` and `opportunities_before` are held fixed while L is switched. **64.9% of bank-2 rows have no prior team review, but 0% of bank-1 rows do** (a bank-1 team must have failed once). Setting L=1 on a never-reviewed row creates an impossible state. The never-reviewed indicator is absorbed by the `log1p(clip(since,0))=0` coding.
- Restricting the standardization to rows with ≥1 prior review (both banks feasible) gives batting RR 0.791, fielding RR 0.606, RR ratio **0.766** (`results/positivity_reviewed_target.json`). **The conclusion is unchanged**, but the full-target probabilities in Figure 1 partly rest on extrapolated covariate combinations.
- In that feasible subset, bank 2 means "the last review succeeded" and bank 1 means "a review failed." The contrast is therefore entangled with **feedback from prior review outcomes** (confidence/learning after a failure), not just scarcity. No method in the package separates these.

## C. Bayesian model
- **What it is:** stage 1 fits one ridge logistic model with 60 team×role inventory slopes and forms 30 team contrasts b with **game-clustered** covariance S. Stage 2: b ~ N(θ, S), θⱼ ~ N(μ, τ²), μ ~ N(0,1), τ ~ HalfNormal(0.5) on a grid [0, 2]. μ is integrated analytically and τ on an 801-point grid; 8,000 iid draws. **Not MCMC**, so R-hat/ESS do not apply; there is no convergence issue.
- **Independent recomputation** (my own closed-form quadrature on a 5,001-point τ grid to 5): median **0.624 [0.513, 0.758]** vs. Codex 0.622 [0.512, 0.754]. The difference equals Monte Carlo error (MC SE of the log-median about 0.0014). ✔ **0.622 is genuinely supported by the fitted model.**
- **Prior sensitivity** (mine): HalfCauchy(0.5) 0.624, Uniform(0, 5) 0.624, Codex tighter 0.631, Codex wider 0.622, τ=0 0.623. No posterior mass above τ=2. **Prior-insensitive.**
- **Critical caveat:** the posterior is essentially the **GLS fixed-effect mean of the same 30 team estimates (0.621)**. It is a re-summary of one regression fit on the same rows and adds partial-pooling and team-heterogeneity information (τ median 0.22; Q=41.8 on 29 df). **It is not corroborating evidence.** Calling regression and Bayesian results "agreement across methods" overstates their independence.
- Stage 1 uses game-only clustering, not the max envelope. Minor, given that cluster SEs are similar. Team-role bank-1 requests range 8–49, so team-level normal approximations are rough (stage-1 SEs 0.29–0.55).
- The "Bayesian completion" probabilities (Gaussian conditional extension) are a further approximation layered on top. Codex labels them correctly.

## D. Wild-score inference
- **Statistic:** a nuisance-projected (efficient) score for γ under the restricted model (no L×D), summed by game, studentized by the centered cluster variance, T=24.79. Rademacher signs on **centered** game scores, B=3,999, seed fixed. p=(1+#{T*≥T})/(B+1). ✔ Correct construction (Kline–Santos score bootstrap).
- **p=0.00025 is the Monte Carlo floor** 1/(3,999+1): no draw exceeded T. Holm in the seven-test family: 7 × 0.00025 = **0.00175**. That number is reproducible, but it is **an upper bound set by B, not an estimate.** Codex discloses "resolution floor."
- **My independent version** (my model, B=99,999): game level p ≤ 1e-5 (asymptotic 8e-7). **Team level (30 clusters)** Rademacher p ≤ 1e-5 centered / 5e-5 uncentered; Webb 6-point uncentered 1.4e-4. **The result survives clustering on teams,** which addresses the main dependence concern with game-level-only resampling.
- **Multiplicity:** see SCIENTIFIC_AUDIT §Overfitting. The role×inventory hypothesis was already tested (and found significant) in the five-test family before being re-entered as H2. The seven-test Holm does not correct for that, nor for earlier exploration.

## E. Empirical smoothing
- **Point estimate reproduced exactly** with my own kernel code from saved count arrays: 0.82348.
- **Settings:** Gaussian kernels (margin SD 1 inch, inning SD 1.5 innings, truncated 2.5 SD, zero boundary); exact count×3 score bands; support rule effective N ≥ 30 and effective games ≥ 10 in all four groups (opportunity-only, not outcome-based). Bandwidth ±25% sensitivities: 0.80 / 0.83. These were fixed in the frozen plan before fitting. **No evidence of tuning on the outcome.**
- **Why it is weaker. What I could and could not confirm:**
  1. **Uncertainty-method asymmetry (confirmed, new).** The smoother's reported interval uses a *crossed* bootstrap (game multinomial × team Poisson). Its variance (SE 0.1335) equals V_game + V_team + V_(game,team) almost exactly (0.1276). It double-counts the intersection, whereas the regression uses V_game + V_team − V_(game,team). Under the **same** two-way formula the smoother's SE is **0.076**, giving 0.823 **[0.704, 0.963]**, p=0.017. Team-only gives [0.705, 0.962]. **Repeated teams do not materially widen the smoother's uncertainty.** The widening is a property of the crossed estimator.
  2. **Point-estimate attenuation (partly explained).** Shared-grid regression 0.727 vs. empirical 0.823. My diagnostic with exact innings (no inning smoothing) moves the ratio to 0.855 (both within-role RRs strengthen, the ratio weakens). So **inning smoothing is not the explanation.** The remaining difference reflects coarser adjustment (no x/z location, edge, team, histories, outs/bases), the cell-varying versus constant-OR functional form, and sampling error. The log-ratio difference ≈0.12 with SE ≥0.10 is **within sampling error**.
  3. Support loss: fielding keeps only ~52% of opportunities but ~67% of requests.
- **Pre-specification:** in the frozen plan (`EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/hypotheses_and_analysis_plan.md`) this smoother was **"primary frequentist H1"**, with its crossed-bootstrap envelope. It returned p=0.144 (Holm 0.866). Point 1 above means the pre-specified H1 test was underpowered by design. Re-computing it now with a different variance and declaring it significant would be post hoc, and I do **not** recommend substituting it. Codex's explanation ("repeated-team uncertainty") is nevertheless **wrong** and should be corrected.

## 6. Dependence
- Clusters: 1,339 games (60–226 rows each, median 141), 30 teams (max 4.4% of rows and 4.3% of requests), 110 catchers (top 5 = 13% of fielding requests), 812 pitchers, 649 batters.
- Treating rows as iid would give SE 0.088 vs. the reported 0.102. Dependence is modest here; **the reported intervals are credible and mildly conservative.**
- No dominance: all 30 team-deletion refits give 0.624–0.666 (Codex, consistent with the influence diagnostics). The largest single-game influence is ±0.003 on the OR ratio.
- df=29 (teams − 1) for t critical values is appropriately conservative.
