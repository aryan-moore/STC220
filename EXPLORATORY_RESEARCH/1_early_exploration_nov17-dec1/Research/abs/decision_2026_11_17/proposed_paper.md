# Boundary mix and apparent ABS correction gaps across strike-zone profiles

**Proposed STC 220 independent research paper — existing exploratory evidence**  
Aryan Moore · November 17, 2026

## Abstract

Do differences in the locations of estimated missed strikes contribute to apparent group differences in ABS correction? Using existing analyses of 1,339 exploration games, I examine official batter corrections per estimated adverse called-strike error across training-defined strike-zone profiles. Large-zone profiles have a 22.16% correction share and small-zone profiles 18.54%, a difference of +3.62 percentage points (pointwise clustered 95% CI +0.14 to +7.09). A symmetric five-boundary decomposition assigns +1.91 points (+0.90 to +2.91) to boundary composition and +1.71 (−1.93 to +5.34) to within-boundary differences. A more detailed comparison retains 87.9% of small/large-profile errors and yields a less precise composition component of +1.06 (−0.26 to +2.38). These are exploratory accounting results. They show why a group correction-rate gap requires a location-composition qualification; they do not establish discrimination, a causal height effect, or equal behavior on fully comparable pitches.

## Research question and hypothesis

**Research question:** In the explored 2026 games, how much of the large-minus-small strike-zone-profile difference in official batter corrections per estimated adverse called-strike error is associated with the mix of error boundaries, and what remains in the existing finer shared-cell comparison?

**Exploratory hypothesis:** The boundary-composition component is positive because large-zone profiles face relatively more errors at boundaries with higher correction shares. A remaining within-cell difference is not presumed to be zero. This hypothesis is stated after examining the data; it is not a new confirmatory test.

## Actual contribution

This paper contributes a specific descriptive accounting of an apparent ABS group gap. It combines official corrections with a clearly labeled estimated-error denominator, documents how error-boundary distributions differ across strike-zone profiles, and separates the raw correction-share difference into composition and within-boundary terms. It then shows that a finer comparison sacrifices support and precision. The contribution is not the discovery that location affects challenges, a new decomposition method, or proof of inequity. It is an empirical demonstration of how group-level correction comparisons can combine different opportunity mixes with different within-location correction behavior, and where these data stop separating them reliably.

## Background and relationship to prior research

