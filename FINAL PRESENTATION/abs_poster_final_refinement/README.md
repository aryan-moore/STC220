# The Last Challenge: final readability refinement

Print **poster_abs_refined.pdf** at **40 inches wide × 30 inches high**. It preserves the audited poster's three-column structure and scientific narrative while emphasizing the empirical contribution, larger graphs, black typography and clearer labels.

**poster_abs_refined.svg** is the editable vector source. **poster_abs_refined_preview.png** is a **12,000×9,000, 300-dpi** preview. The embedded-font vector PDF is the preferred printing file. No native Illustrator/PowerPoint GUI test is claimed.

`figures/` contains six complementary exhibits as PDF/SVG/PNG: three behavior small multiples, larger event-retention bars, individual rule relaxations, paired count heatmaps, the before/after estimate, and the sensitivity plot with three previously audited pooling points. The first exhibit retains all twelve absolute CIs and six difference CIs. The scatter has all nine old rules, three consistent pooling rules and the full-population reference.

Read `novelty_and_design_notes.md` for the primary-source novelty comparison and editorial choices. `verification.md` gives numerical provenance, typography/contrast checks and preserved-source checks. Detailed pre-existing methods and literature are copied unchanged under `sources/`. Every earlier poster and research file remains unchanged; no protected outcomes were read.

## Reproduce

From the STC220 root:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_final_refinement/scripts/prepare.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_final_refinement/scripts/build.py'
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_poster_final_refinement/scripts/verify.py'
```

`prepare.py` checks frozen inputs and reads only existing audited numerical tables, not pitch-outcome caches or the database. `build.py` redraws the figures and poster from `results/chart_data.json`. It fits no models. `drawing.py` supplies shared PDF/SVG vector primitives and uses Arial regular/bold from the macOS Supplemental Fonts directory; adjust `FONT_DIR` on another system. Installed versions are recorded in `results/environment.json`.

The supplied small tables are sufficient to redraw the poster; full re-estimation uses the preserved scripts/caches in `abs_hostile_review/`. The point estimates and uncertainty are unchanged. `results/scatter_data.csv` and `results/count_figure_data.csv` provide the displayed values and retained denominators. `sources/user_brief.txt` preserves the requested refinement scope.

After visually inspecting regenerated renders, `scripts/package.py` can make the ZIP. It checks that the recorded visual-review hashes match the final PDF/SVG. Automated checks and simulated editorial reads do not establish publication priority, causal identification or actual human comprehension.
