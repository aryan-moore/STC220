# Boundary Mix and Apparent ABS Correction Gaps Across Strike-Zone Profiles

Aryan Moore | STC 220 | Final paper, version 1 | November 29, 2026

## Abstract

A hitter's realized benefit from the Automated Ball-Strike (ABS) challenge system depends partly on the umpire errors he encounters. I examine how error-location composition enters differences in official corrections across recorded ABS strike-zone profiles. In 1,339 explored 2026 games, the small-profile group receives 292 corrections among 1,575 estimated adverse called-strike errors (18.54%), compared with 368 among 1,661 errors (22.16%) for the large-profile group. A symmetric five-boundary Kitagawa decomposition separates the 3.62-percentage-point gap into a composition component of 1.91 points (pointwise game/batter-clustered 95% CI 0.90 to 2.91) and a within-boundary component of 1.71 (-1.93 to 5.34). A finer comparison across 23 shared boundary, distance, count, and inventory cells retains 87.9% of extreme-group errors and estimates a smaller composition component of 1.06 points (-0.26 to 2.38). The two decompositions concern different populations and resolutions. Recorded zone profiles are almost constant within hitters, so the comparison is principally between hitters rather than within-hitter zone changes. Existing research already documents upper/lower challenge asymmetry; this study contributes an empirical accounting of a particular group correction gap. The results suggest reporting error exposure alongside correction shares, while leaving causal explanations and individual scouting improvements unresolved. All estimates are exploratory, and unreviewed error labels are geometric estimates rather than official ABS decisions.

## 1. Introduction and motivation

The ABS challenge system makes an umpire's ball-strike decision reviewable, but a review does not occur automatically. MLB introduced the challenge system for the 2026 season; teams begin with two challenges and retain successful challenges (Major League Baseball, 2026). For a hitter to receive a correction, an initial strike must be challenged and officially changed to a ball. An available challenge, the hitter's decision, and the pitch itself all matter.

That sequence creates a measurement problem. An aggregate correction rate can describe the benefit players actually received, but it also combines different error environments. If two groups encounter different kinds of missed strikes, the group with fewer corrections may not be less effective on comparable errors. Conversely, an adjusted comparison should not replace the actual benefits each group received. Both quantities answer useful, different questions.

Boundary location provides a concrete example. Existing research finds that hitters challenge lower-edge opportunities more often than upper-edge opportunities at standardized modeled distances (Merry, 2026a). If one group receives relatively more upper errors, its overall correction share can be lower even when correction rates within boundaries are similar. The familiar boundary asymmetry alone does not establish the size of this composition contribution. The groups' actual exposure to each boundary must also be measured.

This paper studies that accounting problem across recorded ABS zone-height profiles. The research question is: **To what extent do differences in where umpires make incorrect calls account for differences in ABS correction rates across measured strike-zone profiles?** Operationally, I estimate the large-minus-small recorded-profile difference in official batter corrections per **estimated adverse called-strike error**, then separate the gap into error-location composition and within-location correction differences. The word estimated is essential: unchallenged pitches have no official ABS ruling in these data.

The study supplies three connected results. First, the observed groups face markedly different mixes of estimated errors. Second, an established symmetric decomposition assigns a positive 1.91-percentage-point component to that five-boundary mix. Third, the more detailed common-support comparison gives a smaller, less conclusive 1.06-point component. Reporting both prevents a coarse accounting from being mistaken for a complete explanation or a comparison of identical pitches.

The project is a descriptive replication and extension. It does not discover the upper/lower asymmetry, develop an optimal challenge policy, or identify the effect of physical player height. Its practical contribution is to make realized correction-rate comparisons more informative by showing the error environments behind them.

## 2. Existing literature and research contribution

Merry's *The Challenge Threshold* directly precedes the boundary comparison. The article and its methodology appendix study hitter challenges using reconstructed geometry, count, game context, and inventory, and report greater challenge propensity below than above the zone at matched modeled distances. They distinguish legal opportunities from an estimated-incorrect subset and distinguish challenging from the official result. This paper treats the vertical pattern as a replication benchmark. Its all-estimated-error correction denominator, which includes exhaustion, differs from a legal-opportunity challenge-propensity denominator (Merry, 2026a).

