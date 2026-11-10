# Trajectory research: exploratory statistical results

## Prespecified primary comparison

Training is confined to the 603 existing training games; performance is evaluated on different, previously designated exploration games. The reserved 483 games are not accessed. This exploration set was used for earlier questions and is not a new confirmatory sample. [Design](analysis_design.json), [effect support detail](estimand_support_detail.json), [specifications](model_specifications.json), and [fit diagnostics](fit_diagnostics.csv) record the analysis. No feature or alternative is promoted because it has the smallest p-value.

Separate ridge-logistic models predict batter challenges of initial strikes and defensive challenges of initial balls. The **primary baseline already includes pitch type and velocity**, alongside tensor-product horizontal/normalized-height splines, side-specific signed-distance splines, count, inning phase, both inventories, handedness, score, outs, runners and season day. Its paired trajectory model adds one boundary-normal direction measurement. The location/context-only pair is diagnostic, not the main result.

The approach predictor is centered using a training-only location regression and scaled by its training residual SD; this is a modeling parameterization of the same physical variable, not a substitute pitch-type variable. All knots, transformations, category pooling and identity encodings are trained without exploration outcomes. Main ridge penalty is 10 for standardized slopes, 50 for frequent-player intercepts; the intercept is unpenalized. Richer location and weaker-penalty fits are reported as sensitivities.

| role | coefficients | effective_df | training_attempts | training_opportunities |
| --- | --- | --- | --- | --- |
| Batter | 88 | 53.22 | 371 | 3,826 |
| Defense | 88 | 54.49 | 527 | 3,303 |

There are 88 primary coefficients, mostly flexible location features, and only 371/527 training attempts. Ridge shrinkage and held-out evaluation are essential; these should not be presented as stable unpenalized estimates of dozens of psychological mechanisms. Effective degrees of freedom above quantify shrinkage. Player intercepts include only identities with ≥20 training opportunities; rarer/unseen players pool at zero. [Coverage](player_adjustment_coverage.csv) shows that pitcher intercepts cover only about 8% of evaluation opportunities, batter intercepts about 5%, and catcher intercepts about 79%. This sensitivity therefore provides useful catcher adjustment but weak protection against pitcher/batter identity confounding. Similar estimates do not establish that these confounders have been removed.

## Observed and adjusted approach patterns

The effect is the standardized challenge-probability difference at local **within-pitch-type** approach Q75 versus Q25, preserving final location and other measured context. Positive A means more outward travel per forward foot. Effect targets are 1,956 batter and 1,772 defensive opportunities; prediction targets are larger and must not be confused with those samples.

| role | estimate | ci_low | ci_high | evaluation_pitches | evaluation_games | evaluation_attempts | mean_contrast_physical_units | mde_80pct_pp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Batter | -0.30 | -0.70 | 0.10 | 1,956 | 1,011 | 213 | 0.16 | 0.57 |
| Defense | -0.58 | -1.12 | -0.05 | 1,772 | 970 | 276 | 0.15 | 0.77 |

Batter: **-0.30 percentage points (95% CI -0.70 to +0.10)**. Defense: **-0.58 percentage points (95% CI -1.12 to -0.05)**. The physical mean differences are approximately 0.160 and 0.150 in/ft. That is roughly 3 and 6 fewer attempts per 1,000 comparable opportunities, not a measurement of visual-perception errors or of better strategy. A one-point risk difference is the explicit decision-scale yardstick; observed primary estimates are smaller.

![Observed and adjusted](../../figures/trajectory_research/figure_03_observed_adjusted_rates.png)

The approximate 80%-power detectable magnitudes are **0.57 pp** and **0.77 pp**, conditional on this model, support and feature definition. Sampling precision for one-point differences is reasonable, but does not eliminate systematic location/tracking uncertainty.

## Held-out predictive performance

