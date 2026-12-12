# Training-only model development: approach direction and ABS challenges

**STC 220 · Development v3 · All new statistical results use only the original 603 training games**

## Conclusion

Better specification does **not** make the conventional baseline outperform tuned A in this development sample. Direction retains a small incremental prediction gain, but a nonlinear function of conventional inputs captures most of it. Actual direction added **after** that surrogate worsens average nested-CV log loss in both repetitions. Observed matching provides only **six pairs and zero challenges**, so no defensible movement-independent effect estimate is reported. The question remains useful as a measurement/model-comparison project; current evidence does not support an independent perceptual mechanism or a practically important predictive contribution.

The [final-analysis protocol](frozen_final_protocol.md) is a frozen **draft**, with exact training-selected models and an explicit interpretation rule. **It was not executed.** No new exploration records or reserved-game records were read. Previous files and results are preserved.

## What changed and how selection was protected

The [development design](development_design.json) was saved before new outcome-model comparisons. Two salted repetitions of five **game-level outer folds** assess the complete selection pipeline. Three inner game folds choose ridge strength, conventional complexity and its block penalty. Medians, clipping, knots, scaling, categories, surrogate training and geometry support are relearned inside each fitting partition. All candidate models share the same observations within each split; no validation-count filter is used. The earlier frozen call-location model remains a fixed sampling instrument learned from these training games; CV is conditional on that instrument, rather than a refit of the entire earlier research history.

The primary population has **5,166 batter / 4,956 defensive opportunities**, with **550 / 826 challenges** before support. Outer-CV support retains **6,299 opportunities / 787 events** in repetition 1 and **6,288 / 795** in repetition 2, including both roles. These are smaller, training-only populations; their scores are not directly interchangeable with prior exploration results. A held-out game never contributes to its outcome-model fit, tuning or auxiliary direction-model fit. Bootstrap duplicates of an original game stay in the same inner fold.

The predeclared B families are six-field linear, sector slopes, the v2 spline/sector block, and sector slopes plus a nonlinear conventional-only direction surrogate. Mean-likelihood ridge α spans **10⁻⁵ to 1**; conventional-block multipliers are **1 or 10**. Select minimum pooled inner log loss, using a fixed 10⁻⁵ tie tolerance and preferring simpler/stronger-shrunk candidates on ties. A is tuned separately. C uses B's selected penalties unchanged and appends one full-B-residualized direction column; its penalty is **not chosen for a favorable gain**. Arm angle remains excluded under the v2 training-availability decision. Every candidate is retained in the saved paths.

Final development selection, using only three-fold CV on the full training pool, locks:

| Role | Locked conventional family | α | Movement multiplier | Training n | Events | Games |
| --- | --- | --- | --- | --- | --- | --- |
| Batter | spline | 0.01 | 10.0 | 3,949 | 389 | 600 |
| Defense | linear | 0.01 | 10.0 | 3,623 | 570 | 599 |

These final inner scores select the model; outer scores diagnose generalization and never select the winning specification. Selection stability across the 10 outer fits per role is:

| role | B_family | Selections out of 10 |
| --- | --- | --- |
| Batter | sector | 4 |
| Batter | spline | 2 |
| Batter | surrogate | 4 |
| Defense | linear | 10 |

