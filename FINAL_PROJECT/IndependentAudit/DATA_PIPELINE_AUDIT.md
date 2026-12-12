# DATA PIPELINE AUDIT

Method: **independent rebuild from raw `Data/MLB.sqlite`** (`scripts/01_rebuild_from_raw.py`). I opened it read-only and queried only the 1,339 exploration games; the 483 reserved games were never queried. Bank replay, role assignment and request labeling are my own loop-based code, not Codex's vectorized cumsum. Then a row-by-row comparison with Codex's final cache (`EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz`).

## Bottom line
**Every one of Codex's 188,289 analytic rows appears in my rebuild with identical role, team, own bank, opponent bank, and request indicator (0 mismatches on each).** My rebuild has 328 additional rows, all non-requests, all position players pitching. Upstream code removed them deliberately (see ELIGIBILITY_AUDIT.md). No implementation error in inventory reconstruction, role assignment or outcome labeling was found.

## Source and filtering
| Item | Finding |
|---|---|
| Source | `Data/MLB.sqlite` tables `pitches` (Statcast columns) and `abs_challenges` (one row per review: team, challenger type, original/final call, `is_overturned`, `is_in_progress`). Filter `year=2026 AND game_type='R'`. |
| Allowed games | `results/exploratory_directions/game_split.csv`: 1,339 exploration / 603 training / 483 reserved. The analysis uses **exploration only**. The 603 training games are unused, a reasonable but undocumented scope choice. **No reserved game appears** in raw queries, the cache, or the review ledger (asserted). |
| Dates | 2026-03-26 to 2026-09-27 (matches Codex). |
| Duplicates | 0 duplicate pitch keys; 0 duplicate challenge keys; 0 in-progress reviews; 0 reviews unmatched to a pitch. |
| Ordering | Sorted by (game_pk, at_bat_number, pitch_number). Half-inning index never decreases within a game (0 violations), so at-bat order is consistent with game time. |
| Missing data | 107 regulation called pitches in 11 games lack plate/zone geometry and are dropped. **One of them is an actual review**, so one request is lost (documented by Codex). |

## Construction rules (verified)
- **Human call:** `original_call` from the review ledger when reviewed, otherwise `description` → {called_strike: S, ball/blocked_ball: B}. This is necessary because Statcast `description` can carry the post-review call. ✔
- **Role:** S → batting team opportunity; B → fielding team opportunity. ✔ All 2,604 batting requests were batter-initiated. Fielding requests split 3,006 catcher / 97 pitcher. 0 team–role mismatches.
- **Inventory before the decision:** each team starts at 2. A failed review (`is_overturned=0`) decrements the challenger's bank **after** that pitch. Successful reviews do not decrement. ✔ 0 challenges with zero bank, 0 negative banks.
- **Zero-inventory exclusion:** 14,320 called pitches (567 games) with own bank 0 are excluded; they contain 0 requests, as they should.
- **Extra innings:** 5,386 pitches in 121 games and 123 reviews are excluded. Regulation pitches from games that went to extras are retained. This avoids the extra-inning replenishment rule. Lee et al. and Pipping-Gamón et al. describe that rule differently ("additional challenge in every extra inning" vs. "restoration of one challenge when entering extras with none"); it is irrelevant here because extras are excluded.
- **Automatic balls/strikes and pitchouts:** excluded. Not opportunities.

## Independent counts
| Quantity | My rebuild | Codex |
|---|---|---|
| Raw pitches / games | 395,843 / 1,339 | 395,843 / 1,339 (`data_funnel.csv`) |
| Regulation pitches | 390,457 | 390,457 ("all 390,457 parent regulation event rows") |
| Regulation reviews: total / overturned / failed | 5,708 / 3,094 / 2,614 | not tabulated in ChallengeSides |
| Team-games | 2,678 | 2,678 |
| Batting opportunities bank 2 / bank 1 | 41,982 / 16,609 (pre position-player exclusion) | 41,936 / 16,567 |
| Fielding opportunities bank 2 / bank 1 | 92,599 / 37,427 | 92,465 / 37,321 |
| Requests B2 / B1 / F2 / F1 | 1,849 / 755 / 2,357 / 746 | identical |
| Overturned / failed among requests, B2 B1 F2 F1 | 942/907, 352/403, 1,364/993, 435/311 | overturns identical |
| Excluded records | 328 same-game position-player rows; 107 missing-geometry; 14,320 zero-bank; 5,386 extra-inning | consistent |

**Raw request rates:** batting 4.41% (bank 2) vs. **4.56% (bank 1)**; fielding 2.55% vs. 2.00%. **The raw batting rate is higher with one challenge left.** Codex discloses this in text but not in any figure.

## Count anomalies (game 824212, at-bat 43)
Raw sequence for that plate appearance: swinging strike at 0-0, swinging strike at 0-1, **swinging strike at 0-2 that does not end the PA**, foul, ball, foul, blocked ball, foul, then a **"ball" at 2-2 recorded as a walk**. If pitch 3 is recoded as a ball, every later count is consistent and the walk occurs at 3-2.
- **Cause:** an upstream source coding error (pitch 3 mislabeled). Ordering is fine and no record is missing.
- **Effect:** the three analytic rows (pitches 5, 7, 9; fielding, BOS, bank 1, no request) have counts one ball short. Pitch 3 may itself have been a missed fielding opportunity (one row).
- **Inventory and role:** unaffected (no review in that PA).
- **Headline:** excluding the three rows changes the OR ratio from 0.6434577 to 0.6434578. No effect. Codex's handling is appropriate.

## Classification
| Item | Class |
|---|---|
| Inventory, role, outcome construction | **Verified correct** (independent raw rebuild) |
| Lost reviewed pitch (missing geometry) | Data-source limitation (1 request) |
| Count anomaly | Data-source limitation; negligible |
| Exploration-only (training games unused) | Reasonable analytical decision; should be stated |
| Extra-inning exclusion | Reasonable analytical decision |
| Same-game fielder position proxy | Reasonable, but incomplete (see eligibility audit) |
| Technical-outage eligibility | **Unresolved:** no outage field exists; cannot verify |
| Upstream lineage (8 derived files) | Reproducibility risk. Mitigated by my raw rebuild matching exactly |
