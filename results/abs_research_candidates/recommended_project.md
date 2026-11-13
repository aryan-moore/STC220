# Recommended project: late-game ABS challenge selection

**Proposed submission question:** “Among inventory-supported ABS challenge opportunities, how does challenge use on geometrically correct and incorrect calls differ between innings 1–3 and 7–9, after accounting for player composition, remaining challenges and game context?”

Proposed title: *Late-game ABS challenge selection: opportunity quality, inventory, and player composition.* This is an observational behavioral-policy project. Its expected contribution is a focused extension of established inning patterns using the opportunity denominator and explicit statistical uncertainty.

## Hypothesis and estimand

The primary hypothesis is that the adjusted probability of a **batter challenge on an estimated-correct called strike** is higher late than early. The primary metric is a common-covariate standardized late-minus-early probability difference in percentage points. Estimated-incorrect-call capture is a prespecified secondary metric; fielding is a collective corroborating analysis because pitcher/catcher initiation and receiver policy differ. More frequent challenges on correct calls do not by themselves imply worsening perception, bad strategy, or reduced decision value.

The principal result so far is a selection change: raw batter correct-call challenge use rises 1.42%→3.31%, adjusted exploration within-player contrast+1.82pp [1.38,2.25]. The fixed training-only bounded check is+1.56pp [1.01,2.11]. Incorrect-call use also rises, with wider uncertainty. These are developmental estimates that motivated the project and cannot serve as confirmation.

## Implemented pipeline

1. Explicitly whitelist original 603 training and 1339 exploration game IDs in read-only SQL. Reconstruct original calls and pre-pitch inventories; verify challenges against game summaries. Retain regulation ordinary adverse calls with inventory available. Do not load reserved records.
2. Estimate call correctness from the inherited rounded ABS geometry. Require more than 0.5 inch from the boundary for the main selection branch; omit missing geometry. Do not label unchallenged outcomes using observed challenge results. The buffer reduces ambiguity but does not prove perfect tracking or rule correspondence.
3. Save raw counts/rates by inning, role and inventory; compare early 1–3 versus late 7–9. Audit player phase overlap and all sample exclusions.
4. Fit a fixed within-player linear probability association with count, own/other inventory, month, score, outs/runners, handedness, pitch family/speed and geometry. All numerical transformations are training-defined. Use two-way game/player uncertainty and report out-of-range predictions as a limitation of the working linear association.
5. Run the already implemented bounded logistic check with fixed training-only coefficients/penalties and common exploration standardization. It qualitatively agrees; no model wins by significance. Later model development must use training-game cross-validation only and remain separate from this exploratory report.
6. Report selected-pitch overturn decomposition as background, explicitly noting its near-deterministic geometry dependence. Keep the calendar adaptation branch secondary and individual skill/transfer analyses as comparison/feasibility evidence.

![Opportunity-based decision pattern](figures/06_opportunity_selection.png)

![Raw versus geometry-adjusted inning success](figures/03_inning_success.png)

## Precision and alternative explanations

The correct-call batter branch has 32675 early/late exploration opportunities and 730 challenges; its adjusted SE is 0.221pp. A rough two-sided 80%-power detectable difference is 0.62pp under the development design. The incorrect-call batter branch has 2894 opportunities/652 challenges, SE 2.23pp and a detectable difference around 6.24pp. Neither number is an advance power guarantee for protected games; they omit future composition changes and specification uncertainty. Effective information is clustered by game and player, not 32675 independent trials.

Possible explanations include changing value of preserving inventory, end-of-game urgency, leverage, fatigue, coaching, opposing pitching changes and player substitution. Some are represented imperfectly by count/score/inventory controls; none is identified causally. Within-player support is stronger for common correct-call opportunities than rare incorrect-call cells. Private confidence and counterfactual strategy value are absent. Changing inventory is a consequence of earlier choices; conditioning on it yields a descriptive comparison, not the total causal effect of game progression.

## Proposed future freeze and held-out strategy — not executed

This is a draft for discussion before any protected data access. Existing trajectory final-analysis documents remain untouched. Before choosing a final test, resolve which research question owns the protected set and specify multiplicity across any retained trajectory and new-candidate tests. Using the same 483 games for several selected primaries would not be a single clean confirmation. A new season would provide stronger transportability evidence.

If this becomes the sole primary project, freeze:

- **Primary hypothesis/metric:** positive batter estimated-correct-call early/late adjusted risk difference; report estimate and two-sided 95% interval. One primary test only; wrong-call capture, defense and month are secondary, labeled accordingly.
- **Population:** regular-season regulation delivered ordinary takes, original adverse call, pre-pitch own inventory>=1, innings 1–3 or 7–9, valid rounded-geometry inputs and >0.5-inch estimated-correct margin. Stable player IDs. Fixed missingness, discrepancy and legal-eligibility rules must be written before opening held-out records.
- **Baseline/model:** fixed within-batter effect working LPM with the already stated training-defined controls and a late indicator; report no-late-indicator model as the reference specification. Primary estimand is the fixed-control within-player risk difference. Bounded ridge standardization is a sensitivity analysis with fixed training-only penalties. Do not switch estimands/models according to final outcomes.
- **Uncertainty:** two-way game/batter CR1 with explicit algebra validation; retain all qualifying players, diagnose actor/phase support and covariance rank before interpretation. Fit the frozen estimating equation on authorized held-out observations only after freeze, with training-defined preprocessing. This is a predeclared association test, not predictive forecast accuracy. If the model/support fails, declare the primary inconclusive rather than silently changing it. Refit-aware influence/sandwich uncertainty is primary; fixed-model game bootstrap alone is insufficient.
- **Practical threshold:**+0.5 percentage point, chosen now as five additional challenges per 1000 estimated-correct eligible calls; it is a transparent behavioral scale, not an established baseball utility cutoff. Do not claim economic importance without valuing inventory and run consequences.
- **Interpretation:** a lower 95% bound above+0.5pp supports a practically material positive selection association; lower bound above 0 but not above+0.5pp supports direction with uncertain practical magnitude; an upper bound below+0.5pp rules out that prespecified material increase under the model. An interval crossing relevant bounds is inconclusive. No case establishes perception, learning, rationality or causal inventory effects. Secondary findings remain secondary even if their p-values are smaller.

Next development steps are to finalize the novelty framing with the instructor, audit legal eligibility and tracking correctness, review phase/common-support diagnostics, and lock one primary question and full protocol. If model refinement is needed, use only original training-game folds and document the change before final access. The protected evaluation has not been run.
