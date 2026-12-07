# Analysis methods and estimands

## Three outcomes on one probability space

For a role and inventory state s∈{1,2}, let A indicate a request and Y indicate an official successful correction (Y≤A). With common opportunity weights w, calculate R_s=ΣwA/Σw and C_s=ΣwY/Σw. Define Q_s=C_s/R_s=ΣwY/ΣwA. Thus C_s=R_sQ_s exactly. Report R/C per 1,000 opportunities and Q per 100 actual weighted challenges. Every numerator is an observed official event. No model assigns corrections to unchallenged calls.

Raw weights equal 1. The primary standardized comparison uses covariate-overlap weights. If e(X)=P(bank 1|X), bank 1 rows receive 1−e and bank 2 rows receive e. This intends a shared region of observed support, not the whole league. Both R and C use exactly the same weights in each state; Q uses their ratio. The selected-review distribution is allowed to differ across states even when opportunity-level covariates are balanced. Independently standardizing a selected-success regression and multiplying it by an opportunity-standardized request mean would answer a different question and need not satisfy the identity.

## Covariates and fitting

Reuse the original fixed context and geometry design, omitting the bank exposure before predicting bank state. Context includes inning, count×stance, outs, bases, clipped score, month, opposite bank, hands, starter/workload, PA order and zone height. Geometry adds fixed-knot two-dimensional location splines, oriented signed-margin hinges/inside indicator, sector, current type and speed. Penalized batter, pitcher, receiver, team and home-park-proxy identity terms are included. Controls describe the current opportunity; no current review result, eventual score, future count or subsequent bank enters weighting.

Use fixed C=1 ridge logistic loss with no tuning or class weights; an unpenalized intercept and standardized numeric design. Newton optimization follows existing repository infrastructure, with absolute objective-gradient tolerance 10⁻⁶. Stable expit(η)/expit (−η) avoids cancellation at near-certain bank probabilities. No outcome is used to select the propensity model. Feature means, scales and discrete support are treated as fixed for uncertainty; residual balance, extreme propensities and effective opportunity/review counts are reported. Ridge adjustment reduces but cannot guarantee removal of measured composition differences, and does not address unmeasured confounding.

## Prespecified sensitivities

Context-only overlap omits the geometry/type/speed block. Strict common cells use exact inning, count×stance, oriented-margin bins (−∞,−3,−1,−.5,0,.5,1,3,∞) and three score bands. Retain cells with≥5 opportunities and≥3 games per bank. Their shared harmonic target weight is h_c=n_1c n_2c/(n_1c+n_2c); state-specific observations receive h_c/n_sc, normalized over the retained target. This balances the coarse cell distribution exactly, but not every player/continuous covariate. Support selection is conditioned on; cell-frequency/target-weight variation is included.

The history-restricted target requires at least one prior successful own-team review and more than 10 own-team adverse opportunities since the last review. Add strictly lagged successful-review count, opportunity order and elapsed gap. Cumulative failed-review count is excluded because it encodes the bank exactly in regulation. This sensitivity reduces immediate-feedback/composition differences but leaves persistent failure effects and private confidence unresolved.

Selected-success LPMs reproduce the original context-only actor/opponent estimates and existing three-participant controls. A geometry-conditioned three-participant model is a focused sensitivity. Context-only versus geometry-conditioned selected regressions hold player effects fixed, but target conditional performance at different information sets. Current geometry agrees with official success on 99.96%/99.97% of reviewed calls, so a near-zero residual bank coefficient is expected and cannot disprove selection toward favorable pitches. Opportunity-level geometry balancing and selected-case geometry conditioning are distinct operations.

Existing boundary-buffer, near-boundary, within-actor-game, three-player and chronological-half robustness results are retained. They are exploratory and are not new confirmations. A known three-row PA anomaly is disclosed with a fixed-weight omission sensitivity. No new sequence search or 148-model refit was conducted.

## Dependence and uncertainty

All unified estimates use joint row influences for (R1, C1, R2, C2), transformed to levels, contrasts, ratios and accounting terms. Weighting influences combine empirical weighted-mean variation with fitted-propensity coefficient variation. For H=X'WX+diag (1,…,1,0), solve H u=g for the derivative of each weighted mean. Add centered (bank−e)Xu to the direct normalized weighted-mean contribution. Centering penalized scores does not eliminate shrinkage bias. Exact-cell influences also include derivatives of the harmonic target weights with respect to observed cell/state frequencies.

Aggregate influences by game, decision actor, pitcher, batter and team, with game×actor, game×team and game×actor×pitcher crossed candidates. Use the largest marginal candidate variance and t(29). This is a transparent working dependence sensitivity, not an exact finite-sample coverage guarantee. New legacy summaries use the same cluster candidates with the original conservative residual-df correction. Raw and standardized primary outcomes share the same uncertainty conventions; independently implemented cluster arithmetic verifies them.

Report pointwise 95% intervals, log-scale intervals for rate ratios, Holm adjustment for the six primary role×outcome differences, and Bonferroni simultaneous intervals as a supplement. Those adjustments do not erase earlier exploratory selection, the 148-test screen or the 100-idea search. Sensitivities are interpreted by their estimates/targets and uncertainty, not by finding whichever p-value is favorable. Separate role significance is not a formal role-interaction test.

## Tradeoff and magnitude

Decompose C1−C2 symmetrically as (R1−R2)(Q1+Q2)/2 +(Q1−Q2)(R1+R2)/2. These are accounting components, not causal pathways. Required one-bank success for equal yield at its observed weighted request rate is C2/R1; it is an arithmetic benchmark, not a recommended confidence threshold. The net correction-yield interval directly answers whether the measured success gain fully offsets the measured frequency difference in that target.

For scale only, divide exploration opportunity counts by 2×1,339 team-games and multiply by 162. Multiply rate contrasts by both the total measured opportunity exposure and the observed bank 1 exposure. Exposure scales are held fixed for interval conversion. These are not forecasts of corrections caused by a policy, do not model future bank depletion, and cannot be translated into runs or wins without additional validated inputs.
