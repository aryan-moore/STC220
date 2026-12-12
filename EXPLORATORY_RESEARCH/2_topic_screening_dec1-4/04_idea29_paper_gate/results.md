# Completed validation results

All findings are exploratory. Intervals below are 95% unless labeled otherwise. Probability differences are switch minus repeat. Positive prediction gains favor the extension.

## Two different probability contrasts

| estimand                              | role    |     n |   estimate_pp |   low95_pp |   high95_pp |   per1000 |   low95_per1000 |   high95_per1000 |
|:--------------------------------------|:--------|------:|--------------:|-----------:|------------:|----------:|----------------:|-----------------:|
| Original adjusted LPM contrast        | Batter  | 31246 |     0.0196055 | -0.603982  |    0.643193 |  0.196055 |       -6.03982  |          6.43193 |
| Original adjusted LPM contrast        | Defense | 93900 |     0.129325  | -0.0723458 |    0.330997 |  1.29325  |       -0.723458 |          3.30997 |
| Secondary standardized ridge contrast | Batter  | 14574 |    -0.139723  | -0.747727  |    0.468282 | -1.39723  |       -7.47727  |          4.68282 |
| Secondary standardized ridge contrast | Defense | 44062 |    -0.0244973 | -0.248505  |    0.199511 | -0.244973 |       -2.48505  |          1.99511 |

The LPM estimates use the original 31,246/93,900 exploration opportunities and adjust for current and previous family/physics plus player/context controls. The secondary ridge contrasts use models fit before July 1 and standardized to the identical 14,574/44,062 later evaluation covariates, with current-pitch predictors only. Differences in signs are not an inconsistency: samples, conditioning, regularization and estimands differ. Neither contrast is causal.

## Equivalence

Primary adjusted-association TOST, with original bounds unchanged (bounds are probability units):

| role    | margin_name   |   bound |   t_lower |   t_upper |      tost_p | equivalent_05   |
|:--------|:--------------|--------:|----------:|----------:|------------:|:----------------|
| Batter  | original      |  0.01   |  3.34408  | -3.21548  | 0.00159484  | True            |
| Batter  | half_pp       |  0.005  |  1.70419  | -1.57559  | 0.0629841   | False           |
| Batter  | quarter_pp    |  0.0025 |  0.884247 | -0.755644 | 0.227979    | False           |
| Defense | original      |  0.005  |  6.38225  | -3.75916  | 0.000383084 | True            |
| Defense | half_pp       |  0.005  |  6.38225  | -3.75916  | 0.000383084 | True            |
| Defense | quarter_pp    |  0.0025 |  3.84689  | -1.22381  | 0.115437    | False           |

Secondary standardized-ridge TOST:

| role    | margin     |   bound |   t_lower |   t_upper |      tost_p | equivalent_05   |
|:--------|:-----------|--------:|----------:|----------:|------------:|:----------------|
| Batter  | original   |  0.01   |  2.89383  |  -3.83384 | 0.00357705  | True            |
| Batter  | half_pp    |  0.005  |  1.21192  |  -2.15192 | 0.117663    | False           |
| Batter  | quarter_pp |  0.0025 |  0.370955 |  -1.31096 | 0.356683    | False           |
| Defense | original   |  0.005  |  4.34142  |  -4.78875 | 7.86207e-05 | True            |
| Defense | half_pp    |  0.005  |  4.34142  |  -4.78875 | 7.86207e-05 | True            |
| Defense | quarter_pp |  0.0025 |  2.05888  |  -2.50621 | 0.0242937   | True            |

Here t_lower=(estimate+bound)/SE and t_upper=(estimate−bound)/SE. TOST p is the larger one-sided p using t(29); equivalence at α=.05 corresponds to a 90% interval strictly within the bounds. This is separate from the 95% intervals used to describe estimate uncertainty. The secondary defensive ±0.25 result (p≈.0243) is model-specific and is reported even though it does not change the NO-GO recommendation.

Observed full-exploration frequencies are 67.91 batting and 24.63 defensive requests per 1,000. Bounds of 10/5 per 1,000 equal 14.72%/20.30% of those rates. A 2.5-per-1,000 bound still equals 3.68%/10.15%. These are interpretable scales, not externally validated coaching thresholds. Existing boundary-buffer, pitcher-game, no-physics and exact-overlap checks all meet the original role-specific bounds. Tighter defensive conclusions vary by specification; tighter batting equivalence is not established. See all 30 retained rows in `association_equivalence_reused.csv`.

## Chronological prediction, reused and numerically checked

