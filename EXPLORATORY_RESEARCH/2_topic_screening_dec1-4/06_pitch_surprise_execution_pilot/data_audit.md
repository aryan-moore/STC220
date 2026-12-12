# Data audit

**Feasibility passed for a bounded exploratory test, not a season-representative study.** No new season-sized OpenCommand files were downloaded. The existing 8 MiB target prefix and 12 MiB PBP prefix were reused read-only. New acquisition was small source/availability metadata plus eight 2025 MLB game feeds (6,764,058 bytes) for independent identifier validation. No 2026 pitch data or protected-game outcomes were fetched.

## Availability and pitch identifiers

Hugging Face currently lists pitch-level `targets.csv.gz` for 2024, 2025 and 2026, separately from aggregate `command_scores.csv`. The 2025 target file is 62,192,850 compressed bytes; PBP is 107,139,596 bytes. `availability_*.csv` records each season's inventory. The full multi-gigabyte object-detection tree was not downloaded.

OpenCommand keys are `(game_pk, play_id)`. Our local Statcast cache lacks play UUIDs, so the initial bridge uses game, pitcher, batter, pitch type and plate x/z rounded to .01 ft, dropping ambiguous keys. We then independently check UUID-linked public feeds, plate-appearance identity and continuous tracking. No outcome label is used to choose a join.

| stage                   |     n |   games |
|:------------------------|------:|--------:|
| PBP prefix              | 85007 |     291 |
| Target prefix           | 89049 |     319 |
| Shared UUID             | 79454 |     285 |
| Unique coordinate join  | 77577 |     285 |
| Usable raw glove target | 76524 |     285 |

The unique coordinate join retains 97.64% of shared UUID rows, with 2 ambiguous source rows and 264 ambiguous local rows removed. This denominator is **shared target/PBP UUID rows**, not every MLB pitch. Among 2,185 joined rows across eight date-spread games, every UUID is found, every plate appearance agrees, and every UUID-linked plate location agrees. 7 pitch numbers differ because the API excludes automatic timer awards from delivered-pitch numbering while local Statcast counts them. Both affected plate appearances contain the corresponding timer violation. We preserve local pitch keys and never force API pitch numbers onto them. Full numeric trajectory agreement is reported in `coordinate_validation.csv`.

## Coverage and target quality

The bounded source sample covers September 6–28, 2025, 285 games. The eight validation games span that prefix; they do not make the September prefix representative of a season. Prefixes truncate different files at different rows, so apparent missingness combines truncation, source coverage, plausibility filtering and join loss. Date/park/type/description profiles and target-availability versus swing/whiff rates are saved. Missingness is not certified independent of outcomes.

Usable glove estimates total 76,524; the missing/implausible raw-target fraction among matched rows is 1.36%. Median actual-to-raw-glove distance is 10.97 inches, versus 9.68 for exported calibrated targets. The smaller latter distance is not independent evidence of better intentions measurement.

`status`, `plausible`, selected frame and release timing are available; the target export does not provide a calibrated per-pitch uncertainty interval or human intent label. The plausibility filter and successful geometric reconstruction are not proof of correct glove detection. The projection assumes glove depth and reconstructs cameras from broadcast/tracking data. Camera estimation uses retrospective game information; raw glove estimates therefore avoid season target calibration but are not certified real-time features. Catcher setup may differ from private intention or reflect decoys, movement plans and targeting conventions.

## Leakage audit and analysis gate

The inspected inference script calls `infer_targets(a,a)`: exported pitcher/type calibrations use both current and future actual pitch locations. Those exports are excluded from primary predictive inputs. The raw glove estimate is selected in a pre-release window and has no season-level target offset fit. Our separate calibrated sensitivity fits the released estimator only on dates before September 15. Its evaluation subset loses 5,709 rows with unsupported frozen pitcher/type calibration, so an aligned raw-target association is also reported.

| split      |   pitches |   games |   pitchers |   batters |   swings |   whiffs | date_min   | date_max   |
|:-----------|----------:|--------:|-----------:|----------:|---------:|---------:|:-----------|:-----------|
| evaluation |     48397 |     180 |        478 |       446 |    23400 |     5714 | 2025-09-15 | 2025-09-28 |
| train      |     27983 |     105 |        442 |       426 |    13395 |     3183 | 2025-09-06 | 2025-09-14 |

After target, delivered-pitch and tracking eligibility, **76,380 pitches** remain. The outcome-free design calculation gives a reference 80%-power minimum detectable near/far slope difference of 0.93 percentage points under independent Bernoulli(.1) errors, or 1.32 points assuming design effect 2. This supports testing moderate interactions within the current sample. It does not guarantee precision or justify downloading a whole season, and is not an equivalence test.

The daily past-only family predictor has the following diagnostics. These evaluate statistical family prediction, not batter perception:

| split      |     n |   logloss |   repertoire_logloss |   multiclass_brier |   median_pitcher_history |
|:-----------|------:|----------:|---------------------:|-------------------:|-------------------------:|
| evaluation | 48397 |  0.842948 |             0.890387 |           0.518166 |                     1069 |
| train      | 27983 |  0.843495 |             0.889334 |           0.516172 |                     1025 |

All 483 reserved games are excluded by explicit identifier checks; SQL selects only 2025 regular-season pitches. The original 19,537-swings pilot had later-date, previous-pitch and swing-only restrictions. The new all-pitch denominator is intentionally different. Contact-quality coverage is 13,129 balls put in play, with 13,092 exit velocities; no contact-quality effect was fitted or claimed.

Sources: [OpenCommand data](https://huggingface.co/datasets/tomdoyo/open-command), [source code](https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py). Credit Tom Kim/OpenCommand; source target data are CC BY-NC-SA 4.0. Source hashes and the original-cache manifest are saved.
