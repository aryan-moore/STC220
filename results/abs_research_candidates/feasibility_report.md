# Feasibility audit: four ABS research candidates

All findings here are exploratory. Original 603 training games and 1339 exploration games remain separate; the 483 reserved games were excluded using identifiers only. Existing source code, proposals and research outputs were preserved. The new sample was constructed from the SQLite source with an explicit 1942-game whitelist, not by loading a full-season public MLB dataset.

## Verified analysis population

Primary population: regulation innings 1–9, delivered ordinary called pitches (`ball`, `blocked_ball`, `called_strike`), adverse **original human call**, and at least one own challenge remaining before the pitch. Calls were reconstructed before overturns; failed earlier challenges reduce inventory and successful ones retain it. Extra innings are excluded to avoid replenishment-rule ambiguity. This is an inventory-supported opportunity proxy: technical outages, position-player pitching, denied requests and team permission are not fully observed. It is not identical to the official legal-opportunity denominator.

From 573061 whitelisted raw pitch rows,273270 supported opportunities remain:8246 challenges and 4462 overturns. There are 115 missing-geometry rows, retained with flags for main models; two receiver-ID discrepancies are flagged. H1 receiver linkage excludes the contradictory defensive identity; H4 always uses verified initiating IDs for actual challenges. See [sample_flow.csv](sample_flow.csv), [inventory_issues.csv](inventory_issues.csv), and the query ledger. No inventory reconciliation issues remained.

| split       | role    |   opportunities |   challenges |   overturns |   games |
|:------------|:--------|----------------:|-------------:|------------:|--------:|
| exploration | Batter  |           58620 |         2605 |        1295 |    1339 |
| exploration | Defense |          130100 |         3103 |        1799 |    1339 |
| training    | Batter  |           26109 |         1101 |         514 |     603 |
| training    | Defense |           58441 |         1437 |         854 |     603 |

Role rows share games. Batter opportunities are initially called strikes; Defense opportunities are initially called balls. Defense combines fielding decisions and is assigned to the receiving catcher for player effects; it is not pure catcher initiation. Person-level H4 splits actual batter/catcher/pitcher initiators. Catcher and pitcher potential opportunity denominators overlap and must never be summed.

The database contains stable IDs, game/date/inning/count, original and final call, actual challenger/type, pitcher/batter/receiver IDs, score/outs/runners, handedness, pitch type/speed, tracking location and zone bounds. We do not observe private perceptual confidence, coaching instructions, true complete prior exposure, rejected challenge requests, or the counterfactual benefit of saving inventory. Geometry is a measured proxy, not perfect official ABS truth.

## H1: real cross-league data and overlap

The [official 2025 AAA leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&season%5B%5D=2025&gameType%5B%5D=R) is accessible. Embedded JSON has stable numeric IDs and opportunity/challenge/overturn counts; all filters and count identities were verified. Saved HTML is parsed rather than relying on an ID-free visible table export.

| role    |   players |   opportunities |   challenges |   overturns |   players_with_challenge |   median_challenges |   max_challenges |
|:--------|----------:|----------------:|-------------:|------------:|-------------------------:|--------------------:|-----------------:|
| batter  |       881 |           93666 |         4487 |        2022 |                      667 |                   3 |               38 |
| catcher |       179 |          228789 |         4810 |        2585 |                      170 |                  20 |              111 |
| pitcher |         5 |               5 |            5 |           5 |                        5 |                   1 |                1 |

AAA catcher-attributed fielding decisions can be compared to MLB fielding decisions recorded with that receiver, as a secondary team/receiver-policy comparison. The five-pitcher board is incomplete and cannot support pitcher transfer. Do not merge fundamentally different initiating roles or treat five wins as meaningful 100% ability.

| role    |   min_challenges_each |   players |   aaa_challenges |   mlb_challenges |   aaa_overturns |   mlb_overturns |
|:--------|----------------------:|----------:|-----------------:|-----------------:|----------------:|----------------:|
| batter  |                     0 |       398 |             2252 |             1721 |            1005 |             832 |
| batter  |                     1 |       207 |             1575 |             1225 |             711 |             588 |
| batter  |                     5 |        52 |              682 |              530 |             302 |             269 |
| batter  |                    10 |        13 |              220 |              167 |             102 |              96 |
| catcher |                     0 |        78 |             2520 |             2515 |            1378 |            1437 |
| catcher |                     1 |        71 |             2370 |             2303 |            1293 |            1309 |
| catcher |                     5 |        49 |             1902 |             1674 |            1040 |             918 |
| catcher |                    10 |        36 |             1654 |             1279 |             897 |             695 |

At least one challenge in each league leaves 207 batters and 71 receiver IDs; requiring five leaves 52 and 49; requiring ten leaves 13 and 36. The much larger opportunity totals are not the effective sample size for player transfer. All matched batters have median 3 AAA and 2 MLB challenges; receiver medians are in [H1_challenge_count_distributions.csv](H1_challenge_count_distributions.csv). Published all-season AAA player aggregates do not supply distinct game counts or pitch-level difficulty adjustment.

