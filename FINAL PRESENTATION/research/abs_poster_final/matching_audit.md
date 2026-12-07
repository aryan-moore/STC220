# Matching audit

## Finding

No coding error was found in the retained-key set, outcome labels, or event-retention calculation. The original “strict matching” is **coarsened shared-cell weighting**, not one-to-one pitch matching. It retains cells defined by inning, count/stance, reconstructed signed-margin bin and score band, with at least five opportunities and three games in each bank state. Selection uses counts and game support, not review outcomes.

The large estimate difference is mainly a target-population issue in this diagnostic bridge. The same full fitted propensity function, restricted and renormalized over shared rows, gives defense −0.44 [−1.07,+0.19] corrections per 1,000 instead of −5.41 [−6.78,−4.04]. Refitting the same rich model there gives −0.63 [−1.18,−0.08]; strict cell weights give −0.69 [−1.24,−0.13]. Same rows still do not guarantee identical weights, targets or conditioning.

## Holding the adjustment function fixed

| role    | method                  |   estimate |   ci_low |   ci_high |
|:--------|:------------------------|-----------:|---------:|----------:|
| Batter  | full_overlap            |   -6.1045  |  -8.8507 | -3.3583   |
| Batter  | full_fit_matched_target |   -1.0823  |  -2.7384 |  0.57389  |
| Batter  | matched_refit_overlap   |   -1.1249  |  -2.6541 |  0.40425  |
| Batter  | strict_cell_weighting   |   -1.1067  |  -2.6418 |  0.42836  |
| Defense | full_overlap            |   -5.4099  |  -6.7847 | -4.035    |
| Defense | full_fit_matched_target |   -0.43982 |  -1.0722 |  0.19258  |
| Defense | matched_refit_overlap   |   -0.6323  |  -1.1822 | -0.082393 |
| Defense | strict_cell_weighting   |   -0.68819 |  -1.2433 | -0.13308  |

All intervals are 95% working clustered intervals with t(29). Original-fit recovery exactly reproduces saved weights. The restricted-full-fit interval includes full-model fitting and restricted-target variation. The two new fits use the unchanged C=1 model, one per role, only on shared rows. Support selection, preprocessing and ridge bias remain outside these intervals. This diagnostic sequence is not a causal decomposition or independent confirmation, and we do not infer differences between estimators from whether their separate intervals cross zero.

## Which observations and events disappear?

| role    |      n |   retained |   excluded |   requests |   requests_retained |   corrections |   corrections_retained |   teams |   retained_teams |   games |   retained_games |
|:--------|-------:|-----------:|-----------:|-----------:|--------------------:|--------------:|-----------------------:|--------:|-----------------:|--------:|-----------------:|
| Batter  |  58503 |      41612 |      16891 |       2604 |                 639 |          1294 |                    178 |      30 |               30 |    1339 |             1339 |
| Defense | 129786 |     114908 |      14878 |       3103 |                 797 |          1799 |                    198 |      30 |               30 |    1339 |             1339 |

Defense loses 14,878 of 129,786 opportunities,2,306 of 3,103 reviews, and 1,601 of 1,799 successful corrections. Batting loses 16,891 of 58,503 opportunities,1,965 of 2,604 reviews, and 1,116 of 1,294 corrections. Retaining 88.5% of defensive rows consequently retains only 25.7% of reviews and 11.0% of corrections.

| role    | reason               |   opportunities |   requests |   corrections |   cells |   games |
|:--------|:---------------------|----------------:|-----------:|--------------:|--------:|--------:|
| Batter  | Fewer than 5 per bank |           12805 |       1236 |           622 |    1476 |    1338 |
| Batter  | No opposite-bank row |            4086 |        729 |           494 |    1569 |    1196 |
| Batter  | Retained             |           41612 |        639 |           178 |     661 |    1339 |
| Defense | Fewer than 5 per bank |           11402 |       1461 |           939 |    1343 |    1337 |
| Defense | No opposite-bank row |            3476 |        845 |           662 |    1448 |    1143 |
| Defense | Retained             |          114908 |        797 |           198 |     916 |    1339 |

For defense,662 corrections fall in cells with no observed opposite-bank row and 939 fall in cells with fewer than five opportunities per bank. No additional rows fail only the three-game rule after passing the count rule. A missing opposite-bank observation in a fine cell is an empirical finite-sample limitation, not proof that the other inventory is structurally impossible.

## Geometry

