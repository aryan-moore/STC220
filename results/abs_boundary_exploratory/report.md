# Boundary location and practical ABS protection

Exploratory STC 220 follow-up · November 13, 2026

**Recommendation: do not adopt the proposed question as a novel, mechanism-driven final project.** The low-versus-high opportunity-based challenge pattern is already published. Our permitted-game analysis supports that association and adds a useful descriptive decomposition, but cannot determine whether perception, expectations or strategy causes it. This can support a clearly labeled replication-and-extension class project if that scope is acceptable; it does not support a first-discovery or perceptual-mechanism claim.

## What the literature changes

[The Challenge Threshold](https://www.pascalinitiative.com/insights/the-challenge-threshold/) directly compares upper/lower and inside/outside opportunities and reports a vertical behavioral difference. Its [methods appendix](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) makes the estimated-error denominator and adjustment explicit. Thus the main boundary hypothesis has direct public prior art, although that article is not established here as peer reviewed. Our exact exhausted-error denominator and height-group decomposition were not found in the inspected sources. That is a bounded extension, not proof of originality. See the [targeted literature audit](literature_audit.md) for source-by-source distinctions, academic overlaps and search scope.

## Sample, definitions and restrictions

All reported estimates use the **1,339 exploration games** already authorized for exploratory work. The hash-verified earlier cache contains 294,063 ordinary called pitches from 603 training and 1,339 exploration games. Exploration contributes 202,937 called pitches before boundary exclusions and **4,818 estimated adverse errors**, from 1,271 games and 571 batters. There are **986 official corrections** and **4,461 errors with positive batting-team inventory**. The database was never opened. The 483 reserved games were not accessed, and no final confirmatory evaluation was run. All 786 recorded earlier files, including database metadata, were preserved.

An estimated adverse error is an original human called strike whose tracked ball center lies more than 0.5 inches beyond a 17-inch zone expanded by a 1.45-inch ball radius. Rounded corners follow the ball/rectangle intersection rule; corners remain their own category. Inside/outside follow batting side, not the pitcher's or a permanently assigned player hand. These estimates are **not official incorrect-call labels for unreviewed pitches**. A correction always requires an actual batter challenge and an official overturn. Original human calls were reconstructed in the prior validated inventory audit, so an overturned strike remains an initial strike in the denominator.

Positive reconstructed pre-pitch inventory is an availability proxy. We lack technical-outage and position-player-pitching flags required by the [official legal-opportunity definition](https://baseballsavant.mlb.com/abs-metrics-documentation). Call these errors *inventory supported*, not legally verified challenge opportunities. We cannot establish the true legal denominator for every boundary.

## Boundary-specific correction and availability

Entries show pointwise 95% clustered intervals in brackets. Correction denominators include errors after exhaustion; the final column conditions on positive inventory.

| Boundary | Corrected/errors | All-error correction % [95% CI] | Inventory present; % [95% CI] | Inventory-supported correction % [95% CI] |
| --- | --- | --- | --- | --- |
| Upper | 190/1153 | 16.48% [13.91, 19.05] | 1049/1153; 90.98% [89.03, 92.93] | 18.11% [15.28, 20.94] |
| Lower | 321/1163 | 27.60% [24.73, 30.47] | 1091/1163; 93.81% [92.14, 95.48] | 29.42% [26.34, 32.51] |
| Inside | 92/531 | 17.33% [13.76, 20.89] | 497/531; 93.60% [91.44, 95.75] | 18.51% [14.71, 22.32] |
| Outside | 298/1657 | 17.98% [15.70, 20.27] | 1530/1657; 92.34% [90.74, 93.93] | 19.48% [17.03, 21.93] |
| Corner | 85/314 | 27.07% [21.98, 32.16] | 294/314; 93.63% [90.86, 96.40] | 28.91% [23.57, 34.26] |

All 986 attempts in the primary beyond-half-inch adverse-error sample were officially overturned, so inventory-supported attempt and correction rates coincide here. This identity does not extend to all challenges or all geometric variants. At zero buffer, some estimated errors are officially upheld; those remain attempts and are never counted as corrections.

The raw Lower-minus-Upper difference is **+11.12 [+7.24, +15.01] pp**. Inside-minus-Outside is **-0.66 [-4.66, +3.34] pp**. Lower-boundary availability is 93.81% versus 90.98% at the upper boundary; the vertical correction gap remains when conditioning on inventory. The high corner correction share is descriptive and imprecise; its geometry and count mix differ, and it is not a third preselected focal contrast.

![Boundary-specific rates](figures/01_boundary_correction_rates.png)

## Adjustment and within-batter comparisons

The fixed linear probability models control piecewise-linear outside distance, individual pitch type, velocity and missingness, all 12 counts, inning, inventory, batting hand, zone height, pitching hand, outs, base state, score margin, late-close situation, batting home status, month, starter proxy and batting team. Distance knots are 1, 2, 3 and 6 inches; distance is capped at 12 inches. Training data supply category encodings and the one missing velocity imputation, with no unseen exploration categories. The full specification and all alternatives were recorded before these adjusted estimates. This is a follow-up motivated by previous results, not preregistration or independent confirmation.

| Specification | Lower − Upper, pp [95% CI] | Inside − Outside, pp [95% CI] |
| --- | --- | --- |
| Raw | +11.12 [+7.24, +15.01] | -0.66 [-4.66, +3.34] |
| Distance only | +11.39 [+7.54, +15.25] | +0.23 [-3.74, +4.20] |
| Context without inventory | +9.06 [+5.24, +12.89] | +1.66 [-2.15, +5.46] |
| Context with inventory | +8.68 [+4.86, +12.50] | +1.43 [-2.39, +5.25] |
| Inventory-supported context | +9.65 [+5.51, +13.80] | +1.58 [-2.54, +5.70] |
| Within batter | +9.52 [+5.29, +13.74] | +2.03 [-2.13, +6.20] |
| Within batter and pitcher | +12.90 [+8.21, +17.59] | +0.98 [-3.82, +5.78] |
| Boundary-specific distance slopes | +9.82 [+5.87, +13.76] | +1.30 [-2.56, +5.16] |
| Within batter with boundary slopes | +10.68 [+6.30, +15.06] | +1.81 [-2.41, +6.03] |
| Pair-only within batter; min1 | +11.66 [+6.30, +17.01] | +2.47 [-2.29, +7.22] |
| Pair-only within batter; min3 | +8.74 [-0.49, +17.98] | +3.75 [-8.25, +15.75] |

The main context-plus-inventory vertical estimate is **+8.68 [+4.86, +12.50] pp**. Its 97.5% interval, accounting for the two focal comparisons within this specification, is [4.31, 13.05] pp. The corresponding within-batter estimate is **+9.52 [+5.29, +13.74] pp**. Batter effects absorb stable batter traits under the additive model, but changing pitch cues, catcher presentation, prior calls and team instructions remain unobserved. Adding pitcher effects changes the magnitude and does not remove the association. It does not create random assignment of boundary. Boundary-slope sensitivity rows average contrasts at the pooled distance distribution of the compared pair; their target differs from a fixed-distance coefficient.

Direct upper/lower within-batter support exists for **286 batters and 1,769 errors** with at least one error at each boundary; only **56 batters and 578 errors** have at least three at each. The stricter sample has a wide interval crossing zero. Horizontal support is 258 batters/1,492 errors at the one-per-side rule and 29/276 at the three-per-side rule. The sparse stricter subsets cannot precisely establish or exclude moderate differences. The full fixed-effect model also uses information linking other boundaries; pair-only fits show the direct comparisons.

Linear models are association summaries, not calibrated probabilities: the full context model predicts 445/4818 values below zero. Within-batter models have more out-of-range predictions. The fixed weak-ridge logistic diagnostic keeps probabilities bounded and gives +8.73 [+5.04, +12.41] pp vertically and +1.59 [-2.27, +5.45] pp horizontally. It conditions uncertainty on the fixed penalty and covariate target; shrinkage bias is not covered. The common-cell boundary comparison gives +9.60 [+5.71, +13.49] pp vertically using 2,215 of 2,316 upper/lower errors in nine shared distance/count/inventory cells. Horizontally it gives +0.32 [-3.70, +4.33] pp using 2,047 errors. These support the broad conclusion without relying only on the additive linear model.

![Adjusted and within-batter comparisons](figures/04_adjusted_boundary_contrasts.png)

## Where zone-height groups encounter errors

Groups use the unchanged training-derived cutoffs of 18.7987 and 19.2942 inches of vertical zone height. They are pitch-level geometry groups, not independently observed body-height categories or immutable player traits. All three groups are shown; the decomposition compares the extremes as requested.

| Zone group | Upper | Lower | Inside | Outside | Corner |
| --- | --- | --- | --- | --- | --- |
| Small | 571/1575 (36.3%) | 265/1575 (16.8%) | 160/1575 (10.2%) | 486/1575 (30.9%) | 93/1575 (5.9%) |
| Middle | 361/1582 (22.8%) | 351/1582 (22.2%) | 160/1582 (10.1%) | 607/1582 (38.4%) | 103/1582 (6.5%) |
| Large | 221/1661 (13.3%) | 547/1661 (32.9%) | 211/1661 (12.7%) | 564/1661 (34.0%) | 118/1661 (7.1%) |

Small-zone hitters encounter relatively more upper errors; large-zone hitters encounter relatively more lower errors. Upper/lower correction rates themselves are similar across height groups in the raw boundary table. The largest observed within-boundary height contrast is at corners, with only 93 Small and 118 Large errors; do not turn that diagnostic into a selected new hypothesis.

![Location distributions and within-boundary rates](figures/02_error_location_and_group_rates.png)

## Descriptive decomposition of the correction gap

Let p_gk be group g's share of estimated errors at location k, and r_gk its official correction rate there. The symmetric Kitagawa identity is:

`R_L − R_S = Σ_k (p_Lk − p_Sk)(r_Lk + r_Sk)/2 + Σ_k (p_Lk + p_Sk)(r_Lk − r_Sk)/2`.

The first term measures location composition using the average of the two groups' rates. The second measures within-location rate differences using average group shares. This symmetric convention avoids choosing either group as the reference; it is an accounting identity, not a causal mediation estimate. Both terms can reflect omitted context. Their intervals incorporate uncertainty in both the location shares and the correction rates, including covariance between terms.

| Component | Five boundaries, full sample; pp [95% CI] | Detailed shared cells, retained sample; pp [95% CI] |
| --- | --- | --- |
| Raw gap | +3.62 [+0.14, +7.09] | +3.13 [-0.53, +6.79] |
| Location composition | +1.91 [+0.90, +2.91] | +1.06 [-0.26, +2.38] |
| Within location | +1.71 [-1.93, +5.34] | +2.07 [-1.71, +5.85] |

The full sample reproduces 292/1,575 corrections for Small and 368/1,661 for Large. **Boundary composition accounts for 1.91 pp**, or 52.7% of the raw gap by point estimate. The remaining 1.71 pp is uncertain. Do not interpret the percentage as a stable fraction: the raw gap is imprecise, and dividing by a gap close to zero is unstable. There is no defensible conclusion that boundary completely explains the difference.

Five boundaries are coarse locations. The stricter analysis adds distance bins (0.5–1, 1–2, 2–3, 3–6, >6 inches), two-strike status and inventory availability. Cells require at least 10 errors and three games in each extreme group. It retains **1,392/1,575 Small errors and 1,451/1,661 Large errors** (2,843/3,236 total, 87.9%), across 23 cells. Its own raw gap is 3.13 pp; composition is 1.06 pp and the within-cell term is 2.07 pp, both uncertain. Those cells improve comparability for measured location/count/inventory, but do not exactly match every pitch and game characteristic. The result cannot be applied to excluded errors, and the two decomposition columns target different populations. Retained-cell uncertainty conditions on the support rule's selected cells; boundary-only decomposition is the full-population primary accounting.

![Decomposition](figures/03_gap_decomposition.png)

## Behavior does not identify perception

Upper-edge estimated errors receive fewer challenges even after observable adjustment. Mean outside distance is 1.83 inches at Upper versus 1.43 at Lower, while two-strike shares are 5.9% versus 12.3%; context matters, and distance alone does not remove the pattern. This supports **less frequent upper-edge challenge action**, not a demonstrated deficit in seeing the top of the zone.

In a prespecified descriptive band 0.5–2 inches from either side of the boundary, with inventory present, the context-adjusted Lower-minus-Upper attempt difference is +7.85 [+3.49, +12.21] pp for estimated balls and +3.54 [+2.13, +4.95] pp for estimated strikes. More lower-edge action on both sides is consistent with a different challenge threshold, prior belief or expectation as well as perceptual uncertainty. It does not isolate perceptual sensitivity. These band models are secondary diagnostics with linear-model limitations and exploratory intervals, not a signal-detection experiment. [Pathak's structural analysis](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf) also notes the observational ambiguity between perception and changing criteria. Independent perception/confidence measurements or an exogenous intervention would be needed to distinguish those explanations.

## Geometry validation and statistical limits

All 12 radius/buffer specifications are reported: radii 1.4324, 1.4500 and 1.4722 inches (the ball-circumference endpoints and midpoint approximation), crossed with exclusions of 0, 0.25, 0.5 and 1 inch. The context-adjusted vertical contrast ranges from **7.95 to 9.10 pp**; every pointwise and two-focal-comparison interval stays positive. Within-batter estimates range from 8.09 to 9.95 pp and retain positive intervals. Every horizontal interval includes zero. This supports robustness to these specified geometric assumptions; it does not cover all correlated tracking or zone-height errors.

Full-boundary composition components range from 1.36 to 1.96 pp across the grid. The 95% lower endpoint comes as close to zero as 0.002 pp; do not describe every decomposition interval as strong evidence. Within-boundary components range from 1.25 to 3.59 pp and all include zero. Reassigning corners to their dominant adjacent edge and excluding the 45 errors beyond six inches preserve the vertical association. No geometry setting was chosen because of significance.

An additional audit applies the same 12 geometries to the secondary detailed-cell decomposition. This extension was recorded after the primary analysis to complete the geometric checks; it changes no primary model or support threshold. Its composition term ranges from 0.89 to 1.95 pp, with intervals crossing zero in some variants. Support changes with the error definition (13–28 retained cells), so the grid does not target one invariant population. Every detailed within-location interval includes zero. The fine-cell accounting therefore does not support a geometry-independent precise fraction of the raw gap attributable to location. See `geometry_detailed_decompositions.csv`, `geometry_detailed_support.csv` and `secondary_geometry_design.json`.

The main rounded reconstruction agrees with 8,241/8,245 official reviewed outcomes in the permitted cache. Exploration agreement is 5,705/5,707, with both disagreements within 0.003 inches; no exploration disagreement exceeds the 0.5-inch main buffer. One training corner disagreement lies 0.767 inches out. All four disagreements are retained in the audit, without manual repair. Agreement among selectively reviewed pitches cannot establish the classification accuracy of every unchallenged pitch. At alternate radii, reviewed agreement declines near the edge, which is why the full sensitivity grid matters.

Uncertainty uses influence functions clustered by game and batter: the interval variance is the maximum of game-only, batter-only and two-way (game+batter−game×batter) variances. Regression intervals include residual degrees-of-freedom factors. Decomposition derivatives include estimated mixture shares, rather than treating them as fixed. Training cutoffs/encodings are held fixed. Common-standardization weights are treated as fixed; logistic targets and penalties are conditional. Focal 97.5% intervals address two comparisons within one model, **not the entire exploratory model and sensitivity grid**. No p-value search or selected specification is used. Games and batters are not independent pitch-level observations, and unmodeled serial team or umpire effects can remain.

The main vertical interval is narrow enough to support a substantial descriptive association: about nine additional official corrections per 100 estimated adverse errors at the lower edge, after the specified adjustment. The main horizontal interval [-2.39, 5.25] pp cannot rule out a several-point difference. Exploratory reuse, the missing legal-eligibility flags and unmeasured behavioral cues limit any wider inference. The evidence for a positive boundary-composition contribution is stronger than the evidence that it is the complete explanation of hitter-group disparities.

![Geometry sensitivity](figures/05_geometry_sensitivity.png)

## Final project decision

**No, the refined question should not become the final project in its present novelty-and-mechanism framing.** The core boundary association has direct prior art, and these data cannot identify why upper-edge errors receive fewer challenges. The new decomposition is interpretable and moderately sized, but is descriptive, specification-dependent in its detailed version, and leaves a wide residual interval.

If the course accepts replication with a bounded extension, a defensible title is **“Where ABS protection falls short: replicating boundary differences and decomposing zone-height correction gaps.”** Its contribution would be transparent denominators, uncertainty, and an explicit distinction between raw incidence, composition and within-location behavior. Present the vertical finding as replicated, the roughly 1.9-point composition term as the main local extension, and the perceptual mechanism as unresolved. Do not spend the reserved games or run a final confirmatory test to decide whether this exploratory result becomes interesting.

Reproduction instructions and complete CSV outputs are listed in [README](README.md). This report is generated from the retained analysis tables; all five figures are supplied as PNG and SVG.
