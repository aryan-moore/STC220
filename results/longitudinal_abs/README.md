# Longitudinal ABS allocation: final-decision package

- [Concise feasibility report and recommendation](feasibility_report.md)
- [Full-text literature audit](literature_audit.md)
- [Metric definitions, fitting uncertainty and limitations](metrics_and_methods.md)
- [Endpoint summary](endpoint_summary.csv), [monthly raw metrics](monthly_metrics.csv), [common-composition metrics](standardized_monthly_metrics.csv)
- [Within-player contrasts](within_player_contrasts.csv), [longitudinal support](longitudinal_support.csv), [training-ruler refits](training_ruler_refit_summary.csv)
- [Verification report](verification_report.md), [analysis design](analysis_design.json), [query ledger](query_ledger.json), [source manifest](source_manifest.json)

Three figures are saved as PNG plus editable SVG and individual captions under`figures/`. The conclusion is that neither current candidate has enough novelty for an originality-led final question; useful replication evidence is retained. No protected evaluation or test-set allocation change occurred. Earlier proposals and results remain unchanged.

## Reproduction

Run from repository root using the existing environment; exact dependencies are in[requirements.txt](requirements.txt). No new internet data are needed.

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/longitudinal/prepare.py
analysis/.venv/bin/python analysis/longitudinal/analyze.py
analysis/.venv/bin/python analysis/longitudinal/report.py
analysis/.venv/bin/python -m unittest discover -s analysis/longitudinal -p 'test_*.py'
analysis/.venv/bin/python analysis/longitudinal/verify.py
```

Preparation queries training 603 rows for run-value/leverage estimation and whitelisted training/exploration keys for pre-pitch context. Every query excludes reserved IDs explicitly by using the permitted list. The cached opportunity sample is independently guard-checked. There is no final-evaluation mode. Random seeds and all specifications are saved, with no exploration-driven hyperparameter search. Numerical results should reproduce within floating-point tolerance; gzip/pickle/image container metadata can vary across platforms.

The source papers were inspected as literature. No external full-season 2026 player/game data or published numerical results were imported into the analysis. The direct Pathak PDF resolved an initially inaccessible JavaScript viewer. Its season-learning section is the decisive novelty finding.
