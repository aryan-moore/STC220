# ABS expected-value extension

Completed December 8, 2026. Exploratory; the evaluation games were already explored. The original poster, handoff and 483 reserved games are unchanged.

## Read first

- `01_Research_Summary.pdf` (2 pages) and editable `.txt`: baseball question, findings and presentation decision.
- `02_Detailed_Statistical_Methods.pdf` (8 pages) and editable `.txt`: all models, assumptions, calibration revision, sequential evaluation, uncertainty and case limitations.
- `final_recommendation.txt`: NO-GO for excessive-conservatism or wins-gained claims; conditional use as an explicitly model-based illustration.
- `literature_comparison.md`: closest prior work and the limited contribution.

**Main result:** after monotone calibration, the EV policy's modeled advantage over a fixed 50% rule is about 0.001184 run-equivalents per team-game, with a working joint game-bootstrap interval [0.000446, 0.001713]. The raw logistic estimate was 0.027187. The conclusion is sensitive to probability calibration and assumed player information. This does not show that actual players are too conservative, and these rewards are not actual runs or wins gained.

## Figures to use

`figures/final_calibrated/` contains six final, vector PDF/SVG and high-resolution PNG exhibits:

1. Official overturn probability versus reconstructed margin, intervals and actual review counts.
2. Future option value by inning and remaining challenges.
3. Required success probability versus current call value.
4. Representative spatial EV surfaces; modeled values, not observed choice rates.
5. Observed request/model categories and sequential policy comparison.
6. The same actual Feduccia cases before/after calibration, including the disappearance of the original inventory-dependent recommendation.

`figures/baseline_logistic/` preserves all first-pass figures. Its seventh figure diagnoses the rejected WP ruler and includes call-value information. Do not combine raw-logistic and calibrated estimates without labeling the model. The final case figure deliberately retains the originally selected pitches; it does not search for a replacement inventory flip.

## Numerical files

- Final primary results: `results/calibrated_policy_comparison.csv`.
- Joint training/evaluation-game uncertainty: `results/calibrated_joint_intervals.csv`; paired model revision: `paired_calibration_change.csv`.
- All eight declared calibrated scenarios: same policy table and `calibrated_decision_summary.csv`.
- Actual four-category counts and magnitude summaries: `calibrated_decision_summary.csv`; pitch-level primary outputs: `calibrated_primary_decisions.csv.gz`.
- Calibration, all folds, support/extrapolation: `calibrated_overturn_metrics.csv`, `overturn_model_metrics.csv`, `overturn_calibration.csv`, `overturn_support.csv`, `reviewed_distance_bands.csv` and `monotone_calibration_parameters.json`.
- Valuation fitness: `win_value_fitness.csv`, `valuation_fitness_decision.json`, `all_288_run_transitions.csv`, `state_transition_fixtures.json`.
- Future process: `calibrated_future_values.csv`, `calibrated_cost_intervals.csv`, `future_process_diagnostics.csv` and numerical compression/integration checks.
- Actual cases: `calibrated_case_comparison.csv`, `case_names.csv`, `worked_cases_with_states.json`, `case_query_ledger.json`.
- Cohort/exclusions: `data_gate.json`, `cohort.csv`, `policy_sample_exclusions.csv`.
- Selective-label sensitivity: `unrequested_selection_envelope.csv` (retrospective raw-model envelope with continuation held fixed; not a deployable policy or full recalibrated policy scenario).

Every raw-model output remains in `results/`; files beginning `calibrated_` are the final monotone specification. The `figure_data/` directory contains plot-only copies/aliases used to reuse plotting functions. Read scenario labels from the final numerical tables when interpreting results.

## Reproduce

Run scripts from the STC220 root using `analysis/.venv/bin/python`, with `PYTHONDONTWRITEBYTECODE=1`. Order:

```text
01_prepare.py
02_probability.py
03_future.py
04_decisions.py
05_joint_uncertainty.py
06_diagnostics.py
07_figures.py
08_calibration_sensitivity.py
09_calibrated_joint_uncertainty.py
10_final_figures.py
11_reports.py
12_numerical_verification.py
```

The scripts are in this folder's `scripts/`. Steps 05/09 each run 100 joint game-bootstrap replicates. Fixed-model evaluation intervals use 500 game resamples. Seeds and fitted coefficients/knots are saved. `11_reports.py` imports the companion audit's shared PDF helper. The original repository is a required input, particularly the permitted cache, split file and historical RE/WP tables. Intermediate working caches are in `data/`; final reported tables are in `results/`. This is a reproducible extension within STC220, not a standalone external dataset release. Dependencies are recorded in `requirements_snapshot.txt`.

## Scientific limits

Official success labels exist only on requested reviews. Predicting success on unreviewed calls requires an untestable transport assumption. Tracking coordinates are not players' live information. Gaussian widths of 1/2 inches are scenarios, not measured perceptual errors. A WP model was rejected for local call-value incoherence despite reasonable overall prediction; primary valuation uses a generic historical run ruler, not win optimality at game endings. Historical ruler uncertainty, model choices and selective-label/private-information uncertainty are not in the joint bootstrap. Isotonic bootstrap intervals are working uncertainty summaries, not guaranteed nominal coverage.

Future value averages unknown opportunities learned from training games. Sequential replay propagates inventory on fixed recorded opportunities and treats the observed choices as a request schedule; it does not identify behavior under different inventories or simulate altered baseball paths. A positive modeled local EV is not an observed player mistake. All findings remain exploratory, and no protected games were opened for outcomes.

See `results/final_numerical_verification.json` and the companion audit's `results/final_verification.json` for checks. Recommendation: retain the current poster's defensible association/event-coverage narrative. This extension does not justify replacing it with an optimal-policy or excessive-conservatism headline.
