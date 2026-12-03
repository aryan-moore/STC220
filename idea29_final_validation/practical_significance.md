# Practical significance and unresolved relationships

## Association, equivalence and importance are different

A non-significant effect test does not establish zero. TOST can reject effects outside a specified margin, under the working model; that does not establish the margin is universally irrelevant in baseball. Operational value also depends on errors, stakes, information, decision costs and whether a policy actually changes. We do not observe enough of those quantities to translate this result into runs or wins.

Observed full-exploration request rates are67.91 per 1,000 eligible batting opportunities and 24.63 per 1,000 defensive opportunities. Original margins are10 and 5 additional requests per 1,000, respectively—14.7% and 20.3% of those rates. These are substantial changes. Half-point margins mean5 per 1,000;quarter-point margins mean2.5. For batting, the latter two are7.4% and 3.7% of the observed rate;for defense,20.3% and 10.1%.

| role    | margin_name   |   bound_per1000 |   bound_relative_rate_percent |   effect_per1000 |   ci_low_per1000 |   ci_high_per1000 |   tost_p | equivalent_05   |
|:--------|:--------------|----------------:|------------------------------:|-----------------:|-----------------:|------------------:|---------:|:----------------|
| Batter  | original      |        10.00000 |                      14.72479 |          0.19606 |         -6.03982 |           6.43193 |  0.00159 | True            |
| Batter  | half_pp       |         5.00000 |                       7.36239 |          0.19606 |         -6.03982 |           6.43193 |  0.06298 | False           |
| Batter  | quarter_pp    |         2.50000 |                       3.68120 |          0.19606 |         -6.03982 |           6.43193 |  0.22798 | False           |
| Defense | original      |         5.00000 |                      20.29831 |          1.29325 |         -0.72346 |           3.30997 |  0.00038 | True            |
| Defense | half_pp       |         5.00000 |                      20.29831 |          1.29325 |         -0.72346 |           3.30997 |  0.00038 | True            |
| Defense | quarter_pp    |         2.50000 |                      10.14916 |          1.29325 |         -0.72346 |           3.30997 |  0.11544 | False           |

The primary batting95% effect interval allows approximately−6.04 to+6.43 requests per 1,000;defense allows−0.72 to+3.31. Original equivalence passes for both roles. Batting half-point equivalence fails, and both primary quarter-point tests fail. It is therefore wrong to say every baseball-relevant association is excluded. All original and narrower margins remain visible; no threshold was changed to obtain a preferred conclusion. Sensitivity-model differences in quarter-point results must not be cherry-picked.

## Does one switch flag help predict the decision?

The baseline already includes location, type, physics, context and penalized player effects. The added flag produces tiny changes in the proper scores, with no stable useful improvement established. The conditional bounds and refit ranges are in[model comparison](model_comparison.md). The numerical gain cannot be converted into additional successful challenges:the forecast target is whether players request a review, not whether a new policy wins or adds runs.

This may help an analyst deprioritize one coarse feature in this particular model. It does not show that a different sequence representation or richer nonlinear model would add no information. Nor does a tiny average increment settle whether specific rare transitions matter. Current absolute calibration is imperfect and the extension does not repair it.

## Hidden relationships

The five predeclared formal contrasts below use joint or shared-cluster covariance, not comparisons of separate significance labels. Holm correction covers the five tests together.

| test                                   | role    |   estimate |   ci_low |   ci_high |   p_value |   holm_p |
|:---------------------------------------|:--------|-----------:|---------:|----------:|----------:|---------:|
| Role interaction: Defense minus Batter | Both    |     0.1097 |  -0.5382 |    0.7577 |    0.7316 |   1.0000 |
| Direction interaction                  | Batter  |     1.5782 |  -3.4789 |    6.6354 |    0.5283 |   1.0000 |
| Late-close interaction                 | Batter  |    -0.7012 |  -2.5369 |    1.1345 |    0.4410 |   1.0000 |
| Direction interaction                  | Defense |    -1.5535 |  -3.0723 |   -0.0348 |    0.0453 |   0.2265 |
| Late-close interaction                 | Defense |     0.3545 |  -0.2124 |    0.9214 |    0.2110 |   0.8441 |

Estimates/intervals in this table are percentage points. No contrast survives the joint correction. The defensive direction difference has a nominal p≈.045 but Holm p≈.227;it is not a discovery. Its uncertainty still permits consequential differences. Direction and pressure estimates can differ even if the pooled association is small;the wide intervals do not establish subgroup equivalence.

The pressure test uses late-close circumstances, not a validated win-leverage index. Other contexts are not all low leverage. We do not substitute realized win-expectancy changes, which would incorporate the outcome and violate pre-decision timing.

## What remains unmeasured

We lack private expectations, confidence, eye movements, subjective surprise, full tunnel geometry in the chosen exposure, and official unchallenged ABS rulings. Eligibility has residual outage/legal measurement uncertainty. The study conditions on a called adverse pitch;it does not estimate sequence effects on swings or the umpire's original call. Current physics adjustment can block part of a total sequence pathway. Those are substantive limits, not problems fixed by a larger significance test.
