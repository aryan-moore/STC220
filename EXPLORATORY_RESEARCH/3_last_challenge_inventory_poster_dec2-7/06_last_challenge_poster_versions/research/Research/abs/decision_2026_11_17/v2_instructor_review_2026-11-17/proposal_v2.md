# Boundary Mix and Apparent ABS Correction Gaps Across Strike-Zone Profiles

Aryan Moore | STC 220 Independent Research Proposal | November 17, 2026

## 1. Research question, contribution, and design

**Question.** In the explored 2026 games, how much of the large-minus-small recorded ABS zone-height-profile difference in official corrections per estimated adverse called-strike error is associated with error-location composition, and what remains in the finer shared-cell comparison?

**Exploratory hypothesis.** The composition component is positive because the groups face different mixes of estimated errors across boundaries with different correction shares. I do not assume that within-cell differences are zero. This hypothesis follows exploration and is not presented as prospectively specified.

**Contribution.** Prior research already establishes lower-versus-upper challenge asymmetry. My contribution is a descriptive accounting of an apparent group correction gap: I separate differences in error-location composition from differences in correction rates within location categories, then show the support and uncertainty limits of a finer comparison. This is a modest empirical extension of existing ABS research using established Kitagawa decomposition. It does not identify a causal height effect, fairness, or perceptual ability.

**Data and outcome.** Existing analyses cover 1,339 exploration games. Among 202,937 tracked ordinary called pitches, 192,370 lie beyond the half-inch ambiguity band; 4,818 are estimated adverse errors, with 986 official batter corrections. An error is an original called strike more than 0.5 inches outside the modeled rounded strike region, using a 17-inch rectangle and 1.45-inch ball radius. Unreviewed classifications are estimates, not official ABS labels. The main denominator includes 357 errors after challenge exhaustion; a separate rate conditions on positive inventory.

**Stable recorded profiles.** Zone height is the recorded span 12*(sz_top-sz_bot), in inches. Fixed cutoffs near 18.799 and 19.294 inches come from equal-batter quantiles of median span among 633 training batters. All training batters and 649 of 651 exploration batters have constant bounds. The exceptional cutoff-crossing records contribute no estimated errors to the small/large comparison. These are stable recorded zone profiles, not independently authenticated physical-height measurements.

**Method.** For each group, the correction share is the sum of its error shares at each boundary times the corresponding correction rates. The symmetric Kitagawa identity divides the raw large-minus-small gap into share differences weighted by average rates and rate differences weighted by average shares. The terms add exactly. The five boundaries are upper, lower, inside, outside, and corner. No causal exchangeability claim is required for this accounting identity.

<!-- PAGEBREAK -->

## 2. Evidence, limitations, and completion plan

**Preliminary evidence.** Correction shares are 18.54%, 20.61%, and 22.16% for small, middle, and large profiles. Small profiles face 36.3% upper-boundary errors and 16.8% lower-boundary errors, compared with 13.3% and 32.9% for large profiles. The focal decomposition compares the extreme groups; the middle group supplies descriptive context.

| Quantity, pp [pointwise 95% CI] | Five boundaries: full focal population | 23 shared cells: retained population |
|---|---|---|
| Raw large-minus-small gap | +3.62 [0.14, 7.09] | +3.13 [-0.53, 6.79] |
| Composition component | +1.91 [0.90, 2.91] | +1.06 [-0.26, 2.38] |
| Within-cell component | +1.71 [-1.93, 5.34] | +2.07 [-1.71, 5.85] |

The finer cells cross boundary, distance, two-strike status, and inventory, requiring ten errors and three games in each extreme group. They retain 2,843 of 3,236 extreme-group errors (87.9%). The two columns concern different populations; their difference is not the isolated effect of adjustment. The detailed composition interval includes zero and will be reported without qualification by significance.

**Uncertainty and limitations.** Existing intervals allow game/batter dependence and uncertainty in cell shares and rates, conditional on geometry, cutoffs, and selected support. They are exploratory pointwise intervals. The existing geometry grid does not establish a precise, invariant composition fraction. The main unresolved weakness is the tracking-derived error denominator for unreviewed pitches: agreement on reviewed calls is selective validation. Groups also share zone geometry with error classification, and finer cells do not remove every contextual difference. Neither a positive composition term nor an uncertain remainder establishes a causal explanation or equivalence.

**Paper and completion.** A complete draft presents the baseball motivation, verified literature, construction audit, group counts, both decompositions side by side, uncertainty, and interpretation. Three unchanged figures show group correction shares, boundary mix, and gap components. Counts and identities reconcile exactly. Remaining work is instructor feedback on originality and scope, followed by normal writing and formatting revisions; no additional model search is needed for review.

**Future confirmation.** A separate future-season protocol would freeze geometry, groups, denominators, decomposition, support, and inference before new outcomes are accessed. All components and support loss would be reported. The 483 reserved games remain unused for this direction, and no confirmatory claim is made from explored observations.

**Selected references.** [Kitagawa (1955)](https://doi.org/10.1080/01621459.1955.10501299), JASA 50(272):1168-1194; [Merry (2026), with methods](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/); [MLB CSV definitions](https://baseballsavant.mlb.com/csv-docs). Full references and policy-study comparisons appear in the accompanying paper.
