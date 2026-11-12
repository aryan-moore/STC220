# Audit tables

## Prediction

| Role | Initial call | Model | Log loss | Brier | ROC AUC | Average precision |
| --- | --- | --- | --- | --- | --- | --- |
| Batter | Strike | A | 0.277077 | 0.079135 | 0.7766 | 0.3365 |
| Batter | Strike | B | 0.278399 | 0.079573 | 0.7743 | 0.3259 |
| Batter | Strike | C | 0.278418 | 0.079585 | 0.7742 | 0.3257 |
| Defense | Ball | A | 0.380438 | 0.115271 | 0.7273 | 0.3393 |
| Defense | Ball | B | 0.381921 | 0.115744 | 0.7252 | 0.3358 |
| Defense | Ball | C | 0.380920 | 0.115445 | 0.7269 | 0.3375 |

## Paired gains

| Role | Log-loss gain [95% CI] | Brier gain [95% CI] |
| --- | --- | --- |
| Batter | -0.000019 [-0.000101, +0.000071] | -0.000012 [-0.000036, +0.000012] |
| Defense | +0.001001 [+0.000556, +0.001463] | +0.000299 [+0.000149, +0.000458] |
| Combined | +0.000445 [+0.000242, +0.000660] | +0.000129 [+0.000062, +0.000202] |

## Physical quartile effects

| Role | Direction model | Contrast, pp [95% CI] | Target n | Events |
| --- | --- | --- | --- | --- |
| Batter | C | +0.28 [-2.18, +2.74] | 1,956 | 213 |
| Batter | A_plus_original_direction | -0.30 [-0.70, +0.10] | 1,956 | 213 |
| Batter | C_location_centered | -0.21 [-0.79, +0.38] | 1,956 | 213 |
| Defense | C | -1.38 [-5.09, +2.33] | 1,772 | 276 |
| Defense | A_plus_original_direction | -0.58 [-1.12, -0.05] | 1,772 | 276 |
| Defense | C_location_centered | -0.82 [-1.66, +0.02] | 1,772 | 276 |

## Sensitivity

| Specification | n | Events | Combined B→C gain [95% CI] |
| --- | --- | --- | --- |
| Original 20–80% region | 15,513 | 1,905 | +0.000445 [+0.000242, +0.000660] |
| Exclude ≤0.5 inch | 5,623 | 539 | -0.004239 [-0.006982, -0.002222] |
| 10–90% region | 26,088 | 2,586 | +0.000384 [+0.000202, +0.000573] |
| 30–70% region | 8,365 | 1,159 | -0.000022 [-0.000254, +0.000219] |
| Within 0.5 inch | 3,439 | 475 | -0.001165 [-0.002857, +0.000613] |
| Within 1 inch | 13,808 | 1,793 | +0.000494 [+0.000137, +0.000885] |
| Within 2 inches | 28,210 | 2,726 | +0.000259 [+0.000147, +0.000380] |
| Exclude ≤0.25 inch | 10,614 | 1,245 | -0.000430 [-0.000636, -0.000246] |
| Exact inning adjustment | 15,513 | 1,905 | +0.000409 [+0.000224, +0.000611] |
| Training-only support | 16,127 | 2,012 | +0.000515 [+0.000288, +0.000761] |
