# Models and results

All results are exploratory. Specifications and the decision rule were saved before interaction effects. There was no pitch-type search, tuning sweep or season expansion. Exact estimands and uncertainty assumptions are in `research_question.md`.

## Primary result

The surprise × miss coefficient is **-0.004758 per nat per 10 inches** (95% working clustered interval [-0.012142, 0.002625]). Equivalently, the +1-nat surprise slope is **0.476 percentage points stronger at 5 inches than 15 inches**, interval **[-0.263, 1.214]**, among 76,380 eligible pitches in 285 games and 515 pitchers.

This is below the operational 1-point magnitude threshold. The interval includes both zero and an approximately 1-point difference; it does not prove the true interaction negligible. It does not justify a causal claim that command unlocks surprise. The fitted +1-nat surprise slopes are -0.569 percentage points at 5 inches and -1.045 points at 15 inches. Both point estimates are negative; the modest positive near-minus-far contrast does not establish an advantage from unexpected pitches. Uncertainty for the primary slope contrast is reported above.

## Secondary outcomes and measurement/pitcher sensitivity

| specification                   | outcome   |   near_minus_far_pp |     low_pp |   high_pp |     n |
|:--------------------------------|:----------|--------------------:|-----------:|----------:|------:|
| primary_raw                     | whiff     |            0.475846 | -0.262516  |  1.21421  | 76380 |
| primary_raw                     | swing     |            1.22379  |  0.109467  |  2.33811  | 76380 |
| conditional_on_swing            | whiff     |            1.09911  | -0.584322  |  2.78255  | 36795 |
| directional_miss                | whiff     |            0.405235 | -0.310015  |  1.12049  | 76380 |
| directional_miss                | swing     |            1.09606  | -0.0147957 |  2.20692  | 76380 |
| target_noise_2in                | whiff     |            0.642856 | -0.086514  |  1.37223  | 76380 |
| target_noise_2in                | swing     |            1.33036  |  0.182263  |  2.47845  | 76380 |
| target_noise_4in                | whiff     |            0.280719 | -0.422903  |  0.984342 | 76380 |
| target_noise_4in                | swing     |            0.996699 | -0.0547466 |  2.04814  | 76380 |
| training_only_calibrated        | whiff     |            0.872049 |  0.0484121 |  1.69569  | 70671 |
| training_only_calibrated        | swing     |            0.402347 | -0.705429  |  1.51012  | 70671 |
| raw_same_calibrated_rows        | whiff     |            0.505994 | -0.283335  |  1.29532  | 70671 |
| raw_same_calibrated_rows        | swing     |            1.0822   | -0.0427309 |  2.20713  | 70671 |
| drop_influential_pitcher_676979 | whiff     |            0.597449 | -0.13034   |  1.32524  | 76005 |
| drop_influential_pitcher_650911 | whiff     |            0.560248 | -0.164811  |  1.28531  | 76053 |
| drop_influential_pitcher_621111 | whiff     |            0.544675 | -0.19539   |  1.28474  | 76180 |

Swing probability is a separate behavioral endpoint. Whiff conditional on swinging is a selected-sample association. Neither can replace the all-pitch primary endpoint because its interval is more favorable. The training-only calibrated association is nominally nonzero, but changes measurement and excludes unsupported cells; the aligned raw-target row distinguishes this from sample selection. Its interval and predictive performance are reported without promoting it to a new primary result.

The 2- and 4-inch noise checks do not correct error or validate intent; they perturb the observed proxy. Signed horizontal/vertical coefficients are in `association_results.csv`, with both axes reported. The three pitcher exclusions are exact refits selected by absolute full-model cluster influence; all three results are shown. They are influence diagnostics, not independent replications.

## Chronological effectiveness prediction

Train September 6–14; evaluate September 15–28. All transforms and player effects are fitted on training only. Current pitch velocity/movement/location enter the effectiveness model, so these are retrospective pitch-outcome forecasts rather than a pre-pitch recommendation system. Family-surprise probabilities themselves remain strictly past-only.

| target                   | model      |   train_n |   test_n |   test_games |   logloss |     brier |
|:-------------------------|:-----------|----------:|---------:|-------------:|----------:|----------:|
| raw                      | A          |     27983 |    48397 |          180 |  0.34393  | 0.10013   |
| raw                      | B          |     27983 |    48397 |          180 |  0.343851 | 0.100116  |
| raw                      | C          |     27983 |    48397 |          180 |  0.343343 | 0.100001  |
| raw                      | D          |     27983 |    48397 |          180 |  0.343267 | 0.099987  |
| raw                      | D_additive |     27983 |    48397 |          180 |  0.343269 | 0.0999868 |
| training_only_calibrated | A          |     27983 |    42688 |          180 |  0.343653 | 0.0999707 |
| training_only_calibrated | B          |     27983 |    42688 |          180 |  0.343594 | 0.0999598 |
| training_only_calibrated | C          |     27983 |    42688 |          180 |  0.343236 | 0.0995156 |
| training_only_calibrated | D          |     27983 |    42688 |          180 |  0.34319  | 0.0995167 |
| training_only_calibrated | D_additive |     27983 |    42688 |          180 |  0.343191 | 0.0995062 |