Merry's *One in Five* also follows estimated incorrect strikes through the availability and challenge process. Thus the correction funnel and the importance of unchallenged errors are prior art, rather than discoveries of the present study (Merry, 2026b). Lee et al. (2026) examine umpire judgment and player challenge decisions under algorithmic review, including how observed behavior varies with information and game circumstances. These studies establish that realized corrections reflect several stages of a selective review process.

Related policy papers have a different objective. Pathak (2026) studies scarce challenges under perceptual noise and evaluates model-based policy shortfall. Pipping-Gamón et al. (2026) study dynamic challenge allocation and correction value. Such models address when a review should be used and how its value changes. The present paper instead accounts for an observed group-rate gap; it estimates neither optimal decisions nor recoverable runs or wins.

The statistical method is also established. Kitagawa (1955) separates a difference between aggregate rates into composition and category-specific rate components. I apply that symmetric identity to the observed distributions of estimated errors and official corrections. The empirical extension is a zone-profile comparison with explicit denominator construction, clustered uncertainty, and a finer shared-cell target. The reviewed sources do not supply this particular accounting. That bounded statement does not establish exhaustive publication priority. The recent ABS articles and preprints are not described here as verified peer-reviewed studies.

## 3. Research question and exploratory hypotheses

The main exploratory hypothesis is that the boundary-composition term is positive: large recorded profiles encounter a relatively larger share of estimated errors at boundaries with higher correction shares. A supporting replication expectation is that lower errors receive a greater corrected share than upper errors. The finer comparison asks whether the composition contribution remains similar once miss distance, two-strike status, and inventory are distinguished.

These expectations follow prior exploration and the published boundary findings. They are not prospectively registered hypotheses, and this paper does not use the exploration sample as independent confirmation. I do not assume that the within-location component equals zero or that composition completely explains the observed gap. A confidence interval spanning zero for the remainder would not establish equivalence of groups.

The focal contrast is large minus small. The middle profile is reported to describe the full sample, but it is not silently substituted into the extreme-group decomposition. The five-boundary accounting and the retained 23-cell accounting are both reported, regardless of the signs or interval endpoints of their components.

## 4. Data and sample construction

### 4.1 Source records and authorized games

The study uses the completed local 2026 Statcast and ABS challenge reconstruction. Its frozen, month-stratified game partition contains 603 training games and 1,339 exploration games. Training supplies the profile cutoffs and the category encodings used in previously completed adjustment diagnostics. All correction-gap estimates in this paper use exploration games. The 483 protected games are excluded. The training and exploration partitions both span March 26 through September 27, 2026; this is not a chronological before/after comparison.

The final audit reads only the existing hash-verified, permitted-only called-pitch cache and saved output tables. It checks every cached game against the frozen authorization list and verifies unique game, plate-appearance, and pitch keys. It does not open the SQLite database, inspect protected pitch records, fit a new model, or search alternative hypotheses. Earlier research artifacts remain unchanged.

The population consists of regulation ordinary called deliveries. Swings, automatic calls, pitchouts, and hit batters are excluded. When a pitch was reviewed, the challenge log supplies the original human call, so a strike later changed to a ball remains an initial strike. This avoids constructing an adverse-error denominator from the final Statcast description.

Exploration has 203,044 ordinary calls before geometry exclusions. Of these, 107 lack required tracking or zone measurements, leaving 202,937 tracked calls. The primary geometry rule excludes 10,567 calls within or on a half-inch ambiguity band, leaving 192,370 classifiable calls. The estimated adverse-error subset contains 4,818 pitches, 571 batters, and 1,271 games. The larger tracked-call population contains 651 batters and all 1,339 exploration games. These counts describe different stages, not conflicting sample sizes.

### 4.2 Estimated adverse errors and official corrections