Fit: 24,156 batting and 72,173 defensive opportunities before July 1. Evaluate: 14,574/44,062 exploration opportunities July 1–September 27, across the same 632 later games. No fitting/evaluation game overlaps. No reserved outcomes. This date split is not independent confirmation.

| role    | model    |   log_loss |     brier |   mean_prediction |   observed_rate |   calibration_slope |
|:--------|:---------|-----------:|----------:|------------------:|----------------:|--------------------:|
| Batter  | baseline |  0.171512  | 0.0498484 |         0.0649429 |       0.0682723 |            0.835186 |
| Batter  | extended |  0.171489  | 0.0498457 |         0.0649381 |       0.0682723 |            0.835276 |
| Defense | baseline |  0.0626612 | 0.0179587 |         0.0221173 |       0.0267804 |            0.814923 |
| Defense | extended |  0.0626647 | 0.0179569 |         0.0221181 |       0.0267804 |            0.814841 |

| role    | metric   |   gain_baseline_minus_extended |       ci_low |     ci_high |   relative_upper95_percent |
|:--------|:---------|-------------------------------:|-------------:|------------:|---------------------------:|
| Batter  | log_loss |                    2.29594e-05 | -3.88853e-05 | 8.4804e-05  |                  0.0494449 |
| Batter  | brier    |                    2.75583e-06 | -1.67662e-05 | 2.22778e-05 |                  0.0446912 |
| Defense | log_loss |                   -3.50771e-06 | -1.61034e-05 | 9.08797e-06 |                  0.0145034 |
| Defense | brier    |                    1.83436e-06 | -1.77714e-06 | 5.44586e-06 |                  0.0303243 |

Gain intervals condition on fitted models and account for clustered loss differences. The separate 100 paired training/evaluation game-refit bootstrap per role has log-loss gain percentile ranges [−0.00024049,+0.00016136] batting and [−0.00012919,+0.00003822] defense. Their upper percentiles are 0.0941%/0.0610% of baseline log loss. Full calibration intercept/slope intervals, Brier refit ranges and the prior-context sensitivity remain in the reused tables and earlier package. Baseline slopes around .8 and average underprediction mean these are not established operational models. The flag scarcely changes calibration. No new score-equivalence threshold or policy value was inferred.

## Focused interactions

All nine formal tests in the complete family, expressed in percentage points:

| test                                    | role    |   difference_pp |   low95_pp |   high95_pp |   p_value |   holm_p9 |
|:----------------------------------------|:--------|----------------:|-----------:|------------:|----------:|----------:|
| Role interaction: Defense minus Batter  | Both    |        0.10972  |  -0.538232 |   0.757672  |  0.731598 |  1        |
| Direction interaction                   | Batter  |        1.57823  |  -3.47894  |   6.63539   |  0.528306 |  1        |
| Late-close interaction                  | Batter  |       -0.701221 |  -2.5369   |   1.13446   |  0.440976 |  1        |
| Direction interaction                   | Defense |       -1.55351  |  -3.07227  |  -0.0347594 |  0.045301 |  0.407709 |
| Late-close interaction                  | Defense |        0.354525 |  -0.212376 |   0.921426  |  0.211025 |  1        |
| Inventory interaction:bank1 minus bank2 | Batter  |       -0.204807 |  -1.42098  |   1.01136   |  0.733013 |  1        |
| Inning interaction:late minus early     | Batter  |        0.350693 |  -1.241    |   1.94238   |  0.655614 |  1        |
| Inventory interaction:bank1 minus bank2 | Defense |       -0.256118 |  -0.694781 |   0.182546  |  0.242105 |  1        |
| Inning interaction:late minus early     | Defense |       -0.17106  |  -0.671157 |   0.329038  |  0.489766 |  1        |

Inventory contrasts compare switch associations at bank1 versus bank2; inning contrasts compare late7–9 versus early1–3. Main effects are included. Middle innings are excluded only for the phase comparison. No corrected interaction is established; this is not equivalence of every subgroup. Pointwise subgroup estimates and information/support diagnostics are separately retained. Directional comparisons use Fastball/Offspeed combinations only, exclude Breaking, and compare each cross-family direction against repeated current-family references. Late-close is a score/inning proxy, not a measured leverage index.

## Audit discrepancies

The prior audit found one inconsistency among 425,819 count-timing checks: a foul recorded after a prior apparently terminal swinging strike, game824212/PA43. The anomalous current row is not modeled, but three later defensive nonrequests enter early fitting/exploration. The already-completed whole-PA omission sensitivity leaves rounded adjusted results unchanged and forecast gains within 10⁻⁶ on exactly the same evaluation rows. The primary cohort is retained for exact comparison; no anomaly was silently repaired. Technical outages and all exceptional eligibility restrictions remain incompletely authenticated.
