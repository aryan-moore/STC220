# Pitch-location / opposing ABS exhaustion feasibility

**Recommendation: do not commit to this as the final project.** The narrow question appears provisionally distinct, but estimates depend on the comparison and clean event support is poor. No final proposal was written.

- [Feasibility, overlap and recommendation](feasibility_report.md)
- [Literature and originality audit](literature_originality_audit.md)
- [Preliminary estimates and all geometry sensitivities](preliminary_results.md)
- [Methods and data quality](methods_and_quality.md)
- [Independent verification](verification_report.md)
- [Frozen exploratory design](analysis_design.json), [support-driven diagnostic note](support_diagnostic_note.json), [query ledger](query_ledger.json)
- [Raw delivery counts](counts_raw_delivered.csv), [tracked counts](counts_tracked_location.csv), [identity overlap](identity_overlap.csv), [support samples](support_samples.csv)
- [Adjusted effects](adjusted_effects.csv), [event effects](event_effects.csv), [event context changes](event_context_changes.csv)
- [Heatmaps](figures/01_location_heatmaps.png), [adjusted estimates](figures/02_adjusted_associations.png), [event study](figures/03_exhaustion_event_study.png), [composition/support](figures/04_composition_and_support.png)

All four figures have SVG and PNG versions with text captions. All new artifacts are isolated here and in `analysis/pitcher_location/`. Preparation queries only the frozen 603 training and 1,339 exploration IDs. Earlier pitch-record artifacts containing reserved games are never opened. No reserved evaluation, final protocol freeze, proposal commitment or ownership change occurs.

## Reproduce from repository root

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/pitcher_location/prepare.py
analysis/.venv/bin/python analysis/pitcher_location/analyze.py
analysis/.venv/bin/python analysis/pitcher_location/report.py
analysis/.venv/bin/python -m unittest discover -s analysis/pitcher_location -p 'test_*.py'
analysis/.venv/bin/python analysis/pitcher_location/verify.py
```

Dependencies are pinned in `requirements.txt`. SQLite source metadata, permitted IDs, sample hashes and preservation checks are saved. No new internet data are needed to reproduce numerical results; primary literature URLs are in the audit. Container metadata such as gzip timestamps or image software versions can vary, while tabular results should reproduce within floating-point tolerance.
