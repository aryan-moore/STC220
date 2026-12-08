# Numerical results

All analyses are exploratory reanalyses, not independent confirmation. Intervals are pointwise 95% unless specified. Prediction improvement means baseline minus extended-model loss; positive is better. pp means percentage points. Bayesian intervals are conditional on their stated approximate likelihoods/context fits.

## Seven primary frequentist tests: one Holm family

| hypothesis | direction | p | holm_p | reject_at_05 |
|---|---|---|---|---|
| H1 | A empirical shared-target risk-ratio contrast | 0.144291 | 0.865748 | False |
| H2 | A wild-score / repeated-unit role interaction | 0.00025 | 0.00175 | True |
| H3 | A joint progression and late-close modification | 0.480307 | 1 | False |
| H4 | B empirical opponent exhaustion difference | 0.412475 | 1 | False |
| H5 | C Bayesian catcher predictive improvement | 0.922587 | 1 | False |
| H6 | D overlap-weighted failure-origin difference | 0.203502 | 1 | False |
| H7 | E training-selected class pitch-information gain | 0.313553 | 1 | False |

Only H2 survives Holm correction. The old five-test family is separate and retains its original labels. Posterior probabilities, descriptive KS distances and secondary practical-equivalence checks are not primary frequentist p-values.

## A: role/inventory association

Empirical shared-target defensive/batting **risk-ratio ratio = 0.823 [0.632, 1.073]**, compared with the earlier conditional **odds-ratio ratio** near 0.644. These are different scales and targets. The empirical game-only log-contrast interval is [-0.341, -0.039]; the wider game/team interval includes zero. Conditional wild-score statistic=24.793; 3,999 sign draws give p=0.00025 (the Monte Carlo resolution floor). Repeated-unit working p=0.000158; conservative combined primary p=0.00025.

| direction | bandwidth | quantity | estimate | se | low | high | p | game_low | game_high |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | p0 | 0.0323814 | 0.00174669 | 0.028809 | 0.0359558 | 1.26988e-17 | 0.0305455 | 0.0342173 |
| A | 1 | p1 | 0.0262389 | 0.00203094 | 0.0220852 | 0.0303926 | 1.47626e-13 | 0.0238936 | 0.0285842 |
| A | 1 | p2 | 0.0357271 | 0.00195293 | 0.0317329 | 0.0397213 | 1.81267e-17 | 0.0340645 | 0.0374117 |
| A | 1 | p3 | 0.0238397 | 0.00221597 | 0.0193075 | 0.0285984 | 1.22591e-11 | 0.0216353 | 0.026044 |
| A | 1 | contrast | -0.194217 | 0.129433 | -0.458937 | 0.0705044 | 0.144291 | -0.341406 | -0.038669 |

Bayesian team hierarchy:

| prior | mu_sd | tau_scale | mu_mean | mu_low | mu_high | ratio_mean | ratio_median | ratio_low | ratio_high | prob_ratio_below_08 | prob_ratio_below_1 | tau_median | tau_low | tau_high | grid_boundary_mass |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| primary | 1 | 0.5 | -0.474489 | -0.668498 | -0.282839 | 0.625226 | 0.621928 | 0.512478 | 0.753641 | 0.9945 | 1 | 0.2225 | 0.0125 | 0.4875 | 7.93015e-18 |
| tighter | 0.5 | 0.25 | -0.461904 | -0.64578 | -0.279733 | 0.632859 | 0.629834 | 0.524253 | 0.755985 | 0.9945 | 1 | 0.1825 | 0.01 | 0.4225 | 4.14739e-28 |
| wider | 2 | 1 | -0.478079 | -0.676571 | -0.283624 | 0.623084 | 0.619771 | 0.508357 | 0.75305 | 0.994375 | 1 | 0.2375 | 0.015 | 0.5075 | 2.97931e-15 |

Primary posterior median OR ratio=0.622 [0.512,0.754], Pr(ratio<0.8)=99.45%. Between-team log-contrast SD median=0.223 [0.013,0.488]; low dispersion remains plausible, so precise team ranking is unsupported. The normal-likelihood hierarchy incorporates the full game covariance of team contrasts and is conditional on the first-stage logistic context model. It is not a fully joint trial-level posterior.

