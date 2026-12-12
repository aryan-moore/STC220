# Preliminary results

**A raw zone-height contrast is visible, but it becomes small and uncertain after opportunity adjustment.** These are exploratory associations, not verified error rates on unchallenged pitches or evidence of discrimination.

Main geometry uses radius 1.45 inches and excludes the ±0.5-inch uncertainty band. Results use 1,339 exploration games only. Groups were defined in the 603 training games.

| Zone group | Classifiable calls | Adverse errors | Corrections | Adverse exposure (95% CI) | Realized correction (95% CI) | Inventory-supported correction (95% CI) |
| --- | --- | --- | --- | --- | --- | --- |
| Small | 57,872 | 1,575 | 292 | 2.72% [2.57, 2.87] | 18.54% [16.29, 20.79] | 20.19% [17.72, 22.67] |
| Middle | 65,740 | 1,582 | 326 | 2.41% [2.27, 2.55] | 20.61% [17.99, 23.23] | 22.41% [19.57, 25.24] |
| Large | 68,758 | 1,661 | 368 | 2.42% [2.27, 2.57] | 22.16% [19.51, 24.80] | 23.59% [20.78, 26.40] |

## Exposure differs from correction

Small-zone hitters have an estimated adverse error on 2.72% of classifiable called pitches; large-zone hitters have 2.42%. The raw Large-minus-Small contrast is -0.31 pp [-0.51, -0.11]. Among initial strikes, rather than all called pitches, that contrast is -0.54 pp [-1.17, +0.09]. Denominator choice therefore changes the question and its precision. The additive exposure model gives -0.21 pp [-0.38, -0.04], but has poor probability-range behavior and must not be read as a calibrated risk model. The bounded-link outside-call diagnostic gives -0.35 pp [-0.58, -0.11] for conditional miscalling, with a different denominator.

![Estimated adverse exposure](figures/01_error_exposure.png)

## Most estimated adverse errors remain uncorrected

Across groups, 986/4,818 (20.46%) estimated adverse errors are officially overturned. There are 3,475 errors without a challenge despite inventory support, and 357 errors with no inventory. Within the inventory-supported denominator, 986/4,461 (22.10%) are corrected. The apparent attempt/success identity is specific to these confidently outside estimated errors; it does **not** imply all batter challenges succeed or that every true error is challenged.

Small-zone hitters receive 292 corrections out of 1,575 estimated adverse errors, compared with 368/1,661 for large-zone hitters. The raw realized-correction contrast is +3.62 pp [+0.14, +7.09]. For inventory-supported errors alone it is +3.40 pp [-0.34, +7.13]. The no-inventory share is 8.19% for Small versus 6.08% for Large: a -2.11 pp [-4.03, -0.19] difference. Availability explains part of the denominator contrast but is not the only composition difference.

![Correction decomposition](figures/02_error_decomposition.png)

![Realized and inventory-supported correction](figures/03_realized_protection.png)

## Adjusted correction differences are smaller

| Comparison | Estimate, 95% CI |
| --- | --- |
| Raw | +3.62 pp [+0.14, +7.09] |
| Context adjustment | +0.82 pp [-2.75, +4.39] |
| Context + pitcher fixed effects | +1.14 pp [-2.52, +4.80] |
| Shared opportunity cells | +1.71 pp [-2.05, +5.46] |
| Weak-ridge logistic diagnostic | +0.81 pp [-2.74, +4.36] |

The context-adjusted realized contrast is about +0.8 pp, roughly one additional correction per 122 estimated adverse errors if interpreted descriptively. Its interval includes both a modest disadvantage and a several-point advantage. Pitcher fixed effects and the bounded-link check produce similar uncertainty. Conditioning additionally on inventory gives +0.56 pp [-2.96, +4.08]; the inventory-supported challenge contrast is +0.16 pp [-3.64, +3.96]. These are conditional associations among estimated errors, not a causal mediation analysis.