The 2026 `plate_x` and `plate_z` fields measure the ball at midplate, and `sz_top` and `sz_bot` describe ABS zone bounds (Major League Baseball, n.d.-b). The reconstructed strike region is a 17-inch rectangle expanded by a 1.45-inch ball radius. Its corners are rounded because a baseball can intersect a rectangle without its center entering it. Distance is positive outside this expanded region and negative inside.

An **estimated adverse error** is an original human called strike more than 0.5 inches outside the reconstructed region. Classifiable calls have absolute signed distance greater than 0.5 inches. Calls in the ambiguity band are excluded from confident classification; they are not declared correct. The same geometric classification rule is applied to reviewed and unreviewed pitches. For an unreviewed pitch, the resulting label remains an estimate, not an official declaration that the umpire erred.

A **correction** requires an actual batter challenge and an official overturn from initial strike to final ball. There are 986 official corrections among the 4,818 estimated errors. In this particular buffered subset, the 986 actual attempts all succeeded. That equality is a property of the selected primary sample, not a claim that all batter challenges succeed. Nearer-edge geometry variants contain attempts that were upheld, and those are never counted as corrections.

The primary correction share divides official corrections by **all estimated adverse errors**, including 357 after challenge exhaustion. A separate inventory-supported share divides corrections by the 4,461 errors with positive reconstructed pre-pitch batting inventory. The inventory is reconstructed before the current review: successful reviews retain inventory and failed reviews debit the initiating team afterward. All primary corrections have positive inventory.

Positive inventory is not complete legal eligibility. The imported fields do not identify every technical outage or position-player-pitching exception in MLB's legal challenge-opportunity definition (Major League Baseball, n.d.-a). Consequently, an inventory-supported nonchallenge cannot automatically be called a deliberate refusal of a legal opportunity.

### 4.3 Training-derived profiles and within-batter variation

Recorded zone height is the vertical span `12 * (sz_top - sz_bot)`, in inches. The small/middle cutoff is 18.798654856 inches and the middle/large cutoff is 19.294225720 inches. These are the one-third and two-third quantiles of median recorded span among 633 training batters, giving each training batter equal weight. Small is at or below the first cutoff; middle is above the first and at or below the second; large is above the second. These fixed thresholds classify exploration geometry, including hitters absent from training, without using correction outcomes. They do not create equal thirds of exploration pitches.

The profiles are almost constant within hitters. Every training batter has constant recorded top, bottom, and span. In exploration, 649 of 651 batters have constant bounds; all 626 batters shared across partitions have identical median spans at the imported precision. The two exceptions have within-batter span ranges of 0.304646 and 0.062598 inches. One crosses a group cutoff on nine calls, but none is an estimated adverse error. Together, the exceptions contribute six middle-profile errors and no corrections in the error sample. They contribute no errors to the focal small/large comparison. Their provenance is unresolved; no values are repaired or reassigned.

Thus the implementation assigns profiles at the pitch level, but the scientific comparison is principally between hitters. Stable recorded bounds do not independently validate physical stature, make the groups exchangeable, or identify the effect of changing a zone. No separate authenticated physical-height variable is used.

## 5. Methods and statistical decomposition

### 5.1 Denominators and boundary categories

I report estimated adverse errors per classifiable call, official corrections per estimated adverse error, and corrections per inventory-supported estimated error separately. The first describes exposure, the second realized correction of the estimated-error population, and the third a population with inventory present. None is a success rate among challenges. A difference between the last two rates does not estimate what supplying an extra challenge would accomplish.

Estimated errors are assigned to upper, lower, inside, outside, or corner categories. Upper and lower identify vertical rectangle exceedance without horizontal exceedance. Inside and outside identify horizontal exceedance using the batter's actual stance on that pitch. A pitch exceeding both vertical and horizontal bounds is a corner. Corners remain separate in the main analysis rather than being reassigned to whichever boundary gives a stronger contrast.

### 5.2 Symmetric Kitagawa identity

Let p(g,k) be group g's share of estimated errors in boundary or cell k, and r(g,k) its official correction share there. The overall correction share is R(g) = Σ_k p(g,k)r(g,k). For large (L) and small (S) profiles, the symmetric identity is:

