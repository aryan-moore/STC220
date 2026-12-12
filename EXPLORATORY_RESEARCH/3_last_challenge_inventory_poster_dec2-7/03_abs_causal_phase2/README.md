# Final ABS quasi-experimental feasibility study

**Retain the current poster unchanged. No new design passes the identification gate for a causal strategic-response replacement.** A narrow extra-inning access/count effect is available by a known-zero counterfactual; it is mechanical accounting, not a new scarcity or optimal-policy result.

The new replay finds **171 extra-inning games**, **112 exhausted team-games in 92 games** receiving a tenth-inning challenge, and **36 own-team requests / 17 successful corrections** in that inning. RD provenance is improved but the exact operational signed margin remains unverified. Sequential policy methods still lack credible exchangeability and verified outcomes for actions not chosen. No IV passes the audit.

Read `final_decision.md` and `method_comparison.md` first. The three detailed design assessments, IV matrix, identification diagrams and verified literature comparison are the remaining Markdown files. Numerical outputs are under `results/`; diagnostic plots are under `figures/` (SVG/PDF/300-dpi PNG); two bounded provenance downloads are under `sources/`.

## Reproduce

The original `scripts/common.py` freeze ran once; do not overwrite it. Use the existing environment:

```sh
analysis/.venv/bin/python abs_causal_phase2/scripts/fetch_provenance.py
analysis/.venv/bin/python abs_causal_phase2/scripts/audit_extra_sequential.py
analysis/.venv/bin/python abs_causal_phase2/scripts/provenance_context.py
analysis/.venv/bin/python abs_causal_phase2/scripts/accounting_effect.py
analysis/.venv/bin/python abs_causal_phase2/scripts/reports.py
XDG_CACHE_HOME=/private/tmp/stc220_phase2_cache MPLCONFIGDIR=/private/tmp/stc220_phase2_mpl analysis/.venv/bin/python abs_causal_phase2/scripts/figures.py
analysis/.venv/bin/python abs_causal_phase2/scripts/verify.py
```

Network access is unnecessary with supplied caches. The only new MLB download is permitted game 825000; the other download is static official UI code located from a saved 2025 Triple-A page. No season-wide 2026 leaderboard outcome data were requested. The old RD bandwidth/balance tests are reused and traced, not presented as new confirmation.

There are no causal outcome regressions, 2SLS, IPW fits, dynamic programming or reinforcement learning fits. The only new effect calculation is the explicitly limited known-zero review-count accounting, with working repeated-game/team cluster uncertainty. All 483 protected games are excluded. All 3,672 pre-existing snapshot files, including `abs_poster_final/`, remain unchanged.
