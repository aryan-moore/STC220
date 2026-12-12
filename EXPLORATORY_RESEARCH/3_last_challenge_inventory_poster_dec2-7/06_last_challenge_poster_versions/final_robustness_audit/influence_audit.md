# Game team and participant influence

**No individual game, pitcher, recorded catcher or eligible team reverses the negative full defensive contrast or positive paired restriction shift in fixed-weight, fixed-mask deletion diagnostics. Team and catcher dependence still matters.** These are sensitivity diagnostics in the explored cohort, not independent validation or exact estimator refits.

For defense, dropping one game at a time gives full contrasts from -5.509 to -5.303 and paired shifts from +4.890 to +5.072 corrections per 1,000. Dropping one eligible team gives full contrasts from -5.708 to -5.045 and shifts from +4.667 to +5.257. Every deletion is reported in `results/cluster_influence.csv`; none is removed from the main analysis.

The five largest game contributions account for 2.52% of absolute paired-shift contribution mass and 6.23% of the squared one-way game influence mass. The five largest teams account for 36.30% of absolute shift contribution mass and 47.36% of squared team influence mass. The largest single team accounts for 11.43% of squared team influence mass. The five largest catchers account for 33.89% of squared catcher influence mass. Thus the result is not a single-game artifact, but calling team/participant dependence negligible would be misleading. Squared influence shares concern one-way cluster variability; they do not partition the final maximum-candidate multiway variance.

Point contributions are signed weighted correction numerators divided by their bank denominators. They sum to the full or restricted contrast; their difference sums to the paired shift. Centered estimator influences include fitted-propensity derivatives and concern perturbation sensitivity. Their signed sum is approximately zero, so treating a few influences as a percentage of the estimated effect would be invalid. Concentration instead uses absolute point-contribution mass and squared cluster influence mass, with denominators stated.

## Complete deletion range summaries

| role    | unit    |   clusters | full_deletion_range   | change_deletion_range   |   top1_absolute_change_share |   top5_absolute_change_share |   top5_squared_change_influence_share |
|:--------|:--------|-----------:|:----------------------|:------------------------|-----------------------------:|-----------------------------:|--------------------------------------:|
| Batter  | game_pk |       1339 | [-6.318, -5.915]      | [4.827, 5.237]          |                        0.007 |                        0.031 |                                 0.059 |
| Batter  | pitcher |        791 | [-6.415, -5.901]      | [4.816, 5.329]          |                        0.012 |                        0.047 |                                 0.121 |
| Batter  | catcher |        110 | [-6.732, -5.653]      | [4.560, 5.565]          |                        0.052 |                        0.192 |                                 0.322 |
| Batter  | team    |         30 | [-6.676, -5.529]      | [4.590, 5.673]          |                        0.086 |                        0.349 |                                 0.562 |
| Defense | game_pk |       1339 | [-5.508, -5.303]      | [4.890, 5.072]          |                        0.006 |                        0.025 |                                 0.062 |
| Defense | pitcher |        802 | [-5.551, -5.277]      | [4.856, 5.090]          |                        0.009 |                        0.040 |                                 0.092 |
| Defense | catcher |        110 | [-5.595, -5.186]      | [4.744, 5.149]          |                        0.046 |                        0.190 |                                 0.339 |
| Defense | team    |         30 | [-5.708, -5.045]      | [4.667, 5.257]          |                        0.085 |                        0.363 |                                 0.474 |

Shares are proportions. The deletion calculation holds the full fitted function and original F5 mask fixed and renormalizes remaining weights. It removes rows for one recorded pitcher, catcher, eligible team, or game; deleting an eligible team does not remove every opponent opportunity in its games. A game-level deletion removes all role observations from that game. These definitions are separate perturbations, not exchangeable repetitions.

The CSV also reports first-order fit-aware deletion approximations, scaled by the omitted row fraction. They are labeled approximations and do not rebuild support or refit identity coefficients. Full refits for all clusters were not performed. Consequently, the correct conclusion is bounded: **no single recorded cluster overturns these point conclusions under frozen weights and support**.

## Largest defensive team influences on the paired change

| cluster   |    n |   full_contribution |   change_contribution |   change_influence |   deleted_full_fixed_weights |   deleted_change_fixed_weights |
|:----------|-----:|--------------------:|----------------------:|-------------------:|-----------------------------:|-------------------------------:|
| SF        | 4421 |               0.114 |                -0.118 |             -0.213 |                       -5.708 |                          5.257 |
| CHC       | 4229 |              -0.515 |                 0.442 |              0.202 |                       -5.045 |                          4.667 |
| SD        | 4225 |              -0.354 |                 0.398 |              0.194 |                       -5.244 |                          4.743 |
| BAL       | 4244 |              -0.113 |                 0.201 |              0.193 |                       -5.479 |                          4.934 |
| ATH       | 4442 |              -0.058 |                 0.030 |             -0.162 |                       -5.545 |                          5.118 |
| MIL       | 4479 |              -0.152 |                 0.036 |             -0.156 |                       -5.458 |                          5.122 |
| KC        | 4841 |              -0.220 |                 0.210 |              0.131 |                       -5.372 |                          4.925 |
| TEX       | 3794 |              -0.060 |                 0.126 |             -0.128 |                       -5.523 |                          5.001 |
| CLE       | 4580 |              -0.246 |                 0.141 |             -0.120 |                       -5.360 |                          5.013 |
| CIN       | 5728 |              -0.401 |                 0.345 |              0.118 |                       -5.230 |                          4.831 |

Full rankings for all 1,339 games, 802 defensive pitchers, 110 recorded catchers and 30 eligible teams are in the CSV. Batting includes 791 pitchers, 110 catchers and 30 teams. Figure 2 displays deletion ranges, which are not confidence intervals.