**R(L) - R(S) = C + W**

**C = Σ_k [p(L,k) - p(S,k)] [r(L,k) + r(S,k)] / 2**

**W = Σ_k [p(L,k) + p(S,k)] [r(L,k) - r(S,k)] / 2**

C weights differences in the groups' error shares by their average cell correction rates. W weights differences in cell correction rates by their average error shares. The components add exactly to the observed gap and avoid privileging either group's rate schedule as the reference (Kitagawa, 1955). The calculation uses both groups' observed shares, not a pooled standardization distribution.

This is an accounting identity. Algebraic validity does not require causal exchangeability, but causal interpretation would. C is not an intervention that relocates errors, and W does not isolate perception, decision quality, or differential treatment. Broad cells can still contain different pitches, and both terms can reflect unmeasured context and measurement error.

The primary partition contains the five boundaries and retains every small/large estimated error. Each boundary is observed in both groups. The finer partition crosses boundary with outside-distance intervals (0.5,1], (1,2], (2,3], (3,6], and greater than 6 inches, two-strike status, and positive versus exhausted inventory. A detailed cell is retained only if **each extreme group** has at least ten errors from at least three games. No outcome-rate threshold is used.

The finer decomposition recomputes each group's shares and overall rate within its retained population. It neither extrapolates to discarded cells nor standardizes to a separate pooled target. Earlier equity analyses requiring support in all three profiles or using pooled weights are different estimands and are not substituted for this 23-cell comparison.

### 5.3 Clustered uncertainty and exploratory status

Uncertainty uses delta-method influence functions for the estimated cell shares and correction rates. Their joint covariance is retained, so the uncertainty in composition is not calculated by treating error shares as fixed. Influence contributions are aggregated by game, batter, and game-by-batter intersection. Each cluster variance uses its finite-cluster factor G/(G-1). For a reported scalar, the variance is the largest of the game-only, batter-only, and two-way game-plus-batter-minus-intersection variances, bounded below by zero. Pointwise 95% normal intervals use 1.96 standard errors.

This marginal variance envelope avoids relying on a smaller or negative two-way estimate. It is not a guarantee of coverage under every omitted dependence structure. Intervals condition on training cutoffs, geometry, selected common-support cells, and the already chosen research direction. They do not propagate all tracking, cutoff, support-selection, or research-selection uncertainty. Saved wider interval columns designed for two focal boundary comparisons are not treated as a simultaneous guarantee for decompositions or the entire sensitivity grid.

The final audit independently reconstructs both decompositions and their influence-based intervals. No new regression is fitted. All findings remain exploratory; a frozen historical split does not make a question selected after earlier analyses independently confirmed.

## 6. Results

### 6.1 Exposure and realized corrections

**Table 1. Exploration samples and correction denominators by recorded profile.**

| Profile | Classifiable calls | Estimated errors | Errors with inventory | Official corrections | Corrected / all errors | Corrected / supported errors |
|---|---:|---:|---:|---:|---:|---:|
| Small | 57,872 | 1,575 | 1,446 | 292 | 18.54% | 20.19% |
| Middle | 65,740 | 1,582 | 1,455 | 326 | 20.61% | 22.41% |
| Large | 68,758 | 1,661 | 1,560 | 368 | 22.16% | 23.59% |
| Total | 192,370 | 4,818 | 4,461 | 986 | 20.46% | 22.10% |

*Table 1 notes. The correction numerator is restricted to the estimated-error subset. All errors include exhausted inventory; supported errors have positive pre-pitch inventory but are not verified legal opportunities. Estimated adverse exposure per classifiable call is 2.72%, 2.41%, and 2.42% for small, middle, and large profiles. Source: saved equity group summaries and final count reconciliation.*

The small group faces more estimated adverse errors per classifiable call but receives a smaller share corrected. Exposure and correction therefore point to different parts of the process. The primary large-minus-small correction gap is +3.62 percentage points (95% CI +0.14 to +7.09). This aggregate association does not establish an underlying difference in hitter ability.

