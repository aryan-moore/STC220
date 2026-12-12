# Empirical screening

All results are exploratory. The registered100 questions preceded fitting. Retained outputs contain48 scalar coefficients; global BH q-values correct that executed scalar family. They do not correct every earlier ABS analysis, all possible unrun specifications, publication selection or the fact that we selected questions from these data. All 20 chronological prediction comparisons are reported, with nominal fixed-model player-bootstrap intervals. No selected nominal interval is independent confirmation.

Initial sparse regressions reached the iteration cap. They were discarded as a complete run, retained only in `logs/nonconverged_association_screen_discarded.csv`, and rerun with the same hypotheses/covariates after L2 column preconditioning. Every retained scalar sparse fit now passes its convergence assertion. A PA join also failed on mid-PA substitutions and was corrected to include batter identity before fits. Failed runs are logged.

## Shared methods

Primary pitch models are unpenalized partial linear conditional associations. They adjust for current location and its quadratic/interaction terms, speed/movement, count, handedness, inning/outs/score, month, venue, batter and pitcher as applicable. Past-pitch variables are included where specified. The count adjustment is deliberately omitted for the two-strike contrast itself. All model-specific columns, populations and units are saved. A coefficient is not a causal response or a prescribing rule. Whiff per swing differs from swinging strikes per pitch.

The warning models use nonoverlapping ten-four-seam or fifty-swing blocks, strong recent-performance baselines, train-only transforms, fixed ridge penalties and chronological player-held evaluation. Future complete-block availability is a condition of this target, not a random sample of all decisions; no post-removal forecasts are implied. Hitter forecast83 measures future contact, not later PA strikeouts.

## Every retained scalar result

