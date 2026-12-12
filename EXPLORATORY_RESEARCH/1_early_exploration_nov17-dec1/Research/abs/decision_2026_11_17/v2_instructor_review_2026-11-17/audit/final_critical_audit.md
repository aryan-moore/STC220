# Final critical audit of Project A

Version 2, November 17, 2026. **Verdict: no construction defect found that overturns the existing focal correction-rate comparison or either decomposition.** The necessary changes are clearer profile language and more accurate uncertainty labels. The most important remaining measurement weakness is the estimated-error denominator for unreviewed pitches.

## Scope and safeguards

Saved audits, group summaries, code, and decomposition tables were reviewed first. The saved geometry audit did not give separate within-batter ranges for both bounds or identify whether exceptional records entered the focal comparison. To resolve those questions, one essential diagnostic script read the existing permitted-only called-pitch cache after verifying its SHA-256 against the prior manifest. Every cached game belonged to the 1,942-game training/exploration whitelist, and only exploration records supplied the comparison checks. The SQLite database was not opened. No reserved-game records, new specifications, model fits, or confirmatory tests were used.

The diagnostics reproduce fixed measurement definitions and existing accounting identities; they do not try alternative scientific hypotheses. See [script](../scripts/essential_audit.py), [diagnostic record](essential_diagnostics.json), and [prior audit](../../../../../results/abs_equity_feasibility/data_audit.md).

## 1. What the profile variable measures

The stored vertical span is `zone_inches = 12 * (sz_top - sz_bot)`. The two bounds are in feet; their difference is converted to inches. MLB's [CSV definitions](https://baseballsavant.mlb.com/csv-docs) identify these as ABS-defined bounds beginning in 2026. The official [zone description](https://baseballsavant.mlb.com/abs) relates those bounds to stature. The imported fields are zone geometry, however; there is no separately authenticated player-height measurement in this analysis.

The identity between the stature implied by the two bounds has a maximum residual of 3.24 × 10^-8 inches. This confirms internally consistent construction, not independent anthropometric or tracking calibration. Deriving height by dividing a bound by its rule fraction would reuse the same information.

Training cutoffs are equal-batter one-third/two-third quantiles of the median span for 633 training batters: 18.798654856 and 19.294225720 inches. Small is at or below the first cutoff; middle is above it and at or below the second; large is above the second. These thresholds are then applied to the span recorded on each exploration pitch. The groups are not equal thirds of exploration pitches, and they were not chosen using correction outcomes.

**Required wording:** “recorded ABS zone-height profiles” or “recorded vertical zone span.” The existing title is appropriate if the definition follows. Avoid “independently measured player height,” “short versus tall players” as an established anthropometric comparison, or a causal effect of stature. Pitch-level assignment describes the implementation; it should not imply that the recorded zone usually changes from pitch to pitch.

## 2. Within-batter and cross-partition stability

| Population of tracked ordinary calls | Batters | Calls | Batters varying in top / bottom / span | Batters crossing profile groups |
|---|---:|---:|---:|---:|
| Training | 633 | 91,126 | 0 / 0 / 0 | 0 |
| Exploration | 651 | 202,937 | 2 / 2 / 2 | 1 |
| Combined permitted sample | 658 | 294,063 | 2 / 2 / 2 | 1 |

Thus 649/651 exploration batters have constant recorded bounds and span. For all 626 batters present in both partitions, the training and exploration median spans match exactly at the imported precision. There are 25 exploration batters absent from training; the fixed cutoffs still classify their recorded geometry. These are reasonably stable **recorded hitter profiles** in this sample. Stability does not establish biological truth, absence of between-hitter confounding, or transportability to future seasons.

| Exceptional exploration batter ID | Within-batter top range, inches | Bottom range, inches | Span range, inches | Profile behavior |
|---|---:|---:|---:|---|
| 701852 | 0.615039 | 0.310394 | 0.304646 | 210 calls middle; 9 calls large |
| 805346 | 0.126378 | 0.063780 | 0.062598 | All 8 calls middle |

Batter 701852 has span 19.345000 on nine June 26 calls and 19.040354344 on 210 later calls. The former cross the cutoff, but none is an estimated adverse error. The later middle-profile records include six estimated errors and no corrections within that error sample. Batter 805346 has span 19.061220468 on two calls and 19.123818900 on six; neither set contains an estimated adverse error. These exceptions therefore contribute **no errors to the small/large comparison**. Their provenance is unresolved; no values were repaired, reassigned, or dropped. Their existence must be disclosed rather than attributed to a specific measurement process without evidence.

Full results: [per-batter stability](batter_profile_stability.csv), [population summary](profile_summary.csv), [exceptional records](varying_profile_records.csv). The exception table's correction count among all called pitches is deliberately separate from corrections in the estimated-error sample.

## 3. Denominator and numerator reconciliation

The saved and reconstructed original-call definitions agree. Adverse errors are original called strikes more than 0.5 inches outside the modeled rounded strike region, with radius 1.45 inches. All 4,818 adverse-error flags match an independent geometric reconstruction under these fixed definitions. Pitches in the ambiguity band are excluded rather than called correct. Corrections require an actual batter challenge and official overturn; unreviewed classification is never called an official ruling.