![Figure 1. Correction shares by recorded zone-height profile.](figures/01_correction_shares.png)

*Figure 1. Official corrections per estimated adverse error, with pointwise game/batter-clustered 95% intervals. Blue uses all estimated errors; orange conditions on positive inventory. Group labels refer to recorded vertical zone span. Different denominators do not estimate the effect of additional inventory. Values and intervals come from the saved equity tables.*

### 6.2 The errors faced by each profile

**Table 2. Boundary mix within each profile and pooled correction shares.**

| Boundary | Small errors; group share | Middle errors; group share | Large errors; group share | Pooled corrected / errors |
|---|---:|---:|---:|---:|
| Upper | 571; 36.3% | 361; 22.8% | 221; 13.3% | 190 / 1,153 = 16.48% |
| Lower | 265; 16.8% | 351; 22.2% | 547; 32.9% | 321 / 1,163 = 27.60% |
| Inside | 160; 10.2% | 160; 10.1% | 211; 12.7% | 92 / 531 = 17.33% |
| Outside | 486; 30.9% | 607; 38.4% | 564; 34.0% | 298 / 1,657 = 17.98% |
| Corner | 93; 5.9% | 103; 6.5% | 118; 7.1% | 85 / 314 = 27.07% |

*Table 2 notes. Group shares divide a boundary count by all estimated errors in that profile: 1,575, 1,582, and 1,661. Rounded shares need not sum to exactly 100%. Pooled rates use all profiles and include exhausted inventory. The decomposition uses group-specific rates rather than the pooled final column.*

The small group encounters upper errors much more often: 36.3% of its errors, versus 13.3% for the large group. The pattern reverses at the lower boundary, which accounts for 16.8% and 32.9%, respectively. Because lower errors receive a greater corrected share overall, these distributions create a plausible positive composition contribution. Within-boundary rates can still differ, and similar-looking or overlapping intervals do not establish equality.

![Figure 2. Boundary mix and within-boundary correction shares.](figures/02_boundary_mix.png)

*Figure 2. The upper panel describes where each profile's estimated errors occur; the lower panel shows official correction shares within boundaries with pointwise clustered 95% intervals. The two panels distinguish composition from category-specific rates. They do not imply identical pitches within a boundary or equal hitter behavior. Source: saved boundary composition and rate tables.*

Across profiles, lower-minus-upper correction is +11.12 points [7.24, 15.01]. Previously completed context-and-inventory adjustment gives +8.68 [4.86, 12.50], and an additive within-batter boundary comparison gives +9.52 [5.29, 13.74]. These existing diagnostics reinforce the published vertical association. They do not estimate a within-batter effect of the almost constant profile variable or identify why hitters challenge lower errors more often.

<!-- PAGEBREAK -->

### 6.3 Five-boundary and finer-cell accounting

**Table 3. Large-minus-small Kitagawa decompositions, with their own populations. Differences are percentage points; brackets are pointwise clustered 95% intervals.**

| Quantity | Five boundaries: full extreme-group population | 23 shared cells: retained population |
|---|---|---|
| Small corrections / errors | 292 / 1,575 = 18.54% | 249 / 1,392 = 17.89% |
| Large corrections / errors | 368 / 1,661 = 22.16% | 305 / 1,451 = 21.02% |
| Raw gap | +3.62 [0.14, 7.09] | +3.13 [-0.53, 6.79] |
| Composition C | +1.91 [0.90, 2.91] | +1.06 [-0.26, 2.38] |
| Within-location W | +1.71 [-1.93, 5.34] | +2.07 [-1.71, 5.85] |
| Errors retained | 3,236 / 3,236 | 2,843 / 3,236 (87.9%) |

*Table 3 notes. The five-boundary target includes all 1,575 small and 1,661 large errors. Detailed cells require ten errors and three games per extreme group. Each column uses its own group shares and rates. Unrounded components sum exactly within each column; rounded entries can differ by 0.01 point. Source: saved decomposition tables, independently reconciled in the final audit.*

