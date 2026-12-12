# Exploratory comparison of three ABS research directions

## Samples and overlap

Effects use **1,339 exploration games**. Counts are delivered regulation pitches in ABS regular-season games. “Swing pitches” are in the training-defined 20–80% human-call uncertainty region. Feedback units are challenge anchors with three pitches before and after, excluding the anchor.

| Comparison | Available observations | On common support | Games available |
| --- | --- | --- | --- |
| Swing pitches: 2 / 1 / 0 | 37,158 / 14,683 / 3,884 | 19,579 / 12,136 / 3,719 | 1,338 / 1,142 / 513 |
| Batter feedback: failed / successful | 660 / 764 | 594 / 679 | 538 / 593 |
| Defensive feedback: failed / successful | 806 / 949 | 724 / 886 | 654 / 681 |
| Called takes: 2 / 1 / 0 | 134,936 / 53,658 / 14,343 | 92,899 / 48,963 / 13,967 | 1,339 / 1,172 / 537 |

Common support matches exact inning and pre-pitch count. Swing/call comparisons also match location-score quintiles and require ≥5 pitches from ≥3 games in every inventory state. Feedback matches anchor inning/count separately by challenging side, requiring ≥3 events from ≥2 games per outcome. Retained cells: 176 swing, 78 batter-feedback, 85 defensive-feedback, and 248 call cells. There are 96 catchers observed in all three call states; 82 have ≥20 takes in each. Feedback includes 250 pitchers with both successful/unsuccessful batter challenges and 300 with both defensive outcomes, before matching. See [complete sample/overlap tables](comparison_sample_sizes.csv) and [common support](comparison_common_support.csv).

## 1. Hitter swing behavior: feasible behavioral follow-up, small uncertain difference

Standardized swing rates at 2/1/0 inventory are **54.87% / 54.89% / 53.54%**. Zero versus two differs by **-1.34 (95% interval -3.32 to +0.65) percentage points**; one versus two differs by +0.01 (95% interval -1.12 to +1.14).

The zero-versus-two estimate stays negative across the prespecified uncertainty and geometric definitions, but size and precision vary. The ±1-inch estimate is -1.51 points; uncertainty thresholds yield -2.9 to -1.3 points. These are different supported populations, not independent replications. The narrowest region must not be selected because its interval happens to exclude zero.

![Swing behavior](../../figures/exploratory_directions/direction_1_swing_behavior.png)

This is directly observed behavior with useful overlap. The main unresolved confounds are hitter/pitcher composition, pitch type/speed, score, and selection into exhausting inventory. It describes response to the locations received, not the total effect of availability. Next, check within-hitter and within-pitcher comparability before freezing a confirmatory specification.

## 2. Pitcher feedback: interesting height pattern, difficult interpretation

For three-pitch windows, raw success-minus-failure fastball changes are **+6.26 points after batter challenges** and **-5.94 after defensive challenges**. After subtracting training-only count/inning-phase/handedness baselines, they shrink to **-0.84 (95% interval -4.74 to +3.07)** and **+0.29 (95% interval -3.18 to +3.77) points**, respectively.

Normalized-height changes differ by **+0.064 (95% interval +0.010 to +0.118) zone-height fractions** after batter challenges. Defensive challenges show +0.020 (95% interval -0.026 to +0.066). The batter-height estimates are +0.106 / +0.064 / +0.054 for 1/3/5-pitch windows; those windows also select different events.

![Pitcher feedback](../../figures/exploratory_directions/direction_2_pitcher_feedback.png)

Only about 3–6% of three-pitch windows remain within the anchor batter, versus 53–70% of one-pitch windows. An additional, explicitly exploratory same-batter one-pitch diagnostic gives a batter-height contrast of +0.124 (95% interval +0.017 to +0.232). Successful challenges change the count and may end/extend plate appearances; they also reveal different underlying pitch locations. Continued-pitching requirements select which events survive. **This direction warrants a tightly defined pilot, not a claim that pitchers learn from ABS feedback.** Fastball results particularly illustrate count-related confounding.

## 3. Calls and framing value: strongest descriptive decomposition, no evidence of changed technique

Initial and final calls are separated pitch by pitch. The comparison also subtracts a frozen location expectation. At zero versus two inventory, the initial excess-strike difference is **-0.44 (95% interval -0.96 to +0.08) points**, and the final excess-strike difference is **+0.17 (95% interval -0.34 to +0.67)**. With ten rather than five location-score bins, those estimates are -0.05 and +0.44 points. This sensitivity cautions against a strong framing interpretation.

The **net review contribution** differs by **+0.61 (95% interval +0.44 to +0.77) points**. In raw zero-inventory takes, 0 of 4,324 initial strikes were reversed, while 113 initial balls became strikes through defensive challenges. This persistence is partly a mechanical consequence of losing batting challenges, and it distinguishes realized value from a catcher changing behavior.

![Initial versus final calls](../../figures/exploratory_directions/direction_3_catcher_calls.png)

There is no glove-motion or umpire-ID evidence, and catcher composition and fielding-team inventory remain confounds. The raw share of takes with two **fielding** challenges is 41.3% when batting inventory is zero, versus 72.5% when batting inventory is two; joint inventories are not balanced. This direction is well suited to describing what survives review and how existing receiving value is realized. The present estimates do not demonstrate improved framing when batting inventory is zero.

## Measurement, uncertainty, and recommendation

The [official zone](https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf) is evaluated at mid-plate and accounts for contact by any part of the ball. Our reconstructed boundary uses rounded corners and a modeled 1.45-inch radius, with regulation-radius and ±0.5/1/2/3-inch sensitivities. It agrees with 2,536/2,538 training-game challenged rulings; unchallenged classifications remain estimates. The 15-parameter location model uses 480 fitting games and 123 separate calibration games. Calibration differences in uncertain probability bins reach about **6.5 points**, so location adjustment is approximate. Initial-versus-final treatment follows [MLB's framing convention](https://baseballsavant.mlb.com/abs-metrics-documentation).

Intervals account for clustering within games but condition on the training model, target weights, and selected common cells. They do not adjust for exploratory question selection. No p-values were calculated. Inventory is not verified legal eligibility on every pitch; position-player pitching restrictions and upstream feed/schedule completeness still require source checks.

**Prioritize hitter swings for a behavioral project**, with the call-outcome decomposition as a strong descriptive companion. Keep the pitcher-height pattern as a secondary pilot. This ranking weighs measurement, overlap, adjustment sensitivity, and interpretability. None currently identifies a causal ABS effect.

**483 games are reserved in [game_split.csv](game_split.csv)** and excluded from all fits/effect calculations. After assignment, the pipeline does not query their outcomes. Earlier full-season summaries and initial aggregate sanity checks already included these games, so this is not a historically untouched holdout. Freeze one question, population, outcome, and adjustment before using it once. A rough exploration-based extrapolation suggests a reserved-set 95% half-width near **3.3 swing percentage points**, so this set may be too small to pin down a 1–2-point difference; new-season replication may be needed.

[Methods, all effects, and limitations](methods_and_full_results.md) · [Analysis design](analysis_design.json) · [Same-batter diagnostic](additional_diagnostic_design.json)
