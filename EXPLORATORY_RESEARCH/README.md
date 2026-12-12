# Exploratory research

Everything tried before the final project, grouped into four phases in chronological order.
Each study folder has its own README (or `Short_Report.txt` / `decision.txt`) with its verdict.
Numbered prefixes give the order within a phase.

**How the topic evolved:** broad ABS feasibility studies (Nov) → screening 100+ ideas and
rejecting alternatives (Dec 1–4) → a first poster, *"The Last Challenge"*, on challenge inventory
and selectivity (Dec 2–7) → follow-ups comparing batting vs. fielding challenge behavior (Dec 7–8)
→ the **final project** in [`../FINAL_PROJECT/`](../FINAL_PROJECT/).

---

## 1. Early exploration (Nov 17 – Dec 1): `1_early_exploration_nov17-dec1/`

The original repository layout from before the December studies, kept together because its
folders link to each other. See its [README](1_early_exploration_nov17-dec1/README.md).

| Folder | What it is |
| --- | --- |
| `Research/abs/` | Nov 17 ABS decision package, first exploration, score/role study, first paper draft (Nov 29) |
| `Research/player_value/` | SEC (fictional 2026) player/team value tools, tests, roster exports |
| `analysis/` + `results/` | Code and outputs for the Nov 28 – Dec 1 feasibility studies: swing insurance, early-loss coordination, project selection, four new candidates, pitcher ABS dependence, inventory and winning, umpire early/late, inventory discovery, pitch behavior, trajectory research. **`results/exploratory_directions/game_split.csv` defines the train / exploration / reserved split used through the final project.** |
| `figures/`, `reports/`, `docs/` | Shared figures, feasibility PDFs and proposals, Nov 28 layout notes |
| `STC221_old_repo_copy/` | An older, separate git checkout of the same material (left unchanged) |

## 2. Topic screening (Dec 1 – 4): `2_topic_screening_dec1-4/`

Searching for a stronger paper topic. None of these replaced the ABS inventory work.

| Folder | Verdict |
| --- | --- |
| `01_abs_100_ideas/` | 100 ABS research ideas ranked; five proposals |
| `02_finalist_validation/` | Finalists #19, #29, #46 checked; recommended #29 (pitch-family transitions) |
| `03_idea29_final_validation/` | #29 too weak as the main paper → return to challenge inventory |
| `04_idea29_paper_gate/` | NO-GO for #29; recommended inventory/selectivity paper |
| `05_new_baseball_research_discovery/` | 100 new non-ABS ideas; best candidate "pitch surprise vs. execution" |
| `06_pitch_surprise_execution_pilot/` | Pilot of that idea: NO-GO |
| `07_simple_baseball_beliefs/` | Three simple hypotheses: H1 conditional go, H2/H3 NO-GO |

## 3. "The Last Challenge" inventory poster (Dec 2 – 7): `3_last_challenge_inventory_poster_dec2-7/`

The first full poster topic: how the comparison rule (which pitches count as comparable) changes
estimates of ABS challenge behavior when a team has one challenge left. It was replaced by the
final project after instructor feedback and the Dec 8 audits.

| Folder | What it is |
| --- | --- |
| `01_abs_inventory_paper/` | Inventory/selectivity paper draft: GO as an exploratory replication-and-extension |
| `02_abs_causal_feasibility/` | Can it be made causal (DiD / RD)? NO-GO |
| `03_abs_causal_phase2/` | Further quasi-experimental designs: none passed; keep the poster |
| `04_abs_methods_extension/` | Weighting and survival-analysis supplement |
| `05_abs_poster_v1/` | First poster package (Dec 5) |
| `06_last_challenge_poster_versions/` | Every later revision: robustness audit, hostile review, redesign, story revision, refinement, MLB-style final, Maloof and instructor revisions, submission version, supporting visuals. (`roster_analytics_poster/` inside is an unrelated Texas A&M roster poster.) |
| `07_abs_spatial_challenge_extension/` | Spatial (pitch-location) extension: support only, not a new claim |
| `08_research_handoff/` + `.zip` | Dec 7 consolidated handoff of this topic |
| `instructor_feedback/` | Instructor comments on the poster draft and the revision made in response |

## 4. Batting vs. fielding follow-ups (Dec 7 – 8): `4_challenge_role_followups_dec7-8/`

Follow-ups that moved the question to how inventory relates to challenges *by role*. Several
of these are direct inputs to the final analysis (see [`../FINAL_PROJECT/README.md`](../FINAL_PROJECT/README.md)).

| Folder | What it is |
| --- | --- |
| `01_abs_behavior_new_findings/` | Role asymmetry with Bayesian and wild-bootstrap checks. **Core input to the final project.** |
| `02_five_focused_investigations/` | Five focused questions (opponent inventory, etc.) and the analysis cache the final project reuses |
| `03_expected_value_extension/` | Expected value of a challenge |
| `04_methods_audit/` | Statistical methods audit + oral-defense prep for the earlier poster |
| `05_final_scientific_audit/` | Scientific audit that recommended the course correction; its CV folds are reused |
| `06_spatial_review/` | Spatial selectivity review |
| `07_defensive_value_check/` | Defensive scarcity and the value of a correction |
| `08_failure_origin_check/` | Does it matter who lost the first challenge? (not new; not pursued) |
| `09_statistical_methodology/` | Consolidated statistical methodology report |
