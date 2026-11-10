# ABS research: Phase 1–2 findings

## Main finding

The local database supports reconstruction of batting-team challenge inventory. There are **705,016 delivered pitches from 2,425 ABS regular-season games in innings 1–9** after the documented exclusions. The zero-challenge group is observable; its comparability, rather than only its size, needs attention. No hypothesis tests or adjusted effects have been estimated at this checkpoint. These data do not yet support a conclusion for or against the original edge-targeting hypothesis.

## Database structure and availability

| table | rows | columns |
| --- | --- | --- |
| abs_challenges | 11,008 | 19 |
| abs_games | 2,540 | 8 |
| games | 14,901 | 15 |
| pitches | 4,375,215 | 124 |

All columns and declared keys are listed in [schema.md](schema.md), with machine-readable [schema.json](schema.json) and [schema.sql](schema.sql). `pitches` joins `abs_challenges` on `(game_pk, at_bat_number, pitch_number)`; `games` and `abs_games` join by `game_pk`. `pitches` has indexes but no declared unique pitch key. The other three tables declare their keys.

- Challenge data: role, team, challenger ID, original and final calls, overturned status, pending status, catcher, and edge distance. **No table stores pre-pitch challenges remaining.** `edge_distance_ft` is available only for challenged pitches and its provenance/sign convention is not documented in this workspace.
- Pitch data: `plate_x`, `plate_z`, `sz_top`, `sz_bot`, pitch type/name, description, events, count, inning, batter, pitcher, catcher (`fielder_2`), handedness, scores, and runners. The `umpire` field exists but is missing on 705,016/705,016 primary pitches; umpire-specific work needs another source. No direct glove motion, catcher framing score, position-player-pitching flag, or general challenge-eligibility flag was found.
- The pitch records span 2021–2026. Local 2026 regular-season coverage is 2026-03-25 through 2026-09-27, with 2,429 games and 716,787 pitch events. Postseason records run through 2026-10-28. The regular-season data span the season, but a date range and 2,429 local games do not establish a complete official schedule or complete pitch feeds. Reconcile game IDs against a final schedule before claiming full-season completeness. Spring/exhibition/All-Star/postseason records are outside the primary sample.

## Reconstructing inventory

Both clubs start with two challenges. Events are sorted by game, plate appearance, and pitch number. A successful challenge consumes none; a failed challenge reduces **the challenging team's** shared offensive/defensive inventory only after that pitch. Thus a team's failed catcher challenge also reduces its later batting inventory. The pitch that exhausts a team's last challenge is still in state 1. Inventories do not reset at a half-inning or pitcher substitution. This implements the [official rules](https://baseballsavant.mlb.com/abs).

