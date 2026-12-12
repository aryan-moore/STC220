# ABS causal-design feasibility: decision package

**NO-GO for replacing the current STC 220 poster with a causal result.** The Triple-A policy design has better research potential than the RD proposal, and the necessary basic data exist. The present pilot does not establish credible identification or fully reconciled measurement. Keep `abs_poster_final/` unchanged.

The historical pilot covers **168 Friday games, 336 team-games, all 30 clubs, eight pre-policy and four post-policy weeks**. Its official-counter arithmetic DiD is −1.005 requests and −0.552 source-reported corrections per team-game. These are descriptive, not established policy effects. No assignment-valid causal confidence interval is available.

Read `design_comparison.md` for the decision, `did_feasibility.md` for the prioritized results, and `data_availability.md` for measurement problems. `rd_feasibility.md`, `identification_assumptions.md` and `literature_gap.md` complete the requested assessment. All numerical tables are under `tables/`; six diagnostic figures are under `figures/`, each SVG/PDF/300-dpi PNG. Download ledgers and frozen provenance are under `logs/`.

## Reproduction

The freeze in `scripts/common.py` was executed once and must not be overwritten. Existing `analysis/.venv` supplies dependencies. From the repository root:

```sh
analysis/.venv/bin/python abs_causal_feasibility/scripts/inspect_local.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/fetch_pilots.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/fetch_pilots.py --compact
analysis/.venv/bin/python abs_causal_feasibility/scripts/fetch_pilots.py --summaries
analysis/.venv/bin/python abs_causal_feasibility/scripts/parse_feeds.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/rd_pilot.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/did_pilot.py
MPLCONFIGDIR=/private/tmp/stc220_causal_mpl XDG_CACHE_HOME=/private/tmp/stc220_causal_cache analysis/.venv/bin/python abs_causal_feasibility/scripts/figures.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/reports.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/verify.py
```

Network steps require permission in a restricted environment; supplied caches make them unnecessary for reproducing the analysis. The targeted extension to 168 compact records was logged after the initial 12-game availability pilot. There was no season-wide pitch download, broad hypothesis screen, causal outcome RD, inventory IV, or longitudinal weighting model. Two small count regressions are explicitly descriptive team/calendar adjustments.

All 483 protected MLB games remain excluded. The MLB RD sample reuses already explored observations; the 2024 pilot estimates a different quantity and does not independently confirm the prior MLB inventory association. The preservation snapshot covers 3,243 pre-existing files, including the complete fallback poster package.
