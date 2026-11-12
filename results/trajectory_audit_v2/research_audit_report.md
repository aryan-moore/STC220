# Research audit: Pitch Approach Direction and ABS Challenge Decisions

**Princeton STC 220 · November 12, 2026 · Exploratory research audit, version 2**

## 1. Executive summary

The original preliminary results are reproducible, and the main matching, call recovery, pre-pitch inventory and trajectory calculations pass this audit. The original analysis was a reasonable exploratory implementation of its stated baseline. It did **not** establish an effect independent of conventional movement: those controls were missing jointly, legal eligibility remains approximate, and several sensitivities change the estimand or condition on realized outcomes.

Adding approach direction to the stronger joint movement baseline improves combined exploration log loss by **0.000445 nats/opportunity** (game-bootstrap 95% CI **0.000242 to 0.000660**), about **0.137%** relative to B. The gain is concentrated in defensive opportunities; there is no detectable batter gain. This is a small, conditional predictive result. B itself performs worse than the original A baseline, C does not recover that deficit, and excluding the half-inch boundary band makes C worse than B. These findings do not establish robust or practically important added value.

Conventional/location controls predict **99.55% of batter and 99.74% of defensive approach variation** in training-game cross-validation. Holding them fixed while changing direction between the original physical quartiles is consequently a poorly supported comparison. The corresponding movement-adjusted contrasts have wide intervals spanning zero. The original defensive sign reversal occurs during refitting on the restricted sample; it is not caused just by removing near-boundary rows from a frozen fitted model.

**Recommendation:** continue as a narrow measurement and incremental-prediction study, with stronger training-only model development and a frozen final protocol. Do not present the original defensive association as robust evidence of perception, causation or an optical illusion. Current local data cannot precisely isolate small movement-independent physical-quartile effects.

**Reserved-game protection:** no pitch, challenge, outcome or feature records from the 483 reserved games were accessed. Only the existing split's identifiers were read to enforce exclusion. All raw queries explicitly whitelist the original **603 training and 1,339 exploration games**. The database and all original source/results/cache/proposal fingerprints are unchanged. [Query ledger](query_ledger.json), [checks](implementation_checks.json), [manifest](run_manifest.json), and [original fingerprints](original_file_hashes.json) document this. Earlier project-wide summaries had already included the whole season before reservation; that historical limitation is documented in the original README and was not repeated here.

## 2. Was the existing analysis implemented correctly?

**Largely yes, within its documented approximations.** The audit matched all **8,414** whitelisted challenge records one-to-one to pitch keys `(game_pk, at_bat_number, pitch_number)`, found no duplicate/unmatched keys or inventory issues, and reconciled challenge counts with the whitelisted ABS game logs. Initial calls were recovered from `original_call`; all recorded final descriptions agreed with `final_call`. There are **4,535** initial/final flips across these records, including extra innings. Nonchallenged ordinary takes use their recorded call.

An independent sequential state machine checked **566,002 regulation event states**, recording each inventory before applying the current pitch's loss. It agrees with the cumulative-sum implementation. Teams begin with two shared offensive/defensive challenges; success retains inventory, failure debits it afterward, and half-innings do not reset it. Changing later challenge outcomes to successes leaves earlier regulation states unchanged. The existing **564,361-row** complete-motion cache agrees with fresh whitelisted source records.

The original A and A-plus-direction predictions reproduce on exactly the saved keys to within **2×10⁻⁸**. The combined original gain is again **0.000526155 nats/opportunity**, and the original local effects again equal **−0.3045 pp** for batters and **−0.5827 pp** for defense. These are computation checks, not new confirmation.

All primary model predictors are available before the challenge decision: the completed pitch's location/flight and initial call, plus pre-pitch count, inventories, score, outs and runners. `post_*` scores, review results, later pitches and future game states are absent from the primary predictor design. The training-game versus exploration-game split is preserved; transforms and spline knots use training data only. This is a held-out-game study, not a forward-in-calendar forecasting design.

