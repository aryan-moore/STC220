# Verified data and denominator audit

The unchanged source contains 573,061 physical/event rows over 1,942 permitted games (603 training; 1,339 exploration). Only the exploration subset enters this integration's primary estimates:188,289 positive-bank opportunities, comprising 58,503 batting-side and 129,786 defensive-side calls. These include 5,707 actual requests and 3,093 official overturns. The reserved 483 game IDs are checked for exclusion only; their outcomes are never opened. No source database or full-season data download was used.

## Eligibility flow

| role    | stage               |      n |   games |
|:--------|:--------------------|-------:|--------:|
| Batter  | all_raw             | 395843 |    1339 |
| Batter  | original_adverse    |  63638 |    1339 |
| Batter  | ordinary_regulation |  62832 |    1339 |
| Batter  | geometry_valid      |  62803 |    1339 |
| Batter  | positive_bank       |  58503 |    1339 |
| Defense | all_raw             | 395843 |    1339 |
| Defense | original_adverse    | 141892 |    1339 |
| Defense | ordinary_regulation | 139804 |    1339 |
| Defense | geometry_valid      | 139730 |    1339 |
| Defense | positive_bank       | 129786 |    1339 |

The first row is the same physical stream for both roles and must not be summed across roles. Batting opportunities are original called strikes; defensive opportunities are original called balls. Only ordinary regulation pitches with valid geometry and one/two challenges remain. Zero-bank calls are excluded because no request is possible. Source position-player pitching exclusions use a conservative roster proxy. All source games were previously audited as ABS games, but individual technical outages and every exceptional legal restriction remain incompletely authenticated. Use **eligible-opportunity proxy**, not exact official legal population.

One exploration batting review was officially overturned but lacks valid geometry and is excluded consistently from all three primary outcomes. All defensive regulation reviews are retained. The review-coverage audit therefore distinguishes an observed official success from its eligibility for the tracked analysis population; it does not selectively include that success in only one denominator.

| role    |   all_exploration_regulation_reviews |   included_reviews |   excluded_reviews |   excluded_invalid_geometry |   excluded_nonordinary |   excluded_official_overturns |
|:--------|-------------------------------------:|-------------------:|-------------------:|----------------------------:|-----------------------:|------------------------------:|
| Batter  |                                 2605 |               2604 |                  1 |                           1 |                      0 |                             1 |
| Defense |                                 3103 |               3103 |                  0 |                           0 |                      0 |                             0 |

## Raw accounting

| role    |   inventory |   opportunities |   requests |   overturns |   request_per1000 |   success_per100 |   yield_per1000 |   identity_error |   games |   teams |
|:--------|------------:|----------------:|-----------:|------------:|------------------:|-----------------:|----------------:|-----------------:|--------:|--------:|
| Batter  |           1 |           16567 |        755 |         352 |           45.5725 |          46.6225 |         21.2471 |                0 |    1151 |      30 |
| Batter  |           2 |           41936 |       1849 |         942 |           44.091  |          50.9465 |         22.4628 |                0 |    1339 |      30 |
| Defense |           1 |           37321 |        746 |         435 |           19.9887 |          58.311  |         11.6556 |                0 |    1175 |      30 |
| Defense |           2 |           92465 |       2357 |        1364 |           25.4907 |          57.8702 |         14.7515 |                0 |    1339 |      30 |

Request rate=reviews/opportunities; conditional success=official overturns/reviews; correction yield=official overturns/opportunities. Their identity holds to floating-point precision in every role/bank. All unreviewed opportunities have zero realized corrections, without assigning hypothetical ABS correctness. Yield is not the fraction of all incorrect calls corrected.

## Linkage, timing and history

Raw and opportunity keys are unique at game/PA/pitch. Each adverse call belongs to one eligible side. Reviewed pitches are unique; review records determine the original call and official outcome. An independent replay checks 566,002 regulation rows and 8,246 regulation reviews over the permitted source, with zero bank discrepancies. Banks start at 2; a failed review reduces the team's shared offense/defense bank after the current decision; an overturn retains it. Extra innings are outside the population.

Prior reviews, prior successes, prior failures and elapsed own-team opportunities are computed by strictly earlier team-game review orders. Every positive-bank one-challenge row has exactly one previous unsuccessful review. Accordingly, bank state cannot be statistically separated from failure history merely by adding failed-review count as another covariate. The history sensitivity requires a prior successful review and at least 11 subsequent own-team adverse opportunities since the most recent review, and adjusts for successful-review count, opportunity order and elapsed opportunity gap. It changes the target and does not identify a scarcity mechanism.

