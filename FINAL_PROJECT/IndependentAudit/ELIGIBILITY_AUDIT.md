# ELIGIBILITY AUDIT — position-player pitching proxies and count anomalies

Scripts: `scripts/01_rebuild_from_raw.py`, `scripts/02_low_speed_proxy_and_anomalies.py`, `scripts/03_exact_reproduction.py`. Outputs: `results/lowspeed_*`, `results/count_anomaly_*`, `results/exact_sensitivity_eligibility.csv`.

## Is position-player pitching ABS-ineligible?
Baseball Savant's ABS metric documentation (fetched 2026-12-08) lists among challenge-opportunity requirements: **"Exclusion: When a position player is pitching."** That is an *opportunity-count* definition. The page does not say that challenges are legally forbidden in that situation. Neither Lee et al. nor Pipping-Gamón et al. mention it. **Status:** under Savant's opportunity definition these pitches are not opportunities. Whether ABS challenges are *legally* unavailable during position-player pitching is **UNVERIFIED** (the MLB rule text was not obtained). Excluding them matches the official metric convention either way.

## Two different proxies (easily confused)
| Field | Rule | Applied? | Analytic rows affected |
|---|---|---|---|
| `possible_position_pitcher` (`analysis/four_new_candidates_2026_11_29/prepare.py:86-88`) | Pitcher appeared as `fielder_2..9` in the same game | **Yes.** Removed upstream via `ordinary` | 328 rows removed (88 batting, 240 fielding; 0 requests). Confirmed by my raw rebuild. All are recognizable position players (Vaughn, McKinstry, Trevino, Rogers, Tolbert…). |
| `possible_position_pitching` (`analysis/abs_inventory_pitch_behavior_2026_12_01/prepare.py`) | Pitcher-game **median release speed < 75 mph** | **No.** Flag only | 320 rows remain in the analysis (2 requests) |

The fielder rule misses position players who enter *only* to pitch, because the pitcher slot is not among `fielder_2..9`. The low-speed rule was meant to catch them.

## Is low speed a reliable position-player indicator? (independent check)
For each of the 33 flagged pitchers I counted plate appearances **as a batter** in the 1,942 permitted 2026 games (exploration + training; reserved games not queried). With the universal DH, a player with ≥10 PAs is a position player.

| Group | Pitchers | Analytic calls | Requests |
|---|---|---|---|
| Likely position players (≥10 PA; 10–337 PA) | 30 | **240** | **0** |
| **Genuine pitchers (0 PA)**: Carson Palmquist (10 G pitched), Tom Cosgrove (12 G), Ryan Yarbrough (28 G) | 3 | **80** | **2** |

- The proxy is about **75% precise by calls**. **One quarter of the flagged calls are real relievers** whose appearance-median velocity was 73–75 mph. That is not "position-player" pitching.
- **Both "flagged" requests came from real-pitcher appearances.** True position-player appearances contain **zero** requests in 240 calls. Combined with the 328 already removed, that is 0 requests in 568 calls.
- Thresholding is fragile: 100 other pitcher-appearances have median speeds of 75–80 mph.
- Recall is unknown. A position player throwing >75 mph median would be missed by the speed rule.

**Concentration:** flagged rows are 86% innings 7–9 (blowouts), 43% bank 1 (vs. 28% overall), 45 games, 27 teams (WSH 53 calls, mostly Palmquist/Cosgrove false positives).

## Effect on the headline (exact refits with Codex's code)
| Specification | n | OR ratio | 95% working interval |
|---|---|---|---|
| Primary | 188,289 | 0.6435 | [0.523, 0.792] |
| Drop low-speed 320 (Codex's sensitivity) | 187,969 | 0.6411 | [0.523, 0.786] |
| **Drop only the 240 verified position-player calls** (my check) | 188,049 | **0.6396** | [0.521, 0.785] |
| Drop 3 count-anomaly rows | 188,286 | 0.6435 | [0.523, 0.792] |
| Drop 320 + anomalies | 187,966 | 0.6411 | [0.523, 0.786] |

Codex's "excluding those 320 calls changes the OR ratio only to 0.641" is **reproduced exactly**.

## Assessment
1. **The concern does not threaten the main finding.** The largest movement is 0.004 on the OR ratio.
2. **Codex mislabels the sensitivity.** "Exclude low-speed proxy" removes 80 legitimate opportunities and 2 legitimate requests. The defensible correction removes the **240 verified position-player calls**. Under the Savant definition those are not opportunities, so arguably they belong in the **primary** exclusion. That change is justified by an external definition plus independent identity evidence, not by its effect on the estimate (which is negligible either way).
3. Do not describe low velocity as identifying position players. Report it as "low-speed screen, 75% confirmed by batting appearances."
4. **Count anomalies:** a source coding error in one PA (see DATA_PIPELINE_AUDIT.md). No effect on inventory, role or any headline.
5. **Remaining eligibility gap (unresolved):** technical ABS outages cannot be identified from the available tables (`abs_games.has_abs` is game-level only).
