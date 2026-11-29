# Boundary Mix and Apparent ABS Correction Gaps Across Strike-Zone Profiles

Aryan Moore | STC 220 | Complete draft for instructor review | November 17, 2026

## Abstract

Comparing how often groups receive ABS corrections requires accounting for the missed calls they face. I examine official batter corrections per estimated adverse called-strike error across recorded ABS zone-height profiles in 1,339 explored 2026 games. The small-profile group has 292 corrections among 1,575 estimated errors (18.54%), compared with 368 among 1,661 errors (22.16%) in the large-profile group. A symmetric five-boundary Kitagawa decomposition divides the 3.62-percentage-point gap into a composition component of 1.91 points (pointwise clustered 95% CI 0.90 to 2.91) and a within-boundary component of 1.71 (-1.93 to 5.34). A finer 23-cell comparison retains 87.9% of extreme-group errors and gives a composition component of 1.06 (-0.26 to 2.38). A final construction audit confirms that recorded profiles are almost constant within batters and that both decompositions reconcile exactly. The study adds an empirical accounting of a group correction gap to existing research on boundary-dependent challenges. It does not establish a causal height effect, unequal treatment, or a complete compositional explanation. Its main unresolved limitation is the estimated-error denominator for pitches that were never officially reviewed.

## 1. Introduction

An ABS challenge gives a hitter a way to reverse a called strike. A correction requires several things: an adverse call, an available challenge, a decision to use it, and an official overturn. A group's correction rate therefore depends on more than its willingness or ability to challenge. It also depends on the kinds of calls the group receives.

This matters when analysts compare hitters with different strike-zone dimensions. Suppose one group receives more estimated errors near the upper boundary and another receives more near the lower boundary. If correction is less frequent at the upper boundary, the groups can have different aggregate correction shares even when their within-boundary rates are similar. A raw group difference alone cannot separate these ingredients.

My research question is: **In the explored 2026 games, how much of the large-minus-small recorded zone-height-profile difference in official corrections per estimated adverse called-strike error is associated with error-location composition, and what remains in a finer shared-cell comparison?** The exploratory hypothesis is that the composition component is positive. This hypothesis follows inspection of the data; it is not a newly registered confirmatory test. I do not assume that the within-cell component is zero.

The contribution is a specific measurement result. I describe the group gap, document differences in the boundary mix of estimated errors, and separate the gap into composition and within-location terms. I then show the support and precision limits of a more detailed comparison. The decomposition does not identify why a hitter challenges or how behavior would change under an intervention. It clarifies what is being compared before a group correction rate is interpreted as evidence about comparable-opportunity behavior.

## 2. Relevant literature and contribution

