# Methods and full exploratory results

## Sample sizes and overlap first

All analyses use internally reconciled 2026 regular-season ABS games, delivered pitches, and innings 1–9. The original audit is unchanged. Counts below use **exploration games only**, before common-support restrictions. Feedback observations are challenge **anchors**, each with three pre- and three post-pitches; they are not independent pitches. Feedback group 1 means overturned/successful and 0 means confirmed/unsuccessful. Swing/Calls groups are batting-team pre-pitch inventory.

| definition | group | observations | games | batters | pitchers | catchers |
| --- | --- | --- | --- | --- | --- | --- |
| uncertainty_20_80 | 2 | 37,158 | 1,338 | 637.00 | 760 | 110 |
| uncertainty_20_80 | 1 | 14,683 | 1,142 | 608.00 | 712 | 107 |
| uncertainty_20_80 | 0 | 3,884 | 513 | 519.00 | 504 | 93 |
| 3_before_3_after_Batter | 0 | 660 | 538 | — | 379 | 93 |
| 3_before_3_after_Batter | 1 | 764 | 593 | — | 396 | 95 |
| 3_before_3_after_Defense | 0 | 806 | 654 | — | 426 | 99 |
| 3_before_3_after_Defense | 1 | 949 | 681 | — | 444 | 97 |
| ordinary_takes | 2 | 134,936 | 1,339 | 646.00 | 769 | 110 |
| ordinary_takes | 1 | 53,658 | 1,172 | 627.00 | 729 | 107 |
| ordinary_takes | 0 | 14,343 | 537 | 561.00 | 525 | 97 |

Common support requires at least 5 pitches from 3 games **in every state** within exact inning × pre-pitch balls × strikes × training-location-score quintile. Feedback compares success/failure separately for batter and defensive challenges, requiring 3 anchors from 2 games in each group within exact **anchor** inning/count. These thresholds depend on sample support, not outcomes.

| direction | comparison | group | common_cells | available_cells | retained_observations | retained_games | retained_percent |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Swing | uncertainty_20_80 | 2 | 176 | 324 | 19,579 | 1,275 | 52.69 |
| Swing | uncertainty_20_80 | 1 | 176 | 324 | 12,136 | 1,128 | 82.65 |
| Swing | uncertainty_20_80 | 0 | 176 | 324 | 3,719 | 513 | 95.75 |
| Calls | ordinary_takes | 2 | 248 | 540 | 92,899 | 1,326 | 68.85 |
| Calls | ordinary_takes | 1 | 248 | 540 | 48,963 | 1,171 | 91.25 |
| Calls | ordinary_takes | 0 | 248 | 540 | 13,967 | 537 | 97.38 |
| Feedback | 3_before_3_after_Batter | 0 | 78 | 106 | 594 | 492 | 90.00 |
| Feedback | 3_before_3_after_Batter | 1 | 78 | 106 | 679 | 540 | 88.87 |
| Feedback | 3_before_3_after_Defense | 0 | 85 | 108 | 724 | 595 | 89.83 |
| Feedback | 3_before_3_after_Defense | 1 | 85 | 108 | 886 | 648 | 93.36 |

The full [sample table](comparison_sample_sizes.csv) includes all sensitivity definitions and window sizes. [Identifier overlap](identifier_overlap.csv) records games, hitters, pitchers, and catchers represented in all relevant states/outcomes; identity overlap alone does not balance player quality. [Common-cell files](comparison_common_support.csv) quantify the loss of support. Every sensitivity estimate uses its own stated support and target population, so shifts can reflect sample composition as well as the definition.

## Game separation and analysis design

| split | training_role | games |
| --- | --- | --- |
| exploration | not_applicable | 1,339 |
| reserved_confirmation | not_applicable | 483 |
| training | calibration | 123 |
| training | fit | 480 |

Games are assigned once by SHA-256 of a fixed salt and game ID, within calendar month: approximately 25% training, 55% exploration, 20% reserved. Training games are further separated into fitting and calibration games. [game_split.csv](game_split.csv) is frozen and verified on reruns. **After assignment, the pipeline does not query reserved-game outcomes or use them in fits, comparisons, or figures.** Earlier Phase 1–2 descriptions and initial aggregate source sanity checks did use the whole season; this reservation is therefore a prospective separation for the next analysis, not a claim that these games have never informed any prior description. A new-season replication would provide a cleaner independent confirmation.

The plan and thresholds were saved before effects were computed in [analysis_design.json](analysis_design.json). No p-values are calculated and no direction is selected by interval exclusion of zero. Intervals below are descriptive 95% game-clustered intervals, conditional on the frozen training model, training baselines, target cell weights, and selected common support. They do not include uncertainty from choosing questions or definitions and are not confirmatory intervals.

## Boundary and call measurement

