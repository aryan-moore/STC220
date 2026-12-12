# Final refinement verification

All numerical, preservation, typography, contrast and export checks passed. Rendered visual review is recorded separately in `results/visual_review.json`.

## Scientific values and original scope

- Reused 17 frozen audited inputs; no pitch-outcome caches or database outcomes opened, no model fit, no new hypothesis test, and no protected games analyzed.
- All twelve absolute behavior rates and their marginal 95% CIs agree with `sources/unified_outcomes.csv`. All six differences and intervals remain. Success differences explicitly use percentage points. Compatible frequency × success identities hold to numerical precision.
- The exact observed defensive retention fractions are 114,908/129,786 (88.5%), 797/3,103 (25.7%) and 198/1,799 (11.0%). The individually relaxed geometry grouping retains 1,764/1,799 (98.1%). Counts and labels agree with the audited source tables.
- All twelve count cells have checked opportunity and successful-challenge numerators/denominators. The heatmaps use one percentage per cell, with identical 0–100% color scales. The original 0–0 share is 482/1,799 = 26.8%; retained share is 181/198 = 91.4%. Full cell counts remain in `results/count_figure_data.csv`.
- The before/after contrast and original intervals remain −5.41 [−6.78, −4.04] and −0.44 [−1.07, +0.19]. The 91.9% figure is a point-magnitude calculation; the paired change is +4.97 [3.66, 6.28]. Refitted and cell-weighted supporting estimates are unchanged.
- All nine original sensitivity rules, three already computed individual pooling rules and the full before-restriction reference are shown. The added rules share the same full fitted weighting function and fit-aware clustered t(29) interval convention; the reference estimate/CI reproduces across both source calculations. `results/scatter_data.csv` contains every plotted number; `results/displayed_estimates.csv` records provenance. No additional significance or correlation claim was created.

## Readability and exports

- 40×30-inch one-page vector PDF, embedded Arial regular/bold, editable SVG with 208 real text objects, and a 12,000×9,000 pixel 300-dpi preview.
- Title: 100 pt; subtitle: 40 pt; contribution statement: 39 pt; section headings: 35 pt. Body is 24–27 pt; figures/annotations use 20–34 pt, plus 88-pt headline percentages. References/methodological footer: 18 pt. No font is smaller than 18 pt.
- Every nonbold explanatory label, caption, axis label and footnote is near-black (#111111). Colored bold text is restricted to meaningful emphasis. All permitted text colors meet a contrast ratio of at least 5.43:1 on the poster background; black heatmap labels meet at least 6.95:1.
- Retention bars increase from 108 to 180 points high. Three connected-point graphs replace the numerical arrows/table. Two side-by-side heatmaps replace multi-percentage count cells. Sensitivity axes and labels use black text, with all rules decoded.
- 759 words versus 882 in the audited foundation (13.9% fewer). No text-box overlaps; all extracted PDF text stays within page and column bounds; every SVG parses. Six standalone figures have PDF/SVG/PNG exports.

## Preservation and limits

Verified 6,694 pre-existing file size/mtime records and 86 prior poster/figure content hashes unchanged. Source data, earlier posters and all 483 protected games remain preserved. The novelty statement is an empirical contribution within this project, not a claim to invent overlap weighting, conservation or the target-population principle. Publication priority, causal identification, native-editor compatibility and real reader comprehension are not certified by these checks.
