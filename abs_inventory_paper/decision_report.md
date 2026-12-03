# GO: a descriptive inventory and correction-yield paper

**Proceed with the STC 220 paper as an exploratory replication and extension.** Its strongest contribution is the joint accounting and population audit, with modest originality. It supports a coherent baseball-analytics paper without claiming a new metric, a causal scarcity effect or optimal challenge behavior.

## The findings worth writing about

|Primary overlap comparison, one minus two|Batting|Defense|
|---|---:|---:|
|Requests per 1,000 opportunities|−15.87 [−20.22,−11.51]|−14.48 [−16.56,−12.41]|
|Conditional success, percentage points|+2.27 [−2.08,+6.63]|+9.41 [+5.37,+13.46]|
|Successful corrections per 1,000 opportunities|−6.10 [−8.85,−3.36]|−5.41 [−6.78,−4.04]|

These 95% intervals share a clustered uncertainty procedure and include first-order weight fitting. Both request and correction differences, and the defensive success contrast, survive the local six-test Holm correction. Extensive prior selection still makes every result exploratory.

Higher defensive conditional success only partly offsets lower frequency in this target. The symmetric accounting terms are−7.84 corrections per 1,000 from frequency and+2.43 from success, for net−5.41. At the one-bank request rate, equal two-bank yield would require about 88.0% selected success rather than 58.8%. This is arithmetic, not a recommended challenge-confidence threshold.

## Why the conclusion needs qualification

Raw batting request rates are 45.57 versus 44.09 per 1,000, so the raw direction reverses after adjustment. Defensive raw conditional success is 58.31% versus 57.87%, well short of the context-adjusted 9.49-point result. We reproduced that result exactly, then qualified its meaning. Holding three participant effects fixed, the context-only success difference is+11.39 points; conditioning additionally on geometry gives−0.19 [−0.69,+0.30]. Official success is almost determined by geometry among reviewed pitches. This does not disprove selection; it prevents a claim of improved overturn performance at the same measured geometry.

Strict common cells give much smaller correction contrasts: batting−1.11 [−2.64,+0.43] and defense−0.69 [−1.24,−0.13] per 1,000. They retain 71.1%/88.5% of opportunities, but 13.8%/11.0% of successful corrections. Their target is dominated by opportunities that rarely generate corrections. The smaller contrast is not a universally more credible estimate for the full population. The history restriction also changes the target and leaves a prior failure inseparable from bank state.

At the mean observed one-bank exposure per 162 team-games, the primary contrasts have an arithmetic scale of about 6.1 batting and 12.2 defensive corrections. This is not a forecast of corrections caused by low inventory or a policy estimate. Full measured-exposure and uncertainty conversions are tabulated separately.

## Additional contribution beyond prior work

[Lee et al.,§6.3.3](https://arxiv.org/html/2609.25525v1) already studies final-challenge conservation. [Savant](https://baseballsavant.mlb.com/abs) already presents frequency and success; its [advanced leaderboard](https://baseballsavant.mlb.com/leaderboard/abs-challenges) includes richer opportunity/value metrics and inventory splitting. The product identity is established accounting. The possible extension is the compatible standardized comparison and empirical demonstration of how target selection changes the interpretation. Exact novelty remains provisional. This is sufficient for a carefully framed course replication/extension, not a major first-discovery claim.

## Deliverables and remaining work

The complete draft is in `paper_draft.md`, with its unified table, audited denominators, four figures, robustness results, literature comparison and reproducible scripts. Before submission: review the author/course requirements, confirm that an exploratory replication/extension meets the assignment, check references and wording, and decide which supplementary tables to include. No more model search is needed for the present paper. Independent confirmation would require genuinely unexamined permitted data and a design frozen beforehand. All 483 protected games remain untouched.
