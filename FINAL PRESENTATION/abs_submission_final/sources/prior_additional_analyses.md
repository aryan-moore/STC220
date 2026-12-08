# Completed additional analyses

All results are exploratory. These analyses use actual observed data and the previously explored 1,339-game cohort. No protected outcomes were opened. `protocol.md` was frozen before the new ablation and bootstrap results, after the old headline was already known.

## 1. Raw data and event sequencing

The read-only, explicitly game-whitelisted database query returns 395,843 exploration pitch/event rows and 5,831 challenge records (including extra-inning reviews). Pitch and review keys are unique and nonmissing; every review joins once; game challenge and overturn totals agree with `abs_games`. Original calls are recovered from review logs because Statcast descriptions can reflect the final ruling. Team availability is shared across offense and defense and is recorded BEFORE applying the current failed review.

The independently constructed ordinary regulation, valid-location, one/two-challenge cohort exactly matches 58,503 batting opportunities (2,604 requests, 1,294 corrections) and 129,786 defensive opportunities (3,103 requests, 1,799 corrections). Independent rounded-rectangle distances differ by at most 2.2×10⁻¹⁴ inches. This validates the implementation against the local database, not the database against broadcast video or a second location provider.

Among 294,091 adjacent within-PA count transitions checked, one is anomalous: game 824212, PA 43, pitch 3 is a swinging third strike followed by another 0–2 pitch. It was already documented in prior work. The original estimate retains its records; none of this PA's three analysis opportunities is a defensive review. All first pitches start at 0–0. Review table counts are not independently available, so count validation uses source Statcast plus sequencing, rather than claiming a second official count feed.

One batting review with missing geometry is excluded (it was overturned). All 3,103 defensive regulation reviews are included. A missing-location exclusion is applied to all three outcomes together. Game-level ABS status and the conservative fielding-roster proxy for position-player pitching remain imperfect legal-eligibility measurements. Full flow: `raw_denominator_flow.csv`.

## 2. Why corrections disappear

There are 3,707 populated defensive fine cells. The identical opportunity-derived rule is applied to pitches, requests and corrections; successful reviews are not separately filtered. Of the excluded 1,601 corrections, 662 are in cells with no opposite-availability opportunity and 939 are in cells with fewer than five in one group. No additional correction is lost solely to the three-game requirement once five opportunities are required.

Only 5,657/129,786 defensive calls (4.36%) favor an overturn geometrically. They are fragmented across 1,416 nonempty cells and only 40 cells survive. Their retention is 847/5,657 = 14.97%. By contrast, 114,061/124,129 = 91.89% of original-call-favoring pitches survive. Every one of the 1,799 observed official corrections lies in the first region. This is an observed agreement, not permission to call every unreviewed geometric disagreement an official umpire error.

The 0–0 count supplies 35,713/129,786 = 27.52% of all defensive opportunities, 1,980/5,657 = 35.00% of overturn-favoring opportunities and 482/1,799 = 26.79% of corrections before restriction. It is not initially 91.4% of corrections. Later counts have fewer rare opportunities to distribute over inning × stance × score × margin cells. Early-game one-challenge opportunities are especially scarce (634 in inning 1 versus 15,870 with two), which adds joint sparsity. Nine counts retain NONE of their overturn-favoring opportunities, explaining their zero retained corrections. At 0–1 and 1–0, 40 such pitches survive in each count; at 0–0, 767 survive. Availability differences, rare locations and contextual partitioning jointly matter; a uniquely behavioral explanation is not supported.

## 3. Targeted restriction relaxations

Estimand: observed correction retention and the original fitted-weight one-minus-two correction contrast after changing exactly one support requirement. The original coefficient vector, feature definitions, outcome and fitting population are unchanged. Every specified relaxation is reported. These diagnostics do not identify unique causal contributions.

