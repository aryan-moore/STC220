# Reproducibility notes

## Scope

This version finalizes a selected exploratory study. It does not rerun topic selection, revise the scientific specifications, or treat exploration as independent confirmation. Statistical inputs come from the preserved `results/abs_equity_feasibility/`, `results/abs_boundary_exploratory/`, and `Research/abs/decision_2026_11_17/v2_instructor_review_2026-11-17/` packages. The final paper's point estimates and intervals are the saved estimates. Figures are presentation redraws from saved tables; unchanged original figure copies are retained in `sources/original_figures/`.

## Authorization and input lineage

- Frozen partition: `results/exploratory_directions/game_split.csv`, 603 training, 1,339 exploration, and 483 protected game identifiers. Protected identifiers are exclusion metadata; their pitch/challenge records are never read.
- Only pitch-record input to final verification: `results/abs_equity_feasibility/called_sample.pkl.gz`, verified against `data_manifest.json` before reading. It contains 294,063 tracked ordinary calls from the authorized 1,942 games and no protected games.
- All focal estimates use exploration errors. Training establishes equal-batter median-span quantile cutoffs (633 hitters); no exploration correction outcomes select cutoffs.
- The original equity preparation queried only whitelisted 2026 games and reconstructed original calls and pre-pitch inventories. The final scripts do not query SQLite or open all-season outcome caches.
- The older 22-cell all-three-profile equity standardization is not the 23-cell extreme-group boundary decomposition. Final tables and figures use the latter when discussing the finer composition estimate.

## Final commands

Run from `/Users/aryanmoore/Documents/Classes/STC220` using the existing environment:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python Research/abs/final_paper_v1_2026_11_29/scripts/validate_science.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python Research/abs/final_paper_v1_2026_11_29/scripts/build_assets.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python Research/abs/final_paper_v1_2026_11_29/scripts/render.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python Research/abs/final_paper_v1_2026_11_29/scripts/verify_package.py
```

`validate_science.py` checks fixed definitions and saved results. It independently rebuilds geometric classifications, profile cutoffs and exceptions, denominator/numerator counts, common support, decomposition estimates, and game/batter influence-function intervals. It does not fit regressions or test alternative hypotheses. The retained grid is checked as a fixed sensitivity set, without selecting a preferred row.

`build_assets.py` reads saved tables and independent count checks, copies statistical sources, and redraws four scientific figures. It does not read the pitch cache or fit a model. `render.py` builds PDFs/HTML from the complete Markdown sources and renders every PDF page for inspection. `verify_package.py` checks numerical claims, asset lineage, links, text layout, completeness, and preservation.

The commands write only inside this new versioned directory. Do not run the older analysis/report/verification entry points merely to package this paper: some write historical manifests or depend on pre-reorganization paths. Their scientific methods were inspected, and their original outputs remain unchanged.

## Definitions and inference

Main radius 1.45 inches; ambiguity buffer 0.5 inches; five boundaries with batter-relative horizontal sides and separate corners. Main outcome is actual official batter corrections divided by all estimated adverse errors, including exhaustion. Positive inventory is a separate proxy-defined population, not verified legal eligibility. Full and 23-cell decompositions have their own populations, shares, raw gaps, and uncertainty.

The delta method includes estimated cell shares and correction rates jointly. For each scalar, the reported variance is the largest of game-only, batter-only, and two-way (game + batter - game-by-batter) cluster variances with cluster-count corrections. Pointwise intervals use 1.96 standard errors. They condition on cutoffs, geometry, support cells, and selected research direction. No global multiplicity or causal guarantee is claimed.

## Files, dependencies, and rendering

`audit/scientific_verification.json` records scientific checks. `audit/preservation_before.json` records all earlier file sizes/mtimes and selected small text/CSV hashes without opening full-season pitch records. `audit/asset_provenance.json` records unchanged source-table/figure copies. The final package manifest fingerprints deliverables and scripts. No SQLite indexes or source data are changed.

`requirements.txt` and `audit/environment.json` record the actual dependency versions. Times New Roman files from macOS are embedded in the PDF; fonts are not redistributed in the package. Matplotlib provides the scientific plots. PyMuPDF renders PDF QA images because Poppler is unavailable on this host; every final page is visually inspected, with text-boundary and extraction checks supplementing visual review.

The private/local pitch cache is not duplicated in the submission package. Rebuilding its original upstream extraction requires the preserved authorized local data and original methods; the package itself provides the saved numerical tables and final verification code. No external pitch data are downloaded. Reference browsing supplies literature verification only.
