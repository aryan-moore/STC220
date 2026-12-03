# Chronological baseline versus transition model

Fit before July 1 using permitted observations; score exactly the same later exploration rows in each paired comparison. No observation used for evaluation is used for fitting within this run. All were previously explored, so this is not independent confirmation. C=1 and the feature pipelines were fixed before fitting. The sensitivity adds prior context to both models, not to only the extension.

## Absolute scores and calibration

| role    | variant                   | model    |     n |   log_loss |     brier |   mean_prediction |   observed_rate |   calibration_intercept |   calibration_slope |
|:--------|:--------------------------|:---------|------:|-----------:|----------:|------------------:|----------------:|------------------------:|--------------------:|
| Batter  | current_pitch_baseline    | baseline | 14574 |  0.1715121 | 0.0498484 |         0.0649429 |       0.0682723 |              -0.1991263 |           0.8351862 |
| Batter  | current_pitch_baseline    | extended | 14574 |  0.1714891 | 0.0498457 |         0.0649381 |       0.0682723 |              -0.1988771 |           0.8352761 |
| Batter  | prior_context_sensitivity | baseline | 14574 |  0.1717869 | 0.0498781 |         0.0650637 |       0.0682723 |              -0.2082058 |           0.8310958 |
| Batter  | prior_context_sensitivity | extended | 14574 |  0.1717974 | 0.0498781 |         0.0650731 |       0.0682723 |              -0.2085629 |           0.8309875 |
| Defense | current_pitch_baseline    | baseline | 44062 |  0.0626612 | 0.0179587 |         0.0221173 |       0.0267804 |              -0.0022471 |           0.8149235 |
| Defense | current_pitch_baseline    | extended | 44062 |  0.0626647 | 0.0179569 |         0.0221181 |       0.0267804 |              -0.0024247 |           0.8148412 |
| Defense | prior_context_sensitivity | baseline | 44062 |  0.0628058 | 0.0180043 |         0.0221101 |       0.0267804 |              -0.0078390 |           0.8115608 |
| Defense | prior_context_sensitivity | extended | 44062 |  0.0628288 | 0.0180008 |         0.0221066 |       0.0267804 |              -0.0085146 |           0.8110251 |

## Paired proper-score gains

Positive baseline-minus-extended gain favors the extension. The table's relative upper limit is the upper endpoint of the **two-sided conditional95% clustered interval** divided by the baseline score; it is not a guaranteed future-performance bound.

| Role    | Variant                   | Metric   |         Gain | Cluster95CI                | Upper95_relative_baseline   |
|:--------|:--------------------------|:---------|-------------:|:---------------------------|:----------------------------|
| Batter  | current_pitch_baseline    | log_loss |  2.29594e-05 | [-3.88853e-05,8.4804e-05]  | 0.0494%                     |
| Batter  | current_pitch_baseline    | brier    |  2.75583e-06 | [-1.67662e-05,2.22778e-05] | 0.0447%                     |
| Batter  | prior_context_sensitivity | log_loss | -1.04693e-05 | [-4.32243e-05,2.22857e-05] | 0.0130%                     |
| Batter  | prior_context_sensitivity | brier    |  8.95958e-08 | [-9.92574e-06,1.01049e-05] | 0.0203%                     |
| Defense | current_pitch_baseline    | log_loss | -3.50771e-06 | [-1.61034e-05,9.08797e-06] | 0.0145%                     |
| Defense | current_pitch_baseline    | brier    |  1.83436e-06 | [-1.77714e-06,5.44586e-06] | 0.0303%                     |
| Defense | prior_context_sensitivity | log_loss | -2.29621e-05 | [-7.49575e-05,2.90334e-05] | 0.0462%                     |
| Defense | prior_context_sensitivity | brier    |  3.52781e-06 | [-1.13367e-05,1.83923e-05] | 0.1022%                     |

## Model-refitting uncertainty

The primary pipeline also has 100 paired early-training-game/later-evaluation-game bootstrap refits per role. The preprocessing is fixed. These percentile ranges include coefficient-refitting variation but not every source of uncertainty or future-season drift; cross-period actor dependence is not fully captured.

