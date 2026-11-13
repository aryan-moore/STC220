# Preliminary results: exploratory comparison

Recommendation: develop **late-game opportunity selection**, with seasonal policy change as a secondary branch. Transfer of challenge frequency is more apparent than transfer of context-adjusted success; repeatable individual success is unresolved. All four candidates, count thresholds and negative results are retained. These results do not show that players perceive calls less accurately late in games.

## Methods and uncertainty

The analysis design was saved before new outcome models. The fixed context specification uses count indicators, own/other inventory, score, outs/runners, handedness, pitch family/speed, geometry spline/sector and missingness; phase or month is included as specified. Numerical imputation/scaling/geometry knots use training 603 only. Ridge slopes use fixed lambda 10 and bounded-check actor intercepts lambda 50; these were not optimized on exploration results. Within-actor fixed-effects linear probability models (LPMs) use fixed controls and exploration outcomes. Redundant nuisance columns are removed algebraically without using outcomes.

Raw rate intervals cluster by game. Adjusted contrasts use two-way game/actor CR1 covariance, accounting for model fitting under the fixed working specification; an explicit-dummy implementation validates the algebra. Player correlations use 1000 player-record resamples; they condition on realized player aggregates and do not fully propagate shared-game dependence in either league. Predictive differences have 2000 paired exploration-game resamples and additional two-way game/person intervals; these condition on fitted models/AAA aggregates. EB beta intervals condition on estimated hyperparameters. They are not full ability uncertainty. No candidate-level multiplicity adjustment makes these exploratory comparisons confirmatory.

## H1: frequency transfers more clearly than success

All raw-success threshold results (95% player-bootstrap intervals):

| role    |   min_challenges_each |   players |   pearson |   ci_low |   ci_high |   observed_correlation_mde80 |
|:--------|----------------------:|----------:|----------:|---------:|----------:|-----------------------------:|
| batter  |                     1 |       207 |     0.097 |   -0.036 |     0.219 |                        0.194 |
| batter  |                     5 |        52 |     0.457 |    0.220 |     0.640 |                        0.380 |
| batter  |                    10 |        13 |     0.607 |   -0.121 |     0.881 |                        0.709 |
| catcher |                     1 |        71 |     0.011 |   -0.148 |     0.179 |                        0.327 |
| catcher |                     5 |        49 |     0.146 |   -0.076 |     0.453 |                        0.391 |
| catcher |                    10 |        36 |     0.341 |    0.032 |     0.584 |                        0.452 |

The five-challenge batter subset has r=0.457, compared with 0.097 in all 207 qualifying batters. Raising the threshold changes the population and selects by realized trials in both leagues; it is not a valid way to choose the desired conclusion. The 13-batter ten-challenge subset is especially imprecise. Rough independent-player 80%-power detectable observed correlations are about 0.19 for 207 batters,0.38 for 52 and 0.71 for 13. These are planning approximations without measurement-error or AAA game-dependence correction, not observed-power evidence.

Matched MLB training and exploration observations were identical between baseline and augmentation; success conditions on a challenge, usage uses opportunities. The augmentation is the AAA-only EB success or usage logit. Positive log-loss gain is better; units are nats per observation.

| role    | measure   |   training_n |     n |   events |     gain |   two_way_ci_low |   two_way_ci_high |   brier_gain |
|:--------|:----------|-------------:|------:|---------:|---------:|-----------------:|------------------:|-------------:|
| batter  | usage     |        12157 | 27163 |     1227 | 0.001871 |         0.000963 |          0.002780 |     0.000425 |
| batter  | success   |          494 |  1227 |      594 | 0.000076 |        -0.001271 |          0.001423 |     0.000005 |
| catcher | usage     |        32098 | 72607 |     1733 | 0.000378 |         0.000139 |          0.000616 |     0.000081 |
| catcher | success   |          782 |  1733 |      981 | 0.000236 |        -0.000271 |          0.000742 |     0.000054 |

AAA records help predict **usage**, with batter gain 0.001871 and receiver-fielding gain 0.000378. Success gains are only 0.000076 and 0.000236, with intervals spanning zero. Both baselines already condition on measured geometry, which nearly determines ruling; this specifically tests residual incremental value, not every possible unadjusted notion of transfer. Fixed-model intervals omit training-fit and AAA-hyperparameter uncertainty and should not be treated as a definitive population skill test. Correlated measurement error, selection into MLB, and attribution mismatch remain.

![Cross-league raw and shrunken success](figures/01_cross_league_transfer.png)

## H2: no clear season-wide improvement in adjusted success

Raw batter attempts are 4.29% in March/April and 4.35% in September; conditional success 46.17% and 49.73%. Defense attempts rise from 2.10% to 2.80%, while success is 58.41% and 60.26%. Fixed within-player/context/geometry September-minus-April contrasts, in percentage points:

| role    | outcome   |      n | Sep_minus_Apr_pp_95CI   |
|:--------|:----------|-------:|:------------------------|
| Batter  | attempt   |  58620 | +0.40 [-0.15, +0.96]    |
| Batter  | success   |   2605 | -0.75 [-3.86, +2.36]    |
| Defense | attempt   | 130100 | +0.71 [+0.41, +1.02]    |
| Defense | success   |   3103 | +0.64 [-2.71, +3.99]    |

Defense use increases; adjusted conditional success is not clearly improving in either role. This does not fit a simple story of players becoming uniformly more conservative. Six monthly frequency-success correlations are 0.88 for batters and 0.49 for defense; six aggregated time points are not an independent learning test. Known-AAA opportunity shares change from 43.1% to 46.2% for batters and 48.0% to 51.3% for receivers between first and last month, with larger intervening shifts. Separate prior-AAA and April/September-continuing-actor diagnostics are saved; they do not eliminate time-varying selection or establish an experience effect. No-AAA-record players are not labeled novices.

![Seasonal use and success](figures/02_season_patterns.png)

## H3: late-game decline exists; causal explanation does not follow

Exploration early innings 1–3 versus late 7–9:

- Batters:375/711 (52.74%) versus 482/1075 (44.84%); late-minus-early **−7.91pp**, two-way 95% CI[−12.35,−3.46].
- Fielding:638/963 (66.25%) versus 556/1104 (50.36%); **−15.89pp**, CI[−19.92,−11.85].

Context/player adjustment without geometry yields−6.25pp [−13.70,+1.21] and−17.64pp [−23.05,−12.22]. Adding measured geometry gives+0.94pp [−1.99,+3.86] and+1.07pp [−1.01,+3.14]. Raw-minus-adjusted composition associations are−8.84pp and−16.96pp; those are descriptive accounting contrasts, not percentages causally explained.

Late challenged pitches move toward less favorable measured call error: mean oriented margin changes from+0.085 to−0.248 inch for batters and+0.610 to−0.020 for defense. Last-challenge shares rise 8.9%→45.5% and 7.5%→40.9%. Count, speed and score composition also change; full inning×role×inventory counts/intervals are saved in [raw_inning_inventory.csv](raw_inning_inventory.csv).

The LPM geometry fits produce 1089/2605 batter and 1284/3103 defense individual predictions outside 0–1. They are working linear associations, not calibrated individual probability models. A fixed training-only bounded logistic check agrees qualitatively: geometry-standardized late-minus-early **+0.40pp [−1.32,+2.11]** for batters and **+0.09pp [−1.36,+1.54]** for defense. Approximate intervals include training-fit and exploration-target influence, conditional on penalties and excluding shrinkage bias. Geometry predicts the review rule itself; the disappearing residual is not evidence of equal perception or a causal mechanism.

![Raw and standardized inning success](figures/03_inning_success.png)

## H4: leaderboards are noisy; latent ability is weakly resolved

Raw first/second-half success correlations at all specified thresholds:

| role    |   min_challenges_each |   players |   pearson |   ci_low |   ci_high |
|:--------|----------------------:|----------:|----------:|---------:|----------:|
| Batter  |                     1 |       326 |    -0.014 |   -0.129 |     0.093 |
| Batter  |                     5 |        89 |    -0.076 |   -0.295 |     0.142 |
| Batter  |                    10 |        14 |     0.020 |   -0.518 |     0.400 |
| Catcher |                     1 |        78 |    -0.039 |   -0.249 |     0.212 |
| Catcher |                     5 |        68 |     0.090 |   -0.102 |     0.282 |
| Catcher |                    10 |        53 |     0.261 |    0.008 |     0.493 |
| Pitcher |                     1 |        17 |    -0.144 |   -0.555 |     0.349 |
| Pitcher |                     5 |         0 |   nan     |  nan     |   nan     |
| Pitcher |                    10 |         0 |   nan     |  nan     |   nan     |

Catcher r=0.260 at ten challenges per half is not representative of the all-eligible r=−0.039; the context-adjusted ten-per-half catcher correlation is−0.008 [−0.328,+0.307]. Batters do not show stable raw repeatability. Pitchers have only 17 repeaters with at least one per half and none with five per half. No one-season result establishes zero ability.

Full-training beta-binomial estimates put batter and pitcher concentration at the numerical binomial-limit cap (kappa 1e6); catcher kappa 265.25 gives a working latent SD of 3.00pp. Median active-player reliabilities n/(n+kappa) are approximately 0%,12.24%,0%. These estimates describe heterogeneous **selected challenge success**, not perception. Near-cap posterior intervals and almost tied EB ranks can look absurdly precise if hyperparameter uncertainty is ignored; do not publish their narrow bands as full skill intervals.