Extra innings replenish an exhausted inventory to one at the inning's start. They are excluded here; their states remain unassigned. See [MLB's extra-inning explanation](https://www.mlb.com/news/abs-challenge-system-mlb-2026). No inferred extra-inning state enters the sample.

All 10,556 regular-season challenge events match unique pitch keys. The challenger team, role, player IDs, resolved result, and call change are checked. Game totals are reconciled to `abs_games`, and neither team's regulation inventory is allowed below zero. Unmatched events or unresolved/inconsistent logs quarantine the entire game. These checks detect internal inconsistencies; they cannot prove that an upstream source omitted no events.

The [pitch audit](pitch_inventory_audit.csv.gz) records every regular-season event, each team's pre-event inventory, the batting team's state, and exclusion reason. No-ABS games are excluded rather than assigned state 0. **Inventory is not identical to legal challenge availability:** position-player pitching and other pitch-specific restrictions are not identifiable here. The current counts describe remaining inventory; later availability analyses must resolve those restrictions.

## Sample sizes

`total_pitches` counts delivered pitches, excluding automatic balls/strikes but retaining genuine pitches with missing tracking. Ordinary called pitches are `ball`, `blocked_ball`, and `called_strike`; HBP, pitchouts, swings, and automatic calls are outside that called-pitch denominator. Unique catchers use the pitch-level `fielder_2`; missing IDs are excluded from unique counts.

| batting_challenges_before | total_pitches | unique_games | unique_pitchers | unique_catchers | called_pitches |
| --- | --- | --- | --- | --- | --- |
| 2 | 466,568 | 2,425 | 820 | 111 | 243,231 |
| 1 | 188,855 | 2,131 | 799 | 109 | 97,927 |
| 0 | 49,593 | 985 | 655 | 102 | 25,714 |

Games and players can appear in several states; these columns must not be added to obtain unique totals. The [counts CSV](challenge_state_sample_counts.csv) also gives all event totals, automatic-call exclusions, and tracking availability.

| exclusion_reason | pitch_events | games |
| --- | --- | --- |
| automatic_call_not_thrown | 1,761 | 655 |
| extra_innings | 8,767 | 209 |
| game_without_abs | 1,243 | 4 |
| included | 705,016 | 2,425 |

Exclusions are mutually exclusive and ordered; the primary sample plus excluded events equals 716,787. Games in this exclusion table overlap across reasons.

## Comparability and figures

Mean inning by state is 2: 4.12, 1: 6.16, 0: 7.30. The first observed zero-inventory pitch is in inning 1. This temporal imbalance means a raw difference can reflect starters versus relievers, fatigue, score, count, or player composition.

| lower_state | higher_state | games_with_both | lower_state_pitches_in_shared_games | higher_state_pitches_in_shared_games |
| --- | --- | --- | --- | --- |
| 0 | 2 | 985 | 49,593 | 159,634 |
| 1 | 2 | 2,131 | 188,855 | 385,099 |
| 0 | 1 | 976 | 49,015 | 83,666 |

Across the 108 inning-by-count cells, 107 contain all three states. Presence alone is not adequate precision. Inspect cell-level pitch and game counts in [sample_by_inning_count.csv](sample_by_inning_count.csv), plus [inning_count_overlap.csv](inning_count_overlap.csv); totals by inning and count are saved separately. Shared games improve comparisons but do not make inventory changes random.

![Sample availability](../figures/sample_availability.png)

![Inning and count composition](../figures/inning_count_composition.png)

Additional figures show [raw location heatmaps](../figures/pitch_location_preview.png), [location distributions](../figures/location_distributions_preview.png), and [pitch selection](../figures/pitch_selection_preview.png). They are descriptive previews with common scales and within-state denominators. No edge band was selected. Differences are unadjusted and cannot establish changes in targeting or causation. Full vector versions accompany every PNG.

## Data-quality findings and measurement limits

- Across the entire pitch table: 0 duplicated pitch keys and 0 rows with null pitch keys. For regular-season inventory reconstruction: 0 flagged issues; 0 pitch/game metadata discrepancies. Across all ABS games: 0 challenge-total reconciliation failures. Details are saved even when empty.
- 2 regular-season challenged pitches have inconsistent catcher IDs across tables. [catcher_id_discrepancies.csv](catcher_id_discrepancies.csv) preserves them. They do not alter team inventory, but require source review before catcher-level analysis.
- 10 2026 player ID/name mappings have multiple variants; see [player_identifier_variants.csv](player_identifier_variants.csv). Variants need review and are not automatically duplicate people. Games with recorded challenges despite `has_abs=0`: 1; see [abs_availability_flag_conflicts.csv](abs_availability_flag_conflicts.csv) for game types. No unavailable-flag game is admitted to the primary sample.
- Within the primary sample: 315 pitches lack an x or z coordinate; 315 lack a zone boundary; 0 have inverted/equal boundaries; 0 have invalid counts; 0 have nonfinite nonmissing locations. Missingness for **every database column** is in [column_missingness.csv](column_missingness.csv) (pitch-table scope: all 2026 events; other tables: all rows). [relevant_field_quality.csv](relevant_field_quality.csv) adds blank-string checks and primary-sample missingness.
- For challenged takes, the initial human call is recovered from `original_call`. A post-review Statcast description must not be treated as the initial umpire call. Unchallenged ordinary takes use their recorded descriptions. Official ABS final calls are observed on challenged pitches only, so their disagreement rates are selected by challenge behavior.
- [Statcast documentation](https://baseballsavant.mlb.com/csv-docs) defines 2026 locations at the middle of the plate and 2026 `sz_top`/`sz_bot` as ABS zone bounds. Vertical previews use `(plate_z - sz_bot)/(sz_top - sz_bot)`. This convention differs from older seasons. Coordinate/zone provenance in this particular import still needs raw-feed verification.
- The [ABS zone](https://baseballsavant.mlb.com/abs) is 17 inches wide with height fractions 27% and 53.5%. Its rectangle is distinct from the boundary for the baseball's center. No radius-adjusted distance, official decision reconstruction, or empirical borderline region is asserted here; verify the ball-radius convention and rounded-corner geometry against raw ABS rulings before computing those outcomes. Rounding and tracking uncertainty also matter.

## Next analysis checkpoint

First resolve catcher discrepancies, position-player pitching, and schedule/feed completeness. Use the inning/count tables to define comparable samples before examining test results. Then choose a small set of outcomes and report observed differences with game-clustered 95% intervals. Estimate detectable effects using game-level resampling and the actual overlap, rather than treating pitches as independent.

For umpire uncertainty, fit a location-call model on separate training games and evaluate it on held-out games; never define and test a borderline region on the same observations. Additional pitcher/catcher controls should depend on within-player state overlap. Separate existing framing becoming more valuable from a catcher actually changing behavior; catcher identity and called outcomes alone cannot identify glove behavior. [MLB's framing metrics](https://baseballsavant.mlb.com/abs-metrics-documentation) also distinguish initial calls from challenge value.

Inferential tests, p-values, confidence intervals, minimum detectable effects, and framing/umpire models are **deferred**, as requested, until this Phase 1–2 checkpoint is reviewed. The current result neither proves nor disproves the original hypothesis.