For the full focal population, the composition estimate is +1.91 points [0.90, 2.91], and the within-boundary term is +1.71 [-1.93, 5.34]. Thus differences in boundary mix make a positive contribution to the observed five-boundary accounting. The remainder is uncertain and can contain substantial differences. Neither the identity nor its intervals establish that composition completely explains the gap.

Dividing 1.91 by the estimated 3.62-point raw gap gives approximately 53% as a point-estimate ratio. I do not use that ratio as a precise percentage explained: its denominator is uncertain and close enough to zero that such a ratio is unstable. The absolute component in percentage points is more informative.

![Figure 3. Full-population and retained-population decomposition components.](figures/03_gap_decomposition.png)

*Figure 3. Observed raw gaps and the symmetric composition and within-location components. Each color identifies a different target population. Components add to that target's own raw gap. The detailed composition interval includes zero. The figure uses saved point estimates and pointwise clustered intervals; it is not an intervention analysis.*

## 7. Robustness and common-support analysis

### 7.1 Why the finer result differs

The finer analysis retains 1,392/1,575 small errors (88.4%) and 1,451/1,661 large errors (87.4%). Its 23 cells include 21 positive-inventory cells and two exhausted-inventory cells; no greater-than-six-inch cell meets support. It excludes 393 of the original 3,236 extreme-group errors, including 43 small-group and 63 large-group corrections. Its raw gap is therefore +3.13 points rather than +3.62.

Within this retained population, C is +1.06 [-0.26, 2.38], and W is +2.07 [-1.71, 5.85]. Two changes separate these estimates from the coarse accounting. First, cells distinguish distance, count, and inventory, so broad within-boundary heterogeneity is redistributed between composition and rate components. Second, insufficiently supported errors are removed and the remaining group shares are renormalized. The 0.85-point reduction in C cannot be attributed solely to adjustment on one unchanged population.

The detailed estimate is less conclusive because its composition interval includes zero, the rate remainder is wide, and the result pertains only to retained cells. More detailed categories can improve measured comparability while leaving fewer observations per comparison and increasing uncertainty. Passing support thresholds does not balance every pitch characteristic or justify extrapolation to omitted errors. This study does not supply a counterfactual result for discarded cells.

### 7.2 Geometry sensitivity and reviewed-call agreement

The existing twelve-variant grid crosses radii of 9/(2π), 1.45, and 9.25/(2π) inches (approximately 1.4324, 1.4500, and 1.4722) with ambiguity buffers of 0, 0.25, 0.5, and 1 inch. These alternatives change the estimated-error definition and sample; no setting is selected for significance. Every component and support count is retained in the accompanying tables.

Five-boundary composition estimates range from +1.36 to +1.96 points. Their pointwise intervals remain positive, but the weakest lower endpoint is only +0.002 points. That narrow margin does not establish a strongly geometry-invariant result. Detailed composition estimates range from +0.89 to +1.95 points; five of twelve intervals include zero, and retained support ranges from 13 to 28 cells. Every detailed within-location interval includes zero. The finer geometric grid was a disclosed later audit of the existing design, not independent confirmation.

![Figure 4. Existing geometry sensitivities for the composition component.](figures/04_geometry_composition.png)

*Figure 4. Composition estimates and pointwise clustered 95% intervals for all twelve saved radius/buffer combinations, for both coarse and detailed accounting. The primary 1.45-inch radius and 0.5-inch buffer are marked with diamonds. Error populations and detailed-cell support change across rows; these are sensitivity results, not repeated estimates of one invariant population.*

The rounded reconstruction agrees with 8,241 of 8,245 reviewed pitches in the permitted cache. Exploration alone has 5,705 agreements among 5,707 reviews, with both disagreements within 0.003 inches of the boundary and neither beyond the main half-inch buffer. One training disagreement lies 0.767 inches outside. All disagreements remain in the audit without manual repair. Agreement on selectively reviewed pitches cannot establish the classification accuracy of unreviewed pitches, which form most of the denominator.

