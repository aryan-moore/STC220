# Feasibility: fielding-team ABS inventory and swings

**Question:** Do hitters take more borderline pitches when the FIELDING team has zero rather than one ABS challenge remaining? A negative swing difference supports the predicted direction. This is distinct from batting-team inventory.

## Samples and overlap first

Only the frozen **1,339 exploration games** were queried. No reserved-game pitch records, outcomes, or inventories were read; no full-season pitch-audit file was opened. The 483 reserved IDs were used only as an exclusion check. The existing training model was scored from its saved coefficients and spline knots, without refitting.

All swing opportunities (delivered swings or ordinary called takes; excludes automatic calls, HBP, pitchouts, and ambiguous challenge/swing records):

| fielding_inventory | pitches | games | hitters | pitchers |
| --- | --- | --- | --- | --- |
| 2 | 255,978 | 1,339 | 648 | 769 |
| 1 | 104,605 | 1,189 | 636 | 746 |
| 0 | 27,842 | 550 | 576 | 513 |

Borderline opportunities, defined by frozen initial-human-call strike probability **20–80%**:

| fielding_inventory | pitches | games | hitters | pitchers |
| --- | --- | --- | --- | --- |
| 2 | 37,070 | 1,339 | 637 | 760 |
| 1 | 14,739 | 1,145 | 605 | 728 |
| 0 | 3,916 | 501 | 525 | 486 |

Zero versus one, on common exact inning × ball-strike count × BATTING inventory × location-score-quintile cells (≥5 pitches and ≥3 games in each defensive state):

| fielding_inventory | available | retained | percent_retained | games | hitters | pitchers | weighted_effective_pitches | cells |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 14,739 | 9,192 | 62.37 | 1,111 | 595 | 708 | 9,011.15 | 274 |
| 0 | 3,916 | 3,205 | 81.84 | 500 | 520 | 472 | 2,649.67 | 274 |

| identifier_type | observed | both_states | at_least_5_pitches_per_state | at_least_10_pitches_per_state | supported_identity |
| --- | --- | --- | --- | --- | --- |
| game_pk | 1,169 | 477 | 247 | 85 | 247 |
| batter | 615 | 515 | 331 | 159 | 321 |
| pitcher | 753 | 461 | 299 | 142 | 169 |

Identity overlap is pooled over contexts; it does not guarantee the same hitter/pitcher faces both inventories in the same inning/count/location. For games, the supported column requires ≥5 pitches per state in that game; for people it also requires ≥3 distinct games per state. Separate within-hitter and within-pitcher checks iteratively require identity and context support. Their final sample status:

| model | pitches | zero | one | games | identities | status | support_iterations |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Expanded controls | 12,396 | 3,205 | 9,191 | 1,162 | — | estimated | — |
| Within hitter | 7,899 | 2,425 | 5,474 | 1,135 | 273.00 | estimated | 4.00 |
| Within pitcher | 2,947 | 1,198 | 1,749 | 799 | 109.00 | estimated | 5.00 |

## Adjusted associations and precision

All effects below are **zero minus one FIELDING challenge**, in percentage points. Cell standardization controls inning, count, batting inventory, and the frozen location-score bin. Expanded weighted cell-fixed-effect adjustment adds continuous location score, horizontal/normalized vertical location and quadratic terms, handedness, pitch family/speed, score difference, outs, runner count, and linear day of season. Separate player checks add hitter OR pitcher identity, never sparse identity interactions.

| model | estimate | ci_low | ci_high | games | detectable_effect_80pct_pp |
| --- | --- | --- | --- | --- | --- |
| Cell-standardized | -0.49 | -2.47 | 1.49 | 1,162 | 2.83 |
| Expanded controls | -0.52 | -2.57 | 1.52 | 1,162 | 2.92 |
| Within hitter | 0.57 | -1.70 | 2.83 | 1,135 | 3.23 |
| Within pitcher | -1.77 | -5.33 | 1.79 | 799 | 5.08 |

