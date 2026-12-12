# Three fixed hypotheses: results

All results are exploratory associations. Binary effects are percentage points; confidence intervals are 95% working game/pitcher-clustered intervals. No p-value threshold determines the recommendation.

## H1: Hard-hit versus weak outs

Primary raw and adjusted estimates, on the same available-outcome rows:

| hypothesis   | period                | model   | outcome   |   effect |    low |   high | units             |      n |   exposed |   comparison |
|:-------------|:----------------------|:--------|:----------|---------:|-------:|-------:|:------------------|-------:|----------:|-------------:|
| H1           | development_2021_2024 | raw     | repeat    |    3.759 |  3.038 |  4.479 | percentage points | 105733 | 54300.000 |    51433.000 |
| H1           | development_2021_2024 | main    | repeat    |   -1.352 | -2.085 | -0.619 | percentage points | 105733 | 54300.000 |    51433.000 |
| H1           | 2025                  | raw     | repeat    |    4.564 |  3.230 |  5.898 | percentage points |  27373 | 14889.000 |    12484.000 |
| H1           | 2025                  | main    | repeat    |    0.339 | -1.087 |  1.766 | percentage points |  27373 | 14889.000 |    12484.000 |
| H1           | 2026                  | raw     | repeat    |    5.678 |  4.336 |  7.020 | percentage points |  21200 | 10939.000 |    10261.000 |
| H1           | 2026                  | main    | repeat    |    0.918 | -0.717 |  2.553 | percentage points |  21200 | 10939.000 |    10261.000 |

Annual primary estimates and fixed robustness checks:

| hypothesis   | period                | model           | outcome   |   effect |    low |   high | units             |      n |   exposed |   comparison |
|:-------------|:----------------------|:----------------|:----------|---------:|-------:|-------:|:------------------|-------:|----------:|-------------:|
| H1           | development_2021_2024 | raw             | repeat    |    3.759 |  3.038 |  4.479 | percentage points | 105733 | 54300.000 |    51433.000 |
| H1           | development_2021_2024 | main            | repeat    |   -1.352 | -2.085 | -0.619 | percentage points | 105733 | 54300.000 |    51433.000 |
| H1           | development_2021_2024 | pitcher_game_FE | repeat    |   -0.856 | -2.858 |  1.146 | percentage points | 105733 | 54300.000 |    51433.000 |
| H1           | 2021                  | raw             | repeat    |    2.818 |  1.479 |  4.157 | percentage points |  25791 | 13139.000 |    12652.000 |
| H1           | 2021                  | main            | repeat    |   -1.825 | -3.324 | -0.326 | percentage points |  25791 | 13139.000 |    12652.000 |
| H1           | 2022                  | raw             | repeat    |    4.333 |  3.038 |  5.627 | percentage points |  26894 | 13783.000 |    13111.000 |
| H1           | 2022                  | main            | repeat    |   -0.256 | -1.711 |  1.199 | percentage points |  26894 | 13783.000 |    13111.000 |
| H1           | 2023                  | raw             | repeat    |    2.833 |  1.566 |  4.101 | percentage points |  26355 | 13519.000 |    12836.000 |
| H1           | 2023                  | main            | repeat    |   -2.051 | -3.468 | -0.635 | percentage points |  26355 | 13519.000 |    12836.000 |
| H1           | 2024                  | raw             | repeat    |    5.033 |  3.661 |  6.404 | percentage points |  26693 | 13859.000 |    12834.000 |
| H1           | 2024                  | main            | repeat    |   -1.073 | -2.611 |  0.465 | percentage points |  26693 | 13859.000 |    12834.000 |
| H1           | 2025                  | raw             | repeat    |    4.564 |  3.230 |  5.898 | percentage points |  27373 | 14889.000 |    12484.000 |
| H1           | 2025                  | main            | repeat    |    0.339 | -1.087 |  1.766 | percentage points |  27373 | 14889.000 |    12484.000 |
| H1           | 2025                  | pitcher_game_FE | repeat    |    0.794 | -3.066 |  4.653 | percentage points |  27373 | 14889.000 |    12484.000 |
| H1           | 2026                  | raw             | repeat    |    5.678 |  4.336 |  7.020 | percentage points |  21200 | 10939.000 |    10261.000 |
| H1           | 2026                  | main            | repeat    |    0.918 | -0.717 |  2.553 | percentage points |  21200 | 10939.000 |    10261.000 |
| H1           | 2026                  | pitcher_game_FE | repeat    |    2.694 | -2.028 |  7.416 | percentage points |  21200 | 10939.000 |    10261.000 |
| H1           | development_2021_2024 | EV_per10 mph     | repeat    |   -0.368 | -0.565 | -0.170 | percentage points | 185213 |   nan     |      nan     |
| H1           | 2025                  | EV_per10 mph     | repeat    |   -0.026 | -0.396 |  0.345 | percentage points |  47024 |   nan     |      nan     |
| H1           | 2026                  | EV_per10 mph     | repeat    |    0.190 | -0.227 |  0.608 | percentage points |  37263 |   nan     |      nan     |