Existing bounded-link, within-batter, corner-reassignment, and tail-exclusion diagnostics also support the replicated vertical association. They do not independently validate the profile-gap decomposition. Linear adjustment models can produce out-of-range fitted probabilities, so their coefficients are supplementary association summaries rather than probability forecasts. The main Kitagawa accounting requires no such regression.

## 8. Practical baseball applications

### 8.1 Evaluating hitter ABS performance

A hitter's successful challenges divided by all challenges measures success among attempted reviews. Official corrections divided by estimated adverse errors instead describes the share of an estimated error environment that was corrected. The second measure recognizes missed corrections, but it also depends on error difficulty and availability. The observed small/large comparison illustrates why neither quantity alone is a pure measure of challenge skill.

For evaluation, an analyst can report attempts, corrections, estimated errors, inventory support, and boundary mix together. A low corrected share should prompt inspection of the denominator before being interpreted as poor recognition. This reporting recommendation follows directly from the demonstrated mixture accounting; it is not a validated individual-player rating system. Most players have few estimated errors: 532 of the 571 error-sample hitters have fewer than twenty. Uncertainty should remain visible rather than being hidden in a leaderboard.

### 8.2 Comparing realized correction rates and error exposure

Raw correction shares remain meaningful descriptions of realized protection. The large group actually has a higher corrected share in these games. A conditional or standardized comparison answers how rates differ under a specified set of comparable categories, which is a different question. Presenting both avoids treating a raw gap as ability while also avoiding adjustment that obscures the experience players actually had.

Boundary exposure is useful context in its own right. A scouting report could show that a hitter's estimated errors are concentrated above the zone, along with miss distance, count, and inventory. That describes the calls the hitter faced. It does not establish that umpires treated the player differently because of stature or that the player failed to see those pitches correctly. Similar raw totals can arise from different underlying exposure profiles.

### 8.3 More informative scouting metrics

One potential extension is to compare correction shares under an explicit common mix of supported error cells, while retaining each player's raw rate and support count. Such a metric would need a defensible target distribution, shrinkage for small player samples, representative classification validation, and testing on genuinely future data. The present study has not estimated or validated those player-level forecasts. The coarse and fine results show why the target and omitted opportunities would need to be reported alongside any adjusted score.

The boundary summaries may also help a coaching staff decide which types of pitches deserve review in a video audit. That is an information-gathering application, not evidence that boundary-specific training changes challenge decisions or improves performance. No training intervention, change in challenge policy, player-development outcome, or run/win improvement is evaluated here.

## 9. Limitations

The primary limitation is the estimated-error denominator. An official overturn is observed, but most pitches classified as errors were not reviewed. Tracking noise, zone-bound measurement, and the assumed radius can therefore affect error inclusion, boundary assignment, and correction shares together. The half-inch buffer and geometry grid make this issue visible; they cannot supply representative official ground truth. Measurement error correlated with recorded profile could bias both the mix and the within-location rates.

The same zone bounds help define profiles and classify pitches. Their stability and internal consistency are useful construction checks, not independent validation. Profiles largely identify different hitters with different pitch environments, opponents, receiving, information, and decisions. The analysis does not identify a causal effect of zone span or physical height, discrimination, or causal mediation through boundary exposure. Within-batter boundary contrasts do not solve the identification problem for an almost constant profile variable.

Common support is limited. Broad boundaries retain coverage but mix different opportunities; finer cells improve comparability on selected dimensions while excluding observations and leaving residual heterogeneity. W can include remaining composition, decision thresholds, team strategy, catcher presentation, measurement error, or other unobserved factors. Its interval spanning zero does not establish equal performance, and C's positive estimate does not isolate a manipulable causal channel.

Inventory support is not complete legal eligibility, and the all-error denominator includes exhaustion by design. Outage and position-player-pitching exceptions remain incompletely identified. Reviewed-call agreement and reconciliation to the local feed do not establish complete coverage of every MLB game or technical event. The paper describes its authorized imported population rather than claiming an independently audited full-season census.