Early-training priors differ: batter kappa 39.14 versus near-binomial catchers/pitchers. July-onward exploration forecasts show batter early-EB gain−0.001449 nats/challenge, two-way interval[−0.005191,+0.002292]; no useful improvement. Catcher gain is only 0.000000598, despite its tiny fixed-fit interval excluding zero. It arises under almost complete pooling and has negligible practical magnitude. Context-adjusted early player-offset variances estimate zero in both batter/catcher training fits; adding those offsets does not distinguish predictions from context-only. Pitcher forecasting has only 18 later challenges. All comparisons are in [H4_predictive_comparisons.csv](H4_predictive_comparisons.csv).

We explicitly refitted heterogeneity under 100 training-game resamples. Their inferred SDs inflated to roughly 27pp for batters and 12pp for catchers, far above the original fits. Repeated sampled games duplicate correlated sparse-player trials, violating the independent-binomial mixture interpretation near a variance boundary. **That distribution is not a valid confidence interval for ability.** It is retained as an adverse estimator-stability diagnostic, rather than hidden or presented as reassuring precision.

Two additional 100-draw checks resample whole player records without merging duplicated records, or simulate from the fitted beta-binomial at observed sample sizes. Their central 95% refit ranges reach 8.98pp/10.64pp for batters and 7.05pp/7.57pp for catchers, often touching the binomial boundary. All final refits converged. These are conditional working-model diagnostics, neither a fully game-clustered latent-ability interval nor evidence those upper values are real skill. Sparse pitcher fits are particularly unstable. We cannot estimate precise person-level ability heterogeneity from these data and assumptions.

![Half-season repeatability](figures/04_player_repeatability.png)

![Player challenge samples](figures/05_player_sample_sizes.png)

## Selected branch: model the decision over available opportunities

This follow-up was added after the four-candidate audit, with its own saved specification. The >0.5-inch buffer, early/late contrast and role definitions were fixed before follow-up fitting. It excludes missing and near-edge measured geometry, does not search buffer widths, and reports estimated-correct and estimated-wrong strata regardless of results. The physical measurement is not the review outcome used as a label for unchallenged pitches.

Exploration FE/LPM contrasts, late-minus-early in percentage points:

| role    | geometric_call    |     n |   events | late_minus_early_pp_95CI   |
|:--------|:------------------|------:|---------:|:---------------------------|
| Batter  | estimated_wrong   |  2894 |      652 | +4.55 [+0.19, +8.92]       |
| Batter  | estimated_correct | 32675 |      730 | +1.82 [+1.38, +2.25]       |
| Defense | estimated_wrong   |  2385 |      931 | +14.56 [+9.49, +19.63]     |
| Defense | estimated_correct | 79138 |      651 | +1.02 [+0.83, +1.21]       |

Independent training 603-only bounded logistic robustness, standardized to common exploration opportunity covariates:

| role    | geometric_call    |   training_n |   evaluation_n | late_minus_early_pp_95CI   |
|:--------|:------------------|-------------:|---------------:|:---------------------------|
| Batter  | estimated_wrong   |         1214 |           2894 | +5.93 [+1.35, +10.52]      |
| Batter  | estimated_correct |        14520 |          32675 | +1.56 [+1.01, +2.11]       |
| Defense | estimated_wrong   |         1090 |           2385 | +15.46 [+10.05, +20.87]    |
| Defense | estimated_correct |        35584 |          79138 | +0.96 [+0.73, +1.19]       |

Raw batter correct-call challenge rates rise 1.42%→3.31%; wrong-call capture 19.84%→25.32%. Fielding rates rise 0.50%→1.23% and 35.47%→44.90%. Increased use on both strata is consistent with a changed selection policy and a possible end-of-game inventory incentive; it does not identify that motive or establish irrational strategy. Linear and bounded analyses agree in direction but use different samples/fitting targets and remain exploratory. There are many opportunities, but the wrong-call batter stratum has only 2894 early/late opportunities and its LPM contrast interval is+0.19 to+8.92pp; subtle changes are poorly resolved.

Correct-call comparisons have strong within-player phase support; wrong-call strata are sparser. Exact actor overlap and training-known shares are retained. LPM out-of-range diagnostics are also retained. Modeling private confidence, fatigue or the value of unused inventory would require additional assumptions or data.

![Opportunity-based challenge selection](figures/06_opportunity_selection.png)

No finding here is a final confirmation. Approximate 80%-power detectable adjusted contrasts (2.80×SE) are 6.24pp/7.24pp on incorrect-call batter/defense strata and 0.62pp/0.27pp on correct-call strata. These are development precision estimates, not guarantees for the 483 protected games. Future selection, new-season conditions and multiple hypotheses reduce transportability.
