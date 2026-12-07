# Phase 2 numerical results

**The score × progression × role interaction is supported as an exploratory association.** At matched score magnitudes, the early-to-late change in the leading–trailing gap is negative for hitters and positive for defense. Their joint difference is **+2.32 [+1.29, +3.35] percentage points**, exploratory p=1.04e-05. This survives fixed score, geometry and cluster checks. It does not establish irrationality or a causal score effect.

**The practical contribution is narrower than a behavioral mechanism.** Historical call-reversal win stakes change in the same qualitative directions, while run stakes at identical counts/base/out states do not. The data support a manageable descriptive extension about game-state-dependent allocation and selection, without showing that any proposed strategy gains wins. The [recommendation](recommendation.md) is to modify the question and proceed only with that bounded scope.

## 1. Formal role interaction

The models use 58,620 hitter and 130,100 fielding opportunities in 1,339 exploration games. Standardization uses 29,942 and 67,034 non-tied opportunities at margins 1–3, with equal weights for magnitudes and common within-role context. Late comparisons avoid impossible leading-home bottom-ninth states. These are different estimands from the original unbalanced whole-season averages.

| contrast | Batter | Defense |
| --- | --- | --- |
| early_trailing | 3.65 [3.16, 4.13] | 1.69 [1.46, 1.92] |
| early_leading | 3.51 [3.01, 4.01] | 1.51 [1.30, 1.73] |
| middle_trailing | 4.51 [4.03, 4.99] | 2.20 [1.92, 2.48] |
| middle_leading | 4.17 [3.69, 4.66] | 2.73 [2.47, 2.99] |
| late_trailing | 6.95 [6.25, 7.66] | 2.97 [2.61, 3.34] |
| late_leading | 5.58 [4.93, 6.22] | 3.87 [3.55, 4.19] |

| role | contrast | Estimate, pp [95% CI] | Exploratory p |
| --- | --- | --- | --- |
| Batter | early_lead_minus_trail | -0.13 [-0.69, +0.43] | 0.642 |
| Batter | middle_lead_minus_trail | -0.34 [-0.93, +0.26] | 0.265 |
| Batter | late_lead_minus_trail | -1.38 [-2.17, -0.58] | 0.000683 |
| Batter | late_minus_early_score_gap | -1.24 [-2.19, -0.29] | 0.0103 |
| Defense | early_lead_minus_trail | -0.18 [-0.42, +0.07] | 0.16 |
| Defense | middle_lead_minus_trail | +0.53 [+0.20, +0.86] | 0.00148 |
| Defense | late_lead_minus_trail | +0.90 [+0.54, +1.27] | 1.29e-06 |
| Defense | late_minus_early_score_gap | +1.08 [+0.72, +1.44] | 5.16e-09 |

The primary Ψ contrast is `(defense late−early score gap) − (hitter late−early score gap)`. Its game/actor interval is +2.32 [+1.29, +3.35] pp; using three-way game/actor/pitcher clustering gives [+1.23, +3.41] pp. This calculation includes shared-game and shared-person cross-role covariance. It does not infer interaction by comparing separate significance labels.

![Adjusted probabilities and score gaps](figures/01_adjusted_role_interaction.png)

The late leading-minus-trailing differences are about **13.8 fewer hitter requests and 9.0 more fielding requests per 1,000 opportunities**. Relative to the trailing standardized rates, those are about 20% fewer hitter and 30% more fielding requests. The difference between role-specific early-to-late changes is 23.2 per 1,000 [12.9,33.5]. These are moderate differences in request allocation within the defined close-score target. Their effect on net team value remains unidentified. They should not be scaled into extra wins by multiplying by average stakes.

Joint coefficient tests of role differences in the middle/late score terms provide a separate, log-odds-scale check:

| model | estimate | degrees_of_freedom | p_exploratory |
| --- | --- | --- | --- |
| M1_context | 20.982 | 2.0 | 2.78e-05 |
| M2_value | 2.262 | 2.0 | 0.323 |

The M2 coefficient test concerns residual terms at fixed value covariates and is not the same estimand as state-consistent risk contrasts. All tests are exploratory; no candidate-selection or phase-refinement adjustment creates independent confirmation.

## 2. Robustness and common support

| model | Triple difference, pp [95% CI] | Three-way 95% CI, pp |
| --- | --- | --- |
| M1_context | +2.32 [+1.29, +3.35] | [+1.23, +3.41] |
| M1_context_late7_8 | +2.18 [+1.19, +3.17] | [+1.13, +3.22] |
| M2_value | +2.65 [+1.62, +3.67] | [+1.58, +3.71] |
| M2_value_values_held | -0.42 [-2.83, +2.00] | [-3.04, +2.20] |
| M3_close_fit | +2.82 [+1.67, +3.96] | [+1.66, +3.97] |
| M4_buffer_shrink | +2.01 [+0.99, +3.02] | [+0.98, +3.04] |