[Merry (2026a)](https://www.pascalinitiative.com/insights/the-challenge-threshold/) already documents greater hitter challenge propensity at the lower boundary than at the upper boundary at matched modeled distances. The [methods appendix](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) distinguishes legal called-strike opportunities from an estimated-incorrect subset and uses geometry, count, context, and inventory. The vertical asymmetry is therefore an established finding that this study replicates, not an original discovery. [Merry (2026b)](https://www.pascalinitiative.com/insights/one-in-five-inside-the-abs-recognition-gap/) also precedes this study's correction funnel.

Related policy research addresses a different objective. [Pathak (2026)](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf) combines role-specific signal detection, win-probability stakes, and dynamic programming to study policy shortfall; its Shapley accounting concerns behavioral parameter groups. [Pipping-Gamón et al. (2026)](https://arxiv.org/html/2610.39452v1) combine modeled uncertainty and dynamic allocation to evaluate correction-run value on later games. Those papers study strategy value rather than the observed zone-profile correction gap studied here. They do not turn this descriptive analysis into a policy evaluation.

The method itself is established: [Kitagawa (1955)](https://doi.org/10.1080/01621459.1955.10501299) decomposes differences between rates into composition and within-category terms. The extension here is its application to a particular ABS comparison. Knowing that boundaries differ does not reveal the sign or size of the composition term; that also depends on the errors each group faces. The reviewed sources do not provide this empirical group-gap accounting. I make no claim of an exhaustive priority search or a new statistical method. The recent ABS sources are public research articles or preprints, not verified here as peer-reviewed publications.

## 3. Data construction and recorded profiles

### 3.1 Population, geometry, and outcomes

The existing analysis separates 603 training games from 1,339 exploration games. Training supplies the profile cutoffs; reported correction comparisons use exploration games. The 483 reserved games are excluded from this research direction. No new hypothesis search or confirmatory test was performed for this draft. The final audit uses the existing permitted-only cache for essential construction and accounting checks, without opening the database or fitting models.

The analysis covers regulation ordinary called pitches, excluding swings, automatic calls, pitchouts, and hit batters. The original human ruling is reconstructed from challenge records when necessary, so an overturned called strike remains an initial strike. Exploration contains 203,044 ordinary calls before tracking exclusions, of which 107 lack geometry. The 202,937 tracked calls are the starting population for profile diagnostics.

The reconstructed strike region uses a 17-inch rectangle expanded by a 1.45-inch ball radius, with rounded corners. An **estimated adverse error** is an original called strike whose tracked ball center is more than 0.5 inches outside that region. Pitches within or on the half-inch ambiguity band are excluded from confidently classified outcomes, rather than labeled correct. This leaves 192,370 classifiable calls and 4,818 estimated adverse errors. The latter sample includes 571 batters and 1,271 games.

A **correction** requires a real batter challenge and an official overturn. There are 986 such corrections among the estimated errors. All 986 attempts in this primary buffered subset were overturned; this does not mean that all hitter challenges succeed. For unreviewed calls, the error classification is a tracking-based estimate, not an official ABS decision.

The main rate divides corrections by **all estimated adverse errors**, including 357 after challenge exhaustion. A separate inventory-supported rate conditions on positive batting inventory, present for 4,461 errors. It answers a different question. The imported data do not identify every outage or position-player-pitching exception in [MLB's eligibility definition](https://baseballsavant.mlb.com/abs-metrics-documentation), so positive inventory is not described as verified legal eligibility.

### 3.2 What the zone-height profiles represent

Recorded zone height is the vertical span `12 * (sz_top - sz_bot)`, in inches. [MLB's field definitions](https://baseballsavant.mlb.com/csv-docs) identify these as ABS bounds from 2026; its [zone description](https://baseballsavant.mlb.com/abs) relates them to measured stature. This dataset, however, contains the bounds rather than an independent anthropometric measurement. Inferring stature from them would reuse their information. I therefore call the groups **recorded ABS zone-height profiles**.

The cutoffs are the unweighted one-third and two-third quantiles of median span among 633 training batters: 18.798654856 and 19.294225720 inches. Small is at or below the first; middle lies above the first and at or below the second; large is above the second. The fixed thresholds classify the geometry recorded on each exploration pitch, including previously unseen hitters. They are not outcome-selected thresholds or equal thirds of exploration pitches.

The essential audit confirms stable recorded profiles. All 633 training batters have constant `sz_top`, `sz_bot`, and span. In exploration, 649 of 651 batters have constant values. Median spans agree exactly for all 626 batters shared across partitions. The two varying exploration batters have maximum span ranges of 0.304646 and 0.062598 inches. One crosses a cutoff on nine calls; none of those calls is an estimated adverse error. Together, the two batters contribute six estimated errors, all middle-profile, and no corrections within the error sample. Thus profile-switching records do not contribute to the focal small/large error comparison. Their provenance remains unresolved, and no records were repaired or reassigned.

The profile comparison is almost entirely between hitters. Stability helps define the groups but does not make them exchangeable, validate physical height independently, or identify the effect of changing a hitter's zone. Full stability results and the exceptions appear in the [construction audit](audit/final_critical_audit.md).

## 4. Descriptive comparisons

Table 1 separates the populations and denominators. The middle group supplies descriptive context; the decomposition compares the two extremes. Counts reconcile to 192,370 classifiable calls, 4,818 estimated errors, and 986 corrections.

**Table 1. Exploration counts and correction shares by recorded profile.**

| Profile | Classifiable calls | Estimated errors | Corrections | Corrections / all errors | Corrections / inventory-supported errors |
|---|---:|---:|---:|---:|---:|
| Small | 57,872 | 1,575 | 292 | 18.54% | 20.19% |
| Middle | 65,740 | 1,582 | 326 | 20.61% | 22.41% |
| Large | 68,758 | 1,661 | 368 | 22.16% | 23.59% |

The inventory-supported denominators are 1,446, 1,455, and 1,560. Estimated adverse exposure per classifiable call is 2.72%, 2.41%, and 2.42%, respectively. Exposure and correction are different outcomes: a group can face more estimated errors while having a smaller share corrected. The main correction comparison is not a correction rate per pitch or a success rate among challenges.

![Figure 1. Correction shares by recorded zone-height profile.](figures/01_correction_shares.png)

*Figure 1. Official corrections per estimated adverse error. Blue includes errors after exhaustion; orange conditions on positive inventory. The different denominators do not estimate the effect of supplying inventory. Original pointwise clustered 95% intervals are retained.*

The raw large-minus-small correction-share gap is 3.62 percentage points, with a pointwise clustered 95% interval of 0.14 to 7.09. Its significance is not the research contribution. The question is what the aggregate rate combines.

Boundary mix differs considerably. Upper errors account for 571/1,575 small-profile errors (36.3%), compared with 221/1,661 large-profile errors (13.3%). Lower errors account for 16.8% and 32.9%, respectively. Across all profiles, lower-boundary correction is 321/1,163 (27.60%), compared with 190/1,153 (16.48%) at the upper boundary. This replicated asymmetry makes composition relevant without demonstrating why it occurs.

![Figure 2. Error-boundary mix and within-boundary correction shares.](figures/02_boundary_mix.png)

*Figure 2. The left panel shows where each group's estimated errors occur; the right shows correction shares within boundaries. Broad boundary categories still contain heterogeneous pitches. Overlapping group intervals are not formal interaction tests.*

## 5. Symmetric Kitagawa decomposition

For group g and boundary b, let p(g,b) be the share of estimated errors at that boundary and r(g,b) the correction share there. The overall correction rate is R(g) = Σ_b p(g,b)r(g,b). For large (L) and small (S) profiles, the symmetric identity is:

**R(L) - R(S) = C + W**, where

**C = Σ_b [p(L,b) - p(S,b)] [r(L,b) + r(S,b)] / 2**, and

**W = Σ_b [p(L,b) + p(S,b)] [r(L,b) - r(S,b)] / 2**.

C is the composition term: boundary-share differences weighted by the groups' average rates. W is the within-boundary term: rate differences weighted by their average shares. The two terms add exactly to the raw difference and do not privilege one group's rates as the reference. The same identity applies when b represents a more detailed cell.

The identity is appropriate because the question concerns an observed rate gap and its measured ingredients. It does not require a logistic model, a counterfactual score assignment, or exchangeability of groups to hold algebraically. Causal interpretation would require additional assumptions that are unavailable here. In particular, C is not the effect of moving pitches between boundaries, and W is not a pure behavioral, perceptual, or discrimination effect.

The primary partition contains upper, lower, inside, outside, and corner errors. Inside/outside follow batting side, and corners remain separate. Every boundary is observed in both extreme groups, avoiding empty-cell extrapolation. These broad categories retain the full focal error population, but “within boundary” should not be mistaken for “otherwise identical pitch.”

## 6. Full-population and detailed common-support results

The finer analysis crosses boundary with outside-distance bins (0.5–1, 1–2, 2–3, 3–6, and >6 inches), two-strike status, and positive inventory. A cell is retained only if each extreme group has at least ten errors from at least three games. This is observed support on selected dimensions, not proof of joint comparability on every relevant covariate.

The 23 retained cells contain 1,392 small-profile and 1,451 large-profile errors. They retain 87.9% of extreme-group errors: 88.4% small and 87.4% large. Twenty-one cells have positive inventory and two have exhausted inventory; no >6-inch cell meets support. The decomposition uses each group's actual retained-cell shares. It is not a separate pooled-weight standardization, and it does not extrapolate to discarded cells.

**Table 2. Two decompositions, side by side. Values in percentage points; brackets are pointwise clustered 95% intervals.**

| Quantity | Five boundaries: full focal population | 23 shared cells: retained population |
|---|---|---|
| Small corrections / errors | 292 / 1,575 = 18.54% | 249 / 1,392 = 17.89% |
| Large corrections / errors | 368 / 1,661 = 22.16% | 305 / 1,451 = 21.02% |
| Raw large-minus-small gap | +3.62 [0.14, 7.09] | +3.13 [-0.53, 6.79] |
| Composition term C | +1.91 [0.90, 2.91] | +1.06 [-0.26, 2.38] |
| Within-cell term W | +1.71 [-1.93, 5.34] | +2.07 [-1.71, 5.85] |
| Extreme-group errors retained | 3,236 / 3,236 | 2,843 / 3,236 |

The five-boundary composition term is substantial relative to the raw gap. However, the ratio of two uncertain estimates is not a well-established percentage explained. The within-boundary interval also allows meaningful differences in either direction. The coarse accounting neither explains the gap completely nor proves equal behavior within comparable locations.

The detailed result is less decisive: its composition interval includes zero, and its within-cell remainder is imprecise. The change from 1.91 to 1.06 points combines a finer partition with a changed population. It cannot be interpreted as the isolated effect of adjustment on one unchanged sample. Both targets deserve presentation because one preserves coverage while the other improves measured comparability at a cost.

![Figure 3. Full and retained-population decompositions.](figures/03_gap_decomposition.png)

*Figure 3. Exact composition and within-cell terms for two separately defined populations. Components add to the raw gap within each panel. The detailed estimate's uncertainty is part of the result, not a reason to omit it. All three figures are unchanged copies of existing outputs.*

## 7. Uncertainty and existing robustness evidence

The saved delta-method influence calculation includes uncertainty in both cell shares and correction rates, retaining their covariance. Game and batter clustering account for repeated pitches within games and repeated hitters. For each scalar, the reported variance is the maximum of game-only, batter-only, and game-plus-batter-minus-intersection estimates, with finite-cluster corrections. Normal intervals use 1.96 standard errors. This cautious marginal envelope does not establish guaranteed coverage against all omitted dependence, sparse-cell behavior, or model uncertainty.

Intervals are pointwise and exploratory. They condition on training cutoffs, geometry, and selected common-support cells, and do not adjust for choosing this question after previous analyses. Earlier output columns also contain wider intervals using a 2.2414 multiplier intended for two focal boundary contrasts. That multiplier does not provide simultaneous coverage for this decomposition, all geometry variants, or the research search; this draft does not label it as such.

The existing twelve-variant grid crosses three ball radii (approximately 1.4324, 1.4500, and 1.4722 inches) with four ambiguity buffers (0, 0.25, 0.5, and 1 inch). Five-boundary composition estimates range from 1.36 to 1.96 points. Although their saved pointwise intervals remain positive, the smallest lower endpoint is approximately 0.002 points, providing little margin against additional uncertainty. Finer composition estimates range from 0.89 to 1.95 points; five of twelve intervals include zero, and retained support ranges from 13 to 28 cells. This supports caution about a precise, specification-independent composition claim.

Those sensitivities also change the error definition and sometimes the population. They are not independent replications. Existing adjusted, within-batter, bounded-link, and corner/tail diagnostics support the replicated vertical association more consistently than they establish a precise group-gap composition component. No new adjustment was fitted for this paper, and no preferred geometry was selected to obtain significance.

## 8. Limitations

The strongest limitation is measurement of the denominator. Among 8,245 reviewed pitches in the permitted cache, reconstructed rulings agree with 8,241 official decisions. This is reassuring but selective: reviewed pitches can differ from unreviewed ones. The half-inch buffer reduces boundary ambiguity without validating every unreviewed classification. Group-correlated tracking error could affect both which pitches enter the denominator and where they are assigned.

Recorded profile and error classification share zone bounds. Their internal consistency is not independent validation. Profiles also identify different hitters, whose pitch environments, information, and decisions can differ. No causal effect of physical height, zone size, or group membership is identified. The rare varying bounds are disclosed rather than manually repaired.

Broad boundaries leave differences in miss distance, count, inventory history, pitch characteristics, and game situation. Finer cells address only selected dimensions and exclude errors with inadequate support. W can contain residual composition, unmeasured context, behavior, and measurement error. An interval that includes zero does not establish practical equivalence; a positive C does not isolate a causal channel.

The main denominator includes exhaustion, while positive inventory does not establish complete legal eligibility. Full-season feed completeness is not independently established by this study. Dependence checks and geometry variants leave uncertainty from cutoff estimation, support selection, unobserved calibration, and research-direction selection. All findings remain observational and exploratory.

## 9. Discussion and conclusion

A baseball analyst learns a concrete qualification to group correction comparisons. In these games, the small and large recorded profiles face markedly different boundary mixes of estimated missed strikes. The five-boundary accounting assigns a positive 1.91-point component to that composition, while a finer supported comparison estimates a smaller and uncertain component. Raw correction shares therefore combine different error environments with within-location correction differences that these data estimate imperfectly.

The useful practice is to present a group's correction share alongside its estimated-error composition, then show the limits of comparing finer locations. The analysis does not recommend a challenge policy, estimate recoverable wins, or rank hitters' perception. Its originality is modest but substantive: an empirical accounting and support comparison that makes a familiar aggregate statistic easier to interpret.

Before submission, the main remaining work is instructor feedback on the replication-plus-extension scope and ordinary revision of writing and presentation. No additional hypothesis search is necessary. Independent confirmation would require a protocol fixed before genuinely future observations, such as a later ABS season. The existing reserved games must remain unused for this direction, and these explored games cannot confirm the newly selected hypothesis.

<!-- PAGEBREAK -->

## References

- Kitagawa, Evelyn M. 1955. [Components of a Difference Between Two Rates](https://doi.org/10.1080/01621459.1955.10501299). *Journal of the American Statistical Association* 50(272): 1168–1194. DOI: 10.1080/01621459.1955.10501299.
- Major League Baseball. n.d. [Statcast Search CSV Documentation](https://baseballsavant.mlb.com/csv-docs). Baseball Savant. Accessed November 17, 2026.
- Major League Baseball. n.d. [ABS Challenge Dashboard: zone and rule description](https://baseballsavant.mlb.com/abs). Baseball Savant. Accessed November 17, 2026.
- Major League Baseball. n.d. [ABS Metrics Documentation](https://baseballsavant.mlb.com/abs-metrics-documentation). Baseball Savant. Accessed November 17, 2026.
- Merry, Christopher. 2026a. [The Challenge Threshold: What Makes a Hitter Ask ABS?](https://www.pascalinitiative.com/insights/the-challenge-threshold/). Pascal Institute, September. With [ABS Challenge-Decision Methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/). Accessed November 17, 2026.
- Merry, Christopher. 2026b. [One in Five: Inside the ABS Recognition Gap](https://www.pascalinitiative.com/insights/one-in-five-inside-the-abs-recognition-gap/). Pascal Institute, September 11. Accessed November 17, 2026.
- Pathak, Poshak. 2026. [Spending a Scarce Option Under Perceptual Noise: Optimal Challenge Policy for Major League Baseball's Automated Ball–Strike System](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf). October preprint. Accessed November 17, 2026.
- Pipping-Gamón, Jonathan, Zach Sissman, Lila Dodson, and Abraham J. Wyner. 2026. [Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System](https://arxiv.org/abs/2610.39452). arXiv:2610.39452v1, October 29.

## Reproducibility note

Results come from the preserved equity and boundary outputs. The new [audit](audit/final_critical_audit.md) reproduces profile diagnostics, denominators, and the fixed accounting from the hash-verified permitted-only cache, without fitting an analysis model. Existing decomposition tables and sensitivity outputs remain unchanged. [Reference verification](references_verified.md), figure provenance, and [package verification](qa/verification.json) accompany the draft. Earlier project alternatives supply exploration history, not additional confirmatory evidence for this question.