|   id | analysis_family                   | outcome         | exposure           |      n |   estimate |     ci_low |    ci_high |   q_bh_all_scalar_tests |
|-----:|:----------------------------------|:----------------|:-------------------|-------:|-----------:|-----------:|-----------:|------------------------:|
|    1 | Primary pitch screen              | swing           | previous_high      | 224081 | -0.005094  | -0.008461  | -0.001726  |              0.007801   |
|    2 | Primary pitch screen              | swing           | prev_called_strike | 355740 |  0.01115   |  0.00643   |  0.01587   |              1.362e-05  |
|    3 | Primary pitch screen              | swing           | prev_z3            |  98446 | -0.005447  | -0.01442   |  0.003532  |              0.4054     |
|    4 | Primary pitch screen              | swing           | previous_inside    | 106139 | -0.007696  | -0.01107   | -0.004325  |              2.617e-05  |
|    5 | Primary pitch screen              | swing           | velocity_contrast5 | 224081 | -0.006668  | -0.008616  | -0.00472   |              1.741e-10  |
|    6 | Primary pitch screen              | swing           | prev_whiff         | 119277 | -0.004438  | -0.01088   |  0.002006  |              0.3276     |
|    8 | Primary pitch screen              | swing           | favorable_ball     | 161045 |  0.01169   | -0.01676   |  0.04013   |              0.5762     |
|    9 | Primary pitch screen              | swing           | pa_pitch5          | 224081 |  0.07      |  0.05272   |  0.08727   |              4.331e-14  |
|   11 | Primary pitch screen              | swing_length    | two_strikes        | 220246 | -0.1308    | -0.1443    | -0.1174    |              6.366e-64  |
|   12 | Primary pitch screen              | contact         | bat_speed5         | 220246 |  0.006851  |  0.005019  |  0.008684  |              3.121e-12  |
|   12 | Primary pitch screen              | launch_speed    | bat_speed5         |  79205 |  4.27      |  4.186     |  4.353     |              0          |
|   13 | Primary pitch screen              | swing_length    | two_strikes        |  48996 | -0.1145    | -0.1368    | -0.09228   |              1.97e-21   |
|   14 | Primary pitch screen              | swing_length    | prev_whiff         |  55583 | -0.0392    | -0.05947   | -0.01893   |              0.0004531  |
|   15 | Primary pitch screen              | launch_speed    | alignment10        |  79205 | -5.539     | -5.862     | -5.217     |              7.707e-142 |
|   18 | Primary pitch screen              | swing_length    | prev_whiff         |  64520 |  0.003835  | -0.008874  |  0.01654   |              0.695      |
|   19 | Primary pitch screen              | swing_length    | previous_high      | 183018 | -0.01488   | -0.02022   | -0.009534  |              2.245e-07  |
|   24 | Primary pitch screen              | whiff           | location_change    | 188006 | -0.002063  | -0.006175  |  0.002049  |              0.4725     |
|   26 | Primary pitch screen              | launch_speed    | shape_change       |  69105 |  0.006155  | -0.005844  |  0.01815   |              0.4713     |
|   27 | Primary pitch screen              | whiff           | velocity_contrast5 |  11599 | -0.002075  | -0.02487   |  0.02072   |              0.8954     |
|   28 | Primary pitch screen              | whiff           | repeat             | 188006 |  0.01325   |  0.009084  |  0.01741   |              2.839e-09  |
|   37 | Primary pitch screen              | whiff           | prior_pa_length10  | 201800 |  0.01235   |  0.003355  |  0.02135   |              0.01728    |
|   38 | Primary pitch screen              | whiff           | previous_fast5     | 188006 | -0.0009888 | -0.002657  |  0.0006796 |              0.4054     |
|   42 | Primary pitch screen              | release_speed   | first_after_break  | 478660 | -0.6172    | -0.6664    | -0.5681    |              1.563e-93  |
|   57 | Primary pitch screen              | original_strike | shape_change       | 166175 | -3.528e-05 | -0.000227  |  0.0001564 |              0.7832     |
|   61 | Primary pitch screen              | pfx_z           | roof_closed        | 478660 |  0.007822  | -0.003554  |  0.0192    |              0.3276     |
|   65 | Primary pitch screen              | swing           | night              | 294841 |  0.002078  | -0.001417  |  0.005573  |              0.4054     |
|   69 | Primary pitch screen              | launch_speed    | temperature10      |  82784 | -0.06156   | -0.1985    |  0.07534   |              0.533      |
|   72 | Primary pitch screen              | swing           | prior_walk         | 346416 | -0.01739   | -0.02269   | -0.01209   |              9.072e-10  |
|   75 | Primary pitch screen              | swing           | repeat_fouls       | 355740 | -0.005457  | -0.008626  | -0.002289  |              0.002035   |
|   76 | Primary pitch screen              | swing           | inside2            | 355740 | -0.0006978 | -0.007025  |  0.005629  |              0.8839     |
|   79 | Primary pitch screen              | swing           | prior_long_k       | 346416 |  0.006912  | -0.002939  |  0.01676   |              0.3276     |
|   32 | Forecast training association     | nan             | release_drift_in   |    629 |  0.003502  | -0.01218   |  0.01918   |              0.737      |
|   34 | Forecast training association     | nan             | movement_loss_in   |    629 | -0.03373   | -0.09341   |  0.02595   |              0.424      |
|   39 | Forecast training association     | nan             | movement_loss_in   |    629 | -0.008945  | -0.02601   |  0.008119  |              0.466      |
|   31 | Forecast training association     | nan             | velocity_change    |    629 | -0.001754  | -0.03835   |  0.03484   |              0.9245     |
|   17 | Forecast training association     | nan             | length_sd          |    911 |  0.5809    | -1.184     |  2.346     |              0.69       |
|   81 | Forecast training association     | nan             | delta_bs           |    911 |  0.0009132 | -0.002205  |  0.004031  |              0.695      |
|   83 | Forecast training association     | nan             | bs_sd              |    911 | -0.00165   | -0.003747  |  0.0004464 |              0.2555     |
|   29 | 2025 execution/sequence extension | whiff           | surprise_bits      |  19537 | -0.001627  | -0.008919  |  0.005664  |              0.737      |
|   29 | 2025 execution/sequence extension | whiff           | surprise_bits      |  19537 | -0.001724  | -0.008988  |  0.00554   |              0.737      |
|   28 | 2025 execution/sequence extension | whiff           | repeat             |  19537 |  0.01411   | -7.26e-05  |  0.02828   |              0.1116     |
|   28 | 2025 execution/sequence extension | whiff           | repeat             |  19537 |  0.01438   |  0.0002814 |  0.02849   |              0.1043     |
|   72 | Post-screen sensitivity           | swing           | walk               | 346416 |  0.08853   |  0.08152   |  0.09554   |              4.675e-94  |
|   72 | Post-screen sensitivity           | swing           | walk               | 346278 | -0.002303  | -0.009864  |  0.005259  |              0.695      |
|   72 | Post-screen sensitivity           | swing           | walk               |  89254 | -0.1249    | -0.1422    | -0.1076    |              6.095e-39  |
|   72 | Post-screen sensitivity           | swing           | walk               | 346278 | -0.02383   | -0.02959   | -0.01806   |              1.465e-14  |
|   16 | Registered promoted questions     | contact         | prior_length_sd    |  55927 |  0.005264  | -0.01737   |  0.0279    |              0.737      |
|   73 | Registered promoted questions     | swing_length    | prior_runners      |  35314 | -0.001225  | -0.02105   |  0.0186    |              0.9227     |

## Every chronological comparison