M1/M2 use the same fitting population. M3 restricts fitting to ties and margins within three runs. M4 excludes missing/half-inch-buffer geometry and increases player shrinkage, changing both fit and target. Its direction is retained, with a smaller point estimate. The 7–8-only contrast shows that the interaction is not solely a ninth-inning endpoint artifact.

![Fixed specification sensitivity](figures/02_interaction_robustness.png)

Each absolute magnitude is also compared with its exact opposite sign:

| model | role | Estimate, pp [95% CI] |
| --- | --- | --- |
| M1_magnitude_1 | Batter | -1.22 [-2.26, -0.17] |
| M1_magnitude_1 | Defense | +0.99 [+0.59, +1.40] |
| M1_magnitude_1 | Defense_minus_Batter | +2.21 [+1.09, +3.33] |
| M1_magnitude_2 | Batter | -1.09 [-2.06, -0.13] |
| M1_magnitude_2 | Defense | +0.86 [+0.49, +1.24] |
| M1_magnitude_2 | Defense_minus_Batter | +1.95 [+0.90, +3.01] |
| M1_magnitude_3 | Batter | -1.42 [-2.42, -0.42] |
| M1_magnitude_3 | Defense | +1.38 [+0.96, +1.80] |
| M1_magnitude_3 | Defense_minus_Batter | +2.80 [+1.69, +3.91] |

There are 453 hitters and 95 receivers with at least one opportunity in every early/late×leading/trailing cell; 260 and 90 have at least five. The five-per-cell common-actor target gives a triple contrast of **+2.31 [+1.29, +3.33] pp**. This checks stable actor support without claiming an unpenalized within-person experiment.

All 30 teams and all eligible actor clusters receive an influence-deletion diagnostic. Exact refits remove the two extreme teams and the most influential eligible actor:

| deleted_type | deleted_cluster | Estimate, pp [95% CI] |
| --- | --- | --- |
| own_team | TEX | +2.09 [+1.05, +3.13] |
| own_team | STL | +2.54 [+1.50, +3.58] |
| actor_id | 671056 | +2.43 [+1.41, +3.45] |

Those refits retain the pattern. The full scan is an approximation and is labeled as such; it is not 30 exact team refits. Actor 671056 is treated by stable ID, without a name-based join. No result is dropped for being unfavorable.

## 3. Is the difference strategically meaningful?

A 54-parameter historical win model is fitted on 2021–24 and checked on 2025, independently of 2026 challenge behavior. In 2025 its Brier score is 0.1558 and log loss 0.4644; average predicted home-win probability is 52.00% versus 52.99% observed in the retained pitch-state population. Calibration is useful but imperfect, and does not validate every hypothetical call reversal.

Two of 288 historical run-stake states are negative before truncation. Negative modeled win stakes occur on 277/58,620 hitter opportunities(0.47%) and 2,157/130,100 fielding opportunities(1.66%) in exploration; those values are set to zero and retained in the quality audit. They reflect imperfections in the run/half-inning transition ruler. The resulting value alignment is a model-dependent diagnostic, not an official win-value label.

![Historical calibration and player support](figures/06_validation_and_support.png)

The table compares the **potential win-probability change if a call were reversed**, holding counts/base/out/pitch composition fixed. It excludes overturn probability and the future value of inventory.

| role | phase | status | Call-reversal win stake (pp) | Run stake |
| --- | --- | --- | --- | --- |
| Batter | 0 | Trailing | 1.188 | 0.1215 |
| Batter | 0 | Leading | 0.988 | 0.1215 |
| Batter | 2 | Trailing | 1.709 | 0.1215 |
| Batter | 2 | Leading | 1.011 | 0.1215 |
| Defense | 0 | Trailing | 1.256 | 0.1566 |
| Defense | 0 | Leading | 1.578 | 0.1566 |
| Defense | 2 | Trailing | 1.243 | 0.1566 |
| Defense | 2 | Leading | 2.31 | 0.1566 |

Run stakes are constant across assigned score and phase by construction at the common target. In late states, hitter reversal stakes are about 1.71 win-probability points when trailing versus 1.01 when leading. Defensive stakes are 2.31 when leading versus 1.24 when trailing. This independently derived direction agrees with the observed request asymmetry. It is consistent with a strategic-value interpretation; it is not proof that players perceive or optimize those values.

![Independent win-value alignment](figures/03_independent_value_alignment.png)

