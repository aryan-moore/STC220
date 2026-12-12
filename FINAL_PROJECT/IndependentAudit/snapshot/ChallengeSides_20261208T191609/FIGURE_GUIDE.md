# ChallengeSides figure guide

Six standalone main research figures, not a poster layout. Batting is blue; fielding is orange. All PNGs are 300 dpi and have vector SVG companions.

## 01_challenge_probabilities: Requests with one versus two challenges

188,289 audited regulation called-pitch proxies; 1,339 explored games; 58,503 batting / 129,786 fielding calls.
Targets retain each role’s observed geometry/context mixture; only the inventory indicator is changed in predictions. Bars: pointwise 95% working intervals, fixed empirical target. pp=percentage points; eligibility is proxied.

**Calculation:** Role-specific context ridge logistic, standardized within each role; 95% repeated-unit working intervals. Source: `tables/regression_probability_effects.csv`.

**Justified conclusion:** Batting 4.79%→3.77%; fielding 2.76%→1.64%

**Does not establish:** Causation, optimal strategy, exact legal eligibility, or a larger absolute fielding drop

## 02_absolute_relative_scales: Absolute and relative changes

188,289 audited regulation called-pitch proxies; 1,339 explored games; 58,503 batting / 129,786 fielding calls.
Fielding-minus-batting absolute change: -0.095 pp (95% interval -0.543 to +0.354). Different baseline probabilities make relative and absolute comparisons distinct; no larger absolute fielding decline is established.

**Calculation:** Same model, cohort, fixed role targets and 95% working intervals as Figure 1. Source: `tables/regression_probability_effects.csv`.

**Justified conclusion:** Between-role absolute change -0.095 pp [-0.543,+0.354]; RR ratio 0.758

**Does not establish:** A difference in absolute reductions or clinical/operational value from relative significance

## 03_method_reconciliation: Marginal method comparison

All plotted quantities are marginal risk-ratio ratios; conditional OR ratios 0.643/0.622 are intentionally not plotted on this axis.
Full-role targets differ by role. Shared-grid weights align count/score/inning/oriented margin; finer within-cell geometry and participant mixtures remain role specific. Bayesian probabilities require the explicitly documented Gaussian completion; intervals have different conditioning assumptions.

**Calculation:** Fixed targets; frequentist 95% working intervals, approximate Bayesian 95% credible intervals, empirical game/team envelope. Source: `tables/regression_probability_effects.csv; tables/bayesian_probability_effects.csv; tables/empirical_probability_effects.csv`.

**Justified conclusion:** Shared-grid RR-ratio estimates: regression 0.727; Bayesian completion 0.711; empirical 0.823

**Does not establish:** Exact equality of adjustment sets, exact full Bayesian inference, or contradiction from different null crossings

## 04_geometry_curves: Geometry and inventory curves

188,289 audited regulation called-pitch proxies; 1,339 explored games; 58,503 batting / 129,786 fielding calls.
Shown only where the shared four-group target has opportunity support (effective N≥30 and effective games≥10). Bands: pointwise 95% game/team working envelopes. Positive distance favors an overturn in reconstructed geometry, not an observed ABS verdict. Tails outside the plotted window remain in target calculations.

**Calculation:** Empirical 1-inch / 1.5-inning neighborhoods; exact count/score strata; fixed shared-target composition; game/team bootstrap bands. Source: `tables/empirical_distance_curves.csv`.

**Justified conclusion:** Requests rise toward overturn-favoring reconstructed margins; one-bank curves often lie below two-bank curves

**Does not establish:** Perception thresholds, official rulings on unreviewed pitches, or separate discoveries at each location

## 05_robustness_influence: Specification and cluster influence

Full-cohort models retain 188,289 calls unless explicitly restricted. The common-mask subset contains 117,671 calls / 3,755 requests; eligibility-proxy/count-anomaly exclusions are disclosed.
Left: pointwise intervals, not a new search corrected across the models. Progression-row contrast refers to inning 5 outside late-close. Right: complete deletion point diagnostics, not confidence intervals; the primary fit excludes no cluster.

**Calculation:** Prespecified sensitivity models with 95% working intervals; deletion point estimates on a frozen feature basis. Source: `tables/robustness_conditional.csv; tables/cluster_deletion_refits.csv`.

**Justified conclusion:** All-team deletion OR ratios range 0.624–0.666

**Does not establish:** Independence from all possible confounding, identical conditional estimands, or deletion intervals

## 06_support_dependence: Support and dependence diagnostic

The shared target contains 117,671 observed calls / 3,755 requests; neighboring excluded observations can contribute to smooth rates. All four role/bank groups must meet opportunity-only support rules.
Both intervals use the same empirical point and fixed target. The larger repeated-team envelope is primary for this empirical comparison. They are working sensitivities, not guaranteed finite-sample coverage.

**Calculation:** Fixed shared target and bandwidth; game-only log-scale t29 interval versus conservative game/team envelope. Source: `tables/support_retention.csv; tables/figure6_uncertainty_intervals.csv; verification/empirical_probability_draws.npz`.

**Justified conclusion:** Shared target retains ~66% of requests; empirical uncertainty can include or exclude one depending on dependence assumptions

**Does not establish:** A definitive null, a causal explanation, or treating support loss as harmless

## S1_contextual_extensions: Exploratory progression and distance extensions

These are exploratory extensions after substantial prior testing. Each regional probability target differs by geometry/context composition; the two primary extension tests use a separate Holm family.
Bands are challenger-oriented reconstructed distance regions, not official correctness labels. No alternative cutoffs or extra subgroups were searched. Marginal RR variation can occur even under constant conditional odds effects; neither conditional extension test supports context dependence.

**Calculation:** Adjusted context interaction models, region-specific fixed observed targets and 95% working intervals. Source: `tables/extension_tests.csv; tables/extension_probability_effects.csv`.

**Justified conclusion:** Read adjusted test results together with broad regional uncertainty

**Does not establish:** A validated leverage effect, a perceived threshold, or causal conservation mechanism
