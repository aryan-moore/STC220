# The Last Challenge — professional MLB research poster

Print **poster_abs_mlb_final.pdf** at **40 inches wide × 30 inches high**. The three-column composition contains six borderless research sections, read down each column before moving right. It uses the verified `poster_abs_refined.pdf` research and preserves all earlier versions.

**poster_abs_mlb_final.svg** contains editable text and vector marks. **poster_abs_mlb_final_preview.png** is a 12,000×9,000 pixel, 300-dpi preview. The embedded-font vector PDF is the printing file. No native Illustrator/PowerPoint editing test is claimed.

The layout emphasizes the empirical event-retention and restriction results. It reduces text and duplicate numerical displays, enlarges the graphs, and highlights important sensitivity cases while retaining all points/intervals. There are no section boxes, borders or visible alignment grid. Gray is confined to secondary data marks and gridlines; all explanatory text is black.

`supporting_notes.md` contains the detailed methods, all twelve behavior means and six contrasts with original CIs, refit/cell results, all twelve sensitivity rules, complete count denominators and contribution limits. It distinguishes raw counts, adjusted rates, retention, conditional success and changed targets. `verification.md` records numerical, preservation and export checks. `results/visual_review.json` records the simulated executive, analyst, fan, professor and designer review.

## Reproduce

From the STC220 root:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_mlb_poster_final/scripts/build.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_mlb_poster_final/scripts/support.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_mlb_poster_final/scripts/verify.py'
```

Small frozen tables in `results/` and `sources/` are sufficient for redrawing. Original input/preservation checks require the existing repository. No pitch-level outcome files are opened and no models, hypotheses or protected games are analyzed. Fonts are Arial regular/bold from the macOS Supplemental Fonts directory; change `FONT_DIR` in `scripts/drawing.py` on another platform. The full original scientific audit remains unchanged in the earlier research folders.

The requested 20-minute limit was measured from 04:35:44 UTC; completion timing is recorded with the final verification. Actual reader comprehension and causal identification are not certified by a visual or automated check.
