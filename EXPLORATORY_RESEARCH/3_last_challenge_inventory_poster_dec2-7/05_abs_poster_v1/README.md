# Final ABS poster package

**Instructor-review poster with limited conceptual novelty.** The distinctive result is the audited effect of shared-support selection on the correction-yield comparison. See `originality_assessment.md`,`matching_audit.md` and `poster_story_recommendation.md`.

## Main files

- `poster_print.pdf`: vector 40×30-inch landscape poster, with embedded fonts.
- `poster_editable.pptx`: editable text/layout and three native charts with embedded data workbooks. Comparison panels are SVGs with PNG fallbacks and supplied source data.
- `poster_preview.png`: review preview of the PDF.
- `poster_content.md`: concise poster copy, including authorship placeholders.
- `figures/`: five scientific figures, each SVG, PDF and 300 dpiPNG.
- `figure_source_data.csv`: tidy values, intervals, units, populations and provenance for every plotted quantity.
- `tables/`: selection reasons, geometry/count/inning/bank/participant/team profiles, support, balance and estimator bridge.
- `verification_report.md` and `logs/`: numerical, provenance, preservation, format and visual checks.

The current connected course schedule explicitly says 30 in tall by 40 in wide. Its draft/final dates differ from the older local requirements review. We did not modify that older review or claim to have checked the current Canvas assignment. The files remain instructor-review drafts with author fields to fill before submission. No upload or instructor message was sent.

## Reproduce

From the repository root, use the existing`analysis/.venv`. On a fresh package, run`scripts/freeze.py` first; it refuses a second freeze. Then run, with`OPENBLAS_NUM_THREADS=1`:

```sh
analysis/.venv/bin/python abs_poster_final/scripts/matching_audit.py
analysis/.venv/bin/python abs_poster_final/scripts/diagnostics.py
analysis/.venv/bin/python abs_poster_final/scripts/annotate_bridge.py
MPLCONFIGDIR=/private/tmp/stc220_abs_poster_mpl analysis/.venv/bin/python abs_poster_final/scripts/figures.py
analysis/.venv/bin/python abs_poster_final/scripts/poster.py
analysis/.venv/bin/python abs_poster_final/scripts/reports.py
analysis/.venv/bin/python abs_poster_final/scripts/verify.py
```

After inspecting the final PDF preview and figures, record current artifact hashes in `logs/visual_review.json` and run `analysis/.venv/bin/python abs_poster_final/scripts/finalize.py`. This refreshes export checks and the delivery manifest while requiring that verified numerical tables and analysis code remain unchanged. A new export requires a new visual review.

Only two new models are fit: the frozen rich bank-propensity model on each role's shared rows. Full models and primary results are reused. The same-fit restricted-target comparator recovers the existing coefficients/feature basis rather than refitting the full model. Intervals include first-order fitting and target variation, conditioning on support and preprocessing. No new broad search or independent confirmation is claimed.

Spaces/Artifact tooling is unavailable, so the editable poster uses direct OpenXML with native charts and data workbooks. PDF composition preserves vector scientific figures. Numerical/source checks and package-structure checks do not substitute for a Microsoft PowerPoint visual check; the PDF and preview are separately rendered and visually reviewed. All 483 protected games remain excluded and earlier files are preserved.
