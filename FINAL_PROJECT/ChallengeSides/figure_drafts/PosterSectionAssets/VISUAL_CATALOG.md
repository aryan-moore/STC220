# ChallengeSides — Poster Visual Library

24 candidate visuals (3 per poster section) for the ABS challenge-inventory study. This folder contains **standalone graphics only**: no poster layout, mockup or slides. Every empirical number is read from saved, audited research tables. Nothing was refit or retested, no new analysis was run, and the reserved data were not accessed.

![Contact sheet](VISUAL_CATALOG_contact_sheet.png)

`VISUAL_CATALOG_contact_sheet.png` shows all 24 candidates at thumbnail size. Full-resolution files are in the section folders.

## Shared conventions

| | |
|---|---|
| **Size** | Every figure is 10 × 6.25 in. PNGs are 300 dpi (3000 × 1875 px), plus vector SVG (editable text) and PDF. A 10-inch figure fits about one column of a 40 × 30 in poster. |
| **Roles** | **Batting = blue `#2f6db5`, circles.** **Fielding = Princeton orange `#e77500`, squares.** Both colors pass a colorblind-separation check. Shape and text labels repeat the encoding, so color is never the only cue. |
| **Inventory** | Hollow marker = 2 challenges left. Filled marker = 1 left. |
| **Cross-role / sample-level** | Neutral charcoal diamonds. Reserved sample = hollow or hatched marks. |
| **Status label** | The small gray kicker above each title names the figure type: *Conceptual diagram*, *Observed rates/counts*, *Model-adjusted / Model estimate*, or *Frozen validation*. |
| **Scales** | Probability axes start at 0. Ratio axes use a log scale with a dashed reference line at 1. Difference axes have a dashed line at 0. |
| **Typography** | Avenir Next (falls back to Helvetica Neue or Arial). Titles 23 pt; nothing below 13 pt. |

## Index

| Section | A | B | C |
|---|---|---|---|
| 01 Background | ABS review flowchart | Batting vs fielding strike-zone schematic | Shared challenge bank ★ |
| 02 Research question | Role × inventory matrix (real counts) ★ | Contrast schematic | Research-question diagram |
| 03 Data & design | Data pipeline with counts ★ | Dataset overview | Opportunity composition |
| 04 Methods | Analysis workflow (+ smoother p = 0.144) | Context-adjustment schematic | Inning composition ★ |
| 05 Raw results | Raw rates with intervals | Within-role slope chart ★ | Raw rate differences |
| 06 Adjusted results | Adjusted probabilities | Absolute vs relative change ★ | Odds-ratio-ratio role contrast |
| 07 Validation | Development vs reserved ★ | Sensitivity forest ★ | Leave-one-team-out |
| 08 Takeaways | Three takeaways | Limitations diagram | Future-validation roadmap |

★ = recommended for the main poster. Each section's `README.md` gives, for every candidate: main message, status, data source, estimand and uncertainty method, recommendation, and the caveat that belongs in the poster text.

## Recommended set (8 graphics, in story order)

1. **01C Shared challenge bank:** the one concept a newcomer needs: batting and fielding draw on the same small bank. It replaces both 01A and 02C.
2. **02A Role × inventory matrix:** states the question as four cells, with the real development group sizes. The within-role → between-role logic is built in, so 02B is not needed.
3. **03A Data pipeline with counts:** the only graphic showing eligibility screening and the development/reserved split with actual counts. It covers what 03B adds.
4. **05B Raw slope chart:** what actually happened before modeling: fielding falls, batting is flat or uncertain.
5. **04C Inning composition:** uses real data to show why raw and adjusted batting differ (1-left chances come later). It sets up the reversal without the seven-stage ladder.
6. **06B Absolute vs relative change:** the headline role difference (−21% vs −40%). Placing it beside the ≈1-point absolute changes prevents the "twice as large" misreading.
7. **07A Development vs reserved validation:** the strongest evidence. It is the only quantity tested once on reserved games.
8. **07B Sensitivity forest:** the robustness evidence, including unfavorable comparisons and the non-significant original smoother test (p = 0.144). It keeps the poster honest about method sensitivity.

If space allows only six, drop 04C (describe the inning shift in text) and 07B (replace it with a sentence plus the p = 0.144 caveat). **08B** can stand in for written limitations. **06C** is a good substitute for 07A only if the poster omits the validation section.

## Caveats that belong in poster text (not in the graphics)

- 21% and 40% are **development-model probability declines**. They were not validated in the reserved games, which tested only the conditional odds-ratio ratio.
- An odds-ratio ratio is not a probability ratio.
- The reserved games come from the **same 2026 season**. Teams and players recur, and the freeze was self-sealed. This is not an external replication.
- The original designated empirical-smoother test was **not significant (p = 0.144)**.
- All results are observational associations, not causal effects or evidence about optimal challenge strategy.
- The historical development cohort (188,289) uses multiway working intervals with a t(29) reference. The matched cohort (188,046) and the holdout use the frozen game-cluster convention. 0.643 and 0.640 differ for that reason.

## Sources and reproducibility

- `scripts/build_all.py` regenerates everything: `.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/PosterSectionAssets/scripts/build_all.py`.
- `scripts/common.py` holds the style, data access and a `verify()` step. `verify()` checks every fact listed in the production brief against the tables and stops the build on any mismatch. It also checks that the per-inning table reproduces the audited group counts and mean innings.
- `source_values.csv` lists every plotted number with its source file and row.
- Inputs (read-only):
  - `ResearchSummary/DATA/{primary_results, robustness_results, holdout_results, summary_statistics, explanatory_details}.csv`
  - `HoldoutValidation/tables/{development_comparator, holdout_primary, development_pipeline_funnel, holdout_funnel}.csv`
  - `ChallengeSides/tables/raw_inning_distribution.csv`
  - `IndependentAudit/HoldoutReview/tables/holdout_comparison_summary.csv`
- Style reference: `~/Downloads/trevorfush_poster_DRAFT2.pdf`. Its academic look (orange-accented flowcharts) informed the style, but orange is reserved here for fielding, so diagram structure uses charcoal.

## Limitations of these visuals

- Role-specific odds ratios (batting OR, fielding OR) are not saved with intervals, so no figure shows them separately. 06C instead compares the saved raw and adjusted role contrasts.
- The per-inning table (`raw_inning_distribution.csv`) is a saved descriptive output of the corrected release but is not listed in the ResearchSummary manifest. Its totals and means were verified against manifest tables.
- The 08A mini-charts omit intervals for compactness (panels 1–2). Their full-interval versions are 06B and 05B/06A.
- The 603 "earlier training" games in 03B are taken from the count in METHODS_AND_ASSUMPTIONS.md. They are not analyzed here.
