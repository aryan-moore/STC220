# Critical audit of Phase 2

November 17, 2026. This is a review of saved methods, code, tables, figures, and prior verification. It is not a refit, an alternative-specification search, or a confirmatory analysis. The original estimates remain unchanged.

## 1. Principal finding: mathematically defined, substantively qualified

For role r and phase p, let Δ(r,p) be the standardized predicted probability of challenging while leading by m minus that while trailing by m. Within each role, the same empirical target holds actors, count, base/out state, pitch characteristics, inventory, and top/bottom identity fixed. Margins m = 1, 2, 3 receive equal total weights. Early averages innings 1–3; late averages top 7–9 and bottom 7–8.

The reported triple contrast is

**Ψ = [Δ(defense, late) − Δ(defense, early)] − [Δ(batter, late) − Δ(batter, early)].**

| Saved M1 quantity | Estimate, pp | Pointwise 95% CI, pp |
|---|---:|---:|
| Batting late-minus-early change in lead/trail gap | −1.24 | −2.19 to −0.29 |
| Defense late-minus-early change in lead/trail gap | +1.08 | +0.72 to +1.44 |
| Difference between those changes | **+2.32** | **+1.29 to +3.35** |

The early lead/trail gaps are approximately −0.13 pp batting and −0.18 defense; late gaps are −1.38 and +0.90. Ψ is not a 2.32-point increase for either role, a difference in overturn success, a relative percentage increase, or wins gained. “Triple” describes a risk-scale difference of differences of differences, not a standalone logistic coefficient. Nonlinear risk contrasts and log-odds coefficient tests need not agree.

Sources: [matched score results](../score_role_phase2/tables/matched_score_results.csv), [formal coefficient interactions](../score_role_phase2/tables/formal_coefficient_interactions.csv), and [analysis code](../score_role_phase2/scripts/analysis.py).

## 2. Material defect: early target contains structurally impossible states

Static review of `analysis.py`, `scenario()` and `endpoints()` (approximately lines 99–125), establishes the following:

1. The target retains half-inning identity but is reassigned each inning of a phase and both signs of the own-score margin.
2. Every early top-half prediction averages innings 1, 2, and 3 with weight 1/3 each.
3. In the top of the first, the home team has not batted and its score must be zero. An away batting side cannot trail; a home fielding side cannot lead.
4. The code nevertheless assigns those score states when predicting the matched opposite signs. These are logically impossible game states, not simply rare observed combinations.

Consequently, one sign in the top-first matched comparison is unsupported for the inning-one third of each early top-half component. This does **not** mean one third of the complete contrast is unsupported: total target mass by half and role is not quantified here. The bottom-nine guard is correct but incomplete. Restricting late innings to 7–8 leaves the top-first problem intact. Matching score magnitudes, requiring common actors, or changing the covariance estimator cannot repair structural impossibility.

The saved Ψ remains the value of the implemented prediction functional. It should be described as an exploratory model-extrapolated contrast, rather than an audited supported empirical comparison. No corrected value, corrected significance, or direction of bias can be inferred without defining and estimating a different target. No such estimation was done. Prior arithmetic verification did not test this top-first condition; passing numerical checks is insufficient support validation.

## 3. Empirical target and other support concerns

Fitting uses 58,620 batting and 130,100 fielding opportunities in 1,339 exploration games. The matched target contains 29,942 and 67,034 opportunities at nonzero margins 1–3. It is not all MLB called pitches, tied situations, inventory-exhausted decisions, or the observed naturally occurring late-game population. Equal margin weights are a designed estimand, not the league's score distribution.

Reassigning phase retains the same counts, bases, inventory, players, and geometry. This removes observed composition differences for this question but can create poorly represented player-by-score-by-phase states. The four-cell actor screen of at least five opportunities retains 260 batters and 90 receivers; it addresses broad actor availability, not all joint contexts or feasible game histories. There is no demonstrated joint common support simply because every actor appears in all four coarse cells.

The role targets are separate. Batters challenge original strikes; fielders challenge original balls. Their geometry, information, participants, and distributions differ. Ψ compares two standardized role-specific functionals, not the same interchangeable population under two roles. It does not identify the causal effect of being a hitter rather than a catcher.

## 4. Exact score magnitude and progression

The primary estimate is specific to equally weighted one-, two-, and three-run leads/trails. Saved magnitude-specific results should accompany any report; they are not evidence of invariance across the score distribution. There is no basis for extrapolating to ties, blowouts, or extras. The models contain categorical magnitude terms and lead-by-magnitude interactions, but do not estimate an unrestricted magnitude × phase × role surface. Magnitude-specific contrasts therefore also inherit the specified functional form.

The exact-magnitude contrasts are standardizations of the same fitted M1 model over each magnitude's target, not independent refits or replications. Their shared early support defect also persists. Similar signs alone do not show magnitude-invariant behavior.