| role    |   own_inventory |     n |   prior_review_fraction |   prior_success_fraction |   history_restricted_n |
|:--------|----------------:|------:|------------------------:|-------------------------:|-----------------------:|
| Batter  |               1 | 16567 |                 1       |                  0.47269 |                   4220 |
| Batter  |               2 | 41936 |                 0.35423 |                  0.35423 |                   8722 |
| Defense |               1 | 37321 |                 1       |                  0.46001 |                   9238 |
| Defense |               2 | 92465 |                 0.3497  |                  0.3497  |                  19863 |

The known count anomaly in game 824212/PA 43 contributes three later defensive nonrequests, all bank 1. They are retained for exact original-cohort reproduction. Omitting that PA with the existing primary weights changes the defensive request contrast by 0.00204 and correction contrast by 0.00120 per 1,000; selected success is unchanged. This is a fixed-weight point sensitivity, not a complete refit or a claim to repair the raw sequence.

## Reproduction of earlier findings

| role    | model                                 | outcome     |   old_estimate |    reproduced |   max_difference |      n |
|:--------|:--------------------------------------|:------------|---------------:|--------------:|-----------------:|-------:|
| Batter  | Challenge geometry                    | attempt     |  -0.015491494  | -0.015491494  |    0             |  58503 |
| Batter  | Challenge geometry                    | won_request |  -0.0057753545 | -0.0057753545 |    0             |  58503 |
| Batter  | Selected request success              | success     |   0.035384269  |  0.035384269  |    2.3592239e-16 |   2604 |
| Defense | Challenge geometry                    | attempt     |  -0.013043139  | -0.013043139  |    0             | 129786 |
| Defense | Challenge geometry                    | won_request |  -0.0054075729 | -0.0054075729 |    0             | 129786 |
| Defense | Selected request success              | success     |   0.094875286  |  0.094875286  |    1.3877788e-17 |   3103 |
| Batter  | Selected context + three participants | success     |   0.049905942  |  0.049905942  |    8.1878948e-16 |   2604 |
| Defense | Selected context + three participants | success     |   0.11393447   |  0.11393447   |    5.1347815e-16 |   3103 |

All eight published coefficient comparisons reproduce within 10⁻⁷, including the existing three-participant selected-success robustness. The four original models and two existing three-participant fits were reproduced, with two prespecified geometry-conditioned selected-success sensitivities. New reporting uses a common broader clustered uncertainty procedure and t(29); it does not silently inherit the narrower actor-df intervals.

The complete 148-association screen is retained; its BH and Holm adjustments were recalculated, not its 148 models. It has 24 BH and 19 Holm findings, many algebraically related. These adjustments cover that declared screen, not the repository's entire history of analysis. The source screen includes geometry-estimated correctness outcomes; retaining that record does not promote its estimated unreviewed errors to ground-truth missed corrections. The present three primary outcomes use actual requests and official overturns only.

The next 10 follow-up outcome was independently rebuilt for all 3,300 permitted first-review anchors. Exploration has 181/972 (18.62%) with one left after a failure and 346/1,310 (26.41%) with two after an overturn. Its unit is a first-review team-game anchor with 10 later adverse opportunities, not an individual opportunity or role-specific primary outcome. Prior result and resulting bank are mechanically linked. Adequate-follow-up selection remains.

## Common-support retention and weighting quality

| role    |   opportunities_retained |   opportunity_fraction |   requests_retained |   request_fraction |   corrections_retained |   correction_fraction |
|:--------|-------------------------:|-----------------------:|--------------------:|-------------------:|-----------------------:|----------------------:|
| Batter  |                    41612 |                0.71128 |                 639 |            0.24539 |                    178 |               0.13756 |
| Defense |                   114908 |                0.88537 |                 797 |            0.25685 |                    198 |               0.11006 |

Strict matching retains 71.1% of batting opportunities and 88.5% of defensive opportunities, but only 13.8%/11.0% of observed corrections. Consequently, its smaller absolute correction contrasts describe a substantially different target. It is not simply the original population with more confounding removed.

Primary overlap weights reduce maximum absolute standardized feature differences from 0.659 to 0.025 batting and 0.664 to 0.016 defense. Approximate balance is measured, not assumed exact. Around 17.4%/16.2% of opportunities have fitted bank propensities outside[.05,.95]; the overlap target downweights limited-support regions rather than claiming an effect for all games. The history restriction has weaker balance (maximum 0.087/0.055) and lower effective review counts. Detailed feature balance and effective sample sizes are retained in tables.

Source hashes, pre-run preservation metadata, independent arithmetic/uncertainty checks and final artifact hashes are in `logs/`. All 3,063 earlier files covered by the preservation snapshot remain unmodified. No chronological split or subset is described as independent confirmation.