| Quantity | Reconciled count |
|---|---:|
| Ordinary exploration calls before geometry exclusion | 203,044 |
| Missing geometry | 107 |
| Tracked ordinary exploration calls | 202,937 |
| Within or on ±0.5-inch ambiguity band | 10,567 |
| Classifiable calls | 192,370 |
| Estimated adverse errors | 4,818 |
| Errors with positive batting inventory | 4,461 |
| Errors after exhaustion | 357 |
| Actual attempts in the error sample | 986 |
| Official corrections in the error sample | 986 |

All corrected errors have positive inventory. The equality of attempts and corrections is true only in this primary buffered sample. It is not a success-rate claim about all challenges. The 571 batters and 1,271 games refer to the **error sample**, while 651 and 1,339 refer to tracked calls. Only 650 batters remain among classifiable calls, another reason to label populations explicitly.

| Profile | Classifiable calls | Estimated errors | Positive-inventory errors | Corrections |
|---|---:|---:|---:|---:|
| Small | 57,872 | 1,575 | 1,446 | 292 |
| Middle | 65,740 | 1,582 | 1,455 | 326 |
| Large | 68,758 | 1,661 | 1,560 | 368 |
| Total | 192,370 | 4,818 | 4,461 | 986 |

Main correction shares use all estimated errors, including exhausted inventory. Positive-inventory shares use different denominators. Missing outage/position-player flags mean inventory-supported errors cannot be described as verified legally challengeable opportunities. These points limit interpretation; they do not break the accounting.

## 4. Both decompositions reconcile exactly

| Target | Small corrections/errors | Large corrections/errors | Raw gap, pp | Composition, pp | Within-cell, pp |
|---|---:|---:|---:|---:|---:|
| Five boundaries, full extreme-group error population | 292/1,575 | 368/1,661 | 3.615645576 | 1.905932997 | 1.709712579 |
| Retained 23 detailed cells | 249/1,392 | 305/1,451 | 3.132055182 | 1.059848793 | 2.072206389 |

Recalculation from the fixed observed counts matches the saved components and their sum to within 10^-12 on the probability scale. This is a diagnostic reproduction of the published accounting, not a new specification. The finer target retains 2,843/3,236 errors (87.9%): 88.4% of small and 87.4% of large errors. The retained cells include 21 positive-inventory cells and two exhausted-inventory cells; no >6-inch cell passes support. Neither the middle group nor excluded cells enter the focal decomposition.

The fine-cell support rule is at least ten errors and three games **in each extreme group**. Earlier equity common-support outputs may require all three groups or use pooled standardization; those are different analyses and must not be substituted for the boundary report's 23-cell decomposition. [Reconciliation CSV](decomposition_reconciliation.csv) and [retained-cell source](../../../../../results/abs_boundary_exploratory/decomposition_common_cells.csv) document the distinction.

## 5. Uncertainty and robustness: a necessary labeling correction

The decomposition's influence functions include variation in both cell shares and correction rates. Cluster covariance uses game plus batter minus their intersection, with a scalar variance envelope equal to the largest of two-way, game-only, and batter-only estimates. Pointwise intervals use 1.96 standard errors. They condition on geometry, cutoffs, selected cells, and the already chosen direction; the envelope is not a guarantee against every omitted dependence or measurement error.

The saved `focal_family_ci` columns use a 2.2414 multiplier, originally specified for two boundary contrasts within a specification. The generic function also places those columns on decomposition rows. It does **not** establish simultaneous 95% coverage for all decomposition components, geometry settings, or the research search. The earlier draft's broad “family-adjusted” wording was misleading. Version 2 uses the pointwise intervals and explicitly discloses exploratory selection. For reference, the wider saved raw-gap interval is -0.36 to +7.59 pp; it is a nominal 97.5% marginal interval when applied to that scalar, not a global multiplicity guarantee. No interval was recomputed to improve significance.

The existing twelve radius/buffer variants give coarse composition point estimates 1.36–1.96 pp; the weakest pointwise lower endpoint is approximately 0.002 pp. Finer composition is 0.89–1.95 pp and includes zero in five of twelve saved intervals. The number of retained fine cells changes from 13 to 28. These are existing sensitivity outputs, not new fits; their changing targets and uneven precision preclude a claim of a precisely established, geometry-independent composition fraction.

## 6. Scientific interpretation and readiness

There is no basis to reinterpret this as a causal height effect, discrimination, player skill, or perception. Stable profiles make the group description credible; they do not make groups exchangeable. The five-boundary identity is exact but coarse. The detailed analysis improves measured comparability but is imprecise and changes population. A within-cell interval spanning zero is not an equivalence test.

The project is ready for instructor review as a replication plus a modest descriptive extension. No new fit is essential before that review. The single most important unresolved weakness is the lack of representative official ground truth for unreviewed pitches in the estimated-error denominator, which could affect both group composition and rates. The paper should present this openly rather than try to resolve it through a more favorable model.