| Saved M1 target | Ψ, pp [pointwise 95% CI] |
|---|---|
| Exactly ±1 run | +2.21 [+1.09, +3.33] |
| Exactly ±2 runs | +1.95 [+0.90, +3.01] |
| Exactly ±3 runs | +2.80 [+1.69, +3.91] |
| Four-cell common actors | +2.31 [+1.29, +3.33] |

Source: [exact-magnitude results](../score_role_phase2/tables/matched_magnitude_sensitivity.csv) and [common-actor results](../score_role_phase2/tables/common_actor_target.csv). These are previously saved values, not additional analyses conducted for this audit.

Early/middle/late bins are modeling choices; individual inning adjustment does not prove a smooth behavioral transition. Top-nine and bottom-nine game opportunities differ structurally. The M1 late-7–8 contrast of +2.18 pp [+1.19, +3.17] addresses one late boundary but retains the unsupported early target.

The M2 state-consistent estimate is +2.65 pp [+1.62, +3.67], M3 close-fit +2.82 [+1.67, +3.96], and M4 buffer/stronger-shrinkage +2.01 [+0.99, +3.02]. These saved checks show stability of related implemented functionals; they do not fix a common target defect. M4 changes both population and penalty and cannot isolate either change's effect. Selected exact team/player deletions are sensitivity diagnostics, not independent replications. No new checks were run for this audit.

## 5. Actor definition and uncertainty

Defense uses the **receiving catcher's ID** as its eligible actor label. A fielding challenge may be a pitcher/catcher decision; these records do not isolate the person initiating it or their private information. Regularized actor and pitcher intercepts (L2 penalties 1, or 5 in M4) are not unrestricted conditional fixed effects. A within-role association remains susceptible to player, team, umpire, and context confounding.

The covariance combines game and numeric actor clusters, subtracting their intersection. Shared IDs allow cross-role covariance for people who bat and catch. Three-way game/actor/pitcher inclusion–exclusion gives Ψ an interval of approximately +1.23 to +3.41 pp. This is a useful dependence sensitivity, but does not address unsupported targets, regularization bias, team dependence across games, omitted umpire dependence, or research-direction selection. The intervals condition on historical rulers, feature choices, and penalties; they are exploratory, not post-selection-adjusted confirmatory coverage.

The prior influence scan approximated deletion effects for all eligible teams/actors. Only selected extreme teams TEX/STL and actor 671056 received exact refit/retarget checks. “Robust to every team/player deletion” would overstate that evidence.

## 6. Independent historical win ruler: useful chronology, incomplete validation

The coarse historical model trains on 2021–24 and validates on 2025, before 2026 exploration. It uses 18 half-inning intercepts and nonnegative half-inning slopes for score and batting-signed RE288, with score clipped at ±10. It omits team strength and lineup. Historical game retention requires reaching inning nine and a non-tied recorded final score; reconstructed score maxima are outcomes, not a schedule-completeness audit. Shortened games and seven-inning doubleheaders are excluded.

Validation covers 702,460 regulation pitch states from 2,425 retained games: Brier 0.1558, log loss 0.4644, mean prediction 52.00%, observed 52.99%. Broad calibration is informative but repeated states within games are dependent, and aggregate calibration does not ensure phase/role/score-specific accuracy. Optimizer success was recorded; this audit does not claim nonconvergence.

The relevant stake is the difference between modeled win probabilities after a ball versus a strike. **Calibration of levels does not establish calibration of these local hypothetical differences.** Run-state shrinkage, transitions at walks/strikeouts, third outs, and a fixed extra-inning continuation probability introduce approximation. Simultaneous runner movement and dropped-third-strike exceptions are not fully represented. Negative estimated win stakes were clipped to zero for 277/58,620 batting and 2,157/130,100 fielding opportunities. These rates and the two clipped run-stake states should remain visible diagnostics.

The ruler is neither conventional leverage index nor the full expected value of making a challenge. It excludes private success confidence and the future opportunity cost of inventory. Summed official overturn stakes are modeled correction value, not actual wins caused or net policy gain.

Sources: [historical methods](../score_role_phase2/scripts/historical.py), [WP calibration](../score_role_phase2/tables/historical_wp_calibration.csv), [quality diagnostics](../score_role_phase2/tables/opportunity_value_quality.csv).

## 7. Independence of training data is not exogeneity of the predictor

Historical training prevents the ruler from learning from the same 2026 outcomes. However, pre-win probability and reversal stake still mechanically depend on assigned score and inning, as well as count and bases/outs. Their systematic variation can account for a role pattern descriptively without separating a psychological score effect from rational stakes.

State-consistent prediction recomputes those values after assigning score and inning. This is coherent as a modeled scenario, subject to support, but includes the deterministic value pathway. Persistence of Ψ after adding values does not establish behavior beyond rationality, private information, or inventory opportunity costs. Conversely, attenuation of a coefficient is not a causal decomposition.

