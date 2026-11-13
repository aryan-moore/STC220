# Pitch location after opposing ABS challenge exhaustion

**Decision: the precise question appears more distinct than our optimization and season-learning candidates, but this analysis does not support committing to it as the final project. Move beyond the current ABS hypotheses rather than selecting the positive coefficient from one model.** There is a plausible contribution, a substantial descriptive sample, and a baseball-interpretable signal in one comparison. Joint overlap and event-study precision are the obstacles; statistical significance alone does not resolve them.

## Originality

The potential contribution is narrow: **does the distribution of pitches offered change when the batting team moves from one remaining challenge to none?** This studies an opponent response to lost review availability, including the possibility that the opportunity stream itself changes. It is different from choosing which recorded calls to challenge, identifying perceptual learning, or evaluating optimal policies on a fixed sequence.

The targeted audit found no direct study of this exact exhaustion/location contrast among the papers and additional searches reviewed. That is a provisional novelty finding, not proof of first discovery. Cho and Lee already study KBO pitchers reallocating pitch locations after full ABS adoption; therefore “pitchers adjust to automated zones” is not new. Our possible distinction is within-game loss of an opposing team's review option under human initial calls. See the [literature audit](literature_originality_audit.md), with direct sources and searched terms.

## Sample size is not comparability

Only the original 603 training and 1,339 exploration games were queried. The earlier 49,593/985 zero-inventory count was a pre-split aggregate; it is not the allowable new sample. Across permitted games, there are 40,422 tracked zero-inventory pitches. Main results use exploration games only; training supplies categorical levels and geometry illustration, with no effect-based model selection.

| bat_inventory   | pitches   | games   | pitchers   |
|:----------------|:----------|:--------|:-----------|
| 0               | 27,702    | 544     | 532        |
| 1               | 103,048   | 1,178   | 730        |
| 2               | 258,603   | 1,339   | 769        |

Zero-state pitches average inning 7.34, compared with 6.17 at one and 4.12 at two. Starters account for 17.3%, 38.1% and 68.8%, respectively. Thus inventory and pitching role/game progression are strongly associated. Count, pitch type, handedness, score, and pitcher composition are all tabulated in [composition_by_inventory.csv](composition_by_inventory.csv).

There are 541 games and 496 pitchers observed at both zero and one. **Within the same pitcher-game, only 474 groups contain both states; 326 have at least five pitches in each.** Only 8,285 of the 27,702 zero-state pitches fall in pitcher-games with any one-state observations. Even these observations need not share the same count, inning or batter matchup.

Exact inning × count × pitch-family × batter-hand × score-group × starter contexts with at least 10 pitches and five games in each state retain 22,936 zero and 67,433 one pitches. Adding at least five observations per state within pitcher-game initially leaves 5,538 pitches. Requiring both conditions to continue holding after restriction removes all observations on the next pass. This is an honest failure of the declared joint-support rule, not a reason to relax the rule until a preferred estimate appears. It also does not prove that every coarser observational question is impossible.

![Composition and overlap](figures/04_composition_and_support.png)

## Preliminary location associations

The primary metric is the share of all delivered, tracked, non-pitchout pitches lying just outside the modeled ABS decision boundary, `0 < distance ≤ 2 inches`. Swings, takes and HBP are included; selecting only takes could confound pitch offerings with batter response. The signed distance uses the verified rounded, ball-radius-expanded geometry. Two inches was fixed before contrasts, using the earlier 1/2/3-inch sensitivity grid; all widths and regulation-radius endpoints are reported.

Raw just-outside shares are 11.50% at two challenges, 11.42% at one, and 11.20% at zero. Near-boundary shares on either side are 24.17%, 24.05% and 23.75%. Raw differences do not suggest a large increase in edge use.

All effects below are **zero minus one, in percentage points**, with two-way game/pitcher clustered 95% intervals. Controls include count, exact inning, pitch type, batter hand, zone height, outs/bases, score, month, batting team, fielding inventory, starter status, and pitcher-game workload.

| model                                     | estimate             | ci_low               | ci_high             | games   | pitchers   | detectable_80      |
|:------------------------------------------|:---------------------|:---------------------|:--------------------|:--------|:-----------|:-------------------|
| Raw                                       | -0.22147477553296907 | -0.6876147433609965  | 0.24466519229505834 | 1,181   | 766        | 0.665914239754325  |
| Pitcher FE + context                      | -0.13191232950504994 | -0.6259392978427668  | 0.36211463883266687 | 1,339   | 831        | 0.7057528119110239 |
| Pitcher-game FE + context                 | 1.3286349367005084   | 0.31538301370362953  | 2.341886859697387   | 1,339   | 831        | 1.4475027471383983 |
| Pitcher-game FE; no pitch-type adjustment | 1.3391171307130905   | 0.32463475732444536  | 2.3535995041017355  | 1,339   | 831        | 1.4492605334123498 |
| Pitcher-game FE; context support only     | 1.3658409395039295   | -0.27634676583875356 | 3.0080286448466125  | 1,179   | 755        | 2.345982436203833  |

