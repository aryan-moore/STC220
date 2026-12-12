# Late-Game ABS Challenge Selection: Opportunity Quality and Remaining Inventory

## Research question

Among inventory-supported ABS challenge opportunities, how does challenge use on geometrically correct and incorrect calls differ between innings 1–3 and 7–9, after accounting for player composition, remaining challenges, and game context?

## Motivation and baseball relevance

An ABS challenge is a limited resource. A failed request costs the team a challenge that might be useful later, while a successful request preserves it. A player facing an uncertain call early in the game may therefore make a different choice from one facing a similar call near the end. Lower late-game overturn rates alone cannot tell us whether players recognize calls less accurately, face different opportunities, or become more willing to challenge.

I will study the decision over all observed opportunities, including pitches players leave unchallenged. The primary outcome is the chance that a batter challenges a called strike estimated to be correct. That rate does not measure poor decision-making: a player does not observe the tracking system's coordinates, and the value of saving a challenge can change. Incorrect-call challenge use provides a complementary description of the policy.

## Existing literature

Lee et al. [1] already study opportunity-based challenge decisions using pitch geometry, available information and inventory. The more recent *Challenge or Pass?* [2] directly models dynamic challenge allocation. Our study is a focused empirical extension, with a simple within-batter contrast and an independently audited measurement pipeline. It does not introduce the opportunity-cost mechanism or an optimal policy. Savant's definitions [3] also distinguish legal opportunity from whether a challenge is strategically attractive.

## Hypothesis

The primary hypothesis is that batters are more likely to challenge **estimated-correct called strikes in innings 7–9 than in innings 1–3**, after the fixed adjustment. I will also describe changes in challenging estimated-incorrect strikes. These outcomes can indicate broader observed challenge use, but cannot separately identify perceptual accuracy, private confidence or rationality. Defensive decisions are secondary.

## Data and sample

The existing 2026 SQLite database contains pitch tracking, original and reviewed calls, stable player IDs, challenge outcomes and game context. Development uses the original 603 training and 1339 exploration games. The 483 reserved games remain unopened. Across the permitted games there are 273,270 regulation inventory-supported opportunities and 8246 challenges. The primary preliminary analysis contains 32,675 early/late estimated-correct batter opportunities and 730 challenges in the exploration games.

I reconstruct each original human call before selecting opportunities, because the stored pitch description can reflect an overturned ruling. A batter opportunity requires an ordinary delivered take initially called a strike and at least one own challenge remaining before the pitch. Failed earlier requests reduce inventory; current-pitch losses apply afterward. I exclude extra innings, automatic calls, swings and missing/invalid tracking from geometric comparisons. Technical outages and authoritative position-player pitching status are unavailable, so I use the explicit term inventory-supported rather than claim a perfectly legal denominator.

Geometric correctness uses the saved 2026 middle-of-plate coordinates and ABS zone bounds [4]. I expand the 17-inch rectangle by a modeled 1.45-inch ball radius, retaining rounded corners. Pitches within 0.5 inch of the boundary are left unclassified. The same rule applies whether a pitch was challenged or left alone. This is estimated correctness, not an observed ABS ruling on every pitch.

## Methodology

I will first report attempt rates by inning, estimated correctness and remaining inventory. The primary model is a within-batter linear probability model with a late-inning indicator. It retains the existing controls for count, both teams' inventory, game month, score, outs, runners, handedness, pitch family, speed and flexible measured boundary distance/sector. Numerical transformations use only the original training games. The coefficient is an adjusted late-minus-early probability difference, reported in percentage points.

Two-way game/batter clustered intervals account for correlated observations and fitting the fixed estimating equation. I will report phase overlap, sparse cells, influence and out-of-range predictions. A linear model need not produce calibrated individual probabilities; I retain the already specified training-only bounded logistic model as a sensitivity check, without choosing a winner from its results. Geometry checks use all ten independently specified radius/offset/buffer scenarios. Inventory interactions and an opening-versus-replacement pitcher indicator are labeled exploratory diagnostics, not changes to the primary model.

## Preliminary findings — exploratory

Batters challenge 264/18,606 estimated-correct opportunities early (1.42%) and 466/14,069 late (3.31%). The raw increase is 1.89 percentage points; the unchanged adjusted estimate is **+1.82 points (95% CI 1.38 to 2.25)**. The bounded check gives +1.56 points (1.01 to 2.11). An independent call, inventory, key and geometry reconstruction reproduces the counts and effect.

