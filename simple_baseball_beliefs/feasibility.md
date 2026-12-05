# Feasibility and estimands

## Data and sequencing

Read-only local Statcast regular seasons 2021–2025 plus the explicitly authorized 2026 IDs. SQL excludes the 483 protected games before loading outcome rows. We use actual events, tracking and text; no outcomes are simulated. All prior project files are preserved, with poster content hashes checked separately.

The source contains 4,136,316 pitch/event rows across these permitted years. Each season is processed independently. Duplicate pitch keys trigger exclusion of the entire affected game; 0 games fail that rule. Plate appearances are reconstructed from `(game_pk, at_bat_number)` and pitches sorted by pitch number. The terminal source row must contain a completed, nontruncated PA result and a delivered pitch. Anchor PAs must have one pitcher, one batter and no automatic-ball/strike award.

The response is the first delivered pitch of **the immediately next PA**, at-bat number exactly +1, same half-inning, different batter, same pitcher and a 0–0 starting count. We never jump over absent PAs, pitcher substitutions or inning endings. Primary first-pitch outcomes do **not** require that pitcher to survive the rest of the next PA. Complete next-PA secondaries additionally require unchanged pitcher and a completed endpoint. Location dispersion requires at least three jointly tracked next-PA pitches.

The state immediately before the terminal event (`end_bases`, `end_outs_when_up`) and the observed next-first-pitch state define the transition. They are not confused with the anchor PA's initial state. Extraction retains both, and `event_states()` harmonizes the event-based analysis definition. `event_state_flow_H*.csv` is the final pre-support cohort flow; `initial_extraction_flow.csv` retains the initial PA-start diagnostic. Selecting same-pitcher continuers, tracked contact and shared states defines the target, and can induce selection bias. The continuation tables are descriptive, not a correction for that selection.

An independent public-feed check covers six hypothesis/arm checks on five unique hash-selected anchors in five 2025 games (one single qualifies for both H2 and H3). Terminal event, pitcher, next hitter, next family, velocity and base-out state agree. This is a spot check, not proof of every historical feed or scorer decision. `sequence_validation.csv` preserves each check.

## Exact comparisons

| Hypothesis | Exposure and comparison | Primary estimand |
|---|---|---|
| H1 | Field outs with exit velocity ≥95 mph versus <80 mph, excluding bunts, scoring terminal outs and inning-ending outs; same next pitcher/hitter eligibility | Hard-minus-weak difference in first-pitch repetition of the terminal pitch's family, conditional on the fixed adjustment design. Predictor tendencies are held within pitcher-season × preceding family. The raw difference is also reported. |
| H2 | Nonintentional walk versus single from a PA beginning bases empty, leaving runner on first only, unchanged outs and no runs | Walk-minus-single difference in the following first pitch's geometric zone probability under the same observed state. |
| H3 | Ground-ball reach-on-error explicitly attributed to positions 3–6 in text and matching hit_location, versus ground-ball single fielded by positions 3–6 | Error-minus-single difference in the following first pitch's geometric zone probability within supported before/after base-out/run transitions. Excludes pitcher/catcher errors, bunts and multiple-error descriptions. It does not cover errors only advancing existing runners or errors attached to credited hits. |

H1's ≥95-mph cutoff follows the standard hard-hit definition; <80 mph is a fixed analyst definition of weak contact. The middle band is excluded from the binary contrast, then included in a prespecified continuous-EV sensitivity. No cutoff or pitch type is selected after seeing effects. Supported contact types and H3 transition cells require at least five observations per exposure arm in development and are frozen for later seasons. That minimum is a finite-sample rule, not proof of positivity.

Families are fastball (FF/SI/FC/FA), breaking (SL/ST/CU/KC/CS/SV/SW), offspeed (CH/FS/FO/SC), and other (KN/EP). Unknown families are unavailable for repetition. Geometric zone means plate center within ±17/24 ft horizontally and between recorded sz_bot/sz_top, when all inputs are valid. This is a rectangular tracking proxy, not a called-strike label or exact ABS verdict. Reference-plane/zone measurement changes across seasons are an additional limitation.

## Sample support