## 8. Unsupported fixed-value comparisons

The M2 held-value contrast is −0.42 pp [−2.83, +2.00]. It changes score/inning while retaining values calculated for another state. The saved support warning reports a mean absolute pre-win-probability discrepancy of about 31 pp, with about 63.4% exceeding 10 pp, averaged across the assigned role/phase/sign scenarios. Those are scenario inconsistencies, not descriptive percentages of actual observed pitches.

That result cannot show “win stakes fully explain the interaction,” “there is no remaining score effect,” or “holding leverage constant removes irrationality.” It also cannot be treated as a manipulable baseball comparison. The M2 joint log-odds score-term p-value of 0.323 concerns a different conditional parameter from the risk-scale state-consistent Ψ. Neither independently identifies a behavioral channel. Do not multiply standardized request differences by average win stakes and call the result attainable wins.

Source: [held-value warning](../score_role_phase2/tables/value_held_support_warning.json), [value-target sensitivity](../score_role_phase2/tables/value_target_sensitivity.csv).

## 9. Late success composition: chronology helps, sparse training limits attribution

This analysis is not the same sample or estimand as Ψ. Official success is observed only on actual challenges. Models trained on **204 batting and 261 fielding pre-May training-partition challenges** evaluate 1,459/1,704 May–September exploration challenges in innings 1–3 or 7–9. Chronology is clean, but seasonal transport and small training samples matter. There are no official labels for pitches that were never reviewed.

| Role | Observed late − early success, pp | Full predicted composition, pp | Residual, pp [95% CI] |
|---|---:|---:|---:|
| Batting | −7.62 | −8.47 | +0.85 [−1.78, +3.48] |
| Defense | −17.91 | −14.80 | −3.11 [−5.98, −0.25] |

The fielding residual is not zero on the saved pointwise interval. A claim that measured composition explains the entire late decline would misreport this result. A residual may be unmeasured selection, miscalibration, misspecification, or other omitted information; it does not identify perception deterioration.

For each role, 15 nonempty subset ridge models combine four blocks: location, inventory, count, and game state (including derived historical values and pitch attributes). Shapley averaging allocates changes in the predicted early/late gap across **refitted model inclusions**. This is not distribution replacement within a single fixed model, an intervention on one factor, or a uniquely identified percentage explanation. Blocks are correlated and partly mechanically related; grouping, ridge penalty 5, sparse support, and training composition affect attribution. The 30 subset fits implement a predefined allocation, rather than 30 alternative research specifications, but their multiplicity still makes separate component interpretations fragile.

The full working model has 46 parameters per role against 204 or 261 training challenges. Ridge stabilization makes fitting possible; it does not create information about sparse boundary/count/inventory combinations. A small aggregate residual or low Brier score should not be mistaken for reliable attribution across those combinations.

The largest fielding component is location, −17.46 pp [−21.41, −13.51]. The batting location component is −5.12 [−10.53, +0.30], and inventory is −2.63 [−6.67, +1.41]. Strong channel-specific batting conclusions are unsupported. Order averaging removes order dependence of the chosen allocation rule; it does not remove model or identification assumptions.

Mean predicted success versus observed is 47.19% versus 49.21% batting and 58.66% versus 57.57% defense. Brier scores near 0.040 are conditional on selected challenges with highly informative geometry. They do not validate early/late, inventory-specific, or unchallenged-call calibration. Existing influence intervals propagate fit and empirical-target variation conditional on the fixed ruler and penalties; they do not encompass every calibration, grouping, imputation, or measurement choice.

Sources: [success decomposition](../score_role_phase2/tables/success_decomposition.csv), [calibration](../score_role_phase2/tables/decomposition_calibration.csv), [implementation](../score_role_phase2/scripts/decomposition.py).

## 10. Data construction and overall interpretation

Original calls and sequential inventories were audited previously; eligibility remains a proxy where outages and position-player flags are unavailable. Tracking geometry is an estimate for unreviewed calls. Full-season feed completeness is not established. No database or pitch cache was opened in this review, and none of those limitations was resolved by new data.

**Supported:** the saved models produce a positive exploratory role difference in standardized score/progression associations; observed selected success declines late; measured selected-pitch composition accounts for much of that decline under the working success model.

**Unsupported:** a causal score effect; loss aversion; irrationality; optimal or inferior challenge strategy; a perception mechanism; a claim that independent stakes remove score/inning confounding; a claim that the current Ψ has full legal/common support; or a confirmatory discovery from already explored observations.

The independent win ruler is a useful measurement contribution, and the two descriptive analyses can motivate a future supported study. They do not currently justify the final paper's main strategic claim. A future legal-state target would define a new estimand; changing early innings, support rules, or actor eligibility cannot be called confirmation of the original +2.32 pp.
