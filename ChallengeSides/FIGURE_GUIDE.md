# Figure guide — audit-corrected release, 2026-12-08

Six standalone main figures and two supplements. PNG 300 dpi plus SVG. Batting is blue and fielding orange. Original figures are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Every displayed numeric interval is logged in `tables/corrected_figure_plot_values.csv`; curves and retention bars retain their source tables.

## 01_challenge_probabilities: Raw versus model-adjusted probabilities

Historical cohort: 188,289 regulation adverse-call proxies / 5,707 requests; 1,339 explored games, 30 teams.
Raw: observed role/bank groups. Adjusted: full logistic model, standardized to each role’s own covariate distribution (different populations per role), with inventory labels substituted in the model. These are associations, not within-team changes or feasible causal counterfactuals. Pointwise 95% working game/repeated-unit intervals; denominators label observed groups.

**Calculation:** Observed proportions versus fixed-target ridge-logistic standardization.

**Sources:** `tables/raw_probability_effects.csv; tables/regression_probability_effects.csv; tables/cohort_counts.csv`.

**Justified:** The raw batting +0.15 pp association reverses after adjustment; fielding is negative in both.

**Does not establish:** Causal conservation, observed 21% batting decline, or certified legal eligibility

## 02_absolute_relative_scales: Raw and adjusted absolute/relative effects

Historical cohort: 188,289 regulation adverse-call proxies / 5,707 requests; 1,339 explored games, 30 teams.
Raw RDs: batting +0.148 pp, fielding −0.550 pp. Adjusted RDs: −1.017 and −1.112 pp. Between-role RD difference is fielding minus batting; RR ratio is fielding RR / batting RR. Adjusted targets are each role’s own covariate distribution; pointwise 95% working intervals. The direct contrast, not overlap of separate intervals, addresses the between-role comparison.

**Calculation:** Raw clustered influence and full-model fixed-target delta-method intervals.

**Sources:** `tables/raw_probability_effects.csv; tables/regression_probability_effects.csv`.

**Justified:** Relative role contrast is present raw; similar absolute decreases require adjustment.

**Does not establish:** A larger absolute fielding decline, or equivalence of absolute changes

## 03_method_reconciliation: Marginal effects and uncertainty assumptions

Historical prespecified empirical H1: p=0.144 (Holm=0.866), not significant; it re-estimated target weights and used a crossed-bootstrap envelope.
The fixed-target envelope here is 0.823 [0.635,1.067]; post-audit two-way interval is [0.702,0.966]. Neither retrospectively replaces H1. Intervals: 95% working intervals or approximate Bayesian credible intervals. Bayesian rows are summaries derived from the same data/regression family, not independent corroboration. Raw/full/shared targets differ; shared cells still contain role-specific finer mixtures.

**Calculation:** All plotted effects are marginal RR ratios; working intervals or approximate Bayesian credible intervals.

**Sources:** `tables/raw_probability_effects.csv; tables/regression_probability_effects.csv; tables/bayesian_probability_effects.csv; tables/empirical_probability_effects.csv; tables/smoothing_variance_comparison.csv`.

**Justified:** The original empirical test was nonsignificant; narrower post-audit uncertainty is a sensitivity.

**Does not establish:** Independent confirmation, equal adjustment sets, or a repaired prespecified significant test

## 04_adjustment_ladder: Fixed adjustment sequence

Historical cohort: 188,289 regulation adverse-call proxies / 5,707 requests; 1,339 explored games, 30 teams.
One fixed nested order, same geometry bases, context definitions and ridge penalty. Shaded row adds inning. Left: within-role full empirical-target RR; right: conditional OR ratio. Intervals are pointwise 95% working sensitivities, not new confirmatory tests. Sequential attribution depends on adjustment order and cannot prove confounding is fully removed.

**Calculation:** Seven fixed nested role-specific models; no variable selection.

**Sources:** `tables/adjustment_ladder_conditional.csv; tables/adjustment_ladder_probability_effects.csv`.

**Justified:** Within-role magnitudes depend on adjustment; the raw and adjusted relative role contrasts are below one.

**Does not establish:** A causal effect of inning adjustment or a unique additive attribution to correlated covariates

## 05_robustness_influence: Robustness and influence

Historical full cohort: 188,289 calls. Common-mask refit: 117,671 calls / 3,755 requests; identified position-player exclusion: 188,049 / 5,707.
Left: pointwise 95% working intervals. The 320-call low-speed screen removes 80 legitimate pitcher calls and both flagged requests; it is retained only as a historical sensitivity. The added 240-call exclusion uses independent identity evidence. Progression row is the inning-5 contrast outside late-close. All 30 team deletion points are shown; no cluster is removed from the primary fit.

**Calculation:** Working intervals for fixed models; exact deletion point diagnostics.

**Sources:** `tables/robustness_conditional.csv; tables/verified_position_player_sensitivity.csv; tables/cluster_deletion_refits.csv`.

**Justified:** Conditional direction is stable; the 240-call exclusion gives OR ratio about 0.640.

**Does not establish:** Unmeasured-confounding control, simultaneous intervals or deletion uncertainty

## 06_support_dependence: Support and variance-method sensitivity

Shared target: 117,671 observed calls / 3,755 requests (62.5% / 65.8% retained). Neighboring excluded calls can contribute to kernel rates.
Right: identical point, mask and fixed target; all intervals are 95% working sensitivities. First three intervals use influence linearization with t29; crossed interval uses 1,000 audit-reanalysis resamples and t29. Product weights add rather than subtract the game–team intersection. Historical H1 re-estimated target weights and was nonsignificant (p=0.144); these are post-audit sensitivities, not a replacement test.

**Calculation:** Fixed smoother; game/team/intersection inclusion-exclusion versus crossed multiplier resampling.

**Sources:** `tables/support_retention.csv; tables/smoothing_variance_comparison.csv`.

**Justified:** The former “repeated teams widen uncertainty” explanation was wrong; the resampling procedure drives most widening.

**Does not establish:** Universal invalidity of product bootstraps, guaranteed coverage, or retrospective H1 confirmation

## S1_contextual_extensions: Exploratory contextual extensions

Regional targets differ in context composition. Points and 95% working intervals are marginal RR ratios; panel p-values test conditional role × inventory modification, a different scale. Marginal RRs can vary under a constant conditional OR. Neither extension is supported (raw p=0.588 and 0.752; separate two-test Holm p=1). No threshold or phase search.

**Calculation:** Adjusted region/phase standardization; working intervals.

**Sources:** `tables/extension_tests.csv; tables/extension_probability_effects.csv`.

**Justified:** No supported contextual explanation was found.

**Does not establish:** An early/late mechanism, a boundary threshold, or causal strategy

## S2_geometry_curves: Descriptive shared-support geometry

Shared-support target: 117,671 calls / 3,755 requests; the full cohort is only the source pool. Different vertical axes improve within-role readability and must not be used for visual slope comparisons across roles. Positive distance favors an overturn in reconstructed geometry, not an official unreviewed verdict.
Pointwise 95% bands retain the historical fixed-target crossed-bootstrap envelope; they are conservative-procedure sensitivities, not corrected two-way bands. Opportunity-only effective N≥30 and effective games≥10 in all four groups; tails outside this display remain in calculations.

**Calculation:** Fixed kernel neighborhoods and supported shared target, historical pointwise crossed envelope.

**Sources:** `tables/empirical_distance_curves.csv`.

**Justified:** Requests vary with reconstructed geometry; local uncertainty remains.

**Does not establish:** Direct visual cross-role effect comparison, true perceptual thresholds or a new interaction test