![Figure 1. Early/late batter challenge rates in both measured correctness strata. Numerators/denominators are shown; bars are two-way game/batter 95% intervals. All results are exploratory.](figures/02_early_late_selection.png)

Incorrect-call use also rises, from 19.84% to 25.32%; its adjusted increase is +4.55 points (0.19 to 8.92). The adjusted difference between the incorrect- and correct-call changes is +2.74 points, with an interval spanning zero (−1.64 to 7.11). Absolute probability separation and relative-odds separation move differently. The evidence supports more frequent challenge use in both strata; it does not establish improved or deteriorating discrimination.

![Figure 2. Raw and adjusted contrasts. LPM and bounded estimates use different working-model targets; the 0.5-point practical threshold applies only to the estimated-correct primary.](figures/03_raw_adjusted_contrasts.png)

Support is substantial:603 of 640 batters appear in both periods and supply 99.8% of the primary opportunities. Excluding any one batter or game changes the estimate by at most 0.054 point. Geometric stress estimates range 1.50–2.04 points. These checks improve confidence in the descriptive association, while remaining part of development rather than confirmation.

## Limitations and alternative explanations

The primary LPM produces 37.9% of individual fitted values outside 0–1, so it should be read as a working linear association, with the bounded check reported alongside it. The sparse incorrect-call stratum is less stable. Tracking classifications are imperfect; high agreement on selected reviewed pitches does not validate every unchallenged pitch. The approximate legal denominator remains a limitation even though available position-switch/speed exclusions barely change the primary result.

Remaining inventory, count, score and pitch composition do not statistically remove the association. A diagnostic controlling opening/replacement pitchers gives a somewhat smaller estimate and greater uncertainty. The additional late effect with only one challenge remaining is itself uncertain. Changing inventory is the result of earlier decisions, and game stage also changes pitching, substitutions, leverage, fatigue and incentives. These observations cannot causally identify declining inventory value as the explanation.

![Figure 3. Challenge rates within each inventory group. Inventory is a selected state determined by earlier requests; these patterns are descriptive.](figures/04_inventory_patterns.png)

## Planned confirmatory analysis

Before accessing protected records, I will review and freeze [one complete protocol](frozen_protocol_draft.md). It assigns one primary to the unchanged 483-game set: the estimated-correct batter late coefficient in the fixed within-player model, with training-defined preprocessing and two-way clustered 95% uncertainty. A positive result requires a positive estimate and an interval above zero; practical support requires the lower bound above **+0.5 percentage point**. Support or numerical failures make the primary inconclusive rather than trigger another model. Other correctness strata, defense, inventory and geometric sensitivities remain secondary.

The primary development SE is 0.221 point. Simple square-root game-count scaling suggests roughly 0.37-point SE and about a1.03-point 80%-power detectable difference in 483 games, but this is only a planning illustration: shared players, composition changes and specification uncertainty can invalidate that approximation. No protected counts or outcomes were used for it. Earlier trajectory tests will not remain concurrent primaries under this proposed allocation; ownership is documented separately. No final evaluation has been run.

## Expected contribution

This project will provide a transparent account of how late-game challenge selection differs across measured opportunities, with a clear separation between observed behavior and proposed motives. Its contribution is a careful undergraduate empirical extension and reproducible validation, rather than a claim to discover changing perception or the best challenge strategy. A null or inconclusive protected result will be reported under the same rules.

## References

1. Lee, K., Han, G., Lee, S., and Ko, J. (2026). [When the Strike Zone Becomes Algorithmic](https://arxiv.org/abs/2609.25525). Preprint.
2. Pipping-Gamón, J., Sissman, Z., Dodson, L., and Wyner, A.J. (2026). [Challenge or Pass? A Dynamic Policy for MLB’s Automated Ball-Strike System](https://arxiv.org/abs/2610.39452). Preprint. See the [literature update](literature_and_framing.md) for the inspected methods and precise scope distinction.
3. MLB, Baseball Savant. [ABS Metrics Documentation](https://baseballsavant.mlb.com/abs-metrics-documentation).
4. MLB, Baseball Savant. [Statcast CSV Documentation](https://baseballsavant.mlb.com/csv-docs).