| rule                    |   opportunities |   corrections |   opportunity_pct |   correction_pct |
|:------------------------|----------------:|--------------:|------------------:|-----------------:|
| reference               |          114908 |           198 |            88.537 |           11.006 |
| omit_inning             |          128209 |          1291 |            98.785 |           71.762 |
| omit_count              |          127838 |          1381 |            98.499 |           76.765 |
| omit_stance             |          120539 |           463 |            92.875 |           25.737 |
| omit_score              |          121000 |           464 |            93.230 |           25.792 |
| omit_geometry           |          127900 |          1764 |            98.547 |           98.054 |
| minimum_opportunities_1 |          119260 |           412 |            91.890 |           22.902 |
| minimum_games_1         |          114908 |           198 |            88.537 |           11.006 |
| geometry_side_only      |          125051 |           717 |            96.352 |           39.855 |

The “min 1 opportunity” rule still requires at least three distinct games, so it effectively needs at least three observations in each group. The “min 1 game” rule still requires five opportunities, and adds no corrections here. Pooling geometry SIDE only keeps 39.9%; pooling all geometry bands keeps 98.1%, showing that both sign segregation and finer subdivisions contribute.

| rule                    |      n |   corrections |   estimate |   ci_low |   ci_high |   max_abs_smd |
|:------------------------|-------:|--------------:|-----------:|---------:|----------:|--------------:|
| full                    | 129786 |          1799 |     -5.410 |   -6.785 |    -4.035 |         0.016 |
| reference               | 114908 |           198 |     -0.440 |   -1.072 |     0.193 |         0.015 |
| omit_inning             | 128209 |          1291 |     -3.594 |   -4.854 |    -2.335 |         0.016 |
| omit_count              | 127838 |          1381 |     -4.853 |   -6.187 |    -3.519 |         0.016 |
| omit_stance             | 120539 |           463 |     -1.341 |   -2.412 |    -0.271 |         0.017 |
| omit_score              | 121000 |           464 |     -1.485 |   -2.576 |    -0.393 |         0.016 |
| omit_geometry           | 127900 |          1764 |     -5.317 |   -6.670 |    -3.964 |         0.016 |
| minimum_opportunities_1 | 119260 |           412 |     -1.387 |   -2.293 |    -0.480 |         0.018 |
| minimum_games_1         | 114908 |           198 |     -0.440 |   -1.072 |     0.193 |         0.015 |
| geometry_side_only      | 125051 |           717 |     -2.140 |   -3.332 |    -0.948 |         0.016 |

Intervals are fit-aware, clustered, conditional working intervals, in corrections per 1,000 opportunities. The larger recovery under pooled geometry is not a recommendation to ignore location: the same fitted weighting model continues to include it. These comparisons show that stringent local sample support is a design choice beyond the model's smooth location adjustment.

All 32 subsets of inning/count/stance/score/geometry were evaluated for retention only. No contrast or significance search was conducted over these 32 subsets. Averaging incremental loss over every ordering allocates 34.3% of the 1,601 lost defensive corrections to geometry partitioning, 26.6% to count, 25.1% to inning, 7.5% to score and 6.5% to stance. This allocation sums exactly and is an order-averaging convention, not a uniquely identified mechanism or independent causal effect. One-at-a-time recovered percentages cannot be added; restrictions interact. Full tables: `factorial_retention.csv`, `order_averaged_loss_allocation.csv`.

## 4. Count-specific coverage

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

The kept/original denominators refer to their OWN outcome at that count. The 0–0 correction retention is 181/482 = 37.6%, versus 17/1,317 = 1.3% across the other counts. The retained correction COMPOSITION is 181/198 = 91.4%. These are different denominators. No claim of population-zero correction probability follows from a sample zero.

## 5. Existing nine-rule sensitivity

For the nine existing defensive rules, the descriptive correlation between correction retention and the signed contrast is −0.996 (rank correlation −1). The rules are dependent, partially nested, and all preserve exact count/stance and minimum three games. No correlation significance test is appropriate or reported. More permissive rules retain more corrections and give larger negative absolute gaps. This is useful within this design family; it does not imply retaining an event causes an association or that the observed full estimate is truth.