| role    | metric   |   replicates |        median |        ci_low |      ci_high |   positive_fraction | qualification                                                                                                                                             |   upper_relative_baseline_percent |
|:--------|:---------|-------------:|--------------:|--------------:|-------------:|--------------------:|:----------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------:|
| Batter  | log_loss |          100 | -7.223065e-07 | -0.0002404897 | 0.0001613554 |                0.49 | Paired training/evaluation GAME bootstrap, preprocessing fixed; exploratory, not a future-season guarantee; cross-period actor dependence not fully modeled |                        0.09407814 |
| Batter  | brier    |          100 |  5.783716e-07 | -7.153022e-05 | 4.597108e-05 |                0.53 | Paired training/evaluation GAME bootstrap, preprocessing fixed; exploratory, not a future-season guarantee; cross-period actor dependence not fully modeled |                        0.09222176 |
| Defense | log_loss |          100 | -6.125228e-06 | -0.0001291921 | 3.821642e-05 |                0.31 | Paired training/evaluation GAME bootstrap, preprocessing fixed; exploratory, not a future-season guarantee; cross-period actor dependence not fully modeled |                        0.06098899 |
| Defense | brier    |          100 | -8.231797e-07 | -2.830163e-05 | 1.368281e-05 |                0.42 | Paired training/evaluation GAME bootstrap, preprocessing fixed; exploratory, not a future-season guarantee; cross-period actor dependence not fully modeled |                        0.0761903  |

## Changes to individual predicted probabilities

These are changes, not measures of whether a prediction improved. Compare them with the proper scores above.

| role    | variant                   |     n |   mean_change_pp |   mean_absolute_change_pp |   rms_change_pp |   p95_absolute_change_pp |   max_absolute_change_pp |
|:--------|:--------------------------|------:|-----------------:|--------------------------:|----------------:|-------------------------:|-------------------------:|
| Batter  | current_pitch_baseline    | 14574 |        -0.000478 |                  0.063816 |        0.128043 |                 0.324747 |                 0.794877 |
| Batter  | prior_context_sensitivity | 14574 |         0.000941 |                  0.030528 |        0.065722 |                 0.156961 |                 0.495011 |
| Defense | current_pitch_baseline    | 44062 |         0.000072 |                  0.010845 |        0.039451 |                 0.072582 |                 0.462954 |
| Defense | prior_context_sensitivity | 44062 |        -0.000343 |                  0.041098 |        0.157837 |                 0.257503 |                 2.253783 |

The baseline and extended calibration curves nearly overlap. Both primary pipelines underpredict the later average request rate and have slopes below 1; adding the flag does not solve this. The comparison therefore does not certify a deployable decision tool, zero information under every model, or the irrelevance of nonlinear sequence geometry.

Training-known identity coverage on evaluation rows is below(the numbers are fractions). Unseen identities receive the common penalized baseline, not a future-fitted effect. Both models use the same fallback.

| role    |   known_hitter_fraction |   known_pitcher_fraction |   known_receiver_fraction |   baseline_iterations |   extended_iterations |
|:--------|------------------------:|-------------------------:|--------------------------:|----------------------:|----------------------:|
| Batter  |                 0.93873 |                  0.89955 |                   0.92933 |                   802 |                   837 |
| Defense |                 0.94785 |                  0.90143 |                   0.92844 |                  1177 |                  1069 |

## Count-anomaly sensitivity

One raw foul-row anomaly has three later defensive nonrequests in the same PA. Quarantining the whole PA removes three early fitting rows and leaves the later evaluation population unchanged. The same primary forecast comparison is:

| role    | metric   |   fit_n |   evaluation_n |   removed_rows |          gain |        ci_low |      ci_high |   baseline_score |   extended_score |
|:--------|:---------|--------:|---------------:|---------------:|--------------:|--------------:|-------------:|-----------------:|-----------------:|
| Defense | log_loss |   72170 |          44062 |              3 | -3.814119e-06 | -1.637911e-05 | 8.750869e-06 |       0.06266096 |       0.06266477 |
| Defense | brier    |   72170 |          44062 |              3 |  1.781699e-06 | -1.820345e-06 | 5.383743e-06 |       0.01795871 |       0.01795693 |

The corresponding conditional association sensitivity is n93,897, with the same rounded+0.13 pp[−0.07,+0.33] result. This is an audit-safety check, not a new hypothesis or an outcome-selected model.