The expanded estimate is **-0.52 pp (95% CI -2.57, +1.52)**, versus **-0.49 pp (95% CI -2.47, +1.49)** with cell standardization alone. The within-hitter and within-pitcher point estimates differ in direction, on different supported samples; this leaves composition/heterogeneity unresolved rather than proving confounding. Approximate 80%-power detectable magnitude is **2.92 pp**; the 95% half-width is **2.04 pp**. These are normal-approximation planning calculations using current exploration-game clustered precision, not calculations on reserved outcomes. Intervals condition on the frozen model, support, and target weights; player dependence across games and model/specification uncertainty are not fully covered.

![Proposal figure](../../figures/defensive_inventory/proposal_figure.png)

## One prespecified specificity analysis

Clear-inside pitches require model probability ≥95% AND reconstructed boundary distance ≤−2 inches; clear-outside pitches require probability ≤5% AND distance ≥+2 inches. Shared inning/count/batting-inventory contexts must have ≥5 pitches from ≥3 games in **all six** region-by-defensive-state groups. Region-specific location terms and the same essential covariates are used. This target population differs from the primary borderline sample.

| term | estimate | ci_low | ci_high | games |
| --- | --- | --- | --- | --- |
| zero_Borderline | -0.57 | -2.53 | 1.40 | 1,197 |
| zero_Inside | -0.25 | -1.42 | 0.93 | 1,197 |
| zero_Outside | -0.89 | -1.91 | 0.13 | 1,197 |

The single prespecified specificity contrast—borderline difference minus the equally weighted mean of inside/outside differences—is **+0.00 pp (95% CI -2.12, +2.12)**. It preserves covariance within games. The contrast is close to zero, with an interval wide enough to permit a roughly 2-point region-specific response. Thus it supplies little current evidence that the association is concentrated at the boundary, and it does not rule out such concentration. A generally negative difference on all pitch regions would not specifically corroborate the borderline-taking mechanism. This check does not make inventory exogenous.

## Sensitivity and baseball meaning

[All boundary sensitivities](boundary_sensitivity.csv) cover 10–90%/30–70% uncertainty, ±1/2/3-inch geometric bands, regulation-radius endpoints, and support thresholds 3/5/10. They were specified before effects and all are reported; each has its own supported population. The radius-adjusted geometry is an approximation to ABS, with rounded corners, rather than treating the rectangle as the ball-center decision boundary.

![Sensitivity](../../figures/defensive_inventory/boundary_sensitivity.png)

The planning yardstick is **2 pp**, or two changed swing/take decisions per 100 borderline opportunities. This is potentially interpretable baseball behavior, not an established run/win value: taking a pitch can help or hurt depending on its location and count. The expanded interval includes a negative 2-point association. Whether any change improves hitting outcomes requires a separate analysis.

## Recommendation and limits

**Do not adopt this directional mechanism as the main STC 220 hypothesis with the current sample. The data support an exploratory association study, but the 2-point precision target, within-player interpretation, and specificity evidence are not strong enough to make it the clearest main project. This is a project-selection decision, not evidence that the effect is zero.**

The choice is based on support, precision, sensitivity and interpretability, not the smallest p-value (none is calculated). Inventory exhaustion is endogenous to prior calls, player challenge skill and game flow. Umpire IDs and verified position-player-pitching/temporary challenge-eligibility flags are unavailable. Remaining inventory is therefore not identical to legal challenge availability. Pitcher/hitter selection, game-level umpiring and unmeasured pitch quality remain potential confounders. Conditioning on pitch location/type describes hitter response to pitches offered, not the total system effect. The [official ABS rules](https://baseballsavant.mlb.com/abs) explain the challenge mechanism, while [Statcast definitions](https://baseballsavant.mlb.com/csv-docs) describe the 2026 mid-plate locations and ABS zone bounds.

Freeze a single supported specification before any future confirmation; do not unlock the reserved set during this feasibility work. Those games were included in earlier aggregate summaries, so any future confirmation must acknowledge that history. Raw data and prior analysis artifacts remain unchanged.
