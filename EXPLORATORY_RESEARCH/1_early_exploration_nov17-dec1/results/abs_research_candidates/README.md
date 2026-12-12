# ABS research candidates: reproducibility

Start with [project_comparison.md](project_comparison.md) and [recommended_project.md](recommended_project.md). Data audit: [feasibility_report.md](feasibility_report.md). Findings: [preliminary_results.md](preliminary_results.md). Prior art: [literature_review.md](literature_review.md). Public source provenance: [data_source_manifest.md](data_source_manifest.md).

All work is exploratory. No reserved records were used and no final test was run. Prior source/results/proposals remain unchanged. `original_file_hashes.json` protects the earlier project files; `data_manifest.json` retains source DB metadata and split hash. `query_ledger.json` contains exact queries and permitted IDs. Saved source snapshots and generated table/prediction/model artifacts are retained.

## Regenerate from repository root

Use the existing `analysis/.venv` (version pins in `requirements_abs_candidates.txt`). The public source files are already saved; do not redownload them for exact reproducibility. A live redownload is a new upstream snapshot. No third-party downloaded `.py` is executed.

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/prepare_abs_candidates.py
analysis/.venv/bin/python analysis/analyze_abs_candidates.py
analysis/.venv/bin/python analysis/followup_abs_candidates.py
analysis/.venv/bin/python analysis/bounded_abs_candidates.py
analysis/.venv/bin/python analysis/validate_heterogeneity_abs_candidates.py
analysis/.venv/bin/python analysis/support_abs_candidates.py
analysis/.venv/bin/python analysis/report_abs_candidates.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python analysis/verify_abs_candidates.py
```

`prepare_abs_candidates.py` is the only analysis module here that queries SQLite; it explicitly restricts every substantive query to the original 1942 permitted IDs. Reporting and validation use the saved nonreserved sample. Random seeds are fixed; numeric tables should reproduce to floating-point tolerance. Gzip/pickle/image container bytes and metadata need not be identical across Python/library platforms.

`analysis_design.json` records the initial design. `followup_design.json`, `probability_check_design.json`, `heterogeneity_validation_design.json`, and `opportunity_probability_check_design.json` label subsequent exploratory checks. They do not retrospectively make exploration confirmatory. The guarded downloader refuses external 2026 MLB datasets and combined CSVs. Its existing-source URLs and checksum manifest describe the obtained inputs.

Figures are PNG and editable SVG with individual `.txt` captions. Tables include all prespecified challenge thresholds, sparse/boundary fits, negative predictive comparisons, model diagnostics, phase support, and the adverse game-resampling heterogeneity diagnostic. The latter is not a latent-ability confidence interval. The final verification report documents completed checks and their limits.