| role | variant | pitches | attempts | training_pitches | training_attempts | parameters | base_logloss | trajectory_logloss | logloss_gain | logloss_gain_ci_low | logloss_gain_ci_high | base_brier | trajectory_brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Batter | Location_context | 8,462 | 856 | 3,826 | 371 | 77 | 0.28 | 0.28 | 0.00 | 0.00 | 0.00 | 0.08 | 0.08 |
| Defense | Location_context | 7,051 | 1,049 | 3,303 | 527 | 77 | 0.38 | 0.38 | 0.00 | -0.00 | 0.00 | 0.11 | 0.11 |
| Batter | Primary_type_speed | 8,462 | 856 | 3,826 | 371 | 88 | 0.28 | 0.28 | 0.00 | 0.00 | 0.00 | 0.08 | 0.08 |
| Defense | Primary_type_speed | 7,051 | 1,049 | 3,303 | 527 | 88 | 0.38 | 0.38 | 0.00 | -0.00 | 0.00 | 0.12 | 0.12 |
| Batter | Player_shrinkage | 8,462 | 856 | 3,826 | 371 | 121 | 0.28 | 0.28 | 0.00 | 0.00 | 0.00 | 0.08 | 0.08 |
| Defense | Player_shrinkage | 7,051 | 1,049 | 3,303 | 527 | 166 | 0.38 | 0.38 | 0.00 | -0.00 | 0.00 | 0.12 | 0.11 |
| Batter | Richer_location | 8,462 | 856 | 3,826 | 371 | 122 | 0.28 | 0.28 | 0.00 | -0.00 | 0.00 | 0.08 | 0.08 |
| Defense | Richer_location | 7,051 | 1,049 | 3,303 | 527 | 122 | 0.38 | 0.38 | 0.00 | -0.00 | 0.00 | 0.12 | 0.12 |

For the single combined primary comparison, log loss changes from **0.324057 to 0.323531** on **15,513** opportunities (1,905 attempts across 1,339 games). The gain is **0.000526 nats/opportunity** (paired game-bootstrap 95% CI 0.000070 to 0.000983), or **0.162% relative improvement**. Brier score changes from **0.095560 to 0.095365**. The one prespecified game-clustered normal approximation gives exploratory **p=0.024** for zero mean paired log-loss gain. This is not confirmatory evidence after the broader project-level hypothesis search.

These metrics evaluate the frozen fitted models; their bootstrap resamples evaluation games 2,000 times with seed 2202026. They do not refit training models in each bootstrap. Classification accuracy is not used as the main criterion. Absolute gains are small even though the combined interval is positive. [Calibration](calibration.csv) is evaluated, never recalibrated, on exploration outcomes.

| role | model | opportunities | observed_percent | predicted_percent | weighted_absolute_bin_gap_pp |
| --- | --- | --- | --- | --- | --- |
| Batter | Baseline | 8,462 | 10.12 | 9.76 | 0.53 |
| Batter | Trajectory | 8,462 | 10.12 | 9.74 | 0.77 |
| Defense | Baseline | 7,051 | 14.88 | 15.60 | 2.27 |
| Defense | Trajectory | 7,051 | 14.88 | 15.53 | 2.26 |

The calibration summary uses the saved probability bins and pitch weights. Bin gaps are descriptive, depend on binning and can be unstable in the sparsely populated tails; adding direction is not a guarantee of improved calibration.

![Prediction comparison](../../figures/trajectory_research/figure_04_predictive_performance.png)

## Role difference and secondary outcomes

The explicit defense-minus-batter interaction is **-0.010 log-odds per +0.1 in/ft**, 95% CI **-0.054 to +0.033**, retaining shared-training-game covariance. It does not establish different responses by role. The two roles necessarily face different initial calls, opportunity distributions and viewpoints; differing marginal-effect intervals are not an interaction test.

| role | attempts | failures | geometry_agreement | games |
| --- | --- | --- | --- | --- |
| Batter | 856.00 | 480.00 | 1.00 | 634.00 |
| Defense | 1,049.00 | 667.00 | 1.00 | 751.00 |

Official failure conditional on an attempt agrees with the geometric rule on about 99.9% of these attempted calls. It is therefore largely a final-location consequence, not a free-standing trajectory/perception outcome. Raw [batter](failure_by_approach_batter.csv) and [defense](failure_by_approach_defense.csv) failure summaries are saved but not interpreted causally. A separate correct-initial-call sensitivity examines attempted disputes outside the half-inch uncertainty buffer; its effect is imprecise and does not establish visual error. Estimated unchallenged errors are saved separately and do not imply irrationality: preserving inventory can be sensible.

## Robustness, uncertainty and limitations

