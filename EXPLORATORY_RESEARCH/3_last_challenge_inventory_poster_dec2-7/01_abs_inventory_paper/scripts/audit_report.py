from common import *
aud=json.loads((OUT/'logs/audit.json').read_text());flow=pd.read_csv(OUT/'tables/denominator_flow.csv');raw=pd.read_csv(OUT/'tables/raw_counts_rates.csv');ret=pd.read_csv(OUT/'tables/common_support_retention.csv');hist=pd.read_csv(OUT/'tables/history_support.csv');repro=pd.read_csv(OUT/'tables/reproduction_differences.csv');diag=pd.read_csv(OUT/'tables/weight_model_diagnostics.csv')
write('data_denominator_audit.md',f'''# Verified data and denominator audit

The unchanged source contains {aud['raw_rows']:,} physical/event rows over1,942 permitted games (603 training;1,339 exploration). Only the exploration subset enters this integration's primary estimates:188,289 positive-bank opportunities, comprising58,503 batting-side and129,786 defensive-side calls. These include5,707 actual requests and3,093 official overturns. The reserved483 game IDs are checked for exclusion only; their outcomes are never opened. No source database or full-season data download was used.

## Eligibility flow

{flow.to_markdown(index=False)}

The first row is the same physical stream for both roles and must not be summed across roles. Batting opportunities are original called strikes; defensive opportunities are original called balls. Only ordinary regulation pitches with valid geometry and one/two challenges remain. Zero-bank calls are excluded because no request is possible. Source position-player pitching exclusions use a conservative roster proxy. All source games were previously audited as ABS games, but individual technical outages and every exceptional legal restriction remain incompletely authenticated. Use **eligible-opportunity proxy**, not exact official legal population.

One exploration batting review was officially overturned but lacks valid geometry and is excluded consistently from all three primary outcomes. All defensive regulation reviews are retained. The review-coverage audit therefore distinguishes an observed official success from its eligibility for the tracked analysis population;it does not selectively include that success in only one denominator.

{pd.read_csv(OUT/'tables/review_coverage.csv').to_markdown(index=False)}

## Raw accounting

{raw.to_markdown(index=False,floatfmt='.6g')}

Request rate=reviews/opportunities; conditional success=official overturns/reviews; correction yield=official overturns/opportunities. Their identity holds to floating-point precision in every role/bank. All unreviewed opportunities have zero realized corrections, without assigning hypothetical ABS correctness. Yield is not the fraction of all incorrect calls corrected.

## Linkage, timing and history

Raw and opportunity keys are unique at game/PA/pitch. Each adverse call belongs to one eligible side. Reviewed pitches are unique; review records determine the original call and official outcome. An independent replay checks566,002 regulation rows and8,246 regulation reviews over the permitted source, with zero bank discrepancies. Banks start at2; a failed review reduces the team's shared offense/defense bank after the current decision; an overturn retains it. Extra innings are outside the population.

Prior reviews, prior successes, prior failures and elapsed own-team opportunities are computed by strictly earlier team-game review orders. Every positive-bank one-challenge row has exactly one previous unsuccessful review. Accordingly, bank state cannot be statistically separated from failure history merely by adding failed-review count as another covariate. The history sensitivity requires a prior successful review and at least11 subsequent own-team adverse opportunities since the most recent review, and adjusts for successful-review count, opportunity order and elapsed opportunity gap. It changes the target and does not identify a scarcity mechanism.

{hist.to_markdown(index=False,floatfmt='.5g')}

The known count anomaly in game824212/PA43 contributes three later defensive nonrequests, all bank1. They are retained for exact original-cohort reproduction. Omitting that PA with the existing primary weights changes the defensive request contrast by0.00204 and correction contrast by0.00120 per1,000; selected success is unchanged. This is a fixed-weight point sensitivity, not a complete refit or a claim to repair the raw sequence.

## Reproduction of earlier findings

{repro[['role','model','outcome','old_estimate','reproduced','max_difference','n']].to_markdown(index=False,floatfmt='.8g')}

All eight published coefficient comparisons reproduce within10⁻⁷, including the existing three-participant selected-success robustness. The four original models and two existing three-participant fits were reproduced, with two prespecified geometry-conditioned selected-success sensitivities. New reporting uses a common broader clustered uncertainty procedure and t(29); it does not silently inherit the narrower actor-df intervals.

The complete148-association screen is retained; its BH and Holm adjustments were recalculated, not its148 models. It has24 BH and19 Holm findings, many algebraically related. These adjustments cover that declared screen, not the repository's entire history of analysis. The source screen includes geometry-estimated correctness outcomes;retaining that record does not promote its estimated unreviewed errors to ground-truth missed corrections. The present three primary outcomes use actual requests and official overturns only.

The next10 follow-up outcome was independently rebuilt for all3,300 permitted first-review anchors. Exploration has181/972 (18.62%) with one left after a failure and346/1,310 (26.41%) with two after an overturn. Its unit is a first-review team-game anchor with10 later adverse opportunities, not an individual opportunity or role-specific primary outcome. Prior result and resulting bank are mechanically linked. Adequate-follow-up selection remains.

## Common-support retention and weighting quality

{ret.to_markdown(index=False,floatfmt='.5g')}

Strict matching retains71.1% of batting opportunities and88.5% of defensive opportunities, but only13.8%/11.0% of observed corrections. Consequently, its smaller absolute correction contrasts describe a substantially different target. It is not simply the original population with more confounding removed.

Primary overlap weights reduce maximum absolute standardized feature differences from0.659 to0.025 batting and0.664 to0.016 defense. Approximate balance is measured, not assumed exact. Around17.4%/16.2% of opportunities have fitted bank propensities outside[.05,.95]; the overlap target downweights limited-support regions rather than claiming an effect for all games. The history restriction has weaker balance (maximum0.087/0.055) and lower effective review counts. Detailed feature balance and effective sample sizes are retained in tables.

Source hashes, pre-run preservation metadata, independent arithmetic/uncertainty checks and final artifact hashes are in `logs/`. All3,063 earlier files covered by the preservation snapshot remain unmodified. No chronological split or subset is described as independent confirmation.
''')
write('methods.md','''# Analysis methods and estimands

## Three outcomes on one probability space

For a role and inventory state s∈{1,2}, let A indicate a request and Y indicate an official successful correction (Y≤A). With common opportunity weights w, calculate R_s=ΣwA/Σw and C_s=ΣwY/Σw. Define Q_s=C_s/R_s=ΣwY/ΣwA. Thus C_s=R_sQ_s exactly. Report R/C per1,000 opportunities and Q per100 actual weighted challenges. Every numerator is an observed official event. No model assigns corrections to unchallenged calls.

Raw weights equal1. The primary standardized comparison uses covariate-overlap weights. If e(X)=P(bank1|X), bank1 rows receive1−e and bank2 rows receive e. This intends a shared region of observed support, not the whole league. Both R and C use exactly the same weights in each state; Q uses their ratio. The selected-review distribution is allowed to differ across states even when opportunity-level covariates are balanced. Independently standardizing a selected-success regression and multiplying it by an opportunity-standardized request mean would answer a different question and need not satisfy the identity.

## Covariates and fitting

Reuse the original fixed context and geometry design, omitting the bank exposure before predicting bank state. Context includes inning, count×stance, outs, bases, clipped score, month, opposite bank, hands, starter/workload, PA order and zone height. Geometry adds fixed-knot two-dimensional location splines, oriented signed-margin hinges/inside indicator, sector, current type and speed. Penalized batter, pitcher, receiver, team and home-park-proxy identity terms are included. Controls describe the current opportunity; no current review result, eventual score, future count or subsequent bank enters weighting.

Use fixed C=1 ridge logistic loss with no tuning or class weights; an unpenalized intercept and standardized numeric design. Newton optimization follows existing repository infrastructure, with absolute objective-gradient tolerance10⁻⁶. Stable expit(η)/expit(−η) avoids cancellation at near-certain bank probabilities. No outcome is used to select the propensity model. Feature means, scales and discrete support are treated as fixed for uncertainty; residual balance, extreme propensities and effective opportunity/review counts are reported. Ridge adjustment reduces but cannot guarantee removal of measured composition differences, and does not address unmeasured confounding.

## Prespecified sensitivities

Context-only overlap omits the geometry/type/speed block. Strict common cells use exact inning, count×stance, oriented-margin bins(−∞,−3,−1,−.5,0,.5,1,3,∞) and three score bands. Retain cells with≥5 opportunities and≥3 games per bank. Their shared harmonic target weight is h_c=n_1c n_2c/(n_1c+n_2c); state-specific observations receive h_c/n_sc, normalized over the retained target. This balances the coarse cell distribution exactly, but not every player/continuous covariate. Support selection is conditioned on; cell-frequency/target-weight variation is included.

The history-restricted target requires at least one prior successful own-team review and more than10 own-team adverse opportunities since the last review. Add strictly lagged successful-review count, opportunity order and elapsed gap. Cumulative failed-review count is excluded because it encodes the bank exactly in regulation. This sensitivity reduces immediate-feedback/composition differences but leaves persistent failure effects and private confidence unresolved.

Selected-success LPMs reproduce the original context-only actor/opponent estimates and existing three-participant controls. A geometry-conditioned three-participant model is a focused sensitivity. Context-only versus geometry-conditioned selected regressions hold player effects fixed, but target conditional performance at different information sets. Current geometry agrees with official success on99.96%/99.97% of reviewed calls, so a near-zero residual bank coefficient is expected and cannot disprove selection toward favorable pitches. Opportunity-level geometry balancing and selected-case geometry conditioning are distinct operations.

Existing boundary-buffer, near-boundary, within-actor-game, three-player and chronological-half robustness results are retained. They are exploratory and are not new confirmations. A known three-row PA anomaly is disclosed with a fixed-weight omission sensitivity. No new sequence search or148-model refit was conducted.

## Dependence and uncertainty

All unified estimates use joint row influences for (R1,C1,R2,C2), transformed to levels, contrasts, ratios and accounting terms. Weighting influences combine empirical weighted-mean variation with fitted-propensity coefficient variation. For H=X'WX+diag(1,…,1,0), solve H u=g for the derivative of each weighted mean. Add centered (bank−e)Xu to the direct normalized weighted-mean contribution. Centering penalized scores does not eliminate shrinkage bias. Exact-cell influences also include derivatives of the harmonic target weights with respect to observed cell/state frequencies.

Aggregate influences by game, decision actor, pitcher, batter and team, with game×actor, game×team and game×actor×pitcher crossed candidates. Use the largest marginal candidate variance and t(29). This is a transparent working dependence sensitivity, not an exact finite-sample coverage guarantee. New legacy summaries use the same cluster candidates with the original conservative residual-df correction. Raw and standardized primary outcomes share the same uncertainty conventions; independently implemented cluster arithmetic verifies them.

Report pointwise95% intervals, log-scale intervals for rate ratios, Holm adjustment for the six primary role×outcome differences, and Bonferroni simultaneous intervals as a supplement. Those adjustments do not erase earlier exploratory selection, the148-test screen or the100-idea search. Sensitivities are interpreted by their estimates/targets and uncertainty, not by finding whichever p-value is favorable. Separate role significance is not a formal role-interaction test.

## Tradeoff and magnitude

Decompose C1−C2 symmetrically as (R1−R2)(Q1+Q2)/2 +(Q1−Q2)(R1+R2)/2. These are accounting components, not causal pathways. Required one-bank success for equal yield at its observed weighted request rate is C2/R1; it is an arithmetic benchmark, not a recommended confidence threshold. The net correction-yield interval directly answers whether the measured success gain fully offsets the measured frequency difference in that target.

For scale only, divide exploration opportunity counts by2×1,339 team-games and multiply by162. Multiply rate contrasts by both the total measured opportunity exposure and the observed bank1 exposure. Exposure scales are held fixed for interval conversion. These are not forecasts of corrections caused by a policy, do not model future bank depletion, and cannot be translated into runs or wins without additional validated inputs.
''')
print('Wrote data/denominator audit and methods; prior files',preserve())
