# FILE MAP — STC220 workspace (as audited 2026-12-08 19:16–19:32 EST)

Snapshot: `IndependentAudit/snapshot/ChallengeSides_20261208T191609/` (all ChallengeSides text/tables/figures; `.npz` draws and mplconfig excluded). SHA-256 of all 99 ChallengeSides files: `results/snapshot_sha256.txt`. A re-hash at 19:32 showed **no change** during the audit. No Codex Python process was running. The Codex VS Code app-server was idle.

## Provenance chain of the headline result (verified)

```
Data/MLB.sqlite  (raw Statcast-style `pitches` + `abs_challenges`, 4.1 GB, read-only)
 └─ analysis/pitcher_location/prepare.py  → results/pitcher_location_abs/permitted_pitch_events.pkl.gz
     (inventory replay via analysis/abs_inventory.py; 1,942 exploration+training games)
 └─ analysis/abs_inventory_pitch_behavior_2026_12_01/prepare.py → results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz
     (adds the LOW-SPEED proxy `possible_position_pitching`: appearance median speed < 75 mph)
 └─ analysis/four_new_candidates_2026_11_29/prepare.py → results/four_new_candidates_2026_11_29/authorized_2026.pkl.gz
     (adds the SAME-GAME FIELDER proxy `possible_position_pitcher` and `ordinary`)
 └─ analysis/abs_inventory_discovery_2026_12_01/prepare.py → results/abs_inventory_discovery_2026_12_01/{authorized_pitches,opportunities}.pkl.gz
 └─ EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/scripts/audit_prepare.py → EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/logs/analysis_rows.pkl.gz (+ tables/denominator_flow.csv)
 └─ abs_poster_final/scripts/matching_audit.py → abs_poster_final/logs/audited_rows_{Batter,Defense}.pkl.gz
 └─ EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/07_abs_spatial_challenge_extension/scripts/prepare.py → EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/07_abs_spatial_challenge_extension/data/{Batter,Defense}.pkl.gz
 └─ EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/audit.py → EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz   ← FINAL ANALYTIC DATASET (188,289 rows)
 └─ EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/{common,role_models,grids}.py → results/{role_bayesian.csv, role_bayes_*.npz, team_meta_inputs.npz, wild_role_test.json, grid_*}
 └─ ChallengeSides/code/{core,audit,analysis,reconciliation,robustness,diagnostics,reports,figures,verify}.py → ChallengeSides/tables, figures, *.md
```

`ChallengeSides/code/core.py` imports `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/common.py`. That file `exec`s `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/analyze.py` as a module. The code chain is **three directories deep**, and the data chain is **eight derived files deep**. ChallengeSides cannot run without `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/`, `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/`, `results/`, and `analysis/.venv`.

## Classification

| Category | Paths |
|---|---|
| **Active research** | `ChallengeSides/` (docs, `code/`, `tables/`, `figures/`, `verification/`, `sources/`) |
| **Supporting dependencies: code** | `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/{common,role_models,grids}.py`; `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/analyze.py` (imported as a library); `analysis/abs_inventory.py`; `analysis/.venv` |
| **Supporting dependencies: derived data** | `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz`; `results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz`; `results/early_abs_coordination_2026_11_28/authorized_challenges.pkl.gz`; `results/exploratory_directions/game_split.csv` (defines the 1,339 / 603 / 483 split); `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/{team_meta_inputs.npz, role_bayes_*.npz, grid_*_arrays.npz, primary_tests.csv}`; `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/primary_tests.csv` |
| **Raw datasets** | `Data/MLB.sqlite` (pitches, abs_challenges, abs_games, games); `Data/TM.sqlite`, `Data/FictionalSEC2026.xlsx` (unrelated to this project) |
| **Derived datasets in the chain (intermediate)** | `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/07_abs_spatial_challenge_extension/data/*.pkl.gz`; `abs_poster_final/logs/audited_rows_*.pkl.gz`; `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/logs/analysis_rows.pkl.gz`; `results/abs_inventory_discovery_2026_12_01/`; `results/four_new_candidates_2026_11_29/`; `results/pitcher_location_abs/` |
| **Historical analyses (same question family, same games)** | `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/` (seven-test family, 15:28 Dec 8); `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/` (five-test family, 11:08 Dec 8); `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/`; `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/07_abs_spatial_challenge_extension/`; `ABS_FAILURE_ORIGIN_CHECK_*`, `ABS_DEFENSIVE_VALUE_CHECK_*`, `ABS_EXPECTED_VALUE_EXTENSION_*`, `ABS_METHODS_AUDIT_*`, `ABS_FINAL_SCIENTIFIC_AUDIT_*`, `ABS_SPATIAL_REVIEW_*`; `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/02_abs_causal_feasibility/`, `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/03_abs_causal_phase2/`, `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/04_abs_methods_extension/` |
| **Historical, other topics** | `abs_research_100_ideas/`, `new_baseball_research_discovery/`, `pitch_surprise_execution_pilot/`, `simple_baseball_beliefs/`, `finalist_validation/`, `idea29_*`, most of `analysis/` (66 entries) and `results/` (53 entries), `STC221/` |
| **Old poster materials** | `FINAL PRESENTATION/` (poster pptx/pdf, `abs_maloof_revision/`, plus a `research/` subtree that **duplicates** older analysis code); `abs_poster_final/` (symlinks into FINAL PRESENTATION); `am3125_instructor_revision.*`, `moorearyan_posterdraft_STFcomments.pdf` |
| **Unclear / duplicated** | `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/08_research_handoff/` and `ABS_RESEARCH_HANDOFF.zip` (111 MB; copies of older code/figures); `FINAL PRESENTATION/research/**` (second copy of `analysis/` scripts with identical names); `tmp/`; `figures/`, `reports/`, `docs/`, `Research/` (pre-ABS course materials) |

## Superseded or conflicting versions to be aware of
- **Two position-pitching proxies with different names:** `possible_position_pitcher` (same-game fielder rule, **applied**) vs. `possible_position_pitching` (low-speed rule, **not applied**). See ELIGIBILITY_AUDIT.md.
- **Two Holm families** testing the same role×inventory hypothesis on the same games: `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/primary_tests.csv` (p=0.00016, Holm 0.00081) and `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/primary_tests.csv` (H2 p=0.00025, Holm 0.00175).
- **Two "empirical smoothing" numbers:** 0.823 [0.632, 1.073] (historical, target resampled) and 0.823 [0.635, 1.067] (ChallengeSides, fixed target). Same point estimate.
- **Duplicated code copies** under `FINAL PRESENTATION/research/` and `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/08_research_handoff/` are not used by ChallengeSides. Do not edit them thinking they are live.

## Reproducibility from available files
Yes. All inputs exist, all 7 SHA-256 hashes in `ChallengeSides/sources/input_hashes.json` match the current files (checked 19:33), and I reproduced the primary fit exactly (see REPRODUCIBILITY.md). I also rebuilt the cohort from raw `Data/MLB.sqlite` independently and matched every row.