| role | variant | estimate | ci_low | ci_high | evaluation_pitches | evaluation_games | evaluation_attempts | mean_contrast_physical_units |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Batter | Location_context | -0.31 | -0.72 | 0.11 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Location_context | -0.57 | -1.08 | -0.06 | 1,772 | 970 | 276 | 0.15 |
| Batter | Primary_type_speed | -0.30 | -0.70 | 0.10 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Primary_type_speed | -0.58 | -1.12 | -0.05 | 1,772 | 970 | 276 | 0.15 |
| Batter | Player_shrinkage | -0.30 | -0.70 | 0.10 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Player_shrinkage | -0.58 | -1.11 | -0.04 | 1,772 | 970 | 276 | 0.15 |
| Batter | Richer_location | -0.33 | -0.73 | 0.08 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Richer_location | -0.58 | -1.11 | -0.05 | 1,772 | 970 | 276 | 0.15 |
| Batter | Weaker_ridge | -0.31 | -0.73 | 0.11 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Weaker_ridge | -0.58 | -1.13 | -0.03 | 1,772 | 970 | 276 | 0.15 |
| Batter | Exclude_uncertain_half_inch | -0.28 | -0.81 | 0.24 | 430 | 359 | 40 | 0.16 |
| Defense | Exclude_uncertain_half_inch | 0.25 | -0.31 | 0.81 | 396 | 331 | 32 | 0.13 |
| Batter | Radius_min | -0.24 | -0.64 | 0.15 | 2,016 | 1,023 | 216 | 0.16 |
| Defense | Radius_min | -0.50 | -1.06 | 0.05 | 1,754 | 961 | 275 | 0.15 |
| Batter | Radius_max | -0.30 | -0.71 | 0.11 | 1,950 | 997 | 205 | 0.16 |
| Defense | Radius_max | -0.48 | -1.01 | 0.06 | 1,754 | 969 | 271 | 0.15 |
| Batter | Plane_minus_0p2ft | -0.31 | -0.71 | 0.09 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Plane_minus_0p2ft | -0.58 | -1.12 | -0.05 | 1,772 | 970 | 276 | 0.15 |
| Batter | Plane_plus_0p2ft | -0.30 | -0.70 | 0.10 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Plane_plus_0p2ft | -0.58 | -1.12 | -0.05 | 1,772 | 970 | 276 | 0.15 |
| Batter | Include_corners | -0.30 | -0.69 | 0.09 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Include_corners | -0.67 | -1.39 | 0.04 | 1,877 | 999 | 293 | 0.22 |
| Batter | Uncertainty_10_90 | -0.17 | -0.42 | 0.08 | 4,301 | 1,268 | 346 | 0.16 |
| Defense | Uncertainty_10_90 | -0.45 | -0.79 | -0.11 | 3,524 | 1,215 | 380 | 0.15 |
| Batter | Exclude_possible_position | -0.32 | -0.73 | 0.09 | 1,956 | 1,011 | 213 | 0.16 |
| Defense | Exclude_possible_position | -0.58 | -1.12 | -0.05 | 1,772 | 970 | 276 | 0.15 |
| Batter | Correct_initial_calls | -0.51 | -1.10 | 0.08 | 396 | 337 | 33 | 0.16 |
| Defense | Correct_initial_calls | 0.20 | -0.34 | 0.74 | 396 | 331 | 32 | 0.13 |
| Defense | Catcher_attempts_only | -0.54 | -1.08 | -0.01 | 1,762 | 969 | 266 | 0.15 |

![Effects and sensitivity](../../figures/trajectory_research/figure_05_marginal_effects.png)

Type/speed adjustment, richer location and limited player shrinkage leave the small primary estimates similar. **Excluding pitches within 0.5 inch changes the defensive estimate to about +0.25 pp (CI roughly −0.31 to +0.81), on only 396 effect-target opportunities.** This does not show the primary estimate is false, but it prevents claiming robustness to near-boundary uncertainty. Radius endpoints also weaken the defensive interval. Perturbing the evaluation plane by ±0.2 ft barely changes the approach estimates, and the midpoint remains the documented primary plane. Broadening uncertainty to 10–90% changes target populations and reduces average effects. Catcher-only results are similar, but that sensitivity conditions away pitcher attempts. All alternative HAA/VAA/late-change/pfx results are in [marginal_effects.csv](marginal_effects.csv) and [predictive_performance.csv](predictive_performance.csv); no alternative becomes a new primary result.

Effect CIs use a game-clustered influence calculation for the training ridge fit plus independent evaluation-game target variation. They condition on spline/basis choices, support cells and local quartile estimates; they omit regularization bias and specification-selection uncertainty. Report them as approximate conditional intervals. Unrecorded umpire/game judgment, selective taking of pitches, endogenous initial calls, player/style pooling, and incomplete legal eligibility limit interpretation. Internal trajectory consistency is not an external calibration of tracking noise. No result demonstrates a causal effect or an optical illusion.