The [official ABS geometry](https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf) is a 17-inch rectangle at mid-plate; a ball touching it counts as a strike. We compute a signed Euclidean distance to that rectangle and subtract a **modeled** 1.45-inch ball radius, retaining rounded corners. Radius sensitivities use 9/(2π) and 9.25/(2π) inches from the [regulation circumference range](https://mktg.mlbstatic.com/mlb/official-information/2026-official-baseball-rules.pdf). This is a public-data approximation, not an official ruling for unchallenged pitches. On training-game challenged takes only:

| radius_inches | challenged_pitches | games | agreement | disagreements | disagreements_within_half_inch |
| --- | --- | --- | --- | --- | --- |
| 1.43 | 2,538 | 595 | 0.99 | 15 | 14 |
| 1.45 | 2,538 | 595 | 1.00 | 2 | 1 |
| 1.47 | 2,538 | 595 | 0.99 | 15 | 14 |

An initial-call logistic model is trained only on fitting-game ordinary takes, using a five-degree-of-freedom spline of boundary distance, boundary sector, batter side, and sector-specific linear distance slopes (15 parameters; no challenge state or player IDs). It uses 72,599 takes from 480 games and is checked on 18,527 takes from 123 different games (Brier score 0.046). See [calibration](location_model_calibration.csv), [coefficients](location_model.json), and training geometry disagreements. Pooled model calibration cannot guarantee correct expectations for each catcher, umpire, pitch type, or game.

For challenged takes, `original_call` supplies the initial human call and `final_call` supplies the reviewed call. For ordinary unchallenged takes these agree with the observed description. One source challenge is labeled as a swing; any such exploration/training record is flagged and excluded. HBP and pitchouts are excluded from swing opportunities; automatic calls were already excluded. Catcher-ID discrepancy pitches are excluded from the call comparison and as feedback anchors. A final call on an **unchallenged** pitch remains a human call, not an ABS truth label. This separation follows [MLB's framing/challenge convention](https://baseballsavant.mlb.com/abs-metrics-documentation).

## 1. Hitter swing behavior

The central region is where the **training-game human-call model** predicts a 20–80% chance of a strike on a take. Sensitivities use 10–90% and 30–70%, plus geometric distances within ±0.5, ±1, ±2, and ±3 inches and the radius endpoints. No band was chosen because it produced a larger difference. The empirical region reflects uncertainty for **takes** and is transferred to all swing opportunities by location; it is not an estimate of what a particular swung-at pitch would certainly have been called.

Rates are standardized to the pooled common-cell distribution of inning, count, and location-score quintile. Contrasts against two remaining challenges, in **percentage points**:

| comparison | estimate | ci_low | ci_high | games | cells |
| --- | --- | --- | --- | --- | --- |
| 1 minus 2 | 0.01 | -1.12 | 1.14 | 1,339 | 176 |
| 0 minus 2 | -1.34 | -3.32 | 0.65 | 1,339 | 176 |

![Swing behavior](../../figures/exploratory_directions/direction_1_swing_behavior.png)

Assess [all swing sensitivities](swing_contrasts.csv), including minimum cell sizes 3/5/10. Inning/count balance removes an obvious source of composition differences, but not hitter discipline, pitcher ability, pitch type/speed, score/leverage, fatigue, or selection into exhausting inventory. Conditioning on delivered pitch location describes hitter response to the pitches received; location and pitch selection may themselves respond to inventory. It is not a total causal effect of the challenge system.

## 2. Pitcher behavior after ABS feedback

We compare nonoverlapping windows of 1/3/5 pitches before and after a challenge, excluding the challenged pitch itself. Windows cannot cross a half-inning or a pitcher substitution, contain another challenge, or have missing outcome features. This avoids using an unusually borderline challenged pitch as its own baseline and limits immediate contamination from another review. The [window flow](feedback_window_flow.csv) documents selection; [anchor records](feedback_windows.csv.gz) make each window reviewable.

Successful and unsuccessful **batter** challenges are kept separate from **defensive** challenges because they reverse opposite initial calls. Location outcomes are normalized zone height and absolute horizontal distance from plate center. Pitch selection is fastball share (FF/SI/FC), with full fastball/breaking/offspeed/other shares saved separately. Before forming changes, each pitch's outcome is centered on a training-only count × inning-phase × batter-side × pitcher-hand baseline, with at least 30 training pitches per baseline cell. Thus “adjusted” below is a change in these centered outcomes, then standardized over common anchor innings/counts. It is not a learning-effect estimate.

Success minus failure in pre/post change, three-pitch windows:

| side | outcome | unit | estimate | ci_low | ci_high | games | cells |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Batter | delta_fastball_residual | percentage points | -0.84 | -4.74 | 3.07 | 827 | 78 |
| Batter | delta_z_norm_residual | zone-height fraction | 0.06 | 0.01 | 0.12 | 827 | 78 |
| Batter | delta_abs_x_residual | inches | -0.04 | -0.54 | 0.47 | 827 | 78 |
| Defense | delta_fastball_residual | percentage points | 0.29 | -3.18 | 3.77 | 977 | 85 |
| Defense | delta_z_norm_residual | zone-height fraction | 0.02 | -0.03 | 0.07 | 977 | 85 |
| Defense | delta_abs_x_residual | inches | 0.38 | -0.06 | 0.81 | 977 | 85 |

![Pitcher feedback](../../figures/exploratory_directions/direction_2_pitcher_feedback.png)

Success itself depends strongly on pitch location and who challenges. A reversal changes the next count, may end/extend a plate appearance, and can affect substitutions. Removing count-related baselines is a descriptive conditional comparison, not an estimate of the total feedback effect. Window requirements select continued pitching and mix subsequent batters; compare [same-batter fractions](feedback_window_composition.csv) before deeper work. Excluding the anchor reduces one regression-to-the-mean artifact but does not remove feedback selection. Pitcher-ID overlap and window-width stability determine feasibility, not the smallest interval.

## 3. Initial calls, review, and catcher-related outcomes

Ordinary takes are compared at a common inning/count/location-score distribution. We also subtract the frozen location expectation pitch by pitch to reduce residual location imbalance within score bins. “Excess strike rate” means observed initial/final strike indicator minus that expectation. It is model-assisted, not a direct measure of catcher glove technique. Five score bins are the main description and ten are a coarsening sensitivity.

Contrasts against state 2, in **percentage points**, for location-adjusted excess rates and net review change:

| outcome | comparison | estimate | ci_low | ci_high | games | cells |
| --- | --- | --- | --- | --- | --- | --- |
| initial_excess | 1 minus 2 | -0.11 | -0.35 | 0.12 | 1,339 | 248 |
| initial_excess | 0 minus 2 | -0.44 | -0.96 | 0.08 | 1,339 | 248 |
| final_excess | 1 minus 2 | 0.06 | -0.15 | 0.27 | 1,339 | 248 |
| final_excess | 0 minus 2 | 0.17 | -0.34 | 0.67 | 1,339 | 248 |
| net_review_change | 1 minus 2 | 0.17 | 0.05 | 0.30 | 1,339 | 248 |
| net_review_change | 0 minus 2 | 0.61 | 0.44 | 0.77 | 1,339 | 248 |

Raw review counts, provided to distinguish initial calls from what survives review:

| state | takes | initial_strikes | strikes_reversed_to_ball | balls_reversed_to_strike |
| --- | --- | --- | --- | --- |
| 0 | 14,343 | 4,324.00 | 0 | 113 |
| 1 | 53,658 | 16,609.00 | 352 | 503 |
| 2 | 134,936 | 41,982.00 | 942 | 1,183 |

![Initial and final calls](../../figures/exploratory_directions/direction_3_catcher_calls.png)

Batting teams with zero inventory cannot reverse an initial strike through their own challenge. The resulting persistence of strikes is partly a **mechanical rule consequence**, not evidence that framing behavior changed. Defensive challenges may still turn balls into strikes; fielding-team inventory also matters and is not randomized or balanced by the main three-state comparison. Initial excess strikes can reflect existing catcher quality, pitcher command/movement, hitter stance, umpire/game composition, and residual model error. There are no glove-motion data or umpire IDs. Catcher overlap is reported, but catcher composition is not controlled by a large fixed-effects model here. Separate stable framing value from altered framing behavior before interpreting any catcher effect.

## Feasibility and recommended follow-up

The call-outcome direction has the clearest measurement and largest take sample, making it the strongest descriptive project. It can separate initial calls from the value of surviving review, but it cannot establish a change in framing technique. Hitter swing behavior is the strongest candidate for a behavioral follow-up: swing decisions are directly observed, and the boundary definition can be frozen before confirmation. Pitcher feedback is feasible as an event-study pilot, but is the least clean comparison because success changes the count and sometimes ends the plate appearance; follow-up windows also select pitchers who remain in the inning. These priorities reflect measurement, overlap, and interpretability, not p-values.

For the chosen follow-up, freeze one population, one boundary definition, one contrast, count/inning restrictions, player-composition checks, and a game-clustered analysis before unlocking reserved games. Use the reserved set once; do not cycle through directions until something appears significant. Additional necessary work includes source review of geometry/catcher discrepancies, verified position-player pitching flags, per-pitch legal challenge eligibility, and final schedule/feed completeness. Current “availability” is reconstructed inventory, which can remain positive while challenges are temporarily prohibited. Neither the held-back games nor these observational comparisons establish causation by themselves.
