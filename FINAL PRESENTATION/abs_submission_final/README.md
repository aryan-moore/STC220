# The Last Challenge - final submission

Use **am3125_finalposter.pdf** for submission. The user authorized the latest completed six-section `abs_mlb_poster_final/poster_abs_mlb_final.pdf` as the foundation. All previous versions remain unchanged.

- `am3125_finalposter.pdf`: one 40 x 30 inch vector page with embedded fonts.
- `am3125_finalposter.svg`: editable text and vector shapes; Arial font family.
- `am3125_finalposter_preview.png`: 12,000 x 9,000 pixels at 300 dpi.
- `final_verification_checklist.pdf` / `.txt`: concise checks and unresolved limits.
- `supporting_notes.md`: complete methods, raw/adjusted estimates and CIs, exact support bands, count denominators, sensitivity key, interpretation and literature.
- `figures/`: six reusable vector PDF/SVG and PNG exhibits.
- `results/`: independent numerical checks, claim ledger, export checks, hashes and visual-review record.
- `sources/`: frozen supporting tables, prior audit reports and the submission brief.

The composition remains three columns read top-to-bottom, then left-to-right. The revision clarifies prior work, motivation, exact groups, weighting/balance, marginal versus difference intervals, retained/original counts, the mechanism of sparse support, the two 0-0 denominators, and fixed-function population changes. Secondary sensitivity points and all original confidence intervals remain. No new research or analysis search was conducted.

## Reproduction

From the STC220 project root, using its existing Python environment:

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/audit_numbers.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/build.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/support.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_submission_final/scripts/verify.py"
```

Inspect the full-page and three close-up renders under `build/`; record their final PDF/SVG hashes in `results/visual_review.json`. Then run `scripts/reports.py` and `scripts/package.py` with the same interpreter. Reports/package scripts require a visual-review record matching the final artifact hashes. The database and exploration-only caches remain local project inputs; this is not a standalone raw-data downloader. Fonts use the existing macOS Arial installation. SVG editability is structurally verified; no native-editor round trip is claimed.

## Reading the conclusion

This is an exploratory, measured example of unequal event coverage under a particular support rule. Conservation has prior research; target changes under restriction are established statistics. The contribution is the observed degree, geometry/count structure and constant-function estimate bridge in ABS data. It does not identify a causal challenge-availability effect, an optimal strategy or runs/wins gained. The 483 reserved games were not used for confirmation. Working intervals omit support/preprocessing and research-selection uncertainty.

The Princeton poster guide informed visual hierarchy, logical flow and concise text: https://libguides.princeton.edu/posters. Desk reviews against the executive, researcher, professor and designer questions are not actual audience tests or an assurance of a course grade.