Prediction uncertainty resamples whole exploration games, retaining both roles together for combined comparisons. Local-effect uncertainty combines training-game ridge influence and independent exploration-game target influence. It does **not** treat pitches within a game as independent. These are approximate conditional intervals, with the limitations in section 9.

## 3. Bugs, omissions and questionable assumptions

The discrepancies were recorded before new outcome-model fits in [preimplementation findings](preimplementation_findings.md). Original scripts and results were preserved rather than patched in place.

- **Missing joint movement control:** the original `Reported_pfx_x` and `Reported_pfx_z` variants substitute a different exposure; they do not test approach beyond both movement measures. This is corrected by the separately labeled A/B/C extension.
- **Exploration-defined support:** original prediction and local-effect cells require minimum exploration feature counts. This is outcome-independent but transductive, so “training-only selection” is too broad a description. Exact reproduction retains it. A separate training-only support diagnostic removes the exploration-count requirement while keeping the original training thresholds.
- **Outcome-conditioned sensitivities:** `Correct_initial_calls` uses official review information in `wrong_reference`; `Catcher_attempts_only` deletes pitcher-initiated positive outcomes from the denominator. These are descriptive alternative targets, not deployable eligibility rules or clean robustness checks for all defensive opportunities. Their original results are retained and labeled; neither restriction enters new primary predictors or samples.
- **Coupled boundary sensitivity:** the half-inch variant refits models, rebuilds support and quartiles, and changes the target simultaneously. The decomposition below separates those changes. It does not identify a measurement-error mechanism.
- **Inning detail:** the original implementation uses three-inning phases, not exact innings. A preserves that exact baseline; the additional exact-inning diagnostic adds six independent within-phase contrasts.
- **Eligibility cannot be verified completely:** the schema has no reliable position-player-pitching flag, per-pitch outage flag, denied/late request log or replay-order flag. The original training speed heuristic can miss hard-throwing position players and flag slow regular pitchers. Its aggregate training history is a sensitivity, not a contemporaneous legal-status predictor.
- **Numerical presentation:** some old Markdown performance tables round tiny gains to `0.00`. The saved CSV values are correct; new tables retain enough precision to show their magnitude.

No systematic arithmetic bug requiring a replacement trajectory formula was found. The new implementation strengthens the baseline and documentation while preserving the original physical definition and original evidence.

## 4. Sample construction and exclusions

These counts cover **only the 1,942 nonreserved games**. They are not season-wide totals. The query returned **573,061 events**, including **7,059 extra-inning events**, **1,343 regulation automatic events**, and **564,659 delivered regulation pitches**. Restricting to ordinary called takes with the adverse initial call and at least one own-team challenge gives **273,270 inventory-supported opportunities** and **8,246 recorded challenges**. This is the best available proxy for eligibility, not verified rulebook eligibility on every pitch. Recorded “attempts” mean logged challenges; denied requests are unavailable.

The following raw exclusions are sequential and mutually exclusive. The row totals sum to all queried events; games can contribute to several statuses.

| Sequential status | exploration rows | training rows | exploration attempts | training attempts |
| --- | --- | --- | --- | --- |
| automatic_event | 888 | 455 | 0 | 0 |
| eligible_complete_motion | 188,580 | 84,538 | 5,707 | 2,538 |
| extra_innings | 5,386 | 1,673 | 123 | 45 |
| missing_or_invalid_motion | 140 | 12 | 1 | 0 |
| no_own_inventory | 14,324 | 6,588 | 0 | 0 |
| not_ordinary_take | 186,525 | 83,952 | 0 | 0 |

There are **152 eligible opportunities with missing/invalid basic trajectory inputs**: 12 training and 140 exploration, including one exploration challenge. The separate complete-motion cache omits 298 delivered pitches overall. Another 25 complete-motion delivered pitches fail the existing reconstruction/time/forward-flight checks; 12 are eligible opportunities, all in training. There are two catcher-identity discrepancies, both training challenges; the trajectory model excludes them conservatively even though team inventory is unaffected. [Missing opportunities](missing_trajectory_opportunities.csv), [invalid motion records](invalid_motion_records.csv), and the full [sample flow](sample_flow.csv) make these losses reviewable.