Adding value controls and recomputing them consistently with assigned game states gives a triple contrast of +2.65 pp [+1.62, +3.67], compared with +2.32 pp initially. That persistence includes the value pathway and is not evidence of irrational behavior unexplained by value. Holding value covariates fixed instead gives −0.42 pp [−2.83, +2.00], a wide residual interval crossing zero. Paired changes relative to M1 are:

| comparison | Estimate, pp [95% CI] |
| --- | --- |
| M2_value_minus_M1 | +0.32 [+0.12, +0.53] |
| M2_values_held_minus_M1 | -2.74 [-4.86, -0.61] |

**Do not interpret the apparent attenuation as a causal explanation.** Score and phase help determine win value, so fixed-value score/phase assignments can contradict the value model. Across the designated assignments, mean absolute pre-win-probability discrepancy is 31.0 points; 63.4% differ by more than 10 points. There is no independently identified “score effect holding strategic value unchanged” here. The residual is also too imprecise to rule out substantial behavior differences.

Reference high/low-stake and competitive-WP targets show:

| model | role | Estimate, pp [95% CI] |
| --- | --- | --- |
| target_high_value | Batter | -2.18 [-3.93, -0.42] |
| target_high_value | Defense | +1.20 [+0.77, +1.62] |
| target_high_value | Defense_minus_Batter | +3.37 [+1.55, +5.20] |
| target_low_value | Batter | -0.91 [-1.59, -0.24] |
| target_low_value | Defense | +1.06 [+0.71, +1.41] |
| target_low_value | Defense_minus_Batter | +1.98 [+1.21, +2.75] |
| target_competitive_WP | Batter | -1.26 [-2.21, -0.30] |
| target_competitive_WP | Defense | +1.13 [+0.75, +1.50] |
| target_competitive_WP | Defense_minus_Batter | +2.38 [+1.34, +3.43] |

The pattern appears in both high- and low-stake targets, so it is not restricted to the high group. Separate intervals do not prove an interaction between value strata. Actual competitive/decided-state frequencies and corrected-win accounting are in [observed_strategic_states.csv](tables/observed_strategic_states.csv); those raw comparisons remain composition-confounded. The stake is not conventional leverage index, and no net policy-value improvement is estimated.

Fixed-inventory targets show that the role/progression pattern is not eliminated by assigning the same available inventory:

| model | role | Estimate, pp [95% CI] |
| --- | --- | --- |
| M1_fixed_inventory_1 | Batter | -0.94 [-1.76, -0.12] |
| M1_fixed_inventory_1 | Defense | +0.77 [+0.48, +1.05] |
| M1_fixed_inventory_1 | Defense_minus_Batter | +1.71 [+0.83, +2.58] |
| M1_fixed_inventory_2 | Batter | -1.39 [-2.43, -0.35] |
| M1_fixed_inventory_2 | Defense | +1.22 [+0.79, +1.65] |
| M1_fixed_inventory_2 | Defense_minus_Batter | +2.61 [+1.46, +3.76] |

Inventory remains endogenous to earlier calls and decisions. The models cannot tell whether retaining an extra challenge was worth more than a particular forgone correction. Position-player/outage exclusions remain incomplete, especially in extreme score states. The close-score fit is reassuring but does not independently verify every pitch's legality.

## 4. #62: a coherent selection extension, with limits

Late request selection changes in the same score/role directions. For pitches estimated 0.5–3 inches **unfavorable** to the challenging side, raw hitter request rates rise 3.67%→6.08% when leading and 3.32%→7.80% when trailing. Fielding rates rise 2.15%→8.19% when leading and 3.20%→4.98% when trailing. These are all-opportunity denominators, not a histogram of chosen challenges. They are unadjusted and use an estimated geometric classification.

Among actual fielding requests, the leading-side estimated-unfavorable share rises 20.3%→41.3%, and success falls 68.8%→47.0%. The trailing fielding share rises 26.7%→36.7%, with success 63.2%→54.2%. Hitters also select less favorable locations late, particularly when trailing. Full phase/status/inventory and pitch-composition tables are retained.

The same M1 model is standardized within all three designated near-boundary strata:

| model | role | Estimate, pp [95% CI] |
| --- | --- | --- |
| geometry_unfavorable_near | Batter | -1.64 [-2.83, -0.45] |
| geometry_unfavorable_near | Defense | +2.67 [+1.76, +3.59] |
| geometry_unfavorable_near | Defense_minus_Batter | +4.31 [+2.77, +5.86] |
| geometry_tracking_buffer | Batter | -3.13 [-5.53, -0.73] |
| geometry_tracking_buffer | Defense | +7.84 [+5.20, +10.48] |
| geometry_tracking_buffer | Defense_minus_Batter | +10.97 [+7.36, +14.59] |
| geometry_favorable_near | Batter | -4.22 [-7.94, -0.50] |
| geometry_favorable_near | Defense | +11.00 [+6.90, +15.10] |
| geometry_favorable_near | Defense_minus_Batter | +15.22 [+9.60, +20.84] |

