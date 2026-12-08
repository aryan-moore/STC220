# Data and feasibility audit

Only cached exploration observations were used. The split manifest contains **483 protected games**; only their identifiers were read to enforce exclusion. No protected outcomes, raw database or new outcome feed was opened. The source cache has unique game/plate-appearance/pitch keys, no missing challenger margin, and 1,339 explored regulation games from March 26–September 27, 2026. All nine selected methodological analyses were attempted.

| role | opportunities | requests | games | catchers | pitchers |
|---|---|---|---|---|---|
| Batter | 58503 | 2604 | 1339 | 110 | 791 |
| Defense | 129786 | 3103 | 1339 | 110 | 802 |

Defense includes 3,006 catcher and 97 pitcher requests; their sum equals all 3,103 defensive requests. Catcher-specific outcomes use the initiating role. Observation count is not independent sample size: there are 30 teams, 110 observed catchers, 812 pitchers and repeated opportunities within games/players. Team and game dependence can materially change uncertainty.

Chronological defense prediction uses **88,641 training calls in 912 games** before August 1 and **41,145 test calls in 427 games** afterward. Two training-only expanding validations predict June and July. A game's rows never cross chronological partitions. Training catches 104 catchers; 95.4% of test opportunities have a previously observed catcher. Test months are no longer encoded as unseen categories. Time still requires extrapolation, and model calibration remains imperfect.

Fixed-window origin analysis: **23,276 calls, 424 requests, 1,102 games, 1,573 team-games**. After defense-origin failure there are 11,493 calls/182 requests; after batting-origin failure, 11,783/242. Inventory remains one; follow-up begins after the failure half-inning and stops by opportunity 20, second failure or regulation game end. Failed-review origin has structural role-cycle timing differences. Distinct-reviewer support remains inadequate for a teammate interpretation.

Arm angle is excluded because 94.7% is missing. Other numeric tracking uses training medians and missing indicators; no complete-case target change is introduced. No validated pre-pitch win-probability leverage index exists in these caches. Late-and-close is explicitly a proxy, not leverage.

## Empirical support before interpretation

| direction | group | n | events | target_n | target_events | target_coverage | event_coverage |
|---|---|---|---|---|---|---|---|
| A | 0 | 41936 | 1849 | 36024 | 1183 | 0.859023 | 0.639805 |
| A | 1 | 16567 | 755 | 14528 | 519 | 0.876924 | 0.687417 |
| A | 2 | 92465 | 2357 | 47613 | 1551 | 0.51493 | 0.65804 |
| A | 3 | 37321 | 746 | 19506 | 502 | 0.522655 | 0.672922 |
| B | 0 | 121617 | 2871 | 41961 | 444 | 0.345026 | 0.15465 |
| B | 1 | 8169 | 232 | 4404 | 59 | 0.539111 | 0.25431 |

A groups 0/1 are batting two/one, 2/3 defense two/one. B groups 0/1 are opponent available/exhausted. The A common target contains 117,671 observed calls and 3,755 requests (62.5% of calls and 65.8% of requests). B contains 46,365 calls and 503 requests (35.7% of calls and 16.2% of requests). These are target memberships; neighboring excluded observations can still contribute to smooth local estimates. The opportunity-only support rule does not select cells based on their outcomes.

Margins range approximately −96 to +20.7 inches. Smoothing clips the tails at −12/+6 and uses a 0.5-inch display grid; full-range distributional distances do not clip. The empirical methods deliberately sacrifice coverage to reduce unsupported comparison. They cannot validate whole-cohort equivalence or replace the previous estimand silently.

## Preservation

`results/preservation_before.json` records 8,127 pre-existing files outside environment/cache internals. `results/input_hashes.json` authenticates the exact authorized caches, split manifest and reused geometry source. The final verification checks preservation, all deliverables and numerical identities. All writes are inside this directory. No poster, PowerPoint or submitted course paper was created or modified.