This is enough for a restricted descriptive/predictive transfer study, especially usage, but not a precise general estimate of independent recognition skill. AAA→MLB selection, different pitch/umpire/opportunity distributions, changing roles, incomplete prior experience and historical rule/zone comparability remain. A verified single-game 2025 StatsAPI pilot proves pitch context is obtainable in at least one game; it does not establish a complete season archive or complete challenger attribution. The current dashboard total and older article differ by 130 challenges; see [data_source_manifest.md](data_source_manifest.md).

## H2: season changes

Monthly exploration associations use 188720 opportunities and 5708 challenges over 1339 games, not monthly independent player samples. March/April are pooled; May–September remain separate. Within-player models account for observed actor composition, count, inventory, inning phase, score, outs/runners, handedness, pitch family/speed and geometry. Known 2025 AAA overlap is a limited exposure indicator; absence does not mean ABS-naive. Strictly prior observed-date histories omit all protected games and cannot be called true cumulative experience.

Calendar behavior is estimable; perceptual learning versus strategy, changing incentives, coaching and feedback is not separately identified. Player effects remove stable differences, not time-varying opportunities or schedule/roster selection. The predeclared calendar analysis is primary within H2; no experience threshold was searched for a favorable trend.

## H3: inning patterns and selection

The decline premise is supported in exploration games. Early/late samples contain 1786 batter challenges and 2067 fielding challenges; the remaining middle innings are retained in all-inning tables. Individual opportunities provide a stronger behavioral denominator than success among selected challenges. The added >0.5-inch geometry branch has 35569 batter and 81523 fielding early/late opportunities; all near-edge exclusions and stratum sizes are reported. Within-player support and bounded-model checks are in [selected_branch_phase_support.csv](selected_branch_phase_support.csv) and [selected_branch_bounded_associations.csv](selected_branch_bounded_associations.csv).

This is the most tractable adjusted selection-policy question. Geometry-adjusted overturn probability is close to a reconstruction of the review rule, so its residual inning coefficient cannot explain causal mechanisms. Inventory is itself affected by earlier choices; conditioning defines the comparison but does not identify the effect of changing inning or conserving a challenge.

## H4: actual player samples

| role    |   opportunity_players |   challenge_players |   challenges |   overturns |   median_challenges_active |   players_atleast5 |   players_atleast10 |   players_atleast20 |
|:--------|----------------------:|--------------------:|-------------:|------------:|---------------------------:|-------------------:|--------------------:|--------------------:|
| Batter  |                   652 |                 509 |         3706 |        1809 |                          5 |                280 |                 140 |                  29 |
| Catcher |                   111 |                 105 |         4395 |        2596 |                         37 |                 96 |                  85 |                  71 |
| Pitcher |                   840 |                  92 |          145 |          57 |                          1 |                  6 |                   0 |                   0 |

Early/late game-disjoint comparisons have 326 batters,78 catchers and 17 pitchers with at least one challenge in each half; five per half leaves 89/68/0, ten leaves 14/53/0. Raw and shrunken rankings are saved, including zero-attempt players without invented ranks. A training beta-binomial mixture can describe selected-trial heterogeneity, but sparse records and boundary variance fits do not identify a precise latent ability distribution. Full model-fitting/resampling diagnostics are retained, including a failed interpretation of the naive game-resampling distribution.

## Comparative feasibility and testing

|   rank | hypothesis                   | unit                                                 | identifiable                                                | decision                                                  |
|-------:|:-----------------------------|:-----------------------------------------------------|:------------------------------------------------------------|:----------------------------------------------------------|
|      1 | H3: late-game selection      | Opportunity; clustered game/person                   | Adjusted association; no causal why                         | Develop refined opportunity-selection primary             |
|      2 | H2: season adaptation        | Within-player month; clustered game/person           | Calendar behavior; perception versus strategy not separated | Secondary calendar branch                                 |
|      3 | H1: cross-league transfer    | 398 batter / 78 receiver IDs;207 /71 challenged both | Matched-cohort prediction; not pure skill transport         | Feasible restricted replication; defer full skill project |
|      4 | H4: individual repeatability | 509 batter /105 catcher /92 pitcher initiators       | Observed repeatability; latent skill weakly resolved        | Diagnostic supporting analysis                            |

H1 fits training 603 context/feature coefficients and scores exploration 1339. H4 forecasts July-onward exploration outcomes using earlier nonreserved histories and early-training priors/context. These are legitimate developmental evaluations conditional on specifications and shared players, not final tests. H2/H3 are fitted descriptive associations on exploration data with fixed controls. No new model grid was selected against exploration outcomes. All candidate selection and later robustness work remain exploratory; no confirmatory p-value has been produced. Final testing requires a new written freeze and authorized future access, preferably a new season for generalization.