| role    | geometry_side                          |      n |   population_share |   retained |   retained_fraction |   requests |   corrections |   corrections_retained |
|:--------|:---------------------------------------|-------:|-------------------:|-----------:|--------------------:|-----------:|--------------:|-----------------------:|
| Batter  | Favors original call in reconstruction |  51890 |           0.88696  |      39841 |             0.7678  |       1309 |             0 |                      0 |
| Batter  | Favors overturn in reconstruction      |   6613 |           0.11304  |       1771 |             0.26781 |       1295 |          1294 |                    178 |
| Defense | Favors original call in reconstruction | 124129 |           0.95641  |     114061 |             0.91889 |       1303 |             0 |                      0 |
| Defense | Favors overturn in reconstruction      |   5657 |           0.043587 |        847 |             0.14973 |       1800 |          1799 |                    198 |

Only 4.36% of defensive opportunities lie on the side of the reconstructed boundary favoring overturn. The shared cells retain 14.97% of that group versus 91.89% of the other group. Batting retains 26.78% versus 76.78%. The mask therefore disproportionately removes the rare locations where observed successful reviews occur. These geometry groups are estimates for unreviewed pitches. The corrections counted here are actual official overturns; no unreviewed error is treated as observed ground truth.

## Counts, innings and bank states

| role    | dimension   | group   |     n |   retained |   excluded |   retention_fraction |   requests |   requests_retained |   corrections |   corrections_retained |
|:--------|:------------|:--------|------:|-----------:|-----------:|---------------------:|-----------:|--------------------:|--------------:|-----------------------:|
| Defense | count_label | 0-0     | 35713 |      33591 |       2122 |               0.9406 |        789 |                 440 |           482 |                    181 |
| Defense | count_label | 0-1     | 18653 |      16559 |       2094 |               0.8877 |        335 |                  48 |           224 |                      7 |
| Defense | count_label | 0-2     | 11077 |      10132 |        945 |               0.9147 |        173 |                  19 |           111 |                      0 |
| Defense | count_label | 1-0     | 12081 |      10602 |       1479 |               0.8776 |        275 |                  70 |           159 |                     10 |
| Defense | count_label | 1-1     | 12397 |      10990 |       1407 |               0.8865 |        278 |                  44 |           178 |                      0 |
| Defense | count_label | 1-2     | 13504 |      12373 |       1131 |               0.9162 |        270 |                  35 |           146 |                      0 |
| Defense | count_label | 2-0     |  3790 |       2747 |       1043 |               0.7248 |        122 |                  17 |            65 |                      0 |
| Defense | count_label | 2-1     |  5526 |       4447 |       1079 |               0.8047 |        178 |                  28 |            96 |                      0 |
| Defense | count_label | 2-2     |  9246 |       8227 |       1019 |               0.8898 |        251 |                  42 |           134 |                      0 |
| Defense | count_label | 3-0     |  1268 |        361 |        907 |               0.2847 |         40 |                   0 |            23 |                      0 |
| Defense | count_label | 3-1     |  2350 |       1474 |        876 |               0.6272 |        123 |                   6 |            58 |                      0 |
| Defense | count_label | 3-2     |  4181 |       3405 |        776 |               0.8144 |        269 |                  48 |           123 |                      0 |

The retained correction distribution changes sharply. At 0–0, the full defensive population has 482 of 1,799 corrections (26.8%); the retained sample has 181 of 198(91.4%). Only 0–0,0–1 and 1–0 contribute any retained defensive corrections. This is a property of the mask and observed events, not a new claim about how players behave by count. It warrants the optional fifth scientific figure without any additional outcome model.

| role    | dimension     |   group |     n |   retained |   excluded |   retention_fraction |   requests |   requests_retained |   corrections |   corrections_retained |
|:--------|:--------------|--------:|------:|-----------:|-----------:|---------------------:|-----------:|--------------------:|--------------:|-----------------------:|
| Defense | inning        |       1 | 16504 |      12789 |       3715 |               0.7749 |        331 |                  15 |           224 |                      0 |
| Defense | inning        |       2 | 15547 |      13087 |       2460 |               0.8418 |        300 |                  32 |           203 |                      0 |
| Defense | inning        |       3 | 15892 |      14115 |       1777 |               0.8882 |        332 |                  97 |           211 |                     43 |
| Defense | inning        |       4 | 15378 |      13982 |       1396 |               0.9092 |        317 |                  86 |           192 |                     27 |
| Defense | inning        |       5 | 15155 |      13915 |       1240 |               0.9182 |        336 |                 105 |           203 |                     40 |
| Defense | inning        |       6 | 14779 |      13630 |       1149 |               0.9223 |        383 |                 119 |           210 |                     34 |
| Defense | inning        |       7 | 14282 |      13140 |       1142 |               0.92   |        349 |                 101 |           207 |                     25 |
| Defense | inning        |       8 | 13350 |      12278 |       1072 |               0.9197 |        363 |                 129 |           170 |                     26 |
| Defense | inning        |       9 |  8899 |       7972 |        927 |               0.8958 |        392 |                 113 |           179 |                      3 |
| Defense | own_inventory |       1 | 37321 |      33973 |       3348 |               0.9103 |        746 |                 221 |           435 |                     55 |
| Defense | own_inventory |       2 | 92465 |      80935 |      11530 |               0.8753 |       2357 |                 576 |          1364 |                    143 |