|   id | cohort        |   train_blocks |   test_blocks |   test_players |   baseline_rmse |   augmented_rmse |   mse_gain |   gain_ci_low |   gain_ci_high |
|-----:|:--------------|---------------:|--------------:|---------------:|----------------:|-----------------:|-----------:|--------------:|---------------:|
|   32 | held_players  |            629 |            78 |             19 |         0.1926  |          0.1924  |  8.787e-05 |    -8.254e-05 |      0.000254  |
|   32 | known_players |            629 |           364 |             83 |         0.1901  |          0.1901  | -1.239e-06 |    -0.0001038 |      0.0001008 |
|   34 | held_players  |            629 |            78 |             19 |         0.561   |          0.5616  | -0.0005964 |    -0.007631  |      0.004488  |
|   34 | known_players |            629 |           364 |             83 |         0.6298  |          0.6318  | -0.002514  |    -0.007046  |      0.00287   |
|   39 | held_players  |            629 |            78 |             19 |         0.1926  |          0.1928  | -9.781e-05 |    -0.0007385 |      0.0006559 |
|   39 | known_players |            629 |           364 |             83 |         0.1901  |          0.1902  | -3.119e-05 |    -0.0005176 |      0.0003532 |
|   31 | held_players  |            629 |            78 |             19 |         0.1927  |          0.1926  |  3.324e-05 |     8.819e-08 |      7.076e-05 |
|   31 | known_players |            629 |           364 |             83 |         0.1902  |          0.1901  |  1.891e-05 |    -6.6e-06   |      4.453e-05 |
|   17 | held_players  |            911 |           123 |             62 |         3.614   |          3.621   | -0.05656   |    -0.1716    |      0.05485   |
|   17 | known_players |            911 |           377 |            210 |         3.901   |          3.899   |  0.01474   |    -0.06353   |      0.08762   |
|   81 | held_players  |            911 |           123 |             62 |         0.0648  |          0.06483 | -3.857e-06 |    -4.21e-05  |      3.318e-05 |
|   81 | known_players |            911 |           377 |            210 |         0.06876 |          0.06874 |  2.687e-06 |    -2.082e-05 |      2.349e-05 |
|   83 | held_players  |            911 |           123 |             62 |         0.0648  |          0.06486 | -8.271e-06 |    -8.386e-05 |      7.622e-05 |
|   83 | known_players |            911 |           377 |            210 |         0.06876 |          0.06868 |  1.05e-05  |    -3.82e-05  |      6.012e-05 |

|   id | cohort        |   train_blocks |   test_blocks |   test_players |   baseline_rmse_inches |   augmented_rmse_inches |   mse_gain |   gain_ci_low |   gain_ci_high |
|-----:|:--------------|---------------:|--------------:|---------------:|-----------------------:|------------------------:|-----------:|--------------:|---------------:|
|   32 | held_players  |             59 |            19 |             10 |                  3.032 |                   3.03  |   0.01064  |       -0.4272 |        0.5702  |
|   32 | known_players |             59 |            96 |             51 |                  2.922 |                   2.927 |  -0.02887  |       -0.2033 |        0.1373  |
|   34 | held_players  |             59 |            19 |             10 |                  3.032 |                   3.031 |   0.004377 |       -0.5886 |        0.5379  |
|   34 | known_players |             59 |            96 |             51 |                  2.922 |                   2.943 |  -0.1211   |       -0.3422 |        0.08192 |

|   id | cohort            |   train_swings |   test_swings |   test_pitchers |   test_batters |   baseline_brier |   augmented_brier |   brier_gain |   gain_ci_low |   gain_ci_high |
|-----:|:------------------|---------------:|--------------:|----------------:|---------------:|-----------------:|------------------:|-------------:|--------------:|---------------:|
|   29 | both_players_held |           7203 |           803 |              97 |             86 |           0.1496 |            0.1496 |    5.466e-05 |    -0.0002772 |      0.0003628 |
|   29 | known_players     |           7203 |         12197 |             373 |            348 |           0.149  |            0.1491 |   -4.273e-05 |    -0.0001473 |      5.566e-05 |

## Interpretation checks

The strongest new contribution is a measurement and incremental-value test, not a statistically significant surprise coefficient. In the 2025 sample, raw surprise correlates positively with whiffs, while the association approaches zero after current-pitch context. Adding the glove-miss proxy barely changes that adjusted coefficient. The coefficient/forward-test pair does not support a useful surprise advantage in this limited operationalization. It does not refute physical tunneling or all possible sequencing strategies.

The positive within-hitter observed bat-speed/contact coefficient is not a causal reversal of existing power/contact research. Recorded speed depends on timing/contact point and choice. Strong angle/contact-quality associations are likewise contemporaneous and contact-selected. Their small p-values do not establish new mechanical advice.

Walk sensitivity models with batter-game fixed effects are especially unsafe as behavioral evidence: short dynamic panels and conditioning on a day’s outcomes can produce severe changes in lagged-outcome coefficients. We retain the sign reversals as a diagnostic, not as a superior causal specification. Direct prior art independently disqualifies the generic 72 novelty claim.

GREEN ideas without a fitted result remain labelled feasibility-only. They were not assigned manufactured estimates. Work was concentrated on plausible gaps and the user’s original priorities rather than fitting another model for every known or blocked question.
