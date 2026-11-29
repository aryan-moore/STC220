# Data audit

November 17, 2026. New calculations use only the original 603 training and 1,339 exploration games. The existing 483 reserved game IDs are read solely to enforce exclusion. Full-season summary counts below come from the [earlier repository audit](../../../results/phase1_phase2_report.md), not new queries of reserved outcomes.

| Dataset | Availability and exact coverage | Content and use | Important limitations |
| --- | --- | --- | --- |
| `Data/MLB.sqlite`, `pitches` | Local, 4,375,215 rows across 2021–2026 in earlier audit; 2026 regular season March 25–September 27, 2,429 local games and 716,787 pitch events; postseason through October 28. | All pitch events, not merely challenges; 124 columns. New minimal read returns 573,061 events in 1,942 permitted games, March 26–September 27. | Date span is not schedule or feed completeness. Local import's upstream revision history is incomplete. No new full-season or external 2026 download. |
| `abs_challenges` | Local, 11,008 events in earlier all-game-type audit; 10,556 regular-season events. | Challenge key, team, initial/final call, result, role, challenger ID/name, catcher, pending status, edge-distance field. New inventory read explicitly whitelists permitted IDs. | Event-only table, no opportunity denominator; no stored pre-pitch inventory; event edge-distance convention insufficiently documented. |
| `abs_games` and `games` | Earlier totals 2,540 / 14,901 rows. | ABS-availability flag/event reconciliation; game context and venue metadata. | An availability flag cannot resolve every pitch-level outage or legal exclusion. |
| `results/abs_research_candidates/mlb_opportunities.pkl.gz` | SHA-256 verified; 273,270 opportunities, 8,246 challenges and 4,462 overturns; March 26–September 27, 2026. | 75 original derived/source columns; all eligible-side ordinary calls with positive reconstructed inventory; original split retained. | This is an inventory-supported proxy, excludes exhausted opportunities and extras; missing geometry on 115 rows. Two catcher discrepancies require attribution care. |
| Official 2025 AAA role boards and saved raw HTML | Saved in `results/abs_research_candidates/sources/`; embedded parameters verified 2025 / AAA / regular season. | 881 batter, 179 receiver and five isolated pitcher records. Counts, player IDs, teams/orgs, usage and success aggregates; useful for matching and EB. | No event dates, locations, within-season splits, official complete season game count, or true perception labels. Catcher board mixes fielding initiators. Pitcher board is unusable for exposure comparisons. |
| Official 2025 AAA feed pilot | Saved June 1 schedule and one game feed, game 781501, June 1, 2025. | 352 pitches, coordinates, team review details; demonstrates a possible future event source. | Seven event-level and two play-level review objects are not nine verified unique ABS requests. Initiating player identity absent from reviewDetails. One game does not establish season coverage. |
| `results/longitudinal_abs/training_ruler_inputs.pkl.gz` | 175,545 regulation pitch states from the 603 training games; new ruler restricts to games through April 30. | Pre-count/base/out state and completed-half remaining runs; no new large raw query needed. | Training outcomes only; model shrinkage, completion restrictions and truncation affect run stakes. New evaluation is May–September only. |
| `Data/TM.sqlite` | Local ~20 GB tracking database; schema plus one metadata row inspected read-only. | Tracking and positioning tables; college data used by other course work. | No challenge log or ABS opportunity field identified in its pitch schema. Not evidence for 2025 AAA or 2026 MLB challenge coverage. No expensive table scan performed. |

## Source provenance