The original 20–80% uncertainty filter means the frozen training model assigns an initial called-strike probability between 0.2 and 0.8. It is an empirical human-call region, not a measured tracking-error probability. Unique-normal/noncorner geometry, original controls and local geometry/handedness support further reduce the sample. A/B/C use identical observations, including B's missing measurements imputed using training medians; B and C have exactly the same conventional block.

| Role | Training n | Training events | Training games | Exploration n | Exploration events | Exploration games |
| --- | --- | --- | --- | --- | --- | --- |
| Batter | 3,826 | 371 | 600 | 8,462 | 856 | 1,333 |
| Defense | 3,303 | 527 | 599 | 7,051 | 1,049 | 1,326 |

Full model and sensitivity counts, nonchallenges, game counts and key hashes are in [model_samples.csv](model_samples.csv). The main within-type local effect targets are only **1,956 batter opportunities / 213 events / 1,011 games** and **1,772 defensive opportunities / 276 events / 970 games**. They require enough same-geometry, handedness and pitch-type support in addition to prediction support. Only **989 training batter rows / 98 events** and **899 training defensive rows / 140 events** lie in these target cells, although outcome models still fit all 3,826 / 3,303 training prediction rows.

| split | role | cells | rows | events | zero_event_cells | under_five_events |
| --- | --- | --- | --- | --- | --- | --- |
| exploration | Batter | 65 | 1,956 | 213 | 7 | 45 |
| exploration | Defense | 65 | 1,772 | 276 | 2 | 37 |
| training | Batter | 65 | 989 | 98 | 13 | 63 |
| training | Defense | 65 | 899 | 140 | 11 | 58 |

Here “cells” means geometry/handedness **and pitch type**; there are 65 per role. The corresponding geometry-only counts are 54 and 55. Many supported cells have few or no training challenges. Support was defined using feature counts, not selected for positive outcomes.

## 5. Strengthened baseline and predictive comparisons

The [frozen audit configuration](audit_design.json) was written before new fits. A is the exact existing baseline: flexible horizontal and normalized-height location, sector-specific signed boundary distance, pitch type, velocity, count, inning phase, both inventories, handedness, score, outs, runners and season day. Its 87 parameters become 88 in the original direction model.

B adds `pfx_x`, `pfx_z`, release x/z position, release extension and spin rate **jointly**. Movement/release fields have fixed three-column quadratic splines, spin rate is linear, and sector-specific slopes allow conventional movement to relate differently to horizontal and vertical boundaries. All clipping bounds, knots, medians, missing indicators and scaling are learned from training features. Extension represents release distance without also duplicating it as release y. Arm angle is available on only **5.17%** of training events, below the fixed 95% inclusion rule, so it is excluded from the main fit. B has 129 parameters; C has 130. The same original ridge penalty **λ=10** applies to standardized slopes, with an unpenalized intercept. No penalty or feature specification was chosen to improve exploration significance.

C adds the original physical approach measure after training-only residualization against the **full B design**. This prevents highly predictable direction components from merely acquiring a cheaper ridge penalty through another column. A parallel `C_location_centered` diagnostic retains the original location-only residualization. These parameterizations span the same unpenalized linear space but induce different shrinkage; both are reported. Raw velocity/acceleration components, HAA/VAA and the exact approach formula are excluded from B to avoid a tautological comparison.