![Score progression by geometry stratum](figures/04_geometry_selection.png)

Effects are present on both favorable and unfavorable estimated opportunities and are larger in probability points on favorable strata, which have different baseline rates. Thus the result is not simply “teams start making bad challenges.” A late change in selection can lower success while also increasing capture of genuine estimated mistakes. Official outcomes are observed only for actual requests; no geometric stratum establishes players' private certainty or perception.

## 5. Decomposition of the success-rate decline

To avoid using future training outcomes in a prospective nuisance predictor, this new calculation trains success models only on pre-May training requests (204 hitter,261 defense) and evaluates May–September early/late exploration requests (1,459 and 1,704). Its sample differs from the original full-season rates. Observed success falls 53.83%→46.21% for hitters and 67.08%→49.17% for defense.

| role | component | Late − early success, pp [95% CI] |
| --- | --- | --- |
| Batter | Observed late-minus-early success | -7.62 [-12.79, -2.45] |
| Batter | All measured composition | -8.47 [-13.32, -3.61] |
| Batter | Residual association / model error | +0.85 [-1.78, +3.48] |
| Batter | location | -5.12 [-10.53, +0.30] |
| Batter | inventory | -2.63 [-6.67, +1.41] |
| Batter | count | +0.97 [-0.29, +2.23] |
| Batter | game_state | -1.69 [-3.09, -0.30] |
| Defense | Observed late-minus-early success | -17.91 [-22.44, -13.39] |
| Defense | All measured composition | -14.80 [-19.28, -10.32] |
| Defense | Residual association / model error | -3.11 [-5.98, -0.25] |
| Defense | location | -17.46 [-21.41, -13.51] |
| Defense | inventory | +2.13 [-1.17, +5.43] |
| Defense | count | +0.01 [-0.70, +0.73] |
| Defense | game_state | +0.52 [-1.19, +2.23] |

The four model-based Shapley components sum to “All measured composition.” Adding residual association/model error reproduces the observed decline. Location contributes the clearest negative component on defense; hitter components are noisier and inventory/location overlap affects allocation. Order-specific component ranges, in percentage points, are:

| role | component | min | max |
| --- | --- | --- | --- |
| Batter | count | 0.43 | 1.8 |
| Batter | game_state | -3.28 | -0.39 |
| Batter | inventory | -4.15 | -1.89 |
| Batter | location | -7.95 | -3.16 |
| Defense | count | -0.22 | 0.32 |
| Defense | game_state | -0.5 | 1.37 |
| Defense | inventory | 1.02 | 3.09 |
| Defense | location | -19.22 | -15.94 |

![Descriptive success decomposition](figures/05_success_composition.png)

The full composition term is −8.47 pp for hitters against a −7.62-pp observed gap, leaving +0.85 pp [−1.78, +3.48]. For defense it is −14.80 pp against −17.91 observed, leaving −3.11 pp [−5.98, −0.25]. The remaining defensive decline is not forced to zero and should not be hidden. It can reflect working-model calibration error, shrinkage, unmeasured selection or measurement problems; it does not establish deteriorating perception. Percentage “explained” shares would obscure offsetting components and model dependence.

#7 and #62 therefore fit one descriptive question: **how score and progression alter which available calls receive requests, and how that selection changes apparent accuracy.** The decline in conditional success is a consequence of the chosen request population in this accounting, not a demonstrated cause of score-dependent behavior. Neither direction of causation is identified.

## 6. Findings we can defend

1. There is an exploratory joint score×progression×role association at matched magnitudes, robust to the designated checks.
2. Late differences of roughly 9–14 requests per 1,000 opportunities are material to usage, while net run/win benefits remain unmeasured.
3. Independent historical win stakes align with the role asymmetry; run stakes alone cannot supply that score/phase distinction at a fixed count/base/out target.
4. Changing measured selection accounts for much of the raw success decline under a declared model, with uncertainty and a remaining defensive residual.
5. Existing work already models roles, score, inning, inventory and selection. Our contribution is a bounded formal contrast, common-support/value audit and coherent accounting extension—not discovery of loss aversion or a new optimal strategy.

See [literature_gap.md](literature_gap.md), [methods.md](methods.md) and [recommendation.md](recommendation.md). Every test is exploratory. All 483 reserved games remain untouched.
