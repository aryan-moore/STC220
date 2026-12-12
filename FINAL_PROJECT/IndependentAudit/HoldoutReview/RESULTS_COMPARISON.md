# Phase 3: Evaluation against the frozen rules

The frozen rules, applied unchanged:
- **Reproduced** iff the upper 95% limit is below 1.
- **Magnitude compatible** iff the holdout CI contains 0.639626.

| Estimate | OR ratio | 95% CI |
|---|---|---|
| Development (historical primary, envelope/t29) | 0.643 | [0.523, 0.792] |
| Development (matched, game/t1338) | 0.640 | [0.538, 0.761] |
| **Holdout (primary, game/t482)** | **0.666** | **[0.502, 0.883]**, p = 0.0049 |

## A. Direction: is the OR ratio < 1?

**Yes.** The ratio is 0.666, so the one-vs-two odds ratio is about 33% smaller (multiplicatively) for fielding than for batting, conditional on the model's covariates.

## B. Does the prespecified 95% CI exclude 1?

**Yes.** The upper limit is 0.883, so the frozen success criterion is met.

**Uncertainty sensitivity (not prespecified, not a replacement test).** This applies the development-style multiway envelope to the same fit:
- The game+team component dominates: SE 0.159 vs. 0.144 game-only.
- Result: [0.481, 0.921], p = 0.016 with t29.

So the conclusion does not depend on using the less conservative game-only inference. It is closer to 1 under the stricter method.

## C. Is the magnitude compatible with 0.643?

**Yes, descriptively.** The holdout CI [0.502, 0.883] contains the matched point 0.640 and the historical 0.643. The holdout/development ratio is 1.04.

**This is not equivalence.** The holdout interval is wide:
- It is compatible with anything from a ~50% to a ~12% smaller fielding odds ratio.
- It cannot rule out an effect substantially weaker than development's (e.g. 0.85).

An informal difference check, treating the two samples as independent: log difference 0.040, SE ≈ √(0.144² + 0.089²) = 0.169, z ≈ 0.24. That gives no evidence of shrinkage, but low power to detect moderate shrinkage.

**Significance ≠ replicated size; overlap ≠ equal effects.**

## Secondary / exploratory: raw vs. adjusted batting (NOT frozen)

These are descriptive only, from `tables/indep_holdout_raw_rates.json`. The batting and fielding odds ratios come from the same frozen fit's `last` and `last + role_last` coefficients. No new model was fit.

| | Raw rate, 2 left → 1 left | Raw RR | Raw OR | Adjusted conditional OR (frozen fit) |
|---|---|---|---|---|
| Batting | 4.545% → 4.620% (**rises**) | 1.017 | 1.017 | 0.723 |
| Fielding | 2.617% → 2.045% | 0.782 | 0.777 | 0.481 |
| Fielding / batting | | | **0.764** (naive pitch-level CI 0.63–0.93) | 0.666 |

- **The raw-vs-adjusted batting reversal recurs in the holdout.** Raw batting is flat to slightly higher with one challenge left. The adjusted conditional odds ratio is lower.
- So the statement that batting teams challenge *less* with one left remains model-dependent in fresh games too.
- The **relative** contrast, fielding falling more than batting, appears both raw (0.76) and adjusted (0.67), as it did in development (0.75 raw / 0.64 adjusted).
- The raw ratio's interval is pitch-independent and therefore too narrow. It is shown only for orientation.

## What the holdout does *not* test

- The smoother / H1 (still nonsignificant in development).
- Bayesian results.
- The within-role 21% / 40% marginal declines.
- Absolute differences.
- Any causal or strategic claim.