Prespecified secondary outcomes:

| hypothesis   | period                | model   | outcome            |   effect |    low |   high | units             |      n |   exposed |   comparison |
|:-------------|:----------------------|:--------|:-------------------|---------:|-------:|-------:|:------------------|-------:|----------:|-------------:|
| H1           | development_2021_2024 | main    | next_geo_zone      |    0.630 | -0.143 |  1.403 | percentage points | 105735 | 54303.000 |    51432.000 |
| H1           | development_2021_2024 | main    | next_release_speed |    0.045 |  0.006 |  0.084 | mph               | 105735 | 54303.000 |    51432.000 |
| H1           | 2025                  | main    | next_geo_zone      |    0.602 | -0.976 |  2.180 | percentage points |  27376 | 14892.000 |    12484.000 |
| H1           | 2025                  | main    | next_release_speed |    0.008 | -0.068 |  0.084 | mph               |  27376 | 14892.000 |    12484.000 |
| H1           | 2026                  | main    | next_geo_zone      |    0.875 | -0.885 |  2.636 | percentage points |  21201 | 10939.000 |    10262.000 |
| H1           | 2026                  | main    | next_release_speed |    0.024 | -0.067 |  0.115 | mph               |  21197 | 10937.000 |    10260.000 |

The pooled raw repetition contrast is positive, while the adjusted development contrast is -1.35 [-2.09, -0.62] points. That adjusted direction does not persist in 2025 (+0.34 [-1.09, +1.77]) or 2026 (+0.92 [-0.72, +2.55]). Repertoire composition, previous-family propensity, contact type and context matter collectively; this comparison does not identify which adjustment caused the reversal.

The development and both later **main-model** intervals lie inside ±3 points, supporting a bounded descriptive null for a large adjusted contrast under that design. The within-outing later intervals are wider and do not establish the same equivalence. The continuous-EV sensitivity also does not show a stable later avoidance pattern. Do not claim pitchers ignore contact quality, never adapt or respond optimally.

Major confounders: contact type/launch angle, terminal-family usage, batter quality and lineup transitions, situational pitch selection, evolving pitch quality, pitcher continuation and tracking coverage. Next-batter identity and pitcher-family tendencies are controlled; private pitch plans, catcher input and every aspect of preceding-hitter quality remain unmeasured. This is the most understandable and least directly duplicated exact question, but a stable directional response has not been established.

## H2: Walks versus bases-empty singles

Primary raw and adjusted estimates, on the same available-outcome rows:

| hypothesis   | period                | model   | outcome       |   effect |    low |   high | units             |     n |   exposed |   comparison |
|:-------------|:----------------------|:--------|:--------------|---------:|-------:|-------:|:------------------|------:|----------:|-------------:|
| H2           | development_2021_2024 | raw     | next_geo_zone |    0.362 | -0.340 |  1.063 | percentage points | 84685 | 30926.000 |    53759.000 |
| H2           | development_2021_2024 | main    | next_geo_zone |    0.955 |  0.033 |  1.878 | percentage points | 84685 | 30926.000 |    53759.000 |
| H2           | 2025                  | raw     | next_geo_zone |   -0.530 | -1.892 |  0.833 | percentage points | 21369 |  7713.000 |    13656.000 |
| H2           | 2025                  | main    | next_geo_zone |    0.555 | -1.299 |  2.410 | percentage points | 21369 |  7713.000 |    13656.000 |
| H2           | 2026                  | raw     | next_geo_zone |   -0.354 | -1.933 |  1.224 | percentage points | 17302 |  6603.000 |    10699.000 |
| H2           | 2026                  | main    | next_geo_zone |   -0.250 | -2.311 |  1.812 | percentage points | 17302 |  6603.000 |    10699.000 |

Annual primary estimates and fixed robustness checks:

| hypothesis   | period                | model                | outcome       |   effect |    low |   high | units             |     n |   exposed |   comparison |
|:-------------|:----------------------|:---------------------|:--------------|---------:|-------:|-------:|:------------------|------:|----------:|-------------:|
| H2           | development_2021_2024 | raw                  | next_geo_zone |    0.362 | -0.340 |  1.063 | percentage points | 84685 | 30926.000 |    53759.000 |
| H2           | development_2021_2024 | main                 | next_geo_zone |    0.955 |  0.033 |  1.878 | percentage points | 84685 | 30926.000 |    53759.000 |
| H2           | development_2021_2024 | pitcher_game_FE      | next_geo_zone |    0.696 | -1.528 |  2.921 | percentage points | 84685 | 30926.000 |    53759.000 |
| H2           | development_2021_2024 | anchor_zone_adjusted | next_geo_zone |    1.231 |  0.232 |  2.229 | percentage points | 84685 | 30926.000 |    53759.000 |
| H2           | 2021                  | raw                  | next_geo_zone |    0.703 | -0.691 |  2.097 | percentage points | 21070 |  7904.000 |    13166.000 |
| H2           | 2021                  | main                 | next_geo_zone |    1.508 | -0.349 |  3.366 | percentage points | 21070 |  7904.000 |    13166.000 |
| H2           | 2022                  | raw                  | next_geo_zone |    1.376 | -0.047 |  2.799 | percentage points | 21120 |  7518.000 |    13602.000 |
| H2           | 2022                  | main                 | next_geo_zone |    1.434 | -0.435 |  3.304 | percentage points | 21120 |  7518.000 |    13602.000 |
| H2           | 2023                  | raw                  | next_geo_zone |   -0.958 | -2.356 |  0.441 | percentage points | 21380 |  7927.000 |    13453.000 |
| H2           | 2023                  | main                 | next_geo_zone |    0.043 | -1.809 |  1.895 | percentage points | 21380 |  7927.000 |    13453.000 |
| H2           | 2024                  | raw                  | next_geo_zone |    0.421 | -1.047 |  1.889 | percentage points | 21115 |  7577.000 |    13538.000 |
| H2           | 2024                  | main                 | next_geo_zone |    0.849 | -1.131 |  2.829 | percentage points | 21115 |  7577.000 |    13538.000 |
| H2           | 2025                  | raw                  | next_geo_zone |   -0.530 | -1.892 |  0.833 | percentage points | 21369 |  7713.000 |    13656.000 |
| H2           | 2025                  | main                 | next_geo_zone |    0.555 | -1.299 |  2.410 | percentage points | 21369 |  7713.000 |    13656.000 |
| H2           | 2025                  | pitcher_game_FE      | next_geo_zone |    0.277 | -4.115 |  4.669 | percentage points | 21369 |  7713.000 |    13656.000 |
| H2           | 2025                  | anchor_zone_adjusted | next_geo_zone |    0.920 | -1.041 |  2.882 | percentage points | 21369 |  7713.000 |    13656.000 |
| H2           | 2026                  | raw                  | next_geo_zone |   -0.354 | -1.933 |  1.224 | percentage points | 17302 |  6603.000 |    10699.000 |
| H2           | 2026                  | main                 | next_geo_zone |   -0.250 | -2.311 |  1.812 | percentage points | 17302 |  6603.000 |    10699.000 |
| H2           | 2026                  | pitcher_game_FE      | next_geo_zone |    1.852 | -3.130 |  6.835 | percentage points | 17302 |  6603.000 |    10699.000 |
| H2           | 2026                  | anchor_zone_adjusted | next_geo_zone |   -0.392 | -2.629 |  1.844 | percentage points | 17302 |  6603.000 |    10699.000 |

Prespecified secondary outcomes:

| hypothesis   | period                | model   | outcome       |   effect |    low |   high | units             |     n |   exposed |   comparison |
|:-------------|:----------------------|:--------|:--------------|---------:|-------:|-------:|:------------------|------:|----------:|-------------:|
| H2           | development_2021_2024 | main    | next_walk_y   |    0.523 |  0.030 |  1.016 | percentage points | 84206 | 30729.000 |    53477.000 |
| H2           | development_2021_2024 | main    | next_spread_y |   -0.007 | -0.014 | -0.000 | feet              | 60691 | 22387.000 |    38304.000 |
| H2           | 2025                  | main    | next_walk_y   |    0.294 | -0.759 |  1.348 | percentage points | 21224 |  7660.000 |    13564.000 |
| H2           | 2025                  | main    | next_spread_y |   -0.003 | -0.017 |  0.010 | feet              | 15271 |  5607.000 |     9664.000 |
| H2           | 2026                  | main    | next_walk_y   |   -0.203 | -1.328 |  0.923 | percentage points | 17173 |  6556.000 |    10617.000 |
| H2           | 2026                  | main    | next_spread_y |   -0.012 | -0.027 |  0.003 | feet              | 12317 |  4803.000 |     7514.000 |

