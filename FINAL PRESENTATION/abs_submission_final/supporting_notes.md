# Supporting methods, uncertainty and complete results

This is a design revision of the completed exploratory ABS study, not new research. No new statistical model or hypothesis test was run. The poster's figures use the exact previously verified point estimates and uncertainty. Earlier poster versions and all 483 protected games remain unchanged.

## Population and definitions

The observational unit is one eligible tracked ordinary called pitch in regulation, with one or two challenges remaining, in 1,339 exploration games from 2026. There are 58,503 batting and 129,786 defensive opportunities. Batting uses original called strikes; defense uses original called balls. Review logs recover the original call where Statcast reflects the final ruling. Requests and successful corrections use opportunity denominators; conditional success uses requested reviews. Success means official overturn, not every umpire error. Eligibility and zone geometry are reconstructed proxies, including a conservative position-player pitching exclusion; per-pitch technical outages are not fully authenticated.

Availability is recorded before applying the current review result. One remaining challenge implies one prior failed request; two implies none. This history makes availability endogenous. Adjustment and comparisons of measured situations do not identify a causal scarcity effect, optimal strategy, runs gained, or player judgment at identical information. This cohort was previously explored; no result here is independent validation.

## Weighting and support

Overlap weights use the frozen C=1 ridge propensity model for one versus two remaining challenges. A pitch receives the fitted probability of being in the other group. The design includes game context, count/handedness, location splines and signed margin, pitch type/speed, workload and player/team identities. It provides approximate measured balance, not causal exchangeability or guaranteed exact balance. Full methods and prior audits are copied unchanged under `sources/`. The balance diagnostic takes the largest absolute difference between one- and two-challenge feature means, divided by each feature’s fixed full-cohort pooled within-group standard deviation. The same denominator is used before and after weighting, over the same nonconstant model features. Full-cohort defense changes from 0.663993 unweighted to 0.015646 weighted; these maxima can occur on different features and do not measure omitted-confounder balance.

The strict reference cells use exact inning, ball-strike count and batter handedness; score bands below −2, within ±2, above +2; signed-location-margin cutpoints −3, −1, −0.5, 0, 0.5, 1, 3 inches. Each group needs at least five opportunities from at least three distinct games at EACH challenge level. These are opportunity-derived criteria, applied identically to pitches, requests and successes. They are not success-count thresholds. All individual relaxations preserve the original fitted weighting function; combining pitch-location groups does not remove pitch location from the model.

The rare geometric region contains 5,657/129,786 (4.36%) defensive opportunities. It occupies 1,416 populated fine cells, of which only 40 meet the reference requirements. Its opportunity retention is 847/5,657 (14.97%), while original-call-favoring opportunities retain 114,061/124,129 (91.89%). Every observed defensive correction is in the former region. These reconstructed labels are not official verdicts on unreviewed calls. The old raw-data audit independently checked joins, duplicates, pre-pitch counts, availability timing and the support mask; the existing count anomaly was disclosed rather than repaired for a dramatic result.

## Observed counts versus adjusted rates

Observed retention is exact sample arithmetic: pitches 114,908/129,786 = 88.5%; requests 797/3,103 = 25.7%; successes 198/1,799 = 11.0%. Combining location bands keeps 1,764/1,799 = 98.1%. The main three-bar chart displays retained/original counts alongside retention percentages. Retention percentages are different from challenge success rates.

Raw observed counts/rates:

| role    |   inventory |   opportunities |   requests |   overturns |   request_per1000 |   success_per100 |   yield_per1000 |
|:--------|------------:|----------------:|-----------:|------------:|------------------:|-----------------:|----------------:|
| Batter  |       1.000 |           16567 |        755 |         352 |            45.573 |           46.623 |          21.247 |
| Batter  |       2.000 |           41936 |       1849 |         942 |            44.091 |           50.946 |          22.463 |
| Defense |       1.000 |           37321 |        746 |         435 |            19.989 |           58.311 |          11.656 |
| Defense |       2.000 |           92465 |       2357 |        1364 |            25.491 |           57.870 |          14.752 |

Adjusted means AND one-minus-two contrasts (95% conditional working intervals):