The analogous batting relationship is weak (Pearson −0.400, rank −0.300), so the strong retention–gap relationship must not be generalized automatically to both roles. All nine original points and intervals remain in the figure and source table, including the restrictive near-zero specification with only 33 retained defensive corrections.

## 6. Balance, effective information and weights

The maximum absolute standardized feature difference falls from 0.664 to 0.0156 for defense and from 0.659 to 0.0255 for batting. The same unweighted pooled within-group SD is used before and after. Ridge penalization prevents a claim of guaranteed exact balance. Many controls and identities are present (1,829 defensive model columns); measured feature balance is not exchangeability.

| role    | rule      |   bank |     n |   requests |   corrections |       ess |   request_ess |   correction_ess |
|:--------|:----------|-------:|------:|-----------:|--------------:|----------:|--------------:|-----------------:|
| Batter  | full      |      1 | 16567 |        755 |           352 | 14298.266 |       637.815 |          298.885 |
| Batter  | full      |      2 | 41936 |       1849 |           942 | 23443.988 |      1188.433 |          563.075 |
| Batter  | reference |      1 | 12711 |        228 |            61 | 11010.655 |       192.583 |           51.356 |
| Batter  | reference |      2 | 28901 |        411 |           117 | 17129.439 |       305.483 |           82.289 |
| Defense | full      |      1 | 37321 |        746 |           435 | 32082.111 |       629.217 |          369.074 |
| Defense | full      |      2 | 92465 |       2357 |          1364 | 52720.579 |      1516.694 |          808.498 |
| Defense | reference |      1 | 33973 |        221 |            55 | 29247.293 |       189.476 |           50.207 |
| Defense | reference |      2 | 80935 |        576 |           143 | 47192.522 |       426.678 |           99.627 |

Opportunity ESS is a precision diagnostic for the weighted denominator, not a substitute for event counts. Under the reference rule, defensive opportunity ESS remains about 29,247 and 47,193, while correction-weight ESS is only 50.2 and 99.6. ESS for outcome-event weights is not an independent effective number of games or a formal degrees-of-freedom calculation. Full weight/propensity quantiles and every model feature's balance are saved. No inverse-probability explosion occurs because overlap weights are bounded, but small propensity and target changes remain relevant.

## 7. Uncertainty and support resampling

The existing analytic intervals include the derivative of the originally fitted ridge propensity and empirical weighted means. Covariance candidates cluster by game, eligible actor, pitcher, batter, team, game×actor, game×team and game×actor×pitcher, with crossed corrections as in the saved implementation. The largest marginal candidate variance is used with t(29). Defense's full-gap maximum comes from team clustering; the reference-gap maximum comes from batter clustering. Taking a maximum is a sensitivity convention, NOT proof of conservative coverage for every possible crossed dependence.

500 paired game resamples hold the coefficient vector and preprocessing fixed. One variant holds support fixed; the other rebuilds it using bootstrap opportunity counts and distinct source games actually sampled. Copies of one game do not count as new distinct games.

| variant      | quantity        |   mean |    sd |   percentile_low |   percentile_high |
|:-------------|:----------------|-------:|------:|-----------------:|------------------:|
| fixed_mask   | full            | -5.376 | 0.813 |           -6.906 |            -3.746 |
| fixed_mask   | restricted      | -0.410 | 0.328 |           -1.073 |             0.273 |
| fixed_mask   | paired_change   |  4.966 | 0.754 |            3.478 |             6.343 |
| fixed_mask   | opportunity_pct | 88.536 | 0.151 |           88.259 |            88.820 |
| fixed_mask   | correction_pct  | 11.029 | 0.772 |            9.642 |            12.533 |
| rebuilt_mask | full            | -5.376 | 0.813 |           -6.906 |            -3.746 |
| rebuilt_mask | restricted      | -0.311 | 0.374 |           -1.045 |             0.398 |
| rebuilt_mask | paired_change   |  5.064 | 0.776 |            3.570 |             6.487 |
| rebuilt_mask | opportunity_pct | 87.706 | 0.338 |           87.043 |            88.325 |
| rebuilt_mask | correction_pct  | 10.979 | 1.347 |            8.284 |            13.654 |

