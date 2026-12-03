# A. Borderline ABS review outcomes

**Question:** Does narrowly winning instead of losing a first own-team review change subsequent requests or waiting time? **Decision: NO-GO for outcome RD now.** The potential identified quantity would be a local total effect of the review outcome, including inventory, ruling and feedback. It would not isolate inventory scarcity.

## What was reused and what is new

The existing 3,547 first regulation reviews span 1,922 permitted games and all start with two challenges. Existing independent geometry gives 427 anchors within ±0.25 inch, 879 within ±0.5 and 1,684 within ±1. Batting/defense half-inch counts are 344/535. No future-survival filter was used. Results and prior covariate diagnostics are copied with source hashes under `results/`.

The sign is constructed from tracked geometry and challenging-team identity relative to the batting team, never from success. The source distance is strictly positive across 8,414 raw reviews. Exact signed ABS assignment distance, its derivation and operational precision were not verified in the local database, which contains only four data tables and no ingestion-provenance table. Relevant ingestion code was not found in this repository; this is a statement about available provenance, not proof that no such code exists elsewhere.

The [official Statcast CSV documentation](https://baseballsavant.mlb.com/csv-docs), fields `plate_x`, `plate_z`, `sz_top` and `sz_bot`, explicitly aligns 2026 location and zone definitions with ABS. That strengthens the proxy’s substantive basis. It does not certify that the derived floating-point boundary equals the exact review assignment variable. Rounding, the ball model and source differences still matter.

We additionally inspected official leaderboard JavaScript. The displayed edge field is named `edge_dist_calc`, its formatter takes absolute magnitude, and the graphic uses `plate_X`, `plate_Z`, zone bounds and a 2.9-inch displayed ball diameter. This supports the 1.45-inch display-radius convention. Client code does **not** reveal the server-side calculation or establish that a raw field is signed and identical to the operational ABS ruler. We did not request an all-season 2026 endpoint to look for it, because that could expose protected outcomes. Source snippets and a hash are in `rd_source_trace.json`.

## Targeted outlier trace

For permitted game 825000, PA 31, pitch 3, the newly fetched official live feed independently confirms the frozen **unsuccessful** review label. This is not resolved as a local transcription error. Local 2026 Statcast geometry gives +0.767 inch; the stored unsigned source distance is 0.763 inch. Applying the same geometry formula to live-feed `pX/pZ` and its zone bounds gives −0.415 inch. The public coordinate inputs differ. The live-feed coordinate plane was not independently certified here, and choosing the version that agrees with the verdict would be outcome-driven calibration. No official signed margin was recovered.

This audit does not require a variable to have an “official” label in principle. A reconstructed running variable could support RD if its relationship to the actual assignment score and its error were independently validated. That validation remains missing. There is no defensible data-driven choice of ruler based merely on which one matches review success.

## Remaining diagnostics and power

At half-inch support, pooled left/right counts are 436/443. The earlier histograms show no obvious coarse heaping; numerical uniqueness is not physical precision. The source unsigned and reconstructed absolute distances differ by median 0.000331 inch, maximum 0.006 inch. One first-review classification disagrees with the independent proxy at +0.767 inch. Changing modeled radius by ±0.05 inch moves 43/48 anchors across zero. The previous seven pooled pre-review covariate intervals include zero but are broad and multiplicity-unadjusted. Their local-linear calculations condition on an unverified ruler and do not establish randomization.

No formal density-continuity test for the true running variable can be certified without that variable. Symmetric bin-count p-values from the prior pilot are not a McCrary/rddensity test. Selection into requesting review, mixture of edges and roles, and whether player information changes smoothly also require investigation. A half-inch local-linear binary benchmark at baseline risk 0.5 needs about a 20.5-point pooled discontinuity for 80% power before cluster, bias and measurement uncertainty; role-specific benchmarks are worse. These are screening calculations, not evidence of adequate power.

## Estimand and stopping rule

With a valid ruler and continuity, the target would be the discontinuity in total subsequent requests/corrections or time-to-next-review for selected first-review team-games at the threshold. Winning changes the count, possible PA/inning termination, feedback and inventory. Those are components of that total effect, not covariates to control away to produce an inventory IV.

If later justified, follow every index case for the next 30 delivered game pitches, with termination an absorbing state, and report realized own-team adverse-call availability as another outcome. Keep zero availability; do not require surviving K future opportunities. A review-success effect on future opportunity availability was not estimated because the measurement gate failed. No outcome RD or 2SLS was fit.

**Novelty:** potentially a different empirical local-feedback question, with established methods and overlap with Lee’s feedback research. Priority is unverified. It does not currently provide a stronger demonstrated contribution than the existing poster.