| Role | Initial call | Model | Log loss | Brier | ROC AUC | Average precision |
| --- | --- | --- | --- | --- | --- | --- |
| Batter | Strike | A | 0.277077 | 0.079135 | 0.7766 | 0.3365 |
| Batter | Strike | B | 0.278399 | 0.079573 | 0.7743 | 0.3259 |
| Batter | Strike | C | 0.278418 | 0.079585 | 0.7742 | 0.3257 |
| Defense | Ball | A | 0.380438 | 0.115271 | 0.7273 | 0.3393 |
| Defense | Ball | B | 0.381921 | 0.115744 | 0.7252 | 0.3358 |
| Defense | Ball | C | 0.380920 | 0.115445 | 0.7269 | 0.3375 |

Lower log loss and Brier are better; higher AUC and average precision are better. Average precision is useful with relatively uncommon challenges; no classification threshold was tuned. The primary score remains log loss. Initial call is completely tied to role by opportunity construction: batters can dispute initial strikes and defense initial balls. A separate within-role ball-versus-strike comparison is not identifiable from this denominator.

The paired B→C differences below are computed on identical opportunities. Positive gain favors C. Intervals use **2,000 exploration-game bootstrap draws**, seed **2202026**, with fitted training models fixed and game-sharing across roles retained.

| Role | Log-loss gain [95% CI] | Brier gain [95% CI] |
| --- | --- | --- |
| Batter | -0.000019 [-0.000101, +0.000071] | -0.000012 [-0.000036, +0.000012] |
| Defense | +0.001001 [+0.000556, +0.001463] | +0.000299 [+0.000149, +0.000458] |
| Combined | +0.000445 [+0.000242, +0.000660] | +0.000129 [+0.000062, +0.000202] |

The combined Brier score changes **0.096013 → 0.095884**, and log loss **0.325452 → 0.325007**. Relative gains are approximately **0.134%** and **0.137%**. The gain is not merely numerically positive: its fixed-model paired interval is positive, but that is conditional exploratory evidence, not a confirmatory result or proof of practical benefit.

**A larger conventional feature set did not make a better predictor here.** Combined A→B log-loss gain is **−0.001395** (95% CI **−0.002616 to −0.000142**). Combined A→C gain is **-0.000950** (95% CI **-0.002178 to +0.000360**). C remains numerically worse than A. At the frozen penalty B uses approximately **77/79 effective degrees of freedom**, compared with A's **52/54**, on only 371/527 training events. Additional variance and redundant predictors are plausible explanations; these exploration results do not authorize tuning against this same evaluation sample. A stronger scientific control set and a stronger out-of-sample predictor are different claims.

With original location-only direction centering, combined B→C gain is **0.000397** (95% CI **0.000196 to 0.000613**). Thus the primary predictive direction is not solely caused by changing the centering convention. [All predictive differences](paired_predictive_differences.csv), [calibration](calibration.csv), and [complete configurations](model_configurations/) are provided.

![Predictive comparisons](figures/predictive_comparison.png)

## 6. Adjusted effects, redundancy and precision

The requested contrasts retain the original within-cell, within-pitch-type training **physical Q75−Q25** values, changing approach while holding other model covariates fixed. These are conditional model contrasts; A/B alone have no direction coefficient and therefore no such estimated direction effect.

| Role | Direction model | Contrast, pp [95% CI] | Target n | Events |
| --- | --- | --- | --- | --- |
| Batter | C | +0.28 [-2.18, +2.74] | 1,956 | 213 |
| Batter | A_plus_original_direction | -0.30 [-0.70, +0.10] | 1,956 | 213 |
| Batter | C_location_centered | -0.21 [-0.79, +0.38] | 1,956 | 213 |
| Defense | C | -1.38 [-5.09, +2.33] | 1,772 | 276 |
| Defense | A_plus_original_direction | -0.58 [-1.12, -0.05] | 1,772 | 276 |
| Defense | C_location_centered | -0.82 [-1.66, +0.02] | 1,772 | 276 |

The original effects reproduce. The full movement-adjusted C effects become **+0.28 pp (95% CI −2.18 to +2.74)** for batters and **−1.38 pp (−5.09 to +2.33)** for defense. These are imprecise and do not establish either direction. Retaining original centering gives **−0.21 pp (−0.79 to +0.38)** and **−0.82 pp (−1.66 to +0.02)**. Ridge parameterization sensitivity is material for effect estimation.

