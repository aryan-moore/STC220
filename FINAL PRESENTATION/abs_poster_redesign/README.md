# The Last Challenge — ABS poster redesign

Print **poster_abs_redesigned.pdf** at **40 inches wide × 30 inches tall**, landscape, with no resizing. The course schedule explicitly specifies this size. The original `FINAL PRESENTATION/poster/poster_print.pdf` remains unchanged.

**poster_abs_redesigned.svg** is the editable source for Illustrator, Inkscape or another SVG editor. It contains real text and vector shapes, grouped by column and figure. Arial regular and bold preserve the measured layout. **poster_abs_redesigned_preview.png** is the 8,000 × 6,000 pixel, 200 dpi preview. Use the vector PDF for printing.

## Reading order

Read down the entire left column, then down the middle, then down the right. The numbered column headings make that order explicit.

1. **Compare one versus two remaining:** a shared-bank diagram, the cohort, and six overlap-weighted contrasts across requests, selected success and correction yield.
2. **Audit retained pitches:** opportunity/request/correction coverage, the exact reference cell definition, and the same-fit restriction bridge with paired uncertainty.
3. **Explain and test:** correction composition by count, all nine predefined support rules, and the bounded conclusion and limitations.

The redesign keeps the original title and empirical story. It redraws the original three-outcome, retention/bridge and count-composition exhibits with larger type and thicker interval marks. The completed nine-rule audit qualifies the original near-zero restricted estimate. All six exhibits are supplied separately in `figures/` as PDF, SVG and PNG.

No new statistical models, hypothesis tests, datasets or validation samples were introduced. The 483 protected games remain untouched. Counts, estimates and intervals come from previously audited results; the scripts perform consistency checks and draw figures. No original research or poster file is overwritten.

## Regenerate

From the STC220 repository root:

```sh
analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_redesign/scripts/prepare.py'
analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_redesign/scripts/build.py'
analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_redesign/scripts/verify.py'
```

`prepare.py` checks original-source hashes and copies small existing tables/reports into `sources/`. `build.py` needs only `results/chart_data.json`, the drawing module, ReportLab, PyMuPDF and Arial fonts. It can redraw the poster and figures without raw game data or a network connection. Adjust `FONT_DIR` in `scripts/drawing.py` if Arial lives elsewhere. Installed package versions are recorded in `results/environment.json`.

The editable source is SVG rather than PPTX. No native PowerPoint or Illustrator application rendering is claimed. Author line: Aryan Moore, matching the existing audited ABS version. Princeton University and STC 220 follow the supplied project affiliation. No unverified collaborator or advisor line is added.

Read `verification.md` for every figure's source, uncertainty interpretation and scientific limits. The earlier audit and oral defense remain available in `../final_robustness_audit/`.