Rebuilding support increases event-retention variability: the 2.5–97.5 percentile range is 8.28%–13.65%. The fixed-fit population shift remains positive, 3.57–6.49 per 1,000. This addresses one discontinuous preprocessing step. It does not refit the propensity, include model/rule/idea selection, or handle player/team dependence across games. The original clustered intervals remain primary. Neither resampling variant is labeled a full-pipeline bootstrap.

Existing leave-one-game/team/pitcher/catcher diagnostics were also inspected: no single cluster reverses the full defensive point sign or positive population shift with weights and support fixed. This is useful sensitivity evidence, not an exact refitting deletion analysis. The broad multiway uncertainty and conditional support remain limitations.

## 8. Compatible frequency–accuracy accounting

Within each availability group and one common set of opportunity weights, let R be weighted review frequency, C weighted official corrections per opportunity, and Q=C/R weighted success among requested reviews. Then C=R×Q EXACTLY. It would generally fail after separately standardizing Q to another covariate target or multiplying averages from different populations.

The symmetric decomposition is ΔC = (R₁−R₂)(Q₁+Q₂)/2 + (Q₁−Q₂)(R₁+R₂)/2. In the full defensive overlap target, the frequency component is −7.84 [−9.00, −6.68] and the selected-success component is +2.43 [1.35, 3.50], totaling −5.41 [−6.78, −4.04] corrections per 1,000. For batting, components are −7.25 [−9.32, −5.17] and +1.14 [−1.05, 3.33], totaling −6.10 [−8.85, −3.36]. Intervals use the joint estimator's clustered influences; component intervals must not be added to obtain a total interval. These are accounting allocations, not causal pathways.

Raw versus adjusted rates differ substantially:

| role    |   inventory |   opportunities |   requests |   overturns |   request_per1000 |   success_per100 |   yield_per1000 |
|:--------|------------:|----------------:|-----------:|------------:|------------------:|-----------------:|----------------:|
| Batter  |       1.000 |           16567 |        755 |         352 |            45.573 |           46.623 |          21.247 |
| Batter  |       2.000 |           41936 |       1849 |         942 |            44.091 |           50.946 |          22.463 |
| Defense |       1.000 |           37321 |        746 |         435 |            19.989 |           58.311 |          11.656 |
| Defense |       2.000 |           92465 |       2357 |        1364 |            25.491 |           57.870 |          14.752 |

In defense, the raw selected-success difference is only +0.44 percentage points, versus adjusted +9.41. Prior decomposition shows that almost all this adjustment shift is associated with the change in weighted requested-review geometry composition. Opportunity balance is not review-conditional geometry balance; better judgment at identical geometry is not established. Do not present the adjusted success gap as a simple raw fact or a player-skill estimate.

## 9. Absolute versus relative gap

The original full fitted-weight correction rates are 10.910 with one and 16.320 with two challenges, ratio 0.669 [0.595, 0.752]. In the reference-restricted population they are 1.719 and 2.159, ratio 0.796 [0.568, 1.116]. The absolute difference shrinks 91.9% in point magnitude, from −5.410 to −0.440. Rarity alone makes absolute differences smaller for a fixed relative effect. The ratio also changes here, but much less precisely. Therefore the 91.9% does not measure removed confounding or causal bias. A natural practical reading is “we now study many fewer correction-relevant situations.”

## Diagnostic figure decisions

Retain count coverage, event-retention bars, targeted geometry/context pooling and the nine-rule retention–gap plot as explanatory evidence. Keep inning frequency and observed pitch locations as supporting figures. The location scatter has broad overlap and very unequal group sizes; it is less informative about why cells fail than the direct cell audit. Margin success is near-deterministic in observed reviews and adds little beyond the geometry support table. None is used to claim a psychological mechanism.