This loss of precision has a concrete explanation. A five-fold **game-level cross-validation within training only**, using no challenge labels, predicts physical approach from the feature sets:

| Role | Features predicting direction | Game-CV variance explained | RMSE, in/ft |
| --- | --- | --- | --- |
| Batter | A | 88.39% | 0.3376 |
| Batter | B | 99.55% | 0.0662 |
| Defense | A | 89.80% | 0.3101 |
| Defense | B | 99.74% | 0.0494 |

At the bottom boundary the approach–`pfx_z` Pearson correlations are **−0.870 / −0.851** (batter/defense); at the top they are **+0.729 / +0.901**. Release x correlates around **+0.83 / +0.81** on the left and **−0.87 / −0.83** on the right. Boundary orientation makes a single pooled correlation misleading. [All Pearson/Spearman correlations](training_correlations.csv) retain every field and sector.

Full-B residual SD is only **0.0565 / 0.0473 in/ft**, compared with the physical quartile separations **0.160 / 0.150 in/ft**. At **92.3% / 89.3%** of original effect-target rows, at least one physical-quartile override lies outside the observed **training residual range in that same local pitch-type cell**. This range check is a diagnostic, not proof of joint-density support or lack of it; it demonstrates why marginal within-type overlap is insufficient after adding movement controls.

A separately declared, additional exploratory diagnostic uses **training conditional-residual quartiles**, added to each row's B-predicted approach, on the same target rows. It changes the contrast and does not replace the original hypothesis:

| Role | Residual Q75−Q25, in/ft | Exploratory contrast, pp [95% CI] | Physical overrides outside local residual range |
| --- | --- | --- | --- |
| Batter | 0.033 | +0.06 [-0.44, +0.56] | 92.3% |
| Defense | 0.035 | -0.33 [-1.21, +0.55] | 89.3% |

The residual contrasts are approximately **+0.06 pp [−0.44,+0.56]** and **−0.33 pp [−1.21,+0.55]**, over physical separations only about 0.033/0.035 in/ft. These also remain inconclusive. Near-deterministic geometric redundancy does not prove zero predictive information, but it makes a separate stable physical-quartile effect difficult to identify.

![Adjusted contrasts](figures/adjusted_contrasts.png)

The local prediction/effect counts are sufficient to fit penalized exploratory models, but not to estimate small movement-independent physical contrasts precisely. Event counts matter more than the season's large pitch total. Primary effect targets have challenges in **193 batter / 258 defensive games**; squared-training-influence concentration corresponds to approximately **49 / 55 games** for C. These concentration counts are diagnostics, **not** independent-sample effective sizes or formal power estimates.

| Role | Model | Current conditional MDE80, pp | Rough 483-game MDE80, pp |
| --- | --- | --- | --- |
| Batter | A_plus_original_direction | 0.57 | 0.95 |
| Batter | C | 3.52 | 5.86 |
| Defense | A_plus_original_direction | 0.77 | 1.27 |
| Defense | C | 5.30 | 8.83 |

MDE80 uses the original approximate two-sided 0.05, 80%-power normal calculation conditional on the fitted model. For C the detectable physical-quartile shifts are now roughly **3.5 / 5.3 pp**, much larger than the original 0.3 / 0.6 pp. The last column is a rough square-root scaling based **only on the counts 483 and 1,339**, assumes comparable support, and ignores separate training versus target uncertainty components; it is not a final-test power calculation. It does not inspect or predict reserved event counts.

## 7. Sensitivity and the defensive reversal