First-inning defensive rows retain 77.5% of opportunities but zero of 224 observed corrections. The retained mask removes review/correction events across innings, not just late-game rows. Defensive opportunity retention is 91.0% for bank 1 and 87.5% for bank 2. Full margin-bin, count/stance, inning, score, type, sector, team and participant profiles are saved in CSVs.

## Players and teams

All 30 teams and all 1,339 games remain represented in each role's shared target. Defensive team opportunity retention ranges from 86.9% to 90.3%; batting from 67.5% to 75.9%. Whole-team exclusion does not explain the event loss. Participant-level removal still varies: the complete MLBAM-ID audit includes batter, pitcher and receiver opportunity/review/correction retention. IDs are not converted to invented names and no player-level hypothesis tests are run. See `tables/participant_team_retention.csv`.

## Positivity, support and extrapolation

| role    | retained   |   bank |     n |   requests |   corrections |   propensity_p01 |   propensity_median |   propensity_p99 |   outside_05_95_fraction |   effective_opportunities |   max_normalized_weight |
|:--------|:-----------|-------:|------:|-----------:|--------------:|-----------------:|--------------------:|-----------------:|-------------------------:|--------------------------:|------------------------:|
| Batter  | False      |      1 |  3856 |        527 |           291 |         0.04037  |             0.4698  |           0.9089 |                  0.01893 |              3289         |               0.0004858 |
| Batter  | False      |      2 | 13035 |       1438 |           825 |         0.0031   |             0.1038  |           0.7065 |                  0.3332  |              6348         |               0.0004129 |
| Batter  | True       |      1 | 12711 |        228 |            61 |         0.05     |             0.4742  |           0.8899 |                  0.01062 |                 1.101e+04 |               0.0001484 |
| Batter  | True       |      2 | 28901 |        411 |           117 |         0.004561 |             0.1779  |           0.7403 |                  0.1939  |                 1.713e+04 |               0.0001424 |
| Defense | False      |      1 |  3348 |        525 |           380 |         0.03001  |             0.4644  |           0.9298 |                  0.02389 |              2837         |               0.0005536 |
| Defense | False      |      2 | 11530 |       1781 |          1221 |         0.002639 |             0.09863 |           0.7078 |                  0.3319  |              5551         |               0.0004655 |
| Defense | True       |      1 | 33973 |        221 |            55 |         0.04863  |             0.4721  |           0.9221 |                  0.01442 |                 2.925e+04 |               5.521e-05 |
| Defense | True       |      2 | 80935 |        576 |           143 |         0.00479  |             0.1685  |           0.7308 |                  0.2049  |                 4.719e+04 |               5.331e-05 |

The rich estimator weights **observed** request/correction outcomes. It does not predict hypothetical successful corrections for unreviewed calls. Nevertheless, its propensity function borrows across covariate configurations, including configurations lacking the strict mask's local cell counts. Its interpretation depends on modeled overlap and measured balance, not exact local comparability everywhere. The original primary balance/propensity diagnostics and the new matched-refit balance tables are retained.

The nearest-opposite diagnostic compares standardized margin, x and normalized height within the same inning/count/stance. Excluded pitches have a larger median nearest distance, but most still have an observed opposite-bank neighbor in that coarser stratum. Distances alone do not prove or solve positivity. The diagnostic separates sparse fine-cell support from a categorical claim of impossible treatment assignment.

## Scope

All 188,289 observations were already explored. The six primary source contrasts and their multiplicity results remain source findings. Two targeted propensity refits complete the requested bridge; no new hypothesis search follows. All 483 reserved games remain excluded. Earlier files are preserved. The audit supports a population-selection poster story, with model and support limitations visible rather than an automatic preference for either estimate.
