# The Last Challenge: hostile review and revised poster

Start with `final_decision.md` and `academic_review.md`. The strongest defensible contribution is an exploratory audit of how a fine comparison rule loses correction-relevant baseball situations. It is not a causal discovery of challenge conservation.

Print `poster_abs_final_review.pdf` at **40 inches wide × 30 inches high**. `poster_abs_final_review.svg` is the editable vector source; text and marks remain editable in an SVG design application. `poster_abs_final_review_preview.png` is an 8,000×6,000, 200-dpi preview. Use the embedded-font PDF for printing. Earlier poster files remain untouched. No native PowerPoint or Illustrator editing test is claimed.

- `academic_review.md`: ruthless verdict and prioritized scientific/presentation weaknesses.
- `additional_analyses.md`: complete new mechanism audit, raw reconstruction, all relaxations, uncertainty, balance/ESS and accounting results.
- `methods.md`: exact unit, population, estimands, weights, support rule, mathematical identities and uncertainty limits.
- `literature_review.md`: primary-source comparison and limits on originality.
- `layman_audit.md`: jargon and expected five-second/30-second/five-minute readings, with real-reader testing explicitly outstanding.
- `figure_audit.md`: decisions and skeptical questions for every old and new exhibit.
- `oral_defense.md` and `oral_defense.pdf`: short presentation, 14 hostile questions and an observed worked example.
- `verification.md`: quantitative provenance, preservation, export and numerical checks.
- `review_scope.md`: reviewed source inventory, prior poster comparison and verified assignment dimensions.
- `figures/`: six main exhibits and four supporting diagnostics, each PDF/SVG/PNG.
- `results/`: full cell ledgers, 32-subset retention, all relaxations, every fitted design feature's balance, ESS, all 500×2×2 bootstrap draws, original numerical tables and claim ledger.
- `logs/`: original-file preservation inventory, input/poster hashes, raw SQL query ledger and verification.

## Reproduce

From the STC220 repository root:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python 'FINAL PRESENTATION/abs_hostile_review/scripts/run_all.py'
```

The scripts require the existing local authorized caches and read-only `Data/MLB.sqlite`; they are not a standalone downloader. The raw query explicitly whitelists only 1,339 exploration game IDs. All 483 protected games remain outside every outcome query/load. Input hashes are checked before work. `freeze.py` records the original baseline and must not be rerun to replace the audit's baseline. The bounded protocol was written before NEW diagnostics but after old results were known.

`audit_raw.py` independently reconstructs original calls, pre-pitch state, geometry and exact support. `mechanism.py` measures every declared relaxation and all 32 partition subsets. `inference.py` recovers the original model without refitting, including clustered influences and all balance/ESS diagnostics. `bootstrap_support.py` compares fixed/rebuilt support under game sampling with coefficients fixed. `diagnostics.py` creates supporting baseball figures. `assemble.py`, `reports.py`, `build_poster.py` and `review_scope.py` assemble the checked deliverables. `verify.py` tests numerical identities, estimates, output geometry and preservation. `package.py` creates the portable ZIP after verification.

Dependencies/installed versions are in `results/environment.json`. Fonts are Arial regular/bold from the system Supplemental Fonts directory, configurable in `scripts/drawing.py`. Figures and the poster use established vector plotting/drawing, not generated scientific imagery. A native SVG editor is needed for GUI editing; the supplied Python source reproduces the PDF directly.

Exploration is disclosed throughout. No additional model is fitted, no protected-data validation is claimed, no p-value is used to choose a story, and no earlier results are silently corrected or overwritten.
