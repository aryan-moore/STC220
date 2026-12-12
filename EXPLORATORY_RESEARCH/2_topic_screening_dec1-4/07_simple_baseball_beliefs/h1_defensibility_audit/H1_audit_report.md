# H1 defensibility audit — December 4, 2026

**H1 remains NO-GO for replacing the ABS poster.** The earlier CONDITIONAL GO applies only to a narrow, model-specific descriptive-null project. This continuation reproduces the six locked models and examines the existing claim; it adds no new outcome, exposure threshold, subgroup or predictor.

## What is reproduced

All original estimates, standard errors and interval endpoints reproduce within 1e-8. Sample sizes and the ±3-percentage-point operational margin remain unchanged. All inputs and pre-existing project files are preserved.

| period                | model           |      n |   estimate |   ci_low |   ci_high | CI_inside_fixed_3pp   |   mixed_unit_rows_percent |
|:----------------------|:----------------|-------:|-----------:|---------:|----------:|:----------------------|--------------------------:|
| development_2021_2024 | main            | 105733 |     -1.352 |   -2.085 |    -0.619 | True                  |                    96.741 |
| development_2021_2024 | pitcher_game_FE | 105733 |     -0.856 |   -2.858 |     1.146 | True                  |                    35.926 |
| 2025                  | main            |  27373 |      0.339 |   -1.087 |     1.766 | True                  |                    97.012 |
| 2025                  | pitcher_game_FE |  27373 |      0.794 |   -3.066 |     4.653 | False                 |                    35.919 |
| 2026                  | main            |  21200 |      0.918 |   -0.717 |     2.553 | True                  |                    95.755 |
| 2026                  | pitcher_game_FE |  21200 |      2.694 |   -2.028 |     7.416 | False                 |                    35.146 |

Effects and intervals are percentage points. “Mixed-unit rows” means the fraction of observations whose pitcher-season/outing × preceding-family unit contains both hard and weak outs. It is not an effective sample size, nor a claim that all other rows contribute no information through the shared controls.

The main intervals lie inside ±3 points. However, the within-outing intervals extend to +4.65 points in 2025 and +7.42 points in 2026. Only about 35–36% of rows belong to within-outing/prior-family units containing both exposures, compared with about 96–97% under the season-level comparison. Stronger local adjustment trades precision for a narrower comparison. It does not establish a robust general claim that pitchers fail to respond.

## Does the development direction persist?

The following are direct coefficient changes, retaining shared-pitcher dependence across periods. They do not infer differences by comparing whether separate confidence intervals cross zero.

| before                |   after | model           |   change |   ci_low |   ci_high |
|:----------------------|--------:|:----------------|---------:|---------:|----------:|
| development_2021_2024 |    2025 | main            |    1.691 |    0.126 |     3.257 |
| development_2021_2024 |    2025 | pitcher_game_FE |    1.650 |   -2.664 |     5.963 |
| development_2021_2024 |    2026 | main            |    2.270 |    0.496 |     4.045 |
| development_2021_2024 |    2026 | pitcher_game_FE |    3.550 |   -1.550 |     8.650 |
| 2025                  |    2026 | main            |    0.579 |   -1.587 |     2.745 |
| 2025                  |    2026 | pitcher_game_FE |    1.900 |   -4.198 |     7.999 |

The main coefficient moves upward by 1.69 points in 2025 and 2.27 points in 2026 relative to development. These are exploratory comparisons of period-specific adjusted projections. They can reflect population/context changes and model weighting; they do not identify a change in pitchers' psychological behavior. The within-outing changes remain imprecise.

## What the adjusted contrast means

The existing regression coefficient is reproduced as a signed weighted contrast of observed repetition outcomes. Group weights sum to +1 for hard-hit observations and −1 for weak-hit observations. Some implicit comparison weights are negative: the negative mass in the weak-group comparison is approximately 5.8–6.8% in the main fits and 15.3–16.5% in the outing fits. This is not the percentage of observations with negative weights. It does not invalidate the stated linear projection, but it reinforces that the coefficient is not an ordinary average response for every pitcher or situation. All weight diagnostics are in `locked_estimator_audit.csv`.

The data concern selected, non-scoring outs with an immediate same-pitcher/same-half next hitter. They do not establish how pitchers respond after hits, inning-ending outs or removal, whether the catcher made the choice, or whether any response is optimal. A precise conditional average cannot rule out heterogeneous responses.

## Safe finding and decision

A defensible sentence is:

> Under the fixed season-level adjustment, hard-hit outs were not followed by a consistently large difference in next-hitter first-pitch family repetition; more local within-outing comparisons were less precise.

Do not replace this with “pitchers ignore hard contact” or “hard contact has no effect.” The operational three-point margin is an analyst benchmark, not validated coaching utility. No genuinely fresh validation sample has been established, and the protected games remain unavailable for this work.

The audit resolves what the current data can support. It does not clear the remaining conditions for a new poster. Preserve the completed ABS poster and treat H1 as a limited methods/research supplement.

A separate delivery issue remains: `abs_poster_final/poster_content.md` still contains author and affiliation/advisor placeholders, as noted in its existing verification report. No poster file has been changed here; actual submission details must be supplied before those fields can be finalized.

## Reproduction

From the repository root:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python simple_baseball_beliefs/h1_defensibility_audit/audit.py
MPLCONFIGDIR=simple_baseball_beliefs/h1_defensibility_audit/mplconfig analysis/.venv/bin/python simple_baseball_beliefs/h1_defensibility_audit/report.py
```

`audit.py` reuses the locked design and fixed-effects implementation without writing to the original analysis package. Cross-period score sums preserve pitcher dependence, use the same game/pitcher covariance candidates and period-specific finite-sample corrections, and use the smaller original degrees of freedom for each comparison. These remain working exploratory intervals conditional on the original specifications and history variables.

See `verification.json`, `input_manifest.json` and `reproduction_errors.csv`. The accompanying figure is H1's second scientific figure; it is not a new poster.