The adjusted first-pitch zone contrast is +0.96 [+0.03, +1.88] points in development, +0.56 [-1.30, +2.41] in 2025 and -0.25 [-2.31, +1.81] in 2026. The primary endpoint does not establish materially worse first-pitch zone rate after a walk. Development's interval lies inside ±2 points, but the later-season intervals do not both establish that two-sided practical null. The nominal positive development result is not a large or stable improvement.

Walks are longer and selected for outside pitches, batter patience, pitcher wildness and strategic avoidance. Same base-out state does not randomize how the runner reached first. The added anchor-zone model is a diagnostic for observed persistence, not a causal correction. Next-batter fixed effects, team-season and pre-anchor pitcher history address some lineup/quality differences, but not private intent or all time-varying skill. Zone rate and within-PA spread cannot establish true command accuracy. Any secondary next-PA walk association is modest, conditional on the pitcher remaining, and cannot replace the primary question.

## H3: Infield errors versus infield singles

Primary raw and adjusted estimates, on the same available-outcome rows:

| hypothesis   | period                | model   | outcome       |   effect |     low |   high | units             |     n |   exposed |   comparison |
|:-------------|:----------------------|:--------|:--------------|---------:|--------:|-------:|:------------------|------:|----------:|-------------:|
| H3           | development_2021_2024 | raw     | next_geo_zone |   -1.511 |  -3.417 |  0.394 | percentage points | 15449 |  3258.000 |    12191.000 |
| H3           | development_2021_2024 | main    | next_geo_zone |   -0.832 |  -3.514 |  1.851 | percentage points | 15449 |  3258.000 |    12191.000 |
| H3           | 2025                  | raw     | next_geo_zone |    0.884 |  -3.280 |  5.049 | percentage points |  3608 |   689.000 |     2919.000 |
| H3           | 2025                  | main    | next_geo_zone |    0.791 |  -5.432 |  7.014 | percentage points |  3608 |   689.000 |     2919.000 |
| H3           | 2026                  | raw     | next_geo_zone |   -0.762 |  -5.273 |  3.748 | percentage points |  2882 |   583.000 |     2299.000 |
| H3           | 2026                  | main    | next_geo_zone |   -5.749 | -13.112 |  1.615 | percentage points |  2882 |   583.000 |     2299.000 |

Annual primary estimates and fixed robustness checks:

| hypothesis   | period                | model           | outcome       |   effect |      low |    high | units             |     n |   exposed |   comparison |
|:-------------|:----------------------|:----------------|:--------------|---------:|---------:|--------:|:------------------|------:|----------:|-------------:|
| H3           | development_2021_2024 | raw             | next_geo_zone |   -1.511 |   -3.417 |   0.394 | percentage points | 15449 |  3258.000 |    12191.000 |
| H3           | development_2021_2024 | main            | next_geo_zone |   -0.832 |   -3.514 |   1.851 | percentage points | 15449 |  3258.000 |    12191.000 |
| H3           | development_2021_2024 | pitcher_game_FE | next_geo_zone |    3.037 |  -17.161 |  23.235 | percentage points | 15449 |  3258.000 |    12191.000 |
| H3           | 2021                  | raw             | next_geo_zone |   -1.127 |   -4.794 |   2.539 | percentage points |  3912 |   897.000 |     3015.000 |
| H3           | 2021                  | main            | next_geo_zone |    0.536 |   -5.541 |   6.613 | percentage points |  3912 |   897.000 |     3015.000 |
| H3           | 2022                  | raw             | next_geo_zone |   -2.925 |   -6.707 |   0.856 | percentage points |  3999 |   824.000 |     3175.000 |
| H3           | 2022                  | main            | next_geo_zone |   -5.218 |  -10.904 |   0.469 | percentage points |  3999 |   824.000 |     3175.000 |
| H3           | 2023                  | raw             | next_geo_zone |   -3.942 |   -7.937 |   0.054 | percentage points |  3736 |   756.000 |     2980.000 |
| H3           | 2023                  | main            | next_geo_zone |   -2.472 |   -8.667 |   3.724 | percentage points |  3736 |   756.000 |     2980.000 |
| H3           | 2024                  | raw             | next_geo_zone |    1.988 |   -2.051 |   6.027 | percentage points |  3802 |   781.000 |     3021.000 |
| H3           | 2024                  | main            | next_geo_zone |    2.139 |   -3.552 |   7.830 | percentage points |  3802 |   781.000 |     3021.000 |
| H3           | 2025                  | raw             | next_geo_zone |    0.884 |   -3.280 |   5.049 | percentage points |  3608 |   689.000 |     2919.000 |
| H3           | 2025                  | main            | next_geo_zone |    0.791 |   -5.432 |   7.014 | percentage points |  3608 |   689.000 |     2919.000 |
| H3           | 2025                  | pitcher_game_FE | next_geo_zone |  -11.124 | -136.447 | 114.199 | percentage points |  3608 |   689.000 |     2919.000 |
| H3           | 2026                  | raw             | next_geo_zone |   -0.762 |   -5.273 |   3.748 | percentage points |  2882 |   583.000 |     2299.000 |
| H3           | 2026                  | main            | next_geo_zone |   -5.749 |  -13.112 |   1.615 | percentage points |  2882 |   583.000 |     2299.000 |
| H3           | 2026                  | pitcher_game_FE | next_geo_zone |  -47.630 | -286.484 | 191.224 | percentage points |  2882 |   583.000 |     2299.000 |