The official [AAA 2025 dashboard](https://baseballsavant.mlb.com/abs?gameType=regular&level=aaa&year=2025) and [role leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&year=2025&gameType=regular&challengeType=batter&minChal=0&minOppChal=0&page=0&pageSize=5000) are public. Existing saved downloads retain URLs, checksums and save times in [the earlier source manifest](../../../results/abs_research_candidates/data_source_manifest.csv). The board totals are 9,302 challenges and 4,612 overturns; an older article's total differs by 130 requests. That discrepancy is unresolved, so these are a documented snapshot, not a verified exhaustive historical census. No new public datasets were needed or downloaded.

Statcast field definitions and ABS legal-opportunity definitions were rechecked from [MLB documentation](https://baseballsavant.mlb.com/csv-docs) and [ABS metrics](https://baseballsavant.mlb.com/abs-metrics-documentation). Source links inform semantics; our numerical estimates use local observations only. Live revision dates and retrieval success do not independently validate the local import's completeness.

## Join keys, missingness, and reconstruction

The pitch key is `(game_pk, at_bat_number, pitch_number)`; player matching uses numeric MLBAM IDs rather than names. Opportunities are unique on the pitch key, and permitted raw/challenge rows join one-to-one. No duplicate or missing key is silently repaired. Inventory is independently reconstructed before filtering, with no flagged inventory inconsistencies. The new source read and the earlier cache reconcile exactly: 294,182 ordinary called pitches = 273,270 positive-inventory opportunities + 20,912 exhausted calls. Automatic calls, non-ordinary takes and extras are excluded as defined in [methods.md](methods.md).

| split | role | own_inventory | pitches | attempts | overturns | games |
| --- | --- | --- | --- | --- | --- | --- |
| exploration | Batter | 0 | 4324 | 0 | 0 | 518 |
| exploration | Batter | 1 | 16612 | 756 | 353 | 1152 |
| exploration | Batter | 2 | 42008 | 1849 | 942 | 1339 |
| exploration | Defense | 0 | 10000 | 0 | 0 | 534 |
| exploration | Defense | 1 | 37438 | 746 | 435 | 1175 |
| exploration | Defense | 2 | 92662 | 2357 | 1364 | 1339 |
| training | Batter | 0 | 1989 | 0 | 0 | 226 |
| training | Batter | 1 | 7461 | 317 | 141 | 515 |
| training | Batter | 2 | 18648 | 784 | 373 | 603 |
| training | Defense | 0 | 4599 | 0 | 0 | 242 |
| training | Defense | 1 | 17263 | 353 | 211 | 530 |
| training | Defense | 2 | 41178 | 1084 | 643 | 603 |

Variables include batter/pitcher/receiver IDs, team, date, inning/half, count, pre-pitch scores, outs/runners, pitch type/speed, handedness, tracked coordinates and zone bounds, and actual challenge initiator/outcome when a request occurs. Remaining inventory is reconstructed, never assumed to be an imported field. `person_role` and outcome fields are structurally missing on unchallenged pitches; their absence is not an unresolved challenge. Full field-level missingness is in [missingness.csv](results/missingness.csv), with schemas in [schema.json](results/schema.json). Original umpire ID is missing in the earlier primary audit; pitch-specific legality, verified position-player-pitching, private confidence, and coaching instructions are absent.

The cache's existing `score_diff` is a **clipped batting-team margin**, unsuitable by itself for fielding-side lead status. New `own_margin` uses untruncated pre-pitch scores with the sign reversed for defense. Pre home/away score agreement is exact. Adjacent pitch-state checking flags 18 home and 16 away transitions across 34 games; all are saved in [score_transition_flags.csv](results/score_transition_flags.csv). Non-pitch scoring is a plausible explanation, not independently verified from event feeds. We retain explicit pre-pitch scores and report a conservative game-exclusion sensitivity. No post-pitch score, future inventory, eventual winner, or future player aggregate enters the new pitch predictors.

## Completeness and additional-data decisions

**2026 completeness remains unverified.** To call this a full-season census, compare game IDs against a final official schedule, then validate event/inning/pitch-sequence completeness and raw ABS logs. The current project can estimate associations within its observed population without that claim. Extra innings require rule-aware replenishment and continuation modeling and are outside this study.

For #7, resolve legal eligibility, especially position-player pitching in lopsided games, and acquire umpire/context information if available. A pre-pitch win-value model would support a strategic extension. For #71, obtain a small diverse AAA feed sample, deduplicate review objects, verify ruling/coordinate conventions and initiators, then reassess whether a season archive is worth the cost. For #56, complete prior ABS exposure and player feedback histories would be needed to identify experience. #41 benefits most from independent seasons. #100 needs perception/private-confidence information or an experiment, plus defensible counterfactual outcomes and inventory values. Do not turn geometric estimates on unreviewed pitches into official outcomes.

See [run_manifest.json](results/run_manifest.json), [query_ledger.json](results/query_ledger.json), and [input_hashes.json](results/input_hashes.json) for reproducibility and preservation evidence. Database size/mtime are checked; they were not rehashed end to end.
