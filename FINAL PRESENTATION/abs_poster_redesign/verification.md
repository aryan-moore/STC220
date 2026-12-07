# Scientific and design verification

This is a visual redesign of `FINAL PRESENTATION/poster/poster_print.pdf`, informed by the completed final robustness audit. All original posters, numerical outputs, data and the 483 protected games remain unchanged. No new inference or raw-data query was performed.

## Figure sources and contracts

| Figure | Evidence and exact interpretation |
| --- | --- |
| **1. Shared challenge bank** | MLB ABS rules and the existing poster: regulation starts with two challenges, a failed review consumes one, an overturn preserves the bank, and batting and defense share the bank. The two circles are an explanatory state diagram, not observed counts or a sample visualization. |
| **2. Three outcomes** | `abs_inventory_paper/tables/unified_outcomes.csv`, method `overlap_geometry`, rows `request_difference`, `success_difference`, `yield_difference`, separately for Batter/Defense. Displays all six primary differences, one minus two. Requests/corrections use opportunities, selected success uses requests. Each panel retains its own units and x-scale. Navy circles identify batting; red diamonds identify defense, with direct role labels. Source estimates and CI endpoints are copied without recomputation. |
| **3. Event retention** | `abs_poster_final/tables/retention_totals.csv`, Defense. Opportunities: 114,908/129,786 = 88.5365%; requests: 797/3,103 = 25.6848%; corrections: 198/1,799 = 11.0061%. Each bar has its own displayed denominator and uses the same 0–100% scale. Percentages are descriptive cohort facts. No sampling CI is invented for the observed counts. |
| **4. Fixed-fit bridge** | `abs_poster_final/tables/bridge_results.csv`, Defense, `yield_difference`: full_overlap −5.40987 [−6.78471, −4.03503]; full_fit_matched_target −0.43982 [−1.07222, +0.19258]; matched_refit_overlap −0.63230 [−1.18221, −0.08239]; strict_cell_weighting −0.68819 [−1.24330, −0.13308], corrections per 1,000. The first restriction holds the original fitted propensity function fixed, then renormalizes its weights in the restricted sample. The latter two rows show the already completed refit and cell-weight diagnostic path. These are different targets, not a causal decomposition. |
| **Paired bridge annotation** | `abs_methods_extension/results/selection_bridge_changes.csv`, Defense, overlap_full → fixed_fit_selected: +4.97005 [3.66203, 6.27808]. Independently agrees with the original F5 row in the final sensitivity table. This is a paired fit-aware analytic working interval, not a bootstrap and not subtraction of separate CI endpoints. |
| **5. Count composition** | `abs_poster_final/tables/profile_summary.csv`, Defense, dimension `count_label`. At 0–0: 482 of all 1,799 corrections = 26.7927%; 181 of the 198 retained corrections = 91.4141%. The two segments show 0–0 versus other counts and sum to 100%. Counts are official overturns. This describes selection of events, not a newly estimated change in behavior. |
| **6. Nine-rule sensitivity** | `FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv`, all nine Defense rows in the frozen protocol order. Each mark is a same-fit restricted contrast with its saved pointwise 95% working interval. Gray band and dashed line are the original full-overlap interval and point. All original and alternative rules are displayed, with no significance-based selection. The caption gives the full opportunity and event retention ranges. |

All plotting numbers are saved in `results/chart_data.json`; the original tables are preserved in `sources/`. The separately supplied figures use the same drawing functions as the poster.

## Primary numerical checks

| Outcome, one minus two | Batting | Defense |
| --- | --- | --- |
| Requests / 1,000 opportunities | −15.8658 [−20.2189, −11.5127] | −14.4843 [−16.5612, −12.4075] |
| Selected success, percentage points | +2.2720 [−2.0833, +6.6272] | +9.4146 [+5.3663, +13.4630] |
| Corrections / 1,000 opportunities | −6.1045 [−8.8507, −3.3583] | −5.4099 [−6.7847, −4.0350] |

Displayed annotations round to two decimals. This table is for verification, not a replacement statistical specification. Automated checks compare the exact saved values and copied sources. Source cohort: 188,289 tracked adverse-call opportunities, 58,503 batting and 129,786 defense, from 1,339 explored games in 2026 regulation, restricted to banks one/two. The data contain 5,707 requests and 3,093 official corrections. The poster shows the opportunity totals and the relevant defensive event denominators.

## Rule definitions

