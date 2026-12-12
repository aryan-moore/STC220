# Development tables

## Nested paired gains

| Role | Paired gain comparison | Repeat 1 | Repeat 2 | Mean |
| --- | --- | --- | --- | --- |
| Batter | A_fixed_to_B_fixed | -0.005463 | -0.005619 | -0.005541 |
| Batter | A_tuned_to_B_selected | -0.007399 | -0.002796 | -0.005097 |
| Batter | B_selected_to_C_direction | +0.000056 | +0.000019 | +0.000037 |
| Batter | B_selected_to_D_surrogate | -0.000000 | -0.000004 | -0.000002 |
| Batter | D_surrogate_to_E_residual | +0.000018 | -0.000011 | +0.000004 |
| Combined | A_fixed_to_B_fixed | -0.006787 | -0.006200 | -0.006493 |
| Combined | A_tuned_to_B_selected | -0.005633 | -0.001732 | -0.003683 |
| Combined | B_selected_to_C_direction | +0.000216 | +0.000109 | +0.000162 |
| Combined | B_selected_to_D_surrogate | +0.000181 | +0.000090 | +0.000136 |
| Combined | D_surrogate_to_E_residual | -0.000042 | -0.000041 | -0.000042 |
| Defense | A_fixed_to_B_fixed | -0.008442 | -0.006915 | -0.007679 |
| Defense | A_tuned_to_B_selected | -0.003426 | -0.000424 | -0.001925 |
| Defense | B_selected_to_C_direction | +0.000416 | +0.000220 | +0.000318 |
| Defense | B_selected_to_D_surrogate | +0.000408 | +0.000205 | +0.000307 |
| Defense | D_surrogate_to_E_residual | -0.000117 | -0.000079 | -0.000098 |

## Complexity

| Role | Family | Outer log loss | Mean effective df | Mean training log loss |
| --- | --- | --- | --- | --- |
| Batter | linear | 0.285397 | 33.6 | 0.275653 |
| Batter | sector | 0.286667 | 37.0 | 0.274414 |
| Batter | spline | 0.285661 | 36.4 | 0.274665 |
| Batter | surrogate | 0.285576 | 39.3 | 0.273052 |
| Defense | linear | 0.381442 | 43.4 | 0.359035 |
| Defense | sector | 0.383755 | 43.3 | 0.360411 |
| Defense | spline | 0.388332 | 35.0 | 0.367938 |
| Defense | surrogate | 0.383774 | 41.2 | 0.362386 |

## Nonlinear reconstruction

| Repeat | Role | Held-out n | Direction variance explained | RMSE, in/ft |
| --- | --- | --- | --- | --- |
| 1 | Batter | 3,500 | 99.88% | 0.0335 |
| 1 | Defense | 2,799 | 99.98% | 0.0125 |
| 2 | Batter | 3,468 | 99.89% | 0.0336 |
| 2 | Defense | 2,820 | 99.98% | 0.0127 |

## Refit ranges

| comparison | mode | Mean [2.5–97.5% resampling range] |
| --- | --- | --- |
| B_selected_to_C_direction | evaluation_only | +0.000008 [-0.000174, +0.000173] |
| B_selected_to_C_direction | refit_and_evaluation | +0.000003 [-0.000673, +0.000948] |
| B_selected_to_C_direction | refit_only | -0.000021 [-0.000361, +0.000489] |
| D_surrogate_to_E_residual | evaluation_only | -0.000006 [-0.000216, +0.000185] |
| D_surrogate_to_E_residual | refit_and_evaluation | -0.000087 [-0.001080, +0.000271] |
| D_surrogate_to_E_residual | refit_only | -0.000070 [-0.000492, +0.000145] |

## Conditional support

| role | pairs | challenge_events | games | mean_residual_direction_gap |
| --- | --- | --- | --- | --- |
| Batter | 3 | 0 | 5 | 0.0124 |
| Defense | 3 | 0 | 4 | 0.0063 |