| hypothesis   |     year |   pairs |   games |   pitchers |   primary_n |   exposed |   comparison |
|:-------------|---------:|--------:|--------:|-----------:|------------:|----------:|-------------:|
| H1           | 2021.000 |   25791 |    2427 |        852 |       25791 |     13139 |        12652 |
| H1           | 2022.000 |   26898 |    2429 |        834 |       26894 |     13787 |        13111 |
| H1           | 2023.000 |   26355 |    2429 |        827 |       26355 |     13519 |        12836 |
| H1           | 2024.000 |   26694 |    2429 |        819 |       26693 |     13860 |        12834 |
| H1           | 2025.000 |   27376 |    2430 |        830 |       27373 |     14892 |        12484 |
| H1           | 2026.000 |   21201 |    1942 |        810 |       21200 |     10939 |        10262 |
| H2           | 2021.000 |   21075 |    2428 |        869 |       21070 |      7907 |        13168 |
| H2           | 2022.000 |   21121 |    2429 |        841 |       21120 |      7518 |        13603 |
| H2           | 2023.000 |   21380 |    2430 |        832 |       21380 |      7927 |        13453 |
| H2           | 2024.000 |   21115 |    2429 |        825 |       21115 |      7577 |        13538 |
| H2           | 2025.000 |   21369 |    2430 |        847 |       21369 |      7713 |        13656 |
| H2           | 2026.000 |   17302 |    1941 |        828 |       17302 |      6603 |        10699 |
| H3           | 2021.000 |    3913 |    1948 |        713 |        3912 |       897 |         3016 |
| H3           | 2022.000 |    3999 |    1959 |        672 |        3999 |       824 |         3175 |
| H3           | 2023.000 |    3736 |    1906 |        675 |        3736 |       756 |         2980 |
| H3           | 2024.000 |    3802 |    1902 |        677 |        3802 |       781 |         3021 |
| H3           | 2025.000 |    3608 |    1899 |        684 |        3608 |       689 |         2919 |
| H3           | 2026.000 |    2882 |    1485 |        650 |        2882 |       583 |         2299 |

`missingness.csv` reports missing primary/secondary fields and measured context by season. Different outcomes have different denominators. Missing measured adjustment covariates receive a median fill plus missingness flag; categorical unknowns are explicit. H3 contact estimates and weather are imperfect and their absence can be informative.

## Models, assumptions and precision

Primary estimates are ordinary linear adjusted associations, with pitcher-season and next-batter fixed effects; H1 uses pitcher-season × preceding-family effects. Controls: terminal family, observed pre/post state, inning, year, batting team-season, handedness, prior PA length and its square, score, workload, anchor first-pitch velocity, the pitcher's pre-anchor rolling 10-pitch zone/speed, and prior outing PA walk fraction. H1 adds contact type and launch-angle terms; H3 adds contact speed/angle, venue, fielding team, recorded weather and fielding position. Prior 10 values exclude the entire anchor PA. No elaborate predictive model is used.

Secondary velocity adjusts for the next pitch family, separating some pitch-mix change from within-family speed. Secondary next-PA walk outcomes count ordinary `walk` events, not intentional walks, and are selected on completed delivered-pitch PAs and continued pitcher presence. PAs ending on non-delivered awards are outside that secondary denominator. H2 dispersion is the root sum of x/z variances within the next PA (denominator n), requiring three tracked pitches. It mixes target choice, pitch mix, count and actual execution; it is **not command error** or intent accuracy. Zone rate likewise does not directly measure command.

Fixed robustness checks: pitcher-game instead of pitcher-season effects (crossed with preceding family for H1); add anchor-PA zone fraction for H2; continuous EV/10 for H1. These are reported regardless of direction. `within_unit_support.csv` reports units with both exposure conditions. Sparse within-outing H3 comparisons yield extremely wide linear-model intervals and should not be interpreted as physical probability changes. No alternate model was tuned to improve them.

Raw and adjusted 95% working intervals use game/pitcher two-way CR 1 covariance, floored at each one-way variance, with t degrees of freedom from the smaller cluster count. They omit specification/selection uncertainty and covariate measurement bias. The three primary intervals are nominal exploratory intervals, not simultaneous familywise guarantees. No causal psychological response is identified: outcomes, exposure, base states, pitch selection and managerial continuation are interdependent.

Operational practical margins, fixed before fits: repetition ±3 percentage points; zone ±2 points; next-PA walk ±1 point; velocity ±0.5 mph; location spread ±0.1 ft. These are decision benchmarks, not validated coaching utilities. A meaningful-null statement is made only when the entire relevant 95% interval lies inside its margin; otherwise failure to detect a difference is not evidence of equivalence. Reference 80% MDE=2.8×SE is supplied as a precision descriptor, not observed power. The continuous-EV sensitivity has no redefined binary practical-null threshold.

## Chronology and validation status

Primary development: 2021–2024. The fixed design is repeated separately in each season, then in 2025 and authorized 2026. These are chronological **exploratory replications**, not independent confirmation. Existing logs show pre-2026 querying, related walk carryover analyses in 2026, and broad 2026 postseason pitch-field loading. A genuinely unexamined chronological outcome sample cannot be established without using protected games or collecting future data. We do neither and do not advertise previously explored data as fresh validation.