Prespecified secondary outcomes:

| hypothesis   | period                | model   | outcome            |   effect |    low |   high | units             |     n |   exposed |   comparison |
|:-------------|:----------------------|:--------|:-------------------|---------:|-------:|-------:|:------------------|------:|----------:|-------------:|
| H3           | development_2021_2024 | main    | next_release_speed |   -0.049 | -0.175 |  0.077 | mph               | 15450 |  3258.000 |    12192.000 |
| H3           | development_2021_2024 | main    | next_walk_y        |    0.575 | -0.795 |  1.946 | percentage points | 15356 |  3238.000 |    12118.000 |
| H3           | 2025                  | main    | next_release_speed |   -0.004 | -0.308 |  0.300 | mph               |  3608 |   689.000 |     2919.000 |
| H3           | 2025                  | main    | next_walk_y        |    1.862 | -1.521 |  5.245 | percentage points |  3580 |   682.000 |     2898.000 |
| H3           | 2026                  | main    | next_release_speed |    0.108 | -0.249 |  0.466 | mph               |  2882 |   583.000 |     2299.000 |
| H3           | 2026                  | main    | next_walk_y        |   -1.179 | -5.538 |  3.180 | percentage points |  2857 |   576.000 |     2281.000 |

The adjusted development zone contrast is -0.83 [-3.51, +1.85] points, with later estimates +0.79 [-5.43, +7.01] and -5.75 [-13.11, +1.61]. The development interval is not contained within ±2 points; it permits a meaningful decline as well as little difference. Later estimates are wider. The within-outing model has very little remaining comparison information; its extreme intervals diagnose sparsity, not extraordinary psychological effects.

Major confounders: scorer discretion, actual fielder skill, batted-ball difficulty and runner speed, weather/park, pitcher quality and recent control, following hitter, and selected same-pitcher continuation. Error text and first-fielding position improve classification but do not identify a mental shock. Direct post-error prior research already exists. This sample does not support either “errors unravel pitchers” or a precise denial of that claim.

## Decisions

| Project | Status | Reason |
|---|---|---|
| H1 | CONDITIONAL GO for a narrowly framed descriptive-null project; not a poster replacement now | Exact question is relatively distinct and the main models precisely bound a large repetition contrast. Direction changes across seasons, finer within-outing replication is less precise, and no fresh confirmation exists. |
| H2 | NO-GO | Primary first-pitch differences are small, later precision does not establish the prespecified two-sided null, and no true command/contagion mechanism is identified. Broad carryover claims have substantial prior art. |
| H3 | NO-GO | Sparse error exposure and unstable fine adjustment do not deliver a meaningful effect or a ±2-point null; generic post-error performance is already studied. |

H1 is easier to explain than the ABS poster, but none presently establishes a genuinely stronger empirical contribution. The conditions on H1 are unmet: a genuinely unexamined replication and adequate within-outing comparison precision. Do not try to meet them by selecting a favorable outcome, threshold or season before the deadline. Keep all six season results and all robustness checks visible.
