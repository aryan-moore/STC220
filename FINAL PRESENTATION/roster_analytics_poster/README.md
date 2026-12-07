# Texas A&M roster analytics poster

Open **poster_roster_analytics.pdf** for printing. It is one landscape page, exactly **40 × 30 inches**, following the course schedule rather than the brief's fallback dimensions.

- **poster_roster_analytics.svg** is the editable source. Open it in Inkscape, Illustrator or another SVG editor. Text, axes, point marks and tables remain vectors. Use Arial to preserve text measurements.
- **poster_roster_analytics_preview.png** is the 8,000 × 6,000 pixel, 200 dpi preview. Print the vector PDF rather than enlarging the PNG.
- **figures/** contains five separate exhibits in PDF, SVG and PNG formats.
- **scripts/** regenerates the audited data and artwork. **results/** contains source tables, checks and hashes.
- **verification.md** maps every major numerical claim and chart to its source and records limitations.
- **sources/** preserves read-only snapshots of the connected draft board, official depth charts and submitted reports, retrieved December 6, 2026. These are course materials, not public NIL-market data.

This is the roster/NIL case-study poster requested in the new brief. It is separate from the ABS independent research poster. No existing poster, original dataset or research output was overwritten. The 483 protected ABS games were not accessed.

## Regenerate

Run from the STC220 repository root using the existing interpreters:

```sh
python3 'FINAL PRESENTATION/roster_analytics_poster/scripts/audit_data.py'
analysis/.venv/bin/python 'FINAL PRESENTATION/roster_analytics_poster/scripts/build_poster.py'
analysis/.venv/bin/python 'FINAL PRESENTATION/roster_analytics_poster/scripts/verify_exports.py'
```

The data step needs pandas, NumPy and openpyxl, the original `Data/FictionalSEC2026.xlsx`, and this repository's preserved inputs. The rendering step needs ReportLab, PyMuPDF and Arial regular/bold/italic TrueType fonts. The script currently uses the macOS Arial font directory. Adjust `FONT_DIR` for another system. Package versions are recorded in `results/environment.json`.

No network, database query, model fit or protected-data access is needed to regenerate. The connected snapshots intentionally freeze this version. Do not refresh or replace them without reconciling the claims and hash record.

## Limits and next action

The completed draft shows execution of the pitching priority and budget compliance. It does **not** establish superior future performance. No final simulation or evaluator result was found in the reviewed sources. Bat/Mix scores are inherited internal rankings; their raw training/validation pipelines were unavailable for independent replication.

The official depth chart leaves **Backup reliever 3** blank. Name an eligible roster pitcher in that source before finalizing the team submission. This task did not edit any connected sheet. The SVG is the editable design deliverable; no PowerPoint rendering or PPTX editability is claimed.