Joint context-extension tests:

| cluster | F | p |
|---|---|---|
| game | 0.80379 | 0.457352 |
| game_team | 1.05593 | 0.360866 |
| game_catcher | 0.75219 | 0.480307 |
| game_pitcher | 0.827365 | 0.447257 |

Individual progression coefficient=+0.100 [−0.274,+0.475]; late-close coefficient=−0.264 [−0.704,+0.176]. No identified concentration by progression, late-close or edge is established. Corners have zero shared supported cells in the edge-specific audit.

## B: opponent inventory

New smoothed shared-support risks: available 0.995%, exhausted 1.213%; difference **0.218 [-0.318, 0.835] pp**. This narrower target does not reproduce the previous precise whole-cohort equivalence. Secondary frequentist 90% interval is [−0.227,+0.663] pp, so TOST at ±0.5 pp fails. Approximate posterior Pr(|RD|<0.5 pp)=87.6% under prior SD 1 pp; sensitivity is 86.2–92.0%.

| prior_sd | mean | sd | low | high | prob_within_margin | frequentist90_low | frequentist90_high |
|---|---|---|---|---|---|---|---|
| 0.005 | 0.00170867 | 0.00231958 | -0.00283763 | 0.00625497 | 0.920128 | -0.00227174 | 0.00662624 |
| 0.01 | 0.00203756 | 0.00253301 | -0.00292705 | 0.00700216 | 0.876175 | -0.00227174 | 0.00662624 |
| 0.02 | 0.00214056 | 0.00259624 | -0.00294798 | 0.0072291 | 0.861657 | -0.00227174 | 0.00662624 |

Fixed descriptive subgroups (different targets; no additional primary tests):

| subgroup | quantity | estimate | se | low | high | p | game_low | game_high |
|---|---|---|---|---|---|---|---|---|
| own_two | contrast | 0.00330882 | 0.0037846 | -0.00443155 | 0.0119202 | 0.389146 | -0.00115515 | 0.00811242 |
| own_one | contrast | 0.000145792 | 0.00330091 | -0.00660533 | 0.00786886 | 0.965074 | -0.00315739 | 0.00359223 |
| late | contrast | 0.00260894 | 0.00279561 | -0.00310873 | 0.00832661 | 0.358409 | -0.000660728 | 0.00594776 |
| late_close | contrast | 0.00161356 | 0.00335557 | -0.00524936 | 0.00847648 | 0.634224 | -0.00246306 | 0.00569019 |

## C: catcher behavior

Learned offset SD: posterior median=0.251 [0.157,0.354], conditional on context and conditional trial independence. Pr(SD>0.2)=85.7%, not a near-certain practically large heterogeneity claim. A continuous half-normal prior gives zero probability to SD exactly zero a priori; excluding zero in its interval is not a point-null posterior test.

| prior_scale | sigma_mean | sigma_median | sigma_low | sigma_high | prob_sigma_gt_02 | upper_grid_mass | mean_sigma2 |
|---|---|---|---|---|---|---|---|
| 0.25 | 0.249838 | 0.243953 | 0.151208 | 0.343637 | 0.824804 | 1.45146e-39 | 0.0648034 |
| 0.5 | 0.257348 | 0.251199 | 0.156903 | 0.354296 | 0.857126 | 7.09408e-34 | 0.0687324 |
| 1 | 0.259327 | 0.253112 | 0.158619 | 0.357094 | 0.864703 | 1.86863e-32 | 0.0697886 |

| target_reliability | reference_risk | n_median | n_low | n_high |
|---|---|---|---|---|
| 0.5 | 0.0219424 | 683.285 | 351.302 | 1676.69 |
| 0.8 | 0.0219424 | 2733.14 | 1405.21 | 6706.75 |

Prospective models, all 41,145 test calls:

| model | n | games | logloss | brier | calibration_intercept | calibration_slope | predicted | observed |
|---|---|---|---|---|---|---|---|---|
| Bayes_0.25 | 41145 | 427 | 0.0586972 | 0.01716 | -0.206381 | 0.97983 | 0.0288891 | 0.0257869 |
| Bayes_0.5 | 41145 | 427 | 0.0587021 | 0.0171619 | -0.206708 | 0.979613 | 0.0288895 | 0.0257869 |
| unpooled_offset | 41145 | 427 | 0.0598211 | 0.0174396 | -0.264314 | 0.93319 | 0.0287442 | 0.0257869 |
| Bayes_1.0 | 41145 | 427 | 0.0587034 | 0.0171624 | -0.206795 | 0.979555 | 0.0288896 | 0.0257869 |
| league | 41145 | 427 | 0.120102 | 0.0251366 | 0.0107113 | 0.95933 | 0.0219478 | 0.0257869 |
| raw_rate | 41145 | 427 | 0.120995 | 0.0252399 | -2.64794 | 0.261148 | 0.0240765 | 0.0257869 |
| context | 41145 | 427 | 0.0586879 | 0.0171397 | -0.206499 | 0.981037 | 0.0289248 | 0.0257869 |

Primary catcher improvement **-0.000014 [-0.000312, 0.000283]** log loss. Secondary TOST at ±0.0005 gives p=0.0011593; the 90% interval [-0.000261,0.000233] is inside the margin. This establishes a bounded predictive increment for the frozen shrunk model/test period, conditional on training; it does not establish absent catcher differences. Brier's 90% interval slightly exceeds its ±0.0001 margin, so a joint two-metric equivalence claim is not made.

Raw unpooled offsets worsen log loss by about 0.00113; prior-scale sensitivities retain the tiny shrunk-model increment. High early quartile excess requests decline from +0.759 pp to +0.173 pp later; low early quartile moves from −0.763 to −0.226 pp. These descriptive regression-to-mean summaries use early-only group selection and do not measure innate skill.

## D: first failure origin

Overlap weighting gives batting-origin risk 1.931%, defense-origin 1.490%; difference **0.442 [-0.253, 1.150] pp**. The original regression's +0.386 pp remains directionally compatible but less uncertain. Weighted ESS=7,486/7,862 and effective games≈431/418; maximum absolute weighted feature SMD=0.00061. Good measured mean balance cannot establish exchangeability or remove timing/reviewer confounding.

| quantity | estimate | se | low | high | p | game_low | game_high | support_passed |
|---|---|---|---|---|---|---|---|---|
| batting_origin | 0.0193146 | 0.00270016 | 0.0137922 | 0.0249009 | 7.13959e-08 | 0.0160255 | 0.0227313 | True |
| defensive_origin | 0.0148979 | 0.0024208 | 0.00994677 | 0.019849 | 1.04453e-06 | 0.0122968 | 0.017605 | True |
| difference | 0.00441676 | 0.0033949 | -0.00252659 | 0.0115027 | 0.203502 | 0.000461681 | 0.00837184 | True |

## E: defensive prediction

Training-only validation selected **logistic regression**, not a nonlinear model. Test metrics:

| model | block | parameters | features | size | size_units | n | games | logloss | brier | calibration_intercept | calibration_slope | predicted | observed | primary_model_class |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| logistic | B | {} | 95 | 95 | coefficients | 41145 | 427 | 0.0598325 | 0.0174685 | -0.168452 | 0.996121 | 0.029518 | 0.0266132 | True |
| logistic | C | {} | 127 | 127 | coefficients | 41145 | 427 | 0.0603865 | 0.0174224 | -0.192914 | 0.977593 | 0.0294915 | 0.0266132 | True |
| tree | B | {"max_depth": 5} | 95 | 51 | tree nodes | 41145 | 427 | 0.0670067 | 0.0192636 | -0.00158383 | 0.924557 | 0.0242824 | 0.0266132 | False |
| tree | C | {"max_depth": 5} | 127 | 51 | tree nodes | 41145 | 427 | 0.0670067 | 0.0192636 | -0.00158383 | 0.924557 | 0.0242824 | 0.0266132 | False |
| forest | B | {"max_depth": 8} | 95 | 24608 | tree nodes | 41145 | 427 | 0.0635108 | 0.0185055 | 0.190397 | 1.07761 | 0.02549 | 0.0266132 | False |
| forest | C | {"max_depth": 8} | 127 | 24076 | tree nodes | 41145 | 427 | 0.063626 | 0.0185257 | 0.183356 | 1.06642 | 0.0252724 | 0.0266132 | False |
| boosting | B | {"max_leaf_nodes": 15} | 95 | 2250 | maximum total leaves | 41145 | 427 | 0.0609574 | 0.0176585 | 0.0506828 | 1.03591 | 0.0266785 | 0.0266132 | False |
| boosting | C | {"max_leaf_nodes": 15} | 127 | 2250 | maximum total leaves | 41145 | 427 | 0.0610125 | 0.0176326 | 0.0838321 | 1.04949 | 0.0264684 | 0.0266132 | False |