A=current quality/context; B=A+surprise; C=A+error+error²; D=A+surprise+error+error²+interaction. **D_additive** is the necessary nested ablation that differs from D only by its interaction. D versus A cannot be interpreted as the interaction's contribution.

| target                   | before     | after   | loss    |         gain |       ci_low |     ci_high |   relative_gain |     n |
|:-------------------------|:-----------|:--------|:--------|-------------:|-------------:|------------:|----------------:|------:|
| raw                      | A          | B       | logloss |  7.88342e-05 |  5.61264e-06 | 0.000157517 |     0.000229216 | 48397 |
| raw                      | A          | B       | brier   |  1.47615e-05 | -4.59621e-06 | 3.4013e-05  |     0.000147423 | 48397 |
| raw                      | A          | C       | logloss |  0.000587423 |  0.000155267 | 0.000999755 |     0.00170797  | 48397 |
| raw                      | A          | C       | brier   |  0.000129348 |  3.53408e-05 | 0.000222549 |     0.0012918   | 48397 |
| raw                      | A          | D       | logloss |  0.000663056 |  0.000265718 | 0.00108312  |     0.00192788  | 48397 |
| raw                      | A          | D       | brier   |  0.000143359 |  5.24286e-05 | 0.000231507 |     0.00143172  | 48397 |
| raw                      | C          | D       | logloss |  7.56333e-05 |  1.81687e-06 | 0.000142666 |     0.000220285 | 48397 |
| raw                      | C          | D       | brier   |  1.40107e-05 | -5.22601e-06 | 3.25575e-05 |     0.000140106 | 48397 |
| raw                      | D_additive | D       | logloss |  1.87907e-06 | -5.46851e-06 | 7.50186e-06 |     5.47406e-06 | 48397 |
| raw                      | D_additive | D       | brier   | -1.42361e-07 | -1.97132e-06 | 1.36283e-06 |    -1.4238e-06  | 48397 |
| training_only_calibrated | A          | B       | logloss |  5.90125e-05 | -1.71558e-05 | 0.000132259 |     0.000171721 | 42688 |
| training_only_calibrated | A          | B       | brier   |  1.0888e-05  | -1.06305e-05 | 3.1266e-05  |     0.000108912 | 42688 |
| training_only_calibrated | A          | C       | logloss |  0.000416456 | -0.000735171 | 0.00151932  |     0.00121185  | 42688 |
| training_only_calibrated | A          | C       | brier   |  0.000455053 |  0.000264119 | 0.000648318 |     0.00455186  | 42688 |
| training_only_calibrated | A          | D       | logloss |  0.000463219 | -0.000730123 | 0.00155318  |     0.00134793  | 42688 |
| training_only_calibrated | A          | D       | brier   |  0.000454001 |  0.000264219 | 0.000658616 |     0.00454134  | 42688 |
| training_only_calibrated | C          | D       | logloss |  4.67628e-05 | -7.52484e-05 | 0.000169702 |     0.000136241 | 42688 |
| training_only_calibrated | C          | D       | brier   | -1.05164e-06 | -2.98942e-05 | 2.53024e-05 |    -1.05676e-05 | 42688 |
| training_only_calibrated | D_additive | D       | logloss |  1.67423e-06 | -0.000100134 | 9.76794e-05 |     4.87842e-06 | 42688 |
| training_only_calibrated | D_additive | D       | brier   | -1.05191e-05 | -3.27589e-05 | 1.23102e-05 |    -0.000105713 | 42688 |

For the primary raw target, the interaction-only log-loss gain is **1.8790738e-06**, interval [-5.4685142e-06, 7.5018562e-06], or **0.000547% relative improvement**. This falls far below the prespecified 0.1% relative threshold. Its Brier gain is **-1.4236143e-07**, interval [-1.9713194e-06, 1.3628325e-06]; the point estimate is slightly worse with the interaction. Training-only calibrated targets also fail to establish reliable interaction-only predictive improvement.

Paired intervals are the envelope of separate 1,000-replicate game and pitcher cluster bootstraps with training fits fixed. They omit uncertainty from refitting surprise, target calibration and effectiveness models and do not constitute full game×pitcher×batter resampling. All classifiers converged under the same fixed objective; `predictive_convergence.csv` records iterations. No alternative model was selected to improve these results.

## Practical interpretation and limits

Execution proxies add some prediction beyond realized pitch quality, but the requested interaction contributes essentially no held-out information in this pilot. That distinction matters: an apparent improvement from model A to D mostly belongs to main effects rather than moderation.

The population is short, nonrandom, tracking/target-selected and previously explored. The raw glove is not intent; calibration is uncertain; the prediction model of pitch choice is an approximation; unobserved pitch plans and batter anticipation can confound associations. Controlling realized pitch location changes the question and can block or select on strategy pathways. These estimates cannot tell a coach to throw a less familiar pitch, demonstrate an execution intervention, identify optimal pitch choice or measure run/win value. The simple interaction also cannot rule out every nonlinear relationship. We stop here rather than search for one.