Nested evaluation guards against tuning optimism; treating overlapping fold scores as independent confidence intervals would be unjustified. See [Cawley and Talbot](https://www.jmlr.org/beta/papers/v11/cawley10a.html) on selection bias and [Bengio and Grandvalet](https://jmlr.csail.mit.edu/papers/v5/grandvalet04a.html) on cross-validation variance. The ranges below are development diagnostics, not confirmatory tests.

## Why B underperforms, and whether tuning rescues it

Positive paired gain favors the right-hand model; units are **nats/opportunity**. D adds the conventional-only surrogate to selected B, unless already included; E adds actual direction after D.

| Role | Paired gain comparison | Repeat 1 | Repeat 2 | Mean |
| --- | --- | --- | --- | --- |
| Batter | A_fixed_to_B_fixed | -0.005463 | -0.005619 | -0.005541 |
| Batter | A_tuned_to_B_selected | -0.007399 | -0.002796 | -0.005097 |
| Batter | B_selected_to_C_direction | +0.000056 | +0.000019 | +0.000037 |
| Batter | B_selected_to_D_surrogate | -0.000000 | -0.000004 | -0.000002 |
| Batter | D_surrogate_to_E_residual | +0.000018 | -0.000011 | +0.000004 |
| Combined | A_fixed_to_B_fixed | -0.006787 | -0.006200 | -0.006493 |
| Combined | A_tuned_to_B_selected | -0.005633 | -0.001732 | -0.003683 |
| Combined | B_selected_to_C_direction | +0.000216 | +0.000109 | +0.000162 |
| Combined | B_selected_to_D_surrogate | +0.000181 | +0.000090 | +0.000136 |
| Combined | D_surrogate_to_E_residual | -0.000042 | -0.000041 | -0.000042 |
| Defense | A_fixed_to_B_fixed | -0.008442 | -0.006915 | -0.007679 |
| Defense | A_tuned_to_B_selected | -0.003426 | -0.000424 | -0.001925 |
| Defense | B_selected_to_C_direction | +0.000416 | +0.000220 | +0.000318 |
| Defense | B_selected_to_D_surrogate | +0.000408 | +0.000205 | +0.000307 |
| Defense | D_surrogate_to_E_residual | -0.000117 | -0.000079 | -0.000098 |

The old fixed-λ B is worse than old A on these same outer observations. Its mean training loss is lower (batter **0.2605 vs 0.2664**; defense **0.3483 vs 0.3522**), while mean effective df rises from about **51/52 to 75/76**. Lower training loss with worse held-out loss is consistent with unnecessary variance in the v2 specification.

Joint tuning reduces the degradation in some repetitions, but selected B still loses to tuned A in **both repetitions**. Tuning reduces B's mean effective df to about **37/43**, versus tuned A's **39/45**. The remaining loss therefore cannot simply be attributed to more effective parameters. Model-selection variability and altered regularization of correlated location/movement terms remain plausible explanations; choosing a stronger global penalty for B can shrink useful A terms too. The finite candidate grid does not establish that every conventional specification is useless. A larger scientific control set and a stronger generalizing predictor are different claims.

Each family below has its own **inner-selected** penalty before outer validation; no family was selected from these outer scores:

| Role | Family | Outer log loss | Mean effective df | Mean training log loss |
| --- | --- | --- | --- | --- |
| Batter | linear | 0.285397 | 33.6 | 0.275653 |
| Batter | sector | 0.286667 | 37.0 | 0.274414 |
| Batter | spline | 0.285661 | 36.4 | 0.274665 |
| Batter | surrogate | 0.285576 | 39.3 | 0.273052 |
| Defense | linear | 0.381442 | 43.4 | 0.359035 |
| Defense | sector | 0.383755 | 43.3 | 0.360411 |
| Defense | spline | 0.388332 | 35.0 | 0.367938 |
| Defense | surrogate | 0.383774 | 41.2 | 0.362386 |

This separates the v2 fixed-penalty result from a general claim about movement: the sample does not demonstrate that the new variables improve generalization after the stated tuning procedure, and flexibility still carries variance. It would be inappropriate to extend the grid after seeing these scores until B wins. [Penalty paths](final_training_candidate_scores.csv), [every inner fold](inner_fold_paths.csv), [outer family scores](complexity_outer_metrics.csv) and [fit stability](outer_fit_stability.csv) preserve the full evidence.

![Nested comparisons](figures/nested_comparisons.png)

![Complexity](figures/complexity_comparison.png)

## Direction versus a nonlinear re-expression of movement

The surrogate predicts physical direction from **only conventional movement/release/spin/speed plus final location and zone bounds**, using a quadratic ridge model separately by boundary. Its auxiliary target is approach in fitting games; it uses neither challenge labels nor a new pitch's measured direction at prediction. Three-way game cross-fitting creates its outcome-training feature. Raw velocity/acceleration and HAA/VAA are excluded. This tests whether an apparent gain can be reproduced by a nonlinear representation of already available variables; it is not an independent physical validation.

| Repeat | Role | Held-out n | Direction variance explained | RMSE, in/ft |
| --- | --- | --- | --- | --- |
| 1 | Batter | 3,500 | 99.88% | 0.0335 |
| 1 | Defense | 2,799 | 99.98% | 0.0125 |
| 2 | Batter | 3,468 | 99.89% | 0.0336 |
| 2 | Defense | 2,820 | 99.98% | 0.0127 |

C's combined gains are about **0.000216 and 0.000109**, while conventional-only D gains are **0.000181 and 0.000090**. E's residual actual-direction gains are **−0.000042 and −0.000041**. Thus most of the small apparent improvement is reproducible from conventional inputs; the remaining measured component shows no consistent average advantage here. Shared tracking provenance, auxiliary regression error and limited model classes prevent claiming strict mathematical identity or a zero effect in all settings. They also prevent interpreting any predictive gain as evidence that players perceive direction independently.

| Role | Comparison | Positive_folds | Fold_gain_range |
| --- | --- | --- | --- |
| Batter | B_selected_to_C_direction | 9/10 | [-0.000041, +0.000171] |
| Batter | D_surrogate_to_E_residual | 5/10 | [-0.000124, +0.000185] |
| Defense | B_selected_to_C_direction | 8/10 | [-0.000305, +0.000928] |
| Defense | D_surrogate_to_E_residual | 3/10 | [-0.000336, +0.000211] |
| Combined | B_selected_to_C_direction | 9/10 | [-0.000126, +0.000399] |
| Combined | D_surrogate_to_E_residual | 3/10 | [-0.000137, +0.000044] |

## Fitting uncertainty and realistic comparisons

The **100 paired game bootstrap replications** use the first outer fold of the first repetition as a training-only 80/20 pilot split. Each replication resamples fitting games, **reselects** family/regularization, and refits preprocessing, nonlinear auxiliaries and all models. Its validation pool and pilot support are held fixed. Independent validation-game resampling separately measures evaluation-only and joint variability, preserving both roles within a game.

| comparison | mode | Mean [2.5–97.5% resampling range] |
| --- | --- | --- |
| B_selected_to_C_direction | evaluation_only | +0.000008 [-0.000174, +0.000173] |
| B_selected_to_C_direction | refit_and_evaluation | +0.000003 [-0.000673, +0.000948] |
| B_selected_to_C_direction | refit_only | -0.000021 [-0.000361, +0.000489] |
| D_surrogate_to_E_residual | evaluation_only | -0.000006 [-0.000216, +0.000185] |
| D_surrogate_to_E_residual | refit_and_evaluation | -0.000087 [-0.001080, +0.000271] |
| D_surrogate_to_E_residual | refit_only | -0.000070 [-0.000492, +0.000145] |

These are finite-bootstrap **resampling ranges**, not universal nested-CV confidence intervals. They are conditional on one pilot split/support; 100 draws give coarse tail precision. A mean or positive fraction is not a p-value. [All draws](pilot_bootstrap_draws.csv) and [bootstrap selections](pilot_bootstrap_selections.csv) distinguish fitting/selection variability from a fixed-model game bootstrap. Fold, repetition and bootstrap instability are reported rather than hidden by one exploration CI.

| role | B_family | Bootstrap selections |
| --- | --- | --- |
| Batter | linear | 19 |
| Batter | sector | 14 |
| Batter | spline | 51 |
| Batter | surrogate | 16 |
| Defense | linear | 68 |
| Defense | sector | 14 |
| Defense | spline | 10 |
| Defense | surrogate | 8 |

Instead of changing direction while holding a nearly deterministic set of conventional covariates fixed, the observed-pair diagnostic matches **actual held-out pitches** on role, boundary, handedness, pitch type, count and own inventory. Calipers require each conventional field/speed within 0.5 fitting SD, boundary distance within 0.25 inch and normalized tangent within 0.15. High/low direction residuals are defined using fitting-only medians. Greedy matching does not read challenge outcomes and never reuses a pitch. Calipers were not relaxed to obtain more events.

| role | pairs | challenge_events | games | mean_residual_direction_gap |
| --- | --- | --- | --- | --- |
| Batter | 3 | 0 | 5 | 0.0124 |
| Defense | 3 | 0 | 4 | 0.0063 |

There are three pairs per role and **no challenge events**. The predeclared minimum of 20 pairs and 20 events is not met, so no effect interval, zero-effect claim or causal interpretation is justified. The residual direction separations are tiny. The present data cannot identify a stable, interpretable movement-independent decision effect under these realistic joint-support requirements. Returning to physical-quartile interventions would rely on unsupported extrapolation.

![Refitting uncertainty](figures/refitting_uncertainty.png)

## Previous findings, final-test readiness and next steps

V2 found a defense-led exploration gain **0.000445** (fixed-model game interval **0.000242–0.000660**), B worse than A, high redundancy, and unsupported physical-quartile contrasts. V3 uses **new training-only nested evaluation**, not fresh exploration evaluation. It preserves the B-underperformance/redundancy conclusions, explains most of the remaining gain through a conventional-only transformation, and demonstrates that fitting/selection variability and sparse conditional events matter. Frozen within/outside-half-inch diagnostics are saved in [boundary diagnostics](frozen_prediction_boundary_diagnostics.csv); they reuse predictions and are not equivalent to v2's restricted-data refit. No favorable region becomes primary.

The [frozen draft protocol](frozen_final_protocol.md) retains one combined log-loss comparison, two-sided 0.05, and a **0.001 nats/opportunity practical planning threshold** fixed before these CV results. Both repeat-level gains are below that yardstick. It freezes exact B/C artifacts, sample/support rules, penalties, missingness and a primary conditional game-bootstrap interval, with separate training-refit sensitivity. Role/region/surrogate comparisons remain secondary; no perceptual or physical-quartile claim is confirmatory. Historical whole-season descriptions and imperfect legal eligibility still limit eventual confirmation.

**Worth pursuing?** Yes as a modest, reproducible measurement and predictive-representation question where null or redundant results are useful. The present evidence gives little reason to expect a practically material improvement or to invest the reserved sample in a claim of an independent direction effect. The draft makes a future limited test concrete; an external season or independent tracking validation would be more informative about generality and mechanism. Do not inspect final records to decide whether to proceed.

## Reproduction and safeguards

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/develop_trajectory_v3.py --stage all`, then `analysis/.venv/bin/python analysis/report_trajectory_development_v3.py` and `analysis/.venv/bin/python analysis/verify_trajectory_development_v3.py`. Stages `prepare`, `nested`, `complexity`, `bootstrap`, `final` can be run separately. They have **no final-evaluation stage**. Preparation reuses the fingerprint-verified training cache when available. The report generator reads saved artifacts only. Source database metadata, the split, previous source/results and new model/data hashes are checked. The original 483 reserved IDs are read only in the split for exclusion; their records are never queried.

New artifacts are all under `results/trajectory_development_v3/` and new v3 analysis modules. [Design](development_design.json), [query ledger](query_ledger.json), [data manifest](data_manifest.json), [previous-file fingerprints](original_file_hashes.json), [run manifest](run_manifest.json), [verification](verification.json), [frozen protocol](frozen_final_protocol.json), [serialized models](frozen_training_models.pkl), [coefficient/penalty lists](frozen_model_parameters.json), [numerical notes](numerical_notes.md) and [all numerical tables](publication_tables.md) support review.