For the same 4,188-error common-support population, the unweighted correction contrast is +2.83 pp [-0.83, +6.48]; after equalizing coarse opportunity composition it is +1.71 pp [-2.05, +5.46]. This within-population change supports a composition explanation, without proving that all differences are explained. Shared-cell and full-sample models target different populations.

The continuous context-adjusted height association is -0.48 pp per inch [-2.81, +1.85]; with pitcher effects it is -0.13 pp per inch [-2.43, +2.18]. The raw tertile pattern is not evidence of a stable monotonic dose-response relationship.

![Adjusted differences](figures/05_adjusted_differences.png)

## Boundary, pitch-family and handedness diagnostics

| Nearest boundary | Small corrected/errors | Middle corrected/errors | Large corrected/errors |
| --- | --- | --- | --- |
| Upper | 93/571 (16.3%) | 60/361 (16.6%) | 37/221 (16.7%) |
| Lower | 73/265 (27.5%) | 101/351 (28.8%) | 147/547 (26.9%) |
| Inside | 23/160 (14.4%) | 25/160 (15.6%) | 44/211 (20.9%) |
| Outside | 85/486 (17.5%) | 113/607 (18.6%) | 100/564 (17.7%) |
| Corner | 18/93 (19.4%) | 27/103 (26.2%) | 40/118 (33.9%) |

![Boundary-specific patterns](figures/04_boundary_patterns.png)

Boundary differences can reflect which calls become estimated errors, the distance of those misses, and the count at which they occur. Corners are separate; inside/outside use the batter's perspective. [Pitch-family tables](pitch_family_rates.csv) and [opportunity composition](opportunity_composition.csv) retain every supported diagnostic; no subgroup was selected by significance. Horizontal and vertical geography are not interchangeable height treatments.

A concrete composition difference is visible: upper-edge errors account for 571/1,575 (36.3%) of Small-zone errors but 221/1,661 (13.3%) of Large-zone errors. Lower-edge errors account for 16.8% versus 32.9%. Both groups correct a larger share of lower-edge than upper-edge errors. This helps explain why a raw correction contrast can appear without a large difference when comparing similar opportunities.

The raw realized-correction gap remains a description of the benefits these groups actually received. Adjusting for boundary and game context deliberately holds possible pathways fixed, including pathways through which geometry might affect error composition. The adjusted contrast therefore does not erase the raw difference or estimate the total causal effect of geometry. It asks whether a residual association remains among observationally similar estimated errors.

The raw L-minus-R realized-correction contrast is +0.97 pp [-1.94, +3.87]. Its context-adjusted counterpart (including zone height) is +0.26 pp [-2.72, +3.23]. These hand comparisons refer to hand used on a pitch, not a permanent binary classification of switch hitters.

## Geometry and value sensitivity

Across all 12 fixed buffer/radius variants, context-adjusted Large-minus-Small correction estimates range from **-0.07 to +1.53 pp**. Every interval includes zero. This is robustness of the conclusion that a substantial residual disparity is not established; it is not proof of equality. [Descriptive sensitivity grid](geometry_sensitivity_contrasts.csv) and [adjusted grid](geometry_adjusted_sensitivities.csv) include every variant, not only favorable results.

Raw training-run-stake correction fractions are 24.85%, 27.22% and 32.81% for Small, Middle and Large. The weighted Large-minus-Small contrast is +7.96 pp [+2.55, +13.38]; using signed untruncated stakes gives +7.93 pp [+2.46, +13.39]. This larger raw contrast can arise from high-value counts and opportunity mix. It is a descriptive secondary result, not an adjusted fairness claim, validated welfare effect or causal estimate of runs saved. Training-ruler uncertainty is not propagated.

## What this does and does not establish

The data show raw group differences in error exposure and realized corrections. They do not establish a persistent zone-height difference in challenge behavior after the planned adjustments. Approximate 80%-power detectable Large-minus-Small correction differences are 5.1 pp for the main adjusted comparison and 5.4 pp for shared cells. A 1–2 pp residual difference is not estimated precisely enough to exclude. Multiple exploratory comparisons, unobserved batter traits and missing legal-eligibility flags further limit interpretation.
