# ABS statistical methods audit and presentation preparation

Completed December 8, 2026. Exploratory throughout. The existing poster and research handoff are unchanged. The 483 reserved games are excluded from outcomes, fitting, exploration and evaluation.

## Start here

- `01_Comprehensive_Methods_Audit.pdf` (12 pages) and editable `.txt`: estimands, exact sample construction, restored calls, pre-pitch inventory, geometry, full availability model, overlap target, fit versus fitness, support, selection/refitting, spatial analysis, inference, decomposition and originality.
- `02_Presentation_Reference_and_Defense.pdf` (6 pages) and editable `.txt`: reference sheet, glossary and 20 oral-defense answers.
- `remaining_weaknesses.txt`: prioritized unresolved assumptions and recommended defense.

## Requested deliverables

| Deliverable | File |
|---|---|
| Comprehensive technical report | `01_Comprehensive_Methods_Audit.pdf` |
| All primary raw/adjusted estimates, SEs and intervals | `results/primary_results.csv`; counts in `raw_counts.csv`; ESS in `effective_sample_sizes.csv` |
| Model diagnostic report | `model_diagnostic_report.txt`; `results/availability_model_diagnostics.csv`, `balance_all_features.csv`, `full_model_specification.csv`; spatial tables in `sources/spatial_*` |
| Complete sensitivity comparison | `results/sensitivity_consolidated.csv` (653 saved rows, 12 families; not independent replications); concise defense-yield rows in `results/primary_sensitivity_summary.csv` |
| Data and methodology flowcharts | `figures/01_sample_construction_flow.*`, `02_methodology_flow.*` |
| Figure interpretation guide | `figure_interpretation_guide.txt` |
| Statistical glossary | `statistical_glossary.txt` |
| Poster methods/results reference | `poster_reference_sheet.txt` |
| Twenty challenging questions | `oral_defense_20_questions.txt` |
| Remaining weaknesses | `remaining_weaknesses.txt` |

The balance figure is `figures/03_covariate_balance.*`. The existing direct spatial maps/curves are in the original `../abs_spatial_challenge_extension/figures/`; their numerical data, diagnostics and literature comparison are copied in `sources/`. They are audited/reused, not passed off as new independent confirmation.

## Main conclusion

The original primary results reproduce. Fine common cells retain 114,908/129,786 defensive opportunities, 797/3,103 requests and 198/1,799 official corrections. Holding the original fitted weighting function fixed, the one-minus-two correction difference moves from -5.410 to -0.440 per 1,000 calls. Most of this change comes from the represented population; refitting adds a smaller change. This is a specific event-coverage and estimand audit. It does not establish a causal effect of scarcity or identify the restricted estimate as less biased.

Overlap weighting, conservation, opportunity denominators and dynamic challenge decisions have prior literature. Our narrow contribution is documenting the magnitude/mechanism of event loss, verifying that it is not a mask/join error, and separating a target change from refitting. No first-in-literature claim is made.

## Reproduce

Run from the STC220 root with the existing `analysis/.venv/bin/python`. The original research repository is an input dependency; this folder is not a standalone replacement for its datasets. No new download or protected-outcome access is required.

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_METHODS_AUDIT_2026_12_08/scripts/01_reproduce.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_METHODS_AUDIT_2026_12_08/scripts/02_audit_existing.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_METHODS_AUDIT_2026_12_08/scripts/03_figures_and_scope.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_METHODS_AUDIT_2026_12_08/scripts/04_reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_METHODS_AUDIT_2026_12_08/scripts/05_finalize.py
```

The companion EV folder is needed only for the final policy/model-fitness comparison mentioned in the reports. The primary reproductions use original saved fits and influences, not reoptimized models. Numerical provenance is in `results/claim_source_index.csv`, the report source keys A1-A8, the sensitivity ledger's `source`/`source_csv_row`, and `results/repository_inventory.csv`.

## Scope and checks

Verified: original estimates/intervals, primary keys, masks, chronological inventory, transformed features/scores, retained denominators, event composition and fixed-fit bridge. Newly calculated: full-feature balance, missingness/fit summaries, narrow radius-mask diagnostic and consolidated provenance. Reused: spatial models and historical sensitivity analyses. Untested/unresolved: causal identification, private information, full primary penalty/geometry refits, legal eligibility during every exceptional condition, and preprocessing/exploratory-selection uncertainty.

Repository inventory covers file metadata; it is not a claim that every historical byte was manually reviewed. Sixteen poster PDF texts were inventoried; no poster was redesigned. Protected document hashes and pre-existing file metadata are checked in `results/final_verification.json`. Rendered final report pages are in `build/poppler/`; final PDFs retain embedded fonts. Dependencies are recorded in `requirements_snapshot.txt`.
