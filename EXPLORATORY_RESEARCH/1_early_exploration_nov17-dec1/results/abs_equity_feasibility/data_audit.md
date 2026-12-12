# Data audit

Only 603 training and 1,339 exploration games were queried. All three outcome-bearing SQL queries bind the explicit 1,942-game whitelist. Reserved identifiers were used solely for exclusion. SQLite was opened read-only with `query_only=ON`; schema inspection reads column metadata only. The database and prior artifacts are fingerprinted before and after work. See [query ledger](query_ledger.json), [SQL](queries.sql), [schema](database_schema.json), and [preservation manifest](preservation_manifest.json).

## Field availability and definitions

| Field | Finding |
| --- | --- |
| `plate_x`, `plate_z`, `sz_top`, `sz_bot` | Available; 12 training and 107 exploration ordinary called pitches lack geometry. No reversed or nonpositive observed lower bounds. |
| Batter/pitcher/catcher IDs, batter and pitcher hand | Available and complete on ordinary called pitches. |
| Pitch type and velocity | Pitch type missing on the same 119 untracked called pitches. Velocity missing on 13 training and 145 exploration calls before geometry exclusion; 39 missing speeds remain in the tracked combined sample. Models use the training median plus a missing indicator. |
| Original human call | Recovered using `abs_inventory.reconstruct`: challenged calls use `original_call`, otherwise ordinary Statcast descriptions. Final descriptions are not mistaken for initial calls. |
| Challenge result and pre-pitch inventory | Both roles' logs are reconciled to game totals. Successful challenges retain inventory; failed challenges debit the initiating team after the pitch. New human calls and both inventories match every one of the 573,061 permitted-cache rows. |
| Date, inning, count, outs, runners, score, home/away | Present. Runner-ID nulls mean unoccupied bases, not automatically missing context. |
| Authoritative ABS boundaries | Official documentation identifies these fields as ABS bounds from 2026. The imported values also satisfy the height-fraction identity and strongly agree with reviewed rulings. There is no separate authenticated calibration or per-pitch ball-radius record. |
| Independent measured player height | No such field in the inspected SQLite tables. Derived height from zone bounds would be the same information reused, not independent validation. |
| Legal availability, technical outage, position-player pitching | Explicit flags unavailable. `inventory > 0` establishes inventory support, not rulebook eligibility. Umpire identity is not usable in the imported schema. |

[Savant's field documentation](https://baseballsavant.mlb.com/csv-docs) distinguishes the 2026 ABS-bound/midplate definitions from earlier data. The [ABS dashboard](https://baseballsavant.mlb.com/abs) supplies the official height fractions. The [metric definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) identify eligibility exceptions. These checks support using **zone geometry** as the predictor; they do not supply a separate anthropometric measurement.

## Geometry and tracking validation

Use the existing rounded rectangle expanded by a 1.45-inch ball radius. Positive signed distance is outside. Comparing predicted final calls with all 8,245 tracked regulation reviews in permitted games gives 8,241 agreements (99.951%). Three disagreements lie within 0.005 inches; one training disagreement is 0.767 inches outside. All four are retained in [the disagreement audit](review_geometry_disagreements.csv). The main ±0.5-inch exclusion removes the three near-boundary cases from confidently classified outcomes, without manually repairing the fourth. Agreement on reviewed pitches is selected-sample evidence, not proof of accuracy for unchallenged calls or within each hitter.

The maximum discrepancy between `sz_top/.535` and `sz_bot/.27` is 3.2e-08 inches. Bounds are constant within every training hitter; only two exploration hitter records have more than one top value, and one hitter crosses a group cutoff. This confirms that the studied geometry is almost entirely between hitters. A batter fixed effect would absorb it. There are 25 exploration hitters absent from training; their groups use the same fixed geometry thresholds.

Observed zone heights range from 17.29 to 21.05 inches. Coordinates include far balls and apparent below-ground midplate locations (ranges in [tracking_ranges.csv](tracking_ranges.csv)); these are not automatically deleted as errors, since bounced/wild deliveries and tracked-plane extrapolation can produce extreme values. Models cap continuous coordinate inputs at fixed limits; outcomes and descriptive denominators remain unchanged. Public rounded/tracked coordinates are not independently calibrated here.

## Coverage

There are 294,182 ordinary called pitches before tracking exclusions: 91,138 training and 203,044 exploration. The tracked sample contains 91,126 and 202,937. Removing the ±0.5-inch uncertainty region leaves **192,370 exploration calls**, with **4,818 estimated adverse errors**, **4,461 inventory-supported errors**, and **986 corrections**. Group sizes appear in [group_support.csv](group_support.csv). Missingness is reported on the pre-exclusion population in [field_missingness.csv](field_missingness.csv), rather than only on complete cases.

571 exploration hitters have at least one estimated adverse error; 532 have fewer than 20, and 211 have no corrections. Group comparisons are feasible; individual correction rankings would mostly describe sampling noise. No independent player-height or legal-eligibility classifier is invented.
