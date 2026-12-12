# ABS equity feasibility package

Start with the [basic summary and diagnosis](executive_summary.md).

- [Literature and originality](literature_review.md)
- [Data audit](data_audit.md)
- [Sample construction and methods](sample_construction.md)
- [Actual preliminary results](preliminary_results.md)
- [Feasibility assessment](research_feasibility.md)
- [Recommended question](recommended_question.md)
- [Independent verification](verification_report.md)

Figures 1–5 are in `figures/`, each as PNG, SVG and a denominator/uncertainty caption. Scripts are in `analysis/abs_equity/` relative to the project root. The SQLite source is read-only and every outcome query includes the 1,942 permitted IDs. Reserved IDs are exclusion metadata only. Dependencies are pinned in `requirements.txt`.

Reproduce from the project root:

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/prepare.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/analyze.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/model_diagnostics.py
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/report.py
analysis/.venv/bin/python -m unittest discover -s analysis/abs_equity -p 'test_*.py'
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python analysis/abs_equity/verify.py
```

Numerical outputs condition on training-defined cutoffs, the existing training-only run-stake ruler, and retained common-support weights. The later logistic diagnostic is disclosed in `model_diagnostic_note.json`. No final-test evaluation or final confirmatory protocol is included. No external 2026 game outcomes are inputs.
