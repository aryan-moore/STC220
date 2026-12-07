# Final ABS Robustness Audit

Read `final_decision.md`, then `matching_sensitivity.md`, `influence_audit.md`, `raw_vs_adjusted_explanation.md` and `claims_and_limitations.md`. Poster changes and use limitations are described in `poster_revision_recommendations.md`; oral answers and timed scripts are in `presentation_defense.md`.

The separate [revised print PDF](poster_revised.pdf), [editable slide](poster_revised.pptx), and [preview](poster_revised_preview.png) preserve the 40 by 30 inch format. The original poster remains unchanged in `../poster/`. The revised copy uses the known author/course line “Aryan Moore, STC 220” and omits unverified university/department/advisor fields. Confirm any collaborators and exact affiliation before printing; see `poster_identity.json`. Native PowerPoint application rendering is not verified. Use the visually checked vector PDF for print.

`protocol.md` was frozen before alternative outcomes. `results/` contains all 18 role/rule results, full feature balance and ESS, all game/pitcher/catcher/team influences and deletion diagnostics, and exact composition decompositions. `figures/` contains exactly four diagnostic figures, each PNG/PDF/SVG. Original research and the fallback poster remain unchanged.

From the STC220 root, use the existing environment:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/audit.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/verify.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/rate_uncertainty.py'
MPLCONFIGDIR=/private/tmp/stc220_final_audit_mpl OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/figures.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/reports.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/poster.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/final_robustness_audit/scripts/finalize.py'
```

The frozen inputs must match their hashes. Do not rerun `freeze.py` or alter the protocol to fit the outcomes. These scripts only write inside this audit folder. They depend on the original repository and permitted caches rather than a standalone raw-data download. The audit fits no new models. It uses paired fit-aware analytic working intervals, conditional on masks and preprocessing, and not a full-pipeline bootstrap. Installed numerical package versions are already recorded in the earlier methods supplement.
