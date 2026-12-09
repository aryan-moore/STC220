# ChallengeSides — verified results

**Assessment: CONDITIONAL GO for technical TA review and a carefully scoped observational project.** The topic is fixed. No poster, slides or final submitted course prose were produced.

## Main numbers

|Role|Two remaining, % [95% interval]|One remaining, % [95% interval]|Change, pp [95% interval]|Relative decrease, % [95% interval]|
|---|---|---|---|---|
|Batting|4.79 [4.53, 5.04]|3.77 [3.49, 4.05]|-1.017 [-1.404, -0.630]|21.25 [13.41,28.38]|
|Fielding|2.76 [2.64, 2.87]|1.64 [1.50, 1.79]|-1.112 [-1.301, -0.922]|40.33 [34.16,45.92]|

These are adjusted predictions on each role's fixed observed covariate distribution, not raw group rates or causal resource effects. Primary conditional inventory OR ratio=0.643458 [0.522724,0.792078]. The independently reproduced game wild-score p=0.00025; the historical seven-test Holm p=0.00175. The original five-test Holm p=0.000807 refers to a separate earlier family; neither corrects the entire exploratory history.

The marginal risk-ratio ratio is **0.758 [0.655, 0.876]**. The absolute-change difference is **-0.095 [-0.543, 0.354] pp**: a larger absolute fielding drop is not established. Approximately 10.2 and 11.1 fewer requests per 1,000 standardized opportunities describe the two within-role associations; no change in wins or decision quality follows.

## Methods reconcile without a sign reversal

On the fixed shared-grid target, regression RR-ratio=0.727 [0.618,0.856], Bayesian Gaussian completion=0.711 [0.617,0.818], empirical smoothing=0.823 [0.635,1.067]. All are marginal probability ratios; all point the same way and intervals overlap. The empirical estimate is less precise, especially under repeated-team uncertainty. Its historical 0.823 [0.632,1.073] used resampled target composition rather than the fixed target used for direct comparison here.

The historical Bayesian 0.622 [0.512,0.754] is a team-mean conditional OR ratio, not this marginal RR ratio. Much of the numerical difference arises on marginalizing: the primary model's conditional OR ratio 0.643 becomes marginal OR ratio 0.757, then marginal RR ratio 0.758. Changing OR to RR after marginalization changes little for these rare events.

## Robustness and limits

All ten fixed specifications give conditional OR-ratio point estimates between 0.637 and 0.674; all their pointwise intervals remain below one. Complete team deletions range 0.624–0.666; the checked influential game/catcher deletions retain the direction. This is not protection against every confounder or specification.

The shared target retains 117,671 calls/3,755 requests (~62.5%/~65.8% of totals), and loses many favorable-margin events. Eligibility remains proxied, including a documented low-speed-appearance discrepancy; excluding those 320 calls changes the OR ratio only to 0.641. Both contextual-extension tests are inconclusive (Holm=1). No secondary mechanism or unrelated finding is promoted.

Read [TA_REVIEW.md](TA_REVIEW.md), then Figures 1–3 and 5. Full details are in [RESEARCH_REPORT.md](RESEARCH_REPORT.md) and [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md).
