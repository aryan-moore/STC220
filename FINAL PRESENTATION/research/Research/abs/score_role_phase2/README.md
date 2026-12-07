# Phase 2: score, progression, role and challenge selection

Start with [recommendation.md](recommendation.md) and [results.md](results.md). Definitions are in [research_question.md](research_question.md), methods and limitations in [methods.md](methods.md), and independently checked prior work in [literature_gap.md](literature_gap.md).

This study refines already explored hypotheses. It preserves the original 603 training / 1,339 exploration / 483 reserved game boundaries and never accesses reserved-game observations. Historical run/win values use existing 2021–2024 data, with 2025 win-model validation. No new external datasets are downloaded. Original files and databases remain unchanged.

## Reproduce from the repository root

Use the existing `analysis/.venv`; no installation or package upgrade is needed. Run these commands in order:

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
export MPLCONFIGDIR=/private/tmp/stc220-abs-mpl
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/historical.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/analysis.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/decomposition.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/extras.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/value_explanation.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/selection_targets.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/report.py
analysis/.venv/bin/python Research/abs/score_role_phase2/scripts/verify.py
```

The historical extraction queries one old season at a time, discards raw frames after aggregation and retains compact sufficient statistics. Main-model outputs contain coefficient CSVs, not duplicated full pitch datasets. Small `.pkl` checkpoints only point to coefficient files; the analysis does not load them. For an interrupted run after complete M1 coefficient files exist, `analysis.py --resume` reconstructs the M1 Hessians, verifies first-order scores, and continues without refitting unchanged M1 parameters. The default command always fits all four specifications.

`decomposition.py` uses pre-May training requests to predict May–September exploration request compositions. `extras.py` supplies joint value-adjustment tests, exact score-magnitude targets, fixed inventory and observed strategic states. `value_explanation.py` quantifies inconsistent held-value assignments and the common-actor target. `selection_targets.py` reports all three fixed near-boundary target strata under the same M1 fit. These are diagnostics and transformations, not a search for the strongest model.

Figures have PNG/SVG versions and individual text captions. Tables include model uncertainty, convergence, common support, all designated alternatives, an all-cluster influence scan, selected exact delete/refit checks, composition/order sensitivity, historical calibration and negative-value diagnostics. [verification_report.md](tables/verification_report.md) records the final checks and their limits. Figure review is documented separately.

This workspace depends on the earlier repository caches and methods; it is not a standalone raw-data distribution. Numeric outputs should reproduce to floating-point tolerance. Container/image metadata bytes may differ. [preservation_manifest.json](tables/preservation_manifest.json) protects prior artifacts; [input_manifest.json](tables/input_manifest.json) and [historical_manifest.json](tables/historical_manifest.json) record provenance. Future-season replication is needed for independent validation; the earlier reserved games are not available for this question.
