# Sample construction and estimands

This is an exploratory feasibility analysis. [The design](analysis_design.json) was saved after the novelty gate and before new group contrasts. [The diagnostic note](model_diagnostic_note.json) explicitly identifies the later bounded-link check. No final confirmatory protocol was written.

1. Select only the existing 603 training and 1,339 exploration identifiers, in every database query. The 483 reserved identifiers are exclusion metadata only. Do not read the earlier full-season pitch audit.
2. Reuse validated inventory and initial-call reconstruction. Validate challenge logs and cache agreement before analysis. Restrict to innings 1–9.
3. Retain ordinary called deliveries (`ball`, `blocked_ball`, `called_strike`) with an initial human ball/strike. Exclude automatic calls, swings, pitchouts and HBP. A successful challenged strike may have a final ball description; its original human strike remains the relevant call.
4. Require finite x/z/bounds and positive ordered bounds. Count untracked calls separately rather than declaring them correct.
5. Calculate signed distance from the rounded expanded zone. Main classifiable calls have `abs(distance) > 0.5 inches`; the remaining 10,567 tracked exploration calls are unresolved by this conservative classification and excluded from both numerator and denominator. They are not labeled correct.
6. Estimate adverse error when the initial human call is strike and signed distance exceeds +0.5 inches. Estimate any disagreement by also counting initial balls deeper than 0.5 inches inside. Use the same geometric rule for challenged and unchallenged calls.
7. Define groups using equal-weighted median zone heights of 633 training hitters. **Small ≤18.79865 inches; Middle >18.79865 and ≤19.29423; Large >19.29423.** These are zone-height tertiles, not verified physical-height labels. Apply them to exploration geometry without outcome-based thresholds. Also retain continuous height and separate batter-hand comparisons.

## Explicit denominators

| Quantity | Numerator | Denominator |
| --- | --- | --- |
| Adverse exposure | Estimated adverse errors | All classifiable ordinary called pitches |
| Adverse error share of strikes | Estimated adverse errors | Classifiable initial human strikes |
| Any-error exposure | Estimated adverse or favorable disagreements | All classifiable ordinary called pitches |
| Realized correction | Geometry-identified adverse errors with official successful batter review | All estimated adverse errors, including zero inventory |
| Inventory-supported correction | Same correction numerator at inventory >0 | Estimated adverse errors at inventory >0 |
| Inventory-supported attempt | Batter challenges of estimated adverse errors at inventory >0 | Estimated adverse errors at inventory >0 |
| No-inventory share | Estimated adverse errors at inventory 0 | All estimated adverse errors |
| Run-stake correction fraction | Sum of fixed training run stakes on corrected adverse errors | Sum of the same stakes on all estimated adverse errors |

Every official correction in the main exploration error subset is also a geometric overturn, but official results never determine the unchallenged denominator. Corrected calls, unchallenged inventory-supported errors, no-inventory errors, challenged-not-overturned errors and other/unknown cases form an exhaustive partition. The last two categories happen to be empty here. Inventory-present nonchallenges can include unobserved legal exceptions; they cannot all be identified as decisions to decline a legal review.

## Models, support and uncertainty

All group effects use exploration games; training defines cutoffs, nuisance levels and the existing RE288 run-stake ruler. The model compares Large minus Small (also reports Middle minus Small) and a separate continuous one-inch height association. Controls are fixed distance hinges and squared terms, boundary-specific distance terms, batter-relative x and normalized z with squares, pitch family, velocity, pitching hand, count, inning phase, outs, base occupancy, score group, home/away, month and starter proxy. Challenge-conditional models include one versus two remaining challenges. Realized correction is modeled both without and with inventory adjustment, which answer different questions. Pitcher fixed effects are a sensitivity, rather than pretending hitter fixed effects identify nearly constant geometry. Handedness models control zone height separately; switch hitters are classified by the hand used on that pitch.

Linear probability models describe average conditional associations. Exposure models produce many negative fitted values; those fits are not usable probability forecasts. A disclosed weak-ridge logistic diagnostic (fixed penalty 1, no tuning) checks correction associations and separately estimates miscalling among modeled-outside called pitches. That exposure diagnostic has a different, explicit denominator and does not replace the all-called exposure rate. Shrinkage bias is not included in its intervals. See [model diagnostics](logistic_standardized_diagnostics.csv).

Shared-cell correction comparisons require ≥10 adverse errors and ≥3 games per tertile in each boundary × distance-bin × two-strike × inventory-support cell. Distance bins are (0.5,1], (1,2], (2,3], (3,6], >6 inches. Pooled retained-cell weights define the standardized target. This rule retains 22 cells and 4,188 errors; see [retention](common_support_retention.csv). Coarse overlap does not establish full covariate balance.

Ratio influences are `(numerator - rate*denominator)/sum(denominator)`. Linear and logistic coefficients use sandwich influences. Aggregate at game, batter and game×batter levels; use game + batter − intersection covariance, with finite-cluster corrections. For each reported scalar, the variance is the maximum of that two-way estimate, game-only and batter-only variances. This deliberately conservative envelope avoids hiding a smaller or negative multiway variance. Normal 95% intervals condition on training cutoffs, training run stakes, selected common support and pooled standardization weights. They do not cover geometric misclassification, functional-form bias or unmeasured confounding. No multiplicity-adjusted confirmatory tests or player rankings are reported.

The full 4-buffer × 3-radius descriptive/adjusted correction grid is retained. Approximate detectable differences are `2.8*SE` (80% power, two-sided 5% normal approximation), interpreted as planning precision, not achieved power. The 5-pp correction-share and 1-pp exposure yardsticks were fixed before contrasts and are not externally established welfare thresholds.

Run-stake fractions reuse the earlier 603-game training-only RE288 ruler: smoothed remaining-run estimates and ball-versus-strike count transitions. It has 26 negative untruncated state differences. Main weights clip these to zero; signed-weight results are also reported, with 126 main-sample adverse errors in negative-stake states. This is an opportunity-value ruler, not observed runs saved. No exploration realized scoring or win changes train the ruler.