Selected-class pitch increment **-0.000554 [-0.001727, 0.000551]** log loss; equivalence at ±0.0005 is unresolved. Forest and boosting increments have narrower secondary intervals inside that log-loss margin, but their baseline models predict worse and do not establish general information absence. The tree's B/C predictions are identical because it selects no pitch-block split.

| primary_model_class | comparison | metric | estimate | se | low | high | p | game_low | game_high | low90 | high90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| True | logistic_B_to_C | logloss | -0.000554006 | 0.00054017 | -0.00172741 | 0.000550766 | 0.313553 | -0.00172741 | 0.000223756 | -0.00152971 | 0.000363812 |
| True | logistic_B_to_C | brier | 4.60583e-05 | 5.96893e-05 | -7.602e-05 | 0.000168137 | 0.446573 | -4.20966e-05 | 0.000153874 | -5.53614e-05 | 0.000147478 |
| False | tree_B_to_C | logloss | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| False | tree_B_to_C | brier | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 |
| False | forest_B_to_C | logloss | -0.000115213 | 8.65215e-05 | -0.000292169 | 6.17433e-05 | 0.193361 | -0.000274424 | 3.83499e-05 | -0.000262224 | 3.1798e-05 |
| False | forest_B_to_C | brier | -2.01435e-05 | 2.29572e-05 | -6.70961e-05 | 2.68092e-05 | 0.387461 | -5.91097e-05 | 1.90833e-05 | -5.91506e-05 | 1.88637e-05 |
| False | boosting_B_to_C | logloss | -5.50957e-05 | 0.000132322 | -0.000325724 | 0.000215533 | 0.6802 | -0.000264902 | 0.000156525 | -0.000279927 | 0.000169736 |
| False | boosting_B_to_C | brier | 2.5867e-05 | 4.33338e-05 | -6.27605e-05 | 0.000114495 | 0.55519 | -4.5322e-05 | 9.37474e-05 | -4.77626e-05 | 9.94966e-05 |

Group perturbation within held-out games increases selected-model loss by about 0.000641 [0.000148,0.001191]. This means the fitted extended model uses the features; it does not mean adding them improves prediction or isolates unique information under correlated geometry/type/movement. Importance did not drive any model selection.

## Distributional descriptions

| comparison | variable | units | n0 | n1 | mean0 | mean1 | median0 | median1 | KS_distance | Wasserstein | KS_low | KS_high | Wasserstein_low | Wasserstein_high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| role | M | inches | 58503 | 129786 | -3.26367 | -7.84343 | -3.05821 | -6.53284 | 0.363266 | 4.57976 | 0.356686 | 0.373933 | 4.47015 | 4.69817 |
| role | inning | innings | 58503 | 129786 | 4.69764 | 4.68541 | 5 | 5 | 0.00783037 | 0.034697 | 0.00504581 | 0.0185542 | 0.0200511 | 0.0739351 |
| opponent | M | inches | 121617 | 8169 | -7.83055 | -8.03504 | -6.52094 | -6.71729 | 0.0181485 | 0.211976 | 0.0111792 | 0.0450755 | 0.0991184 | 0.446994 |
| opponent | inning | innings | 121617 | 8169 | 4.51891 | 7.16416 | 4 | 8 | 0.465385 | 2.64525 | 0.424372 | 0.518118 | 2.43768 | 2.87716 |

No iid KS p-values are used. Wasserstein is in inches for margin and innings for progression. Role opportunity geometry differs greatly (about 4.58 inches Wasserstein), while opponent exhaustion groups differ strongly in inning (about 2.65 innings). These composition facts are not causal explanations.