Reference F5 is coarsened shared-cell support, not one-to-one pitch matching. Cells share exact inning, balls-strikes/stance, signed reconstructed-margin bin and score band. Require at least five opportunities and three distinct games in each bank.

Fine margin cutpoints, inches: −3, −1, −0.5, 0, 0.5, 1, 3, with infinite outer endpoints. Score bands: below −2, −2 through +2, above +2. The frozen protocol's right-closed bin conventions remain unchanged.

- F3/F10 change the minimum opportunity count to 3/10.
- M3/M5/M10 use cutpoints −3, −1, 0, 1, 3 and their named minimum counts.
- I5 groups innings into 1–3, 4–6 and 7–9.
- S5 pools score bands.
- IM5 combines medium margin bins and inning bands, with minimum 5.
- Every rule preserves exact count/stance and requires three distinct games per bank.

Across the nine defensive rules, opportunity retention spans 82.0805–96.7315%; correction retention spans 1.8344–46.8038%. Restricted contrasts span −2.7510 to +0.0174 per 1,000. The direction of attenuation persists within this grid; the exact 11% retention and approximately zero restricted contrast are specification-dependent. The nine reuses of this cohort are not independent validation.

## Interpretation safeguards

These are exploratory observed-data associations. Prior failed reviews help determine bank one, so scarcity, feedback, confidence and game history are not identified separately. Overlap weighting describes a covariate-overlap target, not the full unweighted league population. The fitted propensity is a ridge working model with approximate measured balance.

Yield = request frequency × selected success is compatible because the original estimator uses the same opportunity weights for requests and corrections, and defines success as weighted corrections / weighted requests. The poster does not treat separately standardized incompatible means as an identity.

The saved 95% intervals use the original clustered working procedure and t(29). They are pointwise and conditional on support/preprocessing. They do not incorporate historical research selection, support-rule discovery, all preprocessing variation or ridge bias. No full-pipeline bootstrap or protected-data confirmation is claimed. A restricted interval crossing zero is explicitly not evidence of equivalence.

Reconstructed eligibility and pitch geometry use proxies. Unreviewed calls are not labeled as observed umpire errors. No optimal challenge policy, run-value estimate, causal player adaptation or new statistical method is claimed. Existing literature already covers conservation and success/value tradeoffs. The contribution shown here is event coverage and its effect on the target represented by an association.

## Design decisions and review

The course schedule specifies **40 wide × 30 tall**, matching both existing ABS PDFs. The title is preserved. The actual original plot data, rather than screenshots, drive the new artwork. The reading order is down column 1, down column 2, down column 3. Figure sequence: shared bank, primary associations, retention, bridge, count composition, sensitivity.

The palette follows the supplied navy, off-white, slate, red and charcoal direction. Direct role labels and different marker shapes accompany color. Interval marks are thicker and chart labels larger than the original. No decorative imagery, dashboard cards, logos, photographs or rasterized text is used. A strike-zone illustration is intentionally omitted: the principal finding concerns selection and event coverage, and a new umpire-error heatmap could imply unreviewed ground truth the study does not observe.

The first render was reviewed as a complete poster and in column close-ups. Revisions clarified the opportunity definitions and starting challenge bank, made the common game minimum explicit, and moved references away from the bottom print edge. The final render is checked for text intersections, clipping, font embedding, chart bounds, units, denominators and unchanged source hashes. PDF and SVG share the same measured text and geometry. SVG text remains editable. Native PowerPoint/Illustrator rendering is not claimed.

## References reviewed

Research: [Lee et al. (2026), §6.3.3](https://arxiv.org/html/2609.25525v1); [Pipping-Gamón et al. (2026), §5.2](https://arxiv.org/html/2610.39452); [MLB ABS metrics documentation](https://baseballsavant.mlb.com/abs-metrics-documentation); [Li, Morgan & Zaslavsky, propensity weighting](https://arxiv.org/abs/1404.1785), published JASA 2018, [DOI](https://doi.org/10.1080/01621459.2016.1260466).

Design: [Princeton poster guidance](https://libguides.princeton.edu/posters), [CMU sports poster archive](https://www.stat.cmu.edu/cmsac/poster2020/), [SABR 53 posters](https://sabr.org/convention/sabr53-posters), [MIT Sloan competition](https://www.sloansportsconference.com/research-paper-competition). These informed hierarchy, clear baseball questions and reproducibility; they do not certify the poster or establish novelty. The design is original and does not copy a reference layout.