Finally, the question and sensitivity analyses emerged from extensive exploration. Clustered intervals allow game and hitter dependence but omit some uncertainty from measurement, estimated thresholds, selected support, and the research search. They are pointwise, not simultaneous guarantees. These explored observations cannot provide independent confirmation of the newly selected final question. A future-season study would need definitions and analysis choices fixed before new outcomes were inspected, with a fresh audit of measurement comparability.

## 10. Conclusion

In the explored 2026 games, recorded zone profiles differ in the boundary mix of estimated adverse called strikes, and that mix contributes positively to the five-boundary accounting of their realized correction gap. The coarse composition estimate is +1.91 percentage points [0.90, 2.91], alongside an uncertain +1.71-point within-boundary term. A finer supported comparison retains 87.9% of extreme-group errors and gives a smaller, uncertain +1.06-point composition term [-0.26, 2.38]. The finer estimate qualifies the precision and scope of the coarse result; it is part of the answer rather than an inconvenient robustness check.

The contribution is a transparent empirical decomposition of a particular group-rate comparison, building on documented boundary asymmetry. Correction shares become more informative when reported with estimated-error exposure, boundary mix, inventory support, and uncertainty. The study does not validate causal explanations, challenge-skill rankings, or player-development benefits.

## References

Kitagawa, Evelyn M. 1955. [Components of a Difference Between Two Rates](https://doi.org/10.1080/01621459.1955.10501299). *Journal of the American Statistical Association* 50(272): 1168-1194. Publisher metadata and pagination verified; the original full text was not accessible during this audit.

Lee, Kichang, Gyeongmin Han, Sungmin Lee, and JeongGil Ko. 2026. [When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review](https://arxiv.org/abs/2609.25525). arXiv preprint 2609.25525, version 1, September 22.

Major League Baseball. 2026. [Everything you need to know about the new ABS Challenge System](https://www.mlb.com/news/abs-challenge-system-mlb-2026). Official introduction and rules explanation, April 13. Accessed November 29, 2026.

Major League Baseball. n.d.-a. [ABS Metrics Documentation](https://baseballsavant.mlb.com/abs-metrics-documentation). Baseball Savant. Accessed November 29, 2026.

Major League Baseball. n.d.-b. [Statcast Search CSV Documentation](https://baseballsavant.mlb.com/csv-docs). Baseball Savant. Accessed November 29, 2026.

Merry, Christopher. 2026a. [The Challenge Threshold: What Makes a Hitter Ask ABS?](https://www.pascalinitiative.com/insights/the-challenge-threshold/). Pascal Institute. With [ABS Challenge-Decision Methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/). Public research article and methods appendix. Accessed November 29, 2026.

Merry, Christopher. 2026b. [One in Five: Inside the ABS Recognition Gap](https://www.pascalinitiative.com/insights/one-in-five-inside-the-abs-recognition-gap/). Pascal Institute, September 11. Public research article. Accessed November 29, 2026.

Pathak, Poshak. 2026. [Spending a Scarce Option Under Perceptual Noise: Optimal Challenge Policy for Major League Baseball's Automated Ball-Strike System](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf). Public preprint, October. Available through alphaXiv; no conventional arXiv identifier or journal publication is asserted.

Pipping-Gamón, Jonathan, Zach Sissman, Lila Dodson, and Abraham J. Wyner. 2026. [Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System](https://arxiv.org/abs/2610.39452). arXiv preprint 2610.39452, version 1, October 29.

## Reproducibility statement

The versioned submission package includes the complete Markdown and PDF paper, final figure images and vector files, statistical tables, bibliography, an instructor summary, requirements review, and final verification report. Saved analyses are preserved. The final scientific check independently reproduces geometry, counts, profile construction, both decomposition identities and clustered intervals, and the fixed geometry-grid accounting from the authorized cache. It performs no new model fits or hypothesis searches and does not access the database or protected-game records. Reproduction commands, source fingerprints, the distinction between original analyses and final verification, and the limits of assignment compliance are documented in `reproducibility.md` and `requirements_and_readiness.md`.
