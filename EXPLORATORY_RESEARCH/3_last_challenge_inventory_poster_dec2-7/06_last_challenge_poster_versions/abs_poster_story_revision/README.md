# The Last Challenge — research storytelling revision

Print **poster_abs_story_revision.pdf** at **40 inches wide × 30 inches tall**. This follows the course schedule. The earlier `poster_abs_redesigned.pdf`, its source, the original `poster_print.pdf`, and the completed robustness poster remain unchanged.

**poster_abs_story_revision.svg** is the editable source for Illustrator, Inkscape or another SVG editor. It contains grouped editable text and vector marks. **poster_abs_story_revision_preview.png** is the 8,000 × 6,000 pixel, 200 dpi preview. Use the embedded-font vector PDF for print.

The three columns answer three questions, read down each column before moving right:

1. **What changes with one challenge left?** Compact ABS mechanics and the selectivity hypothesis lead into adjusted absolute rates for both roles. All three outcomes and all six one-minus-two differences retain their 95% clustered intervals. The higher-success conclusion is specific to defense; batting success remains uncertain.
2. **What does a comparable-situation restriction retain?** The dominant exhibit shows 88.5% of defensive opportunities, 25.7% of review requests and 11.0% of successful challenges. The twelve-count heatmap gives retention rates and kept/original counts, rather than only showing composition percentages.
3. **How does the estimated association change?** The original weighting model gives −5.41 before restriction and −0.44 afterward. The resulting 91.9% smaller estimated gap is a description of point-estimate magnitude. Paired uncertainty, alternative weighting choices and all nine comparison rules remain visible.

`figures/` contains the five primary numerical exhibits as PDF, SVG and PNG. `diagnostics/` contains the additional observed strike-zone-location comparison. That plot remains supporting material because it is less explanatory than the count heatmap; see `geometry_assessment.md`.

## Reproduce

From the STC220 repository root:

```sh
analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_story_revision/scripts/prepare.py'
analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_story_revision/scripts/build.py'
analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_story_revision/scripts/verify.py'
```

`prepare.py` verifies and snapshots existing tables. It reads the already audited defensive cohort, checks its exploration-game IDs against the frozen split, and exports only the 1,799 successful-challenge locations needed for the requested diagnostic. It fits no model and introduces no matching rule or hypothesis test. The 483 protected game outcomes remain untouched.

`build.py` redraws the poster and figures from `results/chart_data.json` and `results/correction_locations.csv`, without needing raw game downloads or model fitting. Dependencies are ReportLab, PyMuPDF, pandas and Arial regular/bold. Adjust `FONT_DIR` in `scripts/drawing.py` on a different system. Installed versions are recorded in `results/environment.json`.

Read `verification.md` for numerical provenance and assumptions, `geometry_assessment.md` for the spatial investigation, and `review_notes.md` for the storytelling critique. These results are exploratory and reuse previously explored data. No independent validation or causal scarcity effect is claimed. SVG is the editable deliverable; no PowerPoint/Illustrator application testing is claimed.