Public ABS research already studies opportunity-based decision behavior and optimal allocation. [Merry's decision study and methods](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) directly precede our boundary comparison. [Pathak](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf) and [*Challenge or Pass?*](https://arxiv.org/html/2610.39452v1) address policy objectives rather than this group-gap accounting. Their existence rules out a broad claim that score, time, role, or correction value has been neglected. The [accompanying literature comparison](literature_comparison.md) records their exact methods and results.

The proposed extension asks a measurement question: when groups have different correction shares, how much of the observed gap lies in the distribution of estimated errors across locations? The answer is not supplied by knowing that a vertical asymmetry exists. The composition term could be small, zero, or opposite in sign, depending on which errors each group faces. Its empirical magnitude is therefore informative even though the accounting identity is standard.

## Data and outcome definitions

The existing exploration contains 202,937 ordinary tracked called pitches before boundary exclusions and 192,370 classifiable calls beyond the half-inch ambiguity buffer. Within that population, 4,818 pitches are estimated adverse errors: the original human ruling was a strike, but the tracked ball center was more than 0.5 inches outside the reconstructed strike region. The reconstruction expands a 17-inch rectangle by a 1.45-inch ball radius, including rounded corners. Original calls are retained even when a challenge changes the official ruling.

There are 986 actual batter challenges followed by official overturns in this primary estimated-error sample. The estimated-error sample includes 571 batters and 1,271 games. All 986 attempts in this buffered subset were overturned; the identity between attempt and correction rates is particular to this subset, not a claim about all challenges. Unreviewed pitches have estimated geometry classifications, not official ABS outcomes.

The main outcome is **official corrections divided by all estimated adverse errors**, including errors after challenge inventory is exhausted. A separate inventory-supported rate conditions on positive batting-team inventory. Of the 4,818 estimated errors, 4,461 have positive inventory; the other 357 remain in the main denominator. A low correction share can thus reflect availability as well as selection, and cannot automatically be labeled failure to recognize an error.

Groups use the pitch's ABS zone height, classified by fixed training-derived cutoffs of approximately 18.799 and 19.294 inches. The cutoffs are equal-batter quantiles of median training zone height among 633 batters. The group assignment reflects pitch-level geometry and is not independently measured stature, a protected category, or a randomized exposure. The middle group is shown descriptively; the existing decomposition compares the small and large groups.

## Methods

Estimated adverse errors are assigned to upper, lower, inside, outside, or corner categories. Inside and outside follow batting side. Let p(g,b) be the share of group g's errors at boundary b, r(g,b) its correction share there, and R(g) its overall correction share. The symmetric Kitagawa identity is

**R(L) − R(S) = Σ_b [p(L,b) − p(S,b)] [r(L,b) + r(S,b)] / 2 + Σ_b [p(L,b) + p(S,b)] [r(L,b) − r(S,b)] / 2.**

The first term is the boundary-composition component; the second is the within-boundary component. They sum exactly to the observed raw gap. The decomposition is symmetric in the two groups, but its interpretation still depends on the chosen categories. It is an observed-data accounting, not an intervention setting groups to identical opportunities.

The existing finer comparison crosses boundary with distance bins, two-strike status, and inventory availability. It retains cells with at least ten estimated errors and three games in each group. Its 23 retained cells cover 1,392 small-profile and 1,451 large-profile errors. This changes the target population and must be reported with its own raw gap. Coarse and detailed components cannot be read as a clean adjustment sequence in one unchanged population.

Reported intervals are pointwise 95%, using the saved conservative standard-error envelope over game-only, batter-only, and two-way clustered estimates. The saved family-adjusted interval for the coarse raw gap includes zero. These intervals condition on geometry, cutoffs, cell selection, and earlier exploratory choices. No fit, specification search, or new analysis was performed for this draft.

## Existing results

![Correction shares by zone profile](figures/01_correction_shares.png)

*Figure 1. Official corrections per estimated adverse error, with and without conditioning on positive inventory. The denominators differ; this is not an estimated effect of inventory.*

Small-profile errors are corrected 292/1,575 times (18.54%), middle 326/1,582 (20.61%), and large 368/1,661 (22.16%). The +3.62 pp large-minus-small raw gap is suggestive, but statistical significance is not the paper's contribution. Across the full estimated-error sample, lower-boundary correction is 27.60% (321/1,163) and upper-boundary correction 16.48% (190/1,153). These vertical differences provide background for accounting and overlap with prior research.

![Boundary mix and within-boundary rates](figures/02_boundary_mix.png)

*Figure 2. Group differences in the composition of estimated errors, alongside group-specific correction shares within boundaries. Broad categories leave additional within-boundary heterogeneity.*

Small profiles have 36.3% of estimated errors at the upper boundary and 16.8% at the lower boundary. Large profiles have 13.3% upper and 32.9% lower. Thus, the error mix differs in a direction that can contribute positively to the aggregate correction gap. This is an observed composition difference, not evidence that hitters chose to receive those pitches.

| Existing accounting target | Raw L − S gap, pp [95% CI] | Composition, pp [95% CI] | Within-cell, pp [95% CI] |
|---|---|---|---|
| All small/large errors; five boundaries | +3.62 [+0.14, +7.09] | +1.91 [+0.90, +2.91] | +1.71 [−1.93, +5.34] |
| Retained 23 detailed cells | +3.13 [−0.53, +6.79] | +1.06 [−0.26, +2.38] | +2.07 [−1.71, +5.85] |

![Coarse and detailed decomposition](figures/03_gap_decomposition.png)

*Figure 3. Separate exact decompositions for two different target populations. The detailed composition interval includes zero; neither comparison establishes a zero within-cell gap.*

The coarse composition component is materially sized relative to the observed gap, but the ratio of the two uncertain estimates should not be promoted as a causal percentage explained. The detailed comparison retains 2,843/3,236 small/large errors (87.9%) and is less decisive. The evidence supports a composition qualification, not a complete explanation. Existing geometry sensitivities support the general vertical association more consistently than they establish a precise fine-cell composition component; they do not turn this exploratory accounting into confirmation.

## Discussion and baseball interpretation

A baseball analyst comparing correction shares across profiles should first inspect what kinds of estimated errors each group faces. In these data, a raw group comparison combines a pronounced difference in boundary mix with uncertain within-boundary differences. It therefore provides a poor standalone basis for evaluating comparable-opportunity behavior, fairness, or player ability.

The specific empirical lesson is the magnitude and direction of this mixing in the explored games, together with the loss of precision when locations are described more finely. The paper does not offer a decision rule, demonstrate that any group challenges optimally, or estimate wins attainable by changing behavior. Nor does the within-cell remainder identify a recognition deficit: it can include omitted pitch details, inventory history, player composition, classification error, and other selection.

This is a worthwhile undergraduate contribution when presented as a careful replication and empirical extension. It is not evidence of a wholly new baseball mechanism. The already explored score/role project remains contextual exploratory work and should not be combined into the main hypothesis merely because its reported interaction is statistically stronger.

## Methodological limitations

Tracking reconstruction supplies the denominator for unreviewed pitches. Agreement on reviewed calls does not validate unreviewed calls selected differently. Zone-profile groups share the geometry used to classify errors and are not independent physical-height measures. Residual confounding and misclassification can therefore affect both group composition and rates. Broad boundaries are not fully comparable pitches; detailed matching excludes 12.1% of extreme-group errors and remains imprecise. Interval estimates do not capture all uncertainty from geometry, training cutoffs, sparse-cell decisions, or selection of this research question. All results are observational and exploratory; neither an insignificant remainder nor a significant composition term identifies equity or a causal explanation.

## Completion and prospective validation

The current paper can be completed by checking source definitions, aligning captions and denominators, and writing the results and discussion from these existing outputs. No additional exploratory models are required. The three figures are unchanged copies of earlier outputs.

For genuine replication, freeze a protocol before obtaining a future ABS season, such as 2027, with a fixed observation window, geometry rules, group definitions, decomposition, support thresholds, clustering, and reporting. Specify how rule or tracking changes affect comparability before unblinding outcomes. Report raw, composition, and within-cell terms together and distinguish the retained target. See the [prospective plan](validation_plan.md). No new confirmatory claim can be made from the already explored games, and the 483 reserved games must remain unused for this direction.

## Existing analysis sources

- [Equity sample and preliminary results](../../../results/abs_equity_feasibility/preliminary_results.md); [training cutoffs](../../../results/abs_equity_feasibility/training_group_cutoffs.json).
- [Boundary report and detailed methods](../../../results/abs_boundary_exploratory/report.md).
- [Five-boundary decomposition](../../../results/abs_boundary_exploratory/boundary_decomposition.csv), [finer-cell decomposition](../../../results/abs_boundary_exploratory/comparable_location_decomposition.csv), [retention](../../../results/abs_boundary_exploratory/decomposition_retention.csv).
- [Figure provenance and full captions](figures/README.md); [primary-source literature comparison](literature_comparison.md).
