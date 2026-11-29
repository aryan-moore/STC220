# Saved research results

Study directories contain their own tables, designs, provenance, and verification
records. The [research index](../Research/README.md) links the latest feasibility
studies and the separate ABS study packages.

| Study family | Results |
| --- | --- |
| Initial schema and inventory audit | [Report](phase1_phase2_report.md) · [Schema](schema.md); related audit CSVs remain at this directory's top level |
| Original research-direction comparison and frozen game split | [exploratory_directions/](exploratory_directions/) |
| Defensive inventory | [defensive_inventory/](defensive_inventory/) |
| Trajectory research and later audits | [trajectory_research/](trajectory_research/) · [trajectory_audit_v2/](trajectory_audit_v2/) · [trajectory_development_v3/](trajectory_development_v3/) |
| ABS candidate evaluation | [abs_research_candidates/](abs_research_candidates/README.md) |
| Equity and boundary composition | [abs_equity_feasibility/](abs_equity_feasibility/README.md) · [abs_boundary_exploratory/](abs_boundary_exploratory/README.md) |
| Late-game, longitudinal, and pitcher location studies | [late_game_abs_research/](late_game_abs_research/README.md) · [longitudinal_abs/](longitudinal_abs/README.md) · [pitcher_location_abs/](pitcher_location_abs/README.md) |
| November 28 feasibility studies | [Swing decisions](abs_swing_insurance_2026_11_28/RUN.txt) · [Coordination](early_abs_coordination_2026_11_28/RUN.txt) · [Statcast projects](project_selection_2026_11_28/) |

The initial full-season audit predates the protected-game restriction. Do not load
its pitch-level cache for new model selection. Authorized ABS analyses use only
the frozen 603 training and 1,339 exploration games; the 483 protected games stay
excluded. Source databases and pitch caches were not opened during the cleanup.

Historical manifests retain the paths and source hashes recorded at their original
run. The [reorganization record](../docs/REPOSITORY.md) documents subsequent path
changes without rewriting those scientific records.