The originally frozen comparisons are retained first in [all_original_sensitivity_effects.csv](all_original_sensitivity_effects.csv) and the [complete sensitivity appendix](sensitivity_appendix.md), including unfavorable radius endpoints, corners, alternate exposures, player adjustment and outcome-conditioned variants. None is promoted based on its result. The original half-inch effect is **+0.25 pp [−0.31,+0.81]** on just **396 defensive targets / 32 events**, versus −0.58 pp originally.

The decomposition retains original primary quartiles until the final step. Each row uses the original location/type/speed direction model:

| Step | n | Events | Original model contrast, pp [95% CI] |
| --- | --- | --- | --- |
| 01_primary_fit_primary_target | 1,772 | 276 | -0.58 [-1.12, -0.05] |
| 02_primary_fit_near_only | 731 | 132 | -0.72 [-1.38, -0.06] |
| 03_primary_fit_far_only | 1,041 | 144 | -0.49 [-0.94, -0.04] |
| 04_primary_fit_common_far_target | 396 | 32 | -0.30 [-0.58, -0.02] |
| 05_far_refit_common_target_original_quartiles | 396 | 32 | +0.26 [-0.32, +0.85] |
| 06_far_refit_common_target_far_quartiles | 396 | 32 | +0.25 [-0.31, +0.81] |

Restricting the frozen primary model to far targets keeps its contrast negative; narrowing further to the common 396-row target attenuates it to **−0.30 pp**. Refitting on far training opportunities, on **those exact same evaluation rows and original quartiles**, changes it to **+0.26 pp**. Updating to far-data training quartiles produces +0.25 pp. **The sign changes during refitting**, not during the final quartile update. This is expected to be sensitive to training composition: training defensive events fall **527 → 102**, and local evaluation events **276 → 32**. Common far support contains only 17 geometry cells. Most far primary targets are lost when minimum support is rebuilt.

The original model has a single global approach logit slope, so every positive-direction contrast from a fixed fitted model must share its sign. The decomposition does not prove slopes are homogeneous, nor does it isolate tracking error. A correlated far-minus-near risk-contrast table is retained as a standardization diagnostic, not a free slope-interaction test. The data and changed support/model fit offer plausible reasons for instability; they cannot establish a unique causal explanation.

![Defensive reversal decomposition](figures/defensive_reversal.png)

The new movement-adjusted fits cover every declared scenario. The 20–80%, half-inch and 10–90% comparisons extend previously frozen trajectory variants. The narrower uncertainty region, geometric bands, quarter-inch exclusion, exact inning and training-only support are labeled **additional exploratory analyses**. Their thresholds come from prior project definitions or training-only rules and were not selected for favorable results.

| Specification | n | Events | Combined B→C gain [95% CI] |
| --- | --- | --- | --- |
| Original 20–80% region | 15,513 | 1,905 | +0.000445 [+0.000242, +0.000660] |
| Exclude ≤0.5 inch | 5,623 | 539 | -0.004239 [-0.006982, -0.002222] |
| 10–90% region | 26,088 | 2,586 | +0.000384 [+0.000202, +0.000573] |
| 30–70% region | 8,365 | 1,159 | -0.000022 [-0.000254, +0.000219] |
| Within 0.5 inch | 3,439 | 475 | -0.001165 [-0.002857, +0.000613] |
| Within 1 inch | 13,808 | 1,793 | +0.000494 [+0.000137, +0.000885] |
| Within 2 inches | 28,210 | 2,726 | +0.000259 [+0.000147, +0.000380] |
| Exclude ≤0.25 inch | 10,614 | 1,245 | -0.000430 [-0.000636, -0.000246] |
| Exact inning adjustment | 15,513 | 1,905 | +0.000409 [+0.000224, +0.000611] |
| Training-only support | 16,127 | 2,012 | +0.000515 [+0.000288, +0.000761] |

The half-inch exclusion yields a combined **negative** gain of **−0.004239 nats/opportunity**; the quarter-inch exclusion also turns negative. The 30–70% region is inconclusive; wider regions/geometric bands often retain a small gain. C's physical-quartile intervals span zero in **every new scenario for both roles**. This pattern is too sensitive to support/boundary definition for a robust effect claim. [Full role-specific predictions and metrics](model_performance.csv), [paired gains](paired_predictive_differences.csv) and [all new effects](adjusted_effects.csv) include unfavorable specifications.