The season-level within-pitcher estimate is −0.13 pp [−0.63, +0.36]. The pitcher-game estimate is +1.33 pp [+0.32, +2.34], about one extra just-outside pitch per 75 pitches if taken literally. Omitting pitch type changes it little. However, the context-supported pitcher-game diagnostic is +1.37 pp [−0.28, +3.01], and the strongest planned joint sample has no estimate. These differences reflect different comparisons and model dependence, not a vote in which the significant model wins.

The primary within-pitcher model shows no clear horizontal, vertical or corner concentration. The pitcher-game model has a positive corner component, but no clear overall near-boundary increase. In the context-only sample, the near-boundary share actually falls by about 3.47 pp. All spatial outcomes and sensitivities are retained; isolated secondary intervals are not separate discoveries. There is no stable evidence of a coherent edge-targeting response across the planned comparisons.

![Raw heatmaps](figures/01_location_heatmaps.png)

![Adjusted associations](figures/02_adjusted_associations.png)

## Events: the cleaner comparison is much smaller

Exploration games contain 714 regulation team-exhaustion events: 403 initiated by batters and 311 by defenders. Because inventory is shared across roles, defensive losses also change later batting inventory. They are counted in the broad analysis, but not treated as immediate batting-review events; the opposing pitcher is not pitching to that team at the depletion moment.

The event study uses failed batter reviews, compares second losses (1→0) with first losses (2→1), and excludes the review pitch itself. The pitcher and half-inning must remain unchanged, every delivered slot must be tracked/eligible, and no other challenge may occur in the window. Matching uses fixed context rules, nearest inning within one, and deterministic tie breaks; controls may be reused, with their dependence retained.

| k   | control     | estimate            | ci_low              | ci_high            | pairs   | unique_controls   | df   |
|:----|:------------|:--------------------|:--------------------|:-------------------|:--------|:------------------|:-----|
| 5   | first_loss  | -0.9615384615384615 | -7.354079421162019  | 5.431002498085096  | 104     | 44                | 43   |
| 5   | success_one | -2.173913043478262  | -10.642773992972216 | 6.294947906015692  | 92      | 32                | 30   |
| 10  | first_loss  | 8.000000000000002   | -8.793732009682142  | 24.793732009682145 | 10      | 7                 | 6    |
| 10  | success_one | -1.4285714285714284 | -12.803829864752792 | 9.946687007609933  | 7       | 6                 | 5    |

Only 109 exhaustion events have clean ±5-pitch windows; 104 match first-loss controls, using 44 unique controls. The matched change is −0.96 pp [−7.35, +5.43], too imprecise to distinguish a modest response. Clean ±10-pitch windows retain just 12 exhaustion events, with 10 matches and seven unique first-loss controls. The pre-event contrast is +20 pp [−7.91, +47.91]; it neither establishes nor rules out pretrends. The longer-window estimate changes markedly with comparator and should not be treated as credible identification.

![Event study](figures/03_exhaustion_event_study.png)

## Alternative explanations and scientific value

Pitcher replacement, fatigue, opponent/batter turnover, count progression and late-game tactics remain relevant. Far-outside (>6 inches) and deep-inside (<−3 inches) shares provide location-specificity checks, but they are not guaranteed unaffected negative-control outcomes. Successful batter reviews with one challenge left provide a second comparator; they change the count/call and reveal different information, so they are not randomized controls. [Event context changes](event_context_changes.csv) show a particularly large 23.85 pp difference in the before/after fastball-share change between the ±5 exhaustion and first-loss samples. The fixed matching rule therefore does not balance changing pitch composition, even with the same pitcher throughout each window. That is additional evidence against interpreting the event coefficient as an isolated inventory response.

The challenge-triggering pitch has pre-loss inventory and is selected for unusual perceived location. Event windows exclude it, but broad inventory models include it as part of the offered-pitch distribution. Regression to the mean and challenge selection remain possible explanations. A failed review does not randomize exhaustion, and an event-study discontinuity cannot establish intention or a causal response.

One percentage point—one extra just-outside pitch per 100 delivered pitches—is the fixed planning yardstick. It is interpretable but not a validated run/win threshold. The positive pitcher-game coefficient reaches that scale, while its event-study counterpart is much too noisy and the joint-support comparison is unavailable. We cannot separate an actual strategic response from ordinary pitching changes convincingly enough here.

## Recommendation

This could support an honest exploratory paper about **how estimates of the inventory/location association depend on pitcher turnover and support**. A precise absence of a boundary-specific response would also be scientifically interesting. The current results establish neither a robust strategic shift nor a precise null across defensible comparisons. For an originality-led final STC 220 project, the combination of endogeneity, failed joint support and sparse clean events is too limiting. **Do not commit to a final proposal; move beyond these ABS hypotheses.** No new search for favorable widths, controls or subgroups is warranted.

All prior artifacts are preserved. No reserved-game records were read, no final evaluation was run, and no confirmatory ownership or protocol was changed. See [methods and quality](methods_and_quality.md), [preliminary tables](preliminary_results.md), and [verification](verification_report.md).
