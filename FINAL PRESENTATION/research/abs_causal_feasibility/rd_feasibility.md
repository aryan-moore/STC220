# Design A: narrowly won versus lost first reviews

**NO-GO for causal RD now.** A useful independent geometry proxy exists, but an exact, independently verified signed assignment margin has not been established. No subsequent-outcome RD or inventory IV was fit.

## Cohort and running-variable audit

The permitted MLB cache contains 1,942 games and 8,414 review records. Sorting the complete review sequence by game/PA/pitch and taking the first own-team review gives 3,554 team-game anchors; seven first occur in extras. The **3,547 regulation anchors span 1,922 games**, and each has two challenges immediately before the first review. No future-opportunity survival requirement was imposed. Review order pools batting and fielding because each club shares its bank.

The source `edge_distance_ft` is nonmissing, strictly positive and has 8,414 distinct values across the raw reviews. It is **unsigned**. Its sign convention and derivation are not documented. Multiplying it by `2*is_overturned−1` would construct the assignment variable from the treatment outcome and is prohibited. We did not do that.

For screening only, the independent proxy uses tracked `plate_x`, `plate_z`, `sz_bot`, `sz_top`, a 17-inch rectangle and the previously specified 1.45-inch modeled ball radius, including rounded corners. Challenging-team identity relative to batting-team identity orients the sign; review success never enters that calculation. Its agreement with the recorded original call is checked separately. Positive means overturn-favoring geometry. The proposed proxy threshold is zero, not a verified operational assignment threshold.

| Bandwidth, inches | Pooled | Batting | Defense |
|---|---:|---:|---:|
| ±0.25 | 427 | 163 | 264 |
| ±0.50 | 879 | 344 | 535 |
| ±1.00 | 1,684 | 658 | 1,026 |

The full signed proxy has 3,547 unique values with no visible 0.01-inch grid. Many saved decimals do not establish physical accuracy or the exact ABS measurement used. Its absolute distance differs from the source unsigned distance by a median **0.000331 inch**, maximum **0.006 inch**. One first-review outcome disagrees with the proxy classification, at +0.767 inch (game 825000, PA 31, pitch 3). Changing the assumed radius from 1.45 to 1.40 or 1.50 inches changes the side assignment of 43 or 48 anchors. The reviewed MLB feeds expose tracking and review objects but no independently documented signed ABS assignment-distance field.

## Density, balance and bandwidth diagnostics

Figure 5 displays histograms and observed overturn proportions by independently constructed proxy, separately for batting and defense. Symmetric-count diagnostics are in `rd_bandwidth_support.csv`; these are **not McCrary/rddensity tests**. The pooled left/right counts are 213/214, 436/443 and 805/879 in the three bands. Density continuity for the actual assignment variable remains unverified. Player selection into requesting a review, initial-call selection and boundary-mixture changes also require attention even if players cannot precisely manipulate ABS location.

Triangular local-linear fits for pre-review inning, balls, strikes, outs, score, runners and speed appear in `rd_covariate_diagnostics.csv`. Working intervals use the larger game- or team-cluster variance and t(29); all seven pooled ±0.5-inch intervals include zero, but they are broad and unadjusted across diagnostics. That does not establish balance or validate the running variable. No outcome-driven bandwidth was selected.

At ±0.5 inch, an independent-row local-linear binary-outcome benchmark at baseline risk 0.5 gives an approximately **20.5-point** 80%-power detectable discontinuity pooled, **34.0 points** batting and **25.9 points** defense. These benchmarks omit cluster dependence, bias correction and running-variable uncertainty; they do not establish power for realistic effects. Wider bands provide more rows at the cost of greater smoothness assumptions. Narrower bands are especially imprecise.

## What could a valid RD identify?

If the true signed assignment margin were verified and potential outcome limits were continuous among selected first-review pitches, the discontinuity could identify a **local total effect of narrowly winning rather than losing that review**. Winning retains two challenges, changes the ball–strike ruling and supplies different feedback. The estimand combines these consequences and their downstream game effects. It is not a pure effect of inventory scarcity. Using review outcome as an IV for remaining inventory has an immediately implausible exclusion restriction.

A future valid analysis would retain every index anchor and define requests, corrections and realized own-team adverse-call availability over the next 30 delivered game pitches, with game/regulation termination an absorbing endpoint. Zero future availability stays in the main sample. Regulation-remainder totals could be a sensitivity analysis. Never keep only anchors surviving K own opportunities, control away post-review count changes, or infer a behavioral effect from a selected survivor hazard. Report the discontinuity in opportunity availability alongside the request total. Neither availability nor follow-up effects were estimated here because the measurement gate failed.

If the measurement gate is later resolved, use [local-polynomial RD with robust bias-corrected inference](https://rdpackages.github.io/rdrobust/), role/boundary diagnostics and clustering appropriate to the reviewed team-game process. Working covariate intervals in this pilot are not a substitute for that outcome analysis.