| role    | outcome            |   estimate |   ci_low |   ci_high |
|:--------|:-------------------|-----------:|---------:|----------:|
| Batter  | request_one        |     42.346 |   38.140 |    46.553 |
| Batter  | request_two        |     58.212 |   53.988 |    62.436 |
| Batter  | success_one        |     46.812 |   43.064 |    50.560 |
| Batter  | success_two        |     44.540 |   41.588 |    47.492 |
| Batter  | yield_one          |     19.823 |   17.307 |    22.339 |
| Batter  | yield_two          |     25.928 |   23.593 |    28.262 |
| Batter  | request_difference |    -15.866 |  -20.219 |   -11.513 |
| Batter  | success_difference |      2.272 |   -2.083 |     6.627 |
| Batter  | yield_difference   |     -6.105 |   -8.851 |    -3.358 |
| Defense | request_one        |     18.547 |   16.530 |    20.565 |
| Defense | request_two        |     33.032 |   30.824 |    35.239 |
| Defense | success_one        |     58.820 |   54.845 |    62.795 |
| Defense | success_two        |     49.405 |   46.364 |    52.447 |
| Defense | yield_one          |     10.910 |    9.530 |    12.289 |
| Defense | yield_two          |     16.320 |   15.068 |    17.571 |
| Defense | request_difference |    -14.484 |  -16.561 |   -12.407 |
| Defense | success_difference |      9.415 |    5.366 |    13.463 |
| Defense | yield_difference   |     -5.410 |   -6.785 |    -4.035 |

Request/correction means and changes are per 1,000 opportunities. Success means are percentages of weighted requests; success changes are percentage points. All twelve marginal intervals appear in the behavior graphs, explicitly labeled as marginal. The six one-minus-two difference intervals are retained here; overlapping marginal intervals are not tests of those differences. Batting success remains uncertain. These are adjusted associations, not raw population rates.

Using the SAME opportunity weights, correction rate = request frequency × selected success fraction exactly. Separate standardization targets would generally break that identity. The poster does not interpret the identity as a causal pathway.

## Before/after comparison

The original fitted function remains fixed; only the included pitches change. The correction difference moves from −5.4099 to −0.4398 per 1,000 opportunities. The paired change is +4.9701 [3.6620, 6.2781]. The poster rounds the 91.87% reduction in point-estimate magnitude to 92%; it is not a reduction in bias or a gain in accuracy. The restricted interval includes zero but does not establish equivalence. Events become much rarer: the adjusted two-challenge rate is 16.32 before versus 2.16 after. Relative rates are less changed and less precisely estimated.

| method                  | outcome          |   estimate |   ci_low |   ci_high |
|:------------------------|:-----------------|-----------:|---------:|----------:|
| full_overlap            | yield_difference |     -5.410 |   -6.785 |    -4.035 |
| full_overlap            | yield_ratio      |      0.669 |    0.595 |     0.752 |
| full_fit_matched_target | yield_difference |     -0.440 |   -1.072 |     0.193 |
| full_fit_matched_target | yield_ratio      |      0.796 |    0.568 |     1.116 |
| matched_refit_overlap   | yield_difference |     -0.632 |   -1.182 |    -0.082 |
| matched_refit_overlap   | yield_ratio      |      0.721 |    0.539 |     0.964 |
| strict_cell_weighting   | yield_difference |     -0.688 |   -1.243 |    -0.133 |
| strict_cell_weighting   | yield_ratio      |      0.703 |    0.521 |     0.948 |

Refitted overlap weights on restricted rows give −0.6323 [−1.1822, −0.0824]; harmonic cell weights give −0.6882 [−1.2433, −0.1331]. These secondary choices remain in the supporting record rather than occupying another main chart.

## All sensitivity specifications

All twelve points below plus the before-restriction full reference are plotted. The strict and location-combined cases are emphasized; secondary original rules retain their points and CIs without numeric labels. Every rule requires at least three games per group. Wider location bands merge adjacent half-inch bands while retaining the sign boundary; grouped innings are 1–3, 4–6 and 7–9. The three added individual relaxations are previously calculated estimates from the same fitted function and interval method. These specifications share data and are not independent experiments.

| label   | description                                                                         |   retention_pct |   estimate |   ci_low |   ci_high |
|:--------|:------------------------------------------------------------------------------------|----------------:|-----------:|---------:|----------:|
| 1       | Strict: fine location bands, exact inning/count/hand, score bands; ≥5 pitches/group |          11.006 |     -0.440 |   -1.072 |     0.193 |
| 2       | Same as strict; minimum 3 pitches/group                                             |          22.902 |     -1.387 |   -2.293 |    -0.480 |
| 3       | Same as strict; minimum 10 pitches/group                                            |           1.834 |      0.017 |   -0.280 |     0.314 |
| 4       | Wider location bands; minimum 3 pitches/group                                       |          32.073 |     -1.896 |   -3.030 |    -0.762 |
| 5       | Wider location bands; minimum 5 pitches/group                                       |          18.288 |     -0.933 |   -1.764 |    -0.102 |
| 6       | Wider location bands; minimum 10 pitches/group                                      |           6.504 |     -0.349 |   -0.830 |     0.133 |
| 7       | Innings grouped 1–3, 4–6, 7–9; fine location; minimum 5                             |          35.297 |     -1.923 |   -3.011 |    -0.835 |
| 8       | Score bands combined; fine location; minimum 5                                      |          25.792 |     -1.485 |   -2.576 |    -0.393 |
| 9       | Wider location bands and grouped innings; minimum 5                                 |          46.804 |     -2.751 |   -3.998 |    -1.504 |
| A       | Combine all innings for support; other requirements unchanged                       |          71.762 |     -3.594 |   -4.854 |    -2.335 |
| B       | Combine ball-strike counts for support; other requirements unchanged                |          76.765 |     -4.853 |   -6.187 |    -3.519 |
| C       | Combine all pitch-location bands for support; other requirements unchanged          |          98.054 |     -5.317 |   -6.670 |    -3.964 |

