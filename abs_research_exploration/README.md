# STC 220: six ABS research ideas

Start with [research_findings.md](research_findings.md), then [feasibility_ranking.md](feasibility_ranking.md). [data_audit.md](data_audit.md) documents the data, [methods.md](methods.md) defines the estimators, and [literature_review.md](literature_review.md) describes prior work.

This is a completed exploratory feasibility study, not a confirmatory test. The original 483 reserved games are excluded. The study reuses verified earlier nonreserved data and adjusted results, adds score-based logistic analyses and chronological transfer prediction, and makes no downloads. Existing sources and project artifacts are preserved.

From the repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/stc220-abs-mpl analysis/.venv/bin/python abs_research_exploration/scripts/explore.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python abs_research_exploration/scripts/inventory_tests.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLCONFIGDIR=/private/tmp/stc220-abs-mpl analysis/.venv/bin/python abs_research_exploration/scripts/verify_prior.py
analysis/.venv/bin/python abs_research_exploration/scripts/report.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python abs_research_exploration/scripts/verify.py
```

`explore.py` reads the existing opportunity cache and 2025 leaderboards by reference, reconstructs the permitted-game raw inventory denominator, audits score orientation, and writes tables and seven PNG/SVG figures. `inventory_tests.py` checks joint last-inventory and phase interactions and verifies its primary-model refit against the saved effect. `verify_prior.py` is the earlier independent verifier adapted to write its verification report here; it does not refit or overwrite prior work. `report.py` regenerates the findings, audit, and numerical ranking. `verify.py` independently checks new arithmetic, model results, chronological partitions, links, and preservation. Actual run versions are recorded in [results/run_manifest.json](results/run_manifest.json). These scripts need the repository's existing `analysis/.venv`; installing or upgrading dependencies is unnecessary.

The data stay in their current locations, especially `results/abs_research_candidates/mlb_opportunities.pkl.gz`, its saved public AAA snapshots, and `results/longitudinal_abs/training_ruler_inputs.pkl.gz`. Pickle inputs are trusted local project artifacts, not downloaded executable objects. The new directory is not a standalone raw-data distribution. No season-size datasets or model objects are duplicated. Numeric reruns should agree within floating-point tolerance; image and gzip metadata bytes may vary. See [results/input_hashes.json](results/input_hashes.json) and [results/query_ledger.json](results/query_ledger.json).

All tables use proportions unless a column explicitly says percentage points. Defensive opportunity models represent a shared fielding decision; initiator-level pitcher/catcher samples are reported separately. Geometric estimated errors are not official ABS truth on unreviewed calls. See figure `.txt` captions for each plot's population and uncertainty.