## 8. Trajectory/geometry validation and practical meaning

The coordinate and unit conventions agree with the current [Statcast field documentation](https://baseballsavant.mlb.com/csv-docs): positions and `pfx` values use feet, velocity ft/s, acceleration ft/s², and initial velocity is at y=50 ft. The 2026 plate coordinates are at the middle plane; the 2026 zone-height fields are ABS bounds. The implementation uses y=17/24 ft measured from the plate's rear tip, advances the negative-y trajectory to that plane, and reconstructs x/z from the release coordinates at their own release y. It does not treat release x/z as y=50 positions.

Specifically, solve `50 + vy0*t + ay*t²/2 = 17/24`, use `v_plate = v0 + a*t`, and calculate `12*(nx*vx_plate + nz*vz_plate)/(-vy_plate)`. The result is **inches outward per foot forward**; positive means toward the outside at the nearest boundary. Left/right faces project signed horizontal velocity, top/bottom signed vertical velocity. Beyond two rectangle edges, a ball-radius expansion gives a **rounded** corner with a diagonal normal. Inside medial-axis ties, the nearest normal is ambiguous and the primary sample excludes ties within the original 0.25-inch rule; primary also excludes corner pitches.

The underlying ABS rectangle has 17-inch width and measured height-based limits, as documented by [MLB's ABS dashboard](https://baseballsavant.mlb.com/abs). The modeled 1.45-inch ball radius expands the ball-center decision boundary. It is a fixed public-data approximation; the exact physical radius and optical measurement error are not observed. Current [official opportunity definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) also exclude position-player pitching and technical outages, which the source cannot fully identify. [MLB's rules explainer](https://www.mlb.com/news/abs-challenge-system-mlb-2026) documents additional request/replay restrictions.

Independent direct quadratic roots and forward-plane finite differences checked **all 564,361 cached trajectories**. Time differences are below 2×10⁻¹⁵ seconds and finite-difference direction discrepancies below 10⁻⁹ in/ft. Horizontal/vertical closed forms, numerical boundary gradients, rounded corners and medial-axis flags pass. Signed reconstruction residuals show negligible mean x/z offsets:

| split | n | mean_x_in | mean_z_in | median_radial_in | p99_radial_in |
| --- | --- | --- | --- | --- | --- |
| exploration | 389,287 | 0.00014 | 0.00338 | 0.04789 | 0.08009 |
| training | 175,074 | 0.00025 | 0.00322 | 0.04781 | 0.08011 |

The 21 radial reconstruction outliers are all training rows and remain excluded under the original rule. Original training-only ruling validation at the fixed radius agrees on **2,536/2,538 challenges**. The original front/back-plane comparisons are much worse than the documented midpoint. **These are internal consistency and convention checks.** The reconstructed and reference coordinates share tracking/model provenance; a 0.048-inch median discrepancy is not independent tracking accuracy or a bound on true near-boundary error. No external optical observations were available.

![Movement correlations](figures/movement_correlations.png)

Practically, the primary predictive improvement is less than half a nat of aggregate log loss per 1,000 opportunities. It does not translate directly into improved challenge decisions, run value or wins. The old quartile estimates describe about 3–6 decisions per 1,000 local opportunities; their movement-independent counterparts are not estimated precisely. No strategic utility, player-perception mechanism or causal effect was validated.

## 9. Remaining limitations

Exploration games have supported earlier question selection, so positive intervals remain exploratory even when the current configuration is frozen. Bootstrap prediction intervals are conditional on fitted training models; they omit training-model instability. Effect intervals omit learned-feature/quartile/support uncertainty, shrinkage bias and research-wide specification selection. The strong collinearity and cell sparsity make these omissions material for physical effects. Conventional controls share tracking provenance with approach, so a residual predictive gain can represent nonlinear re-expression or model approximation rather than an independently observed cue.

The main sample conditions on taking the pitch and receiving an adverse human call. Role and initial call are inseparable. Umpire, identity, team strategy and game judgment are incompletely controlled; the original player-shrinkage sensitivity has weak batter/pitcher coverage. Inventory reconstruction is exact for the logs but does not certify per-pitch legal availability. Logged accepted challenges omit denied requests and possible technical failures. Missingness and tracking exclusions can select a different population. The original geometric overlap rules do not guarantee multivariate overlap after controlling for movement. Historical full-season summaries limit the claim that reservation has always been pristine.

## 10. Answers and next steps before final evaluation

1. **Was the original analysis correct?** Its primary computations and original results reproduce. The broad implementation is sound as an exploratory, approximate opportunity analysis. Claims of verified legal eligibility, independent physical validation or movement-independent effects would exceed what was implemented.
2. **Does approach add value beyond traditional movement?** A small defense-led fixed-model predictive gain exists relative to the specified B, with a positive primary paired interval. It is boundary-sensitive, B/C do not outperform A here, and near-complete redundancy prevents a strong claim of distinct information or practical utility.
3. **Are the original effects robust?** No. The batter result was already inconclusive. Defense reverses with boundary exclusion, loses precise support under joint movement adjustment, and depends on shrinkage parameterization. Do not treat its original interval as confirmation.
4. **Are samples sufficient?** They support a limited penalized prediction study. The 371/527 training events, sparse local cells and 40/32 far-target events do not support precise small movement-independent physical-quartile estimates. Large season pitch totals do not solve conditional-support limitations.
5. **What must change before final evaluation?** Develop the conventional baseline's complexity/penalty using game-level folds confined to training; resolve or explicitly delimit legal eligibility; predeclare training-only support, missingness, residualization and endpoint definitions; decide whether a physically supported conditional contrast can be estimated at all; freeze one primary paired log-loss comparison, practical-value criterion, uncertainty method and two-sided 0.05 threshold. Use training resampling to assess model instability and precision without opening reserved games. Remove outcome-conditioned eligibility sensitivities from any confirmatory predictive population. Record the complete protocol before a single future reserved evaluation.
6. **Is the question worth pursuing?** Yes, as a careful measurement/model-comparison project where a small or null result is useful. Current evidence does not justify a perceptual-effect discovery claim. A new season or independent optical information would strengthen validation more than additional favorable specifications on the same exploration games.

No final reserved-game evaluation was run or authorized by this audit.

### Reproduction and artifact index

Run from the project root using the existing pinned environment:

```sh
analysis/.venv/bin/python analysis/audit_trajectory_v2.py
analysis/.venv/bin/python analysis/report_trajectory_audit_v2.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python analysis/verify_trajectory_audit_v2.py
```

Do not rerun the old full-season preparation/audit to regenerate prerequisites. The new audit uses only the existing safe cache and whitelisted source queries, and refuses changed split/source/original fingerprints. Every new file is under `results/trajectory_audit_v2/` or a new analysis script. Original outputs and methodology remain available unchanged. Figures are PNG/SVG; numerical tables are CSV. The report generator reads saved nonreserved results only.

Key artifacts: [design](audit_design.json), [additional diagnostic design](additional_diagnostic_design.json), [preimplementation findings](preimplementation_findings.md), [sample flow](sample_flow.csv), [model key/count audit](model_samples.csv), [model configurations](model_configurations/), [performance](model_performance.csv), [paired differences](paired_predictive_differences.csv), [contrasts](adjusted_effects.csv), [reversal decomposition](reversal_decomposition.csv), [conditional support](conditional_residual_quartile_diagnostic.csv), [precision](precision_diagnostics.csv), [physical checks](physical_validation.csv), [full sensitivity appendix](sensitivity_appendix.md), and [verification](verification.json).