## Full count denominators

The heatmaps have the same 0–100% color scale and one percentage per cell. At 0–0, 181/482 = 37.6% of successes are retained. The 0–0 share among all successes is 482/1,799 = 26.8%; among retained successes it is 181/198 = 91.4%. These fractions have different denominators. This is composition, not success at that count. Nine counts retain no successes because no opportunities whose estimated geometry favors an overturn survive there. Sample zero retention does not imply zero population success probability.

|   balls |   strikes |         n |   retained_n |   corrections |   retained_corrections |   opportunity_pct |   correction_pct |
|--------:|----------:|----------:|-------------:|--------------:|-----------------------:|------------------:|-----------------:|
|   0.000 |     0.000 | 35713.000 |    33591.000 |       482.000 |                181.000 |            94.058 |           37.552 |
|   0.000 |     1.000 | 18653.000 |    16559.000 |       224.000 |                  7.000 |            88.774 |            3.125 |
|   0.000 |     2.000 | 11077.000 |    10132.000 |       111.000 |                  0.000 |            91.469 |            0.000 |
|   1.000 |     0.000 | 12081.000 |    10602.000 |       159.000 |                 10.000 |            87.758 |            6.289 |
|   1.000 |     1.000 | 12397.000 |    10990.000 |       178.000 |                  0.000 |            88.650 |            0.000 |
|   1.000 |     2.000 | 13504.000 |    12373.000 |       146.000 |                  0.000 |            91.625 |            0.000 |
|   2.000 |     0.000 |  3790.000 |     2747.000 |        65.000 |                  0.000 |            72.480 |            0.000 |
|   2.000 |     1.000 |  5526.000 |     4447.000 |        96.000 |                  0.000 |            80.474 |            0.000 |
|   2.000 |     2.000 |  9246.000 |     8227.000 |       134.000 |                  0.000 |            88.979 |            0.000 |
|   3.000 |     0.000 |  1268.000 |      361.000 |        23.000 |                  0.000 |            28.470 |            0.000 |
|   3.000 |     1.000 |  2350.000 |     1474.000 |        58.000 |                  0.000 |            62.723 |            0.000 |
|   3.000 |     2.000 |  4181.000 |     3405.000 |       123.000 |                  0.000 |            81.440 |            0.000 |

## Confidence intervals and dependence

Analytic influences include original fitted-propensity and empirical weighted-mean variation. The saved analysis uses maximum marginal variance across game, actor, pitcher, batter, team and specified crossed game/player/team candidates, with t(29). Grouping, preprocessing, penalty choice and prior research selection remain outside coverage. This is not a guarantee of conservative coverage for arbitrary dependence; the nine-rule intervals are not simultaneous bands. Paired changes preserve covariance between the before/after estimates. No CI endpoints are added to obtain a change interval. No new bootstrap or refitting is claimed.

## Contribution and practical interpretation

Conservation is prior art: [Lee et al., §6.3.3](https://arxiv.org/html/2609.25525v1). The scarcity/value trade-off is developed by [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452). [Li et al.](https://arxiv.org/html/1404.1785v3) establishes the weighting/target-population framework. Our contribution is a measured ABS case explaining disproportionate event loss, count composition and a fixed-fit population bridge; publication priority is not established. A baseball analytics department should inspect event support alongside pitch support before generalizing an adjusted scarcity comparison. No policy improvement or causal effect is inferred.

The prior observed-location diagnostic had broad overlap and did not explain the local support failure as directly as the restriction and count charts. It remains preserved; an extra strike-zone image was omitted from this poster to avoid clutter and a weak visual explanation.

The final submission preserves the foundation’s three-column, six-section layout. No section frames, cards or drawn alignment grid are used. All explanatory text is black, with navy/dark orange for data and restrained emphasis. Only secondary graphical marks are gray. The [Princeton poster guide](https://libguides.princeton.edu/posters) was consulted for logical flow, contrast and distance readability. Visual reviews simulate the requested audiences; they are not human-comprehension experiments.
