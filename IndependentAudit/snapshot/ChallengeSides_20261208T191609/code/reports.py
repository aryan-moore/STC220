from core import *
def read(n):return pd.read_csv(T/f'{n}.csv')
def row(z,key):return z[z.quantity.eq(key)].iloc[0]
def md(z):
 z=z.copy().astype(object).fillna('')
 for c in z:z[c]=z[c].map(lambda v:f'{v:.6g}' if isinstance(v,(float,np.floating)) else str(v))
 return '| '+' | '.join(z.columns)+' |\n|'+'|'.join(['---']*len(z.columns))+'|\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/') for v in r)+' |' for r in z.to_numpy())
def ci(r,m=1,d=3):return f'{m*r.estimate:.{d}f} [{m*r.low:.{d}f}, {m*r.high:.{d}f}]'
def write(n,s):(OUT/n).write_text(s.strip()+'\n')
def main():
 p=read('regression_probability_effects');full=p[p.method.eq('Regression_full_role')];bay=read('bayesian_probability_effects');emp=read('empirical_probability_effects');cond=read('conditional_effect').iloc[0];rs=read('robustness_conditional');delete=read('cluster_deletion_refits');support=read('support_retention');scales=read('scale_decomposition');ex=read('extension_tests');ep=read('extension_probability_effects');counts=read('cohort_counts');raw=counts.copy();raw['request_rate_percent']=100*raw.requests/raw.opportunities;save('raw_request_rates',raw);audit=json.loads((V/'data_audit.json').read_text());favorable=read('context_support_influence');favorable=favorable[favorable.grouping.eq('role+own_inventory+margin_region')&favorable.margin_region.eq('Favorable')];extra=read('additional_player_dependence')
 # No redundant probability-zero tests in delivered result tables.
 for name in ['regression_probability_effects','robustness_probability_effects','extension_probability_effects']:
  z=read(name);z.loc[z.quantity.isin(['bat_two','bat_one','def_two','def_one']),'p_null']=np.nan;save(name,z)
 reconciliation=[]
 for source in [p,bay,emp]:
  for method,z in source.groupby('method',sort=False):
   r=dict(method=method,interval='95% credible, Gaussian completion' if method.startswith('Bayesian') else '95% working, fixed target')
   for _,v in z.iterrows():
    for col in ['estimate','low','high']:r[v.quantity+'_'+col]=v[col]
   reconciliation.append(r)
 save('method_reconciliation',reconciliation)
 display=[]
 for r in reconciliation:
  def f(key,m=1,d=3):return f'{m*r[key+"_estimate"]:.{d}f} [{m*r[key+"_low"]:.{d}f},{m*r[key+"_high"]:.{d}f}]'
  display.append(dict(method=r['method'],bat_two_percent=f('bat_two',100,2),bat_one_percent=f('bat_one',100,2),def_two_percent=f('def_two',100,2),def_one_percent=f('def_one',100,2),RD_difference_pp=f('RD_difference',100,2),risk_ratio_ratio=f('RR_ratio')))
 display=pd.DataFrame(display);save('reconciliation_display',display)
 dt=delete[delete.cluster_type.eq('team')];dg=delete[delete.cluster_type.eq('game_pk')];dc=delete[delete.cluster_type.eq('catcher')];rr=row(full,'RR_ratio');dd=row(full,'RD_difference')
 write('RESULTS_SUMMARY.md',f'''# ChallengeSides — verified results

**Assessment: CONDITIONAL GO for technical TA review and a carefully scoped observational project.** The topic is fixed. No poster, slides or final submitted course prose were produced.

## Main numbers

|Role|Two remaining, % [95% interval]|One remaining, % [95% interval]|Change, pp [95% interval]|Relative decrease, % [95% interval]|
|---|---|---|---|---|
|Batting|{ci(row(full,'bat_two'),100,2)}|{ci(row(full,'bat_one'),100,2)}|{ci(row(full,'bat_RD'),100,3)}|{100*(1-row(full,'bat_RR').estimate):.2f} [{100*(1-row(full,'bat_RR').high):.2f},{100*(1-row(full,'bat_RR').low):.2f}]|
|Fielding|{ci(row(full,'def_two'),100,2)}|{ci(row(full,'def_one'),100,2)}|{ci(row(full,'def_RD'),100,3)}|{100*(1-row(full,'def_RR').estimate):.2f} [{100*(1-row(full,'def_RR').high):.2f},{100*(1-row(full,'def_RR').low):.2f}]|

These are adjusted predictions on each role's fixed observed covariate distribution, not raw group rates or causal resource effects. Primary conditional inventory OR ratio={cond.OR_ratio:.6f} [{cond.low:.6f},{cond.high:.6f}]. The independently reproduced game wild-score p=0.00025; the historical seven-test Holm p=0.00175. The original five-test Holm p=0.000807 refers to a separate earlier family; neither corrects the entire exploratory history.

The marginal risk-ratio ratio is **{ci(rr)}**. The absolute-change difference is **{ci(dd,100)} pp**: a larger absolute fielding drop is not established. Approximately 10.2 and 11.1 fewer requests per 1,000 standardized opportunities describe the two within-role associations; no change in wins or decision quality follows.

## Methods reconcile without a sign reversal

On the fixed shared-grid target, regression RR-ratio=0.727 [0.618,0.856], Bayesian Gaussian completion=0.711 [0.617,0.818], empirical smoothing=0.823 [0.635,1.067]. All are marginal probability ratios; all point the same way and intervals overlap. The empirical estimate is less precise, especially under repeated-team uncertainty. Its historical 0.823 [0.632,1.073] used resampled target composition rather than the fixed target used for direct comparison here.

The historical Bayesian 0.622 [0.512,0.754] is a team-mean conditional OR ratio, not this marginal RR ratio. Much of the numerical difference arises on marginalizing: the primary model's conditional OR ratio 0.643 becomes marginal OR ratio 0.757, then marginal RR ratio 0.758. Changing OR to RR after marginalization changes little for these rare events.

## Robustness and limits

All ten fixed specifications give conditional OR-ratio point estimates between {rs.OR_ratio.min():.3f} and {rs.OR_ratio.max():.3f}; all their pointwise intervals remain below one. Complete team deletions range {dt.OR_ratio.min():.3f}–{dt.OR_ratio.max():.3f}; the checked influential game/catcher deletions retain the direction. This is not protection against every confounder or specification.

The shared target retains 117,671 calls/3,755 requests (~62.5%/~65.8% of totals), and loses many favorable-margin events. Eligibility remains proxied, including a documented low-speed-appearance discrepancy; excluding those 320 calls changes the OR ratio only to 0.641. Both contextual-extension tests are inconclusive (Holm=1). No secondary mechanism or unrelated finding is promoted.

Read [TA_REVIEW.md](TA_REVIEW.md), then Figures 1–3 and 5. Full details are in [RESEARCH_REPORT.md](RESEARCH_REPORT.md) and [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md).
''')
 write('ROBUSTNESS_AUDIT.md',f'''# Statistical integrity, robustness and reconciliation audit

## Definitions and independent data checks

The fixed analysis includes 1,339 explored games / 30 teams / 188,289 tracked regulation adverse-call proxies / 5,707 requests. Batting and fielding original calls are mutually exclusive at a pitch key. The separate authorized review ledger independently reproduces pre-decision inventory on **390,457 regulation event rows**: 3,094 successes preserve the bank; 2,614 failures decrement it only after the challenge pitch. There were zero replay, role/request, success-history, prior-opportunity or elapsed-gap mismatches. The independent rounded-rectangle/radius geometry calculation agrees to {audit['geometry_max_abs_error']:.3g} inches numerically; this verifies code consistency, not measurement truth.

One of 5,708 parent regulation reviews is absent from the analysis because its pitch location/zone geometry is missing: game 823597/PA45/pitch1, a successful batting review. It is preserved in `tables/excluded_regulation_reviews.csv`, not imputed into a modeled geometry. Zero-bank calls are outside the requestable target; extra-inning calls and replenishment are not analyzed. The parent contains 121 games that enter extras; their regulation portions can contribute. Source funnel counts are in `tables/data_funnel.csv`.

**Eligibility is not fully observed.** The old proxy excluded pitchers appearing at a nonpitcher defensive position in that game. It can miss a position player who never fielded there. A separate median-speed proxy flags 320 analysis calls/2 requests and can also falsely flag real slow pitchers. There is no authenticated technical-outage/roster eligibility ledger for every abstention. The historical target is retained transparently, with an exclusion sensitivity. Do not call this a census of certified legal opportunities.

The known count anomaly contributes three nonrequest rows. Its exclusion and the low-speed exclusion were added in a documented pre-fit audit addendum. No primary observations are selectively removed.

## Raw versus adjusted rates

{md(raw[['role','own_inventory','opportunities','requests','request_rate_percent']])}

Raw batting frequency is slightly higher with one remaining; the lower batting probability in the main result appears after standardizing measured opportunity difficulty/context. Therefore “both roles conserve” must always be described as an adjusted association. Bank one follows an earlier failed review and differs in geometry, count and stage. Standardization is neither a randomized comparison nor proof that the measured variables explain all differences.

## Dependence and uncertainty

There are repeated games, teams, catchers, pitchers and batters. Component score-sandwich SEs are saved, rather than treating pitches as independent trials:

{md(read('uncertainty_components'))}

Additional traded/repeated participant sensitivity:

{md(extra)}

The primary sensitivity envelope takes the largest specified variance with t29. This is a cautious working procedure, not guaranteed finite-sample coverage. Complete team deletion and selected exact game/catcher refits supplement, rather than replace, clustered inference. For the empirical method, crossed game/team resampling broadens uncertainty relative to game-only draws. Conditional Bayesian covariance accounts for game correlation in the first stage but retains approximate-likelihood and exchangeability assumptions; its intervals do not inherit the frequentist envelope automatically.

## Fixed model and target checks

{md(rs[['specification','n','features','gradient','OR_ratio','low','high']])}

All models converged. These are sensitivity estimates, not ten newly selected discoveries. The progression-context coefficient is defined at inning 5 outside late-close, so its conditional contrast is not constant in every context. Participant intercepts describe the batter/catcher opportunity; 97 pitcher requests remain defense-side outcomes. The common-mask refit changes the population. Time/score/participant adjustments can change conditional estimands through noncollapsibility.

## Influence and coverage

All 30 leave-one-team-out fits use the frozen feature basis and penalty. Their OR-ratio range is **{dt.OR_ratio.min():.6f}–{dt.OR_ratio.max():.6f}**. Exact deletion of the three most influential games gives **{dg.OR_ratio.min():.6f}–{dg.OR_ratio.max():.6f}**; deletion of the two most influential catchers gives **{dc.OR_ratio.min():.6f}–{dc.OR_ratio.max():.6f}**. First-order influence for every game/team/catcher/pitcher is retained. Influence scores are diagnostics, not causal attribution of the coefficient to a context. No deletion replaces the primary fit.

{md(support)}

Favorable-margin event coverage deserves separate inspection:

{md(favorable[['role','own_inventory','n','requests','retained_n','retained_requests','event_retention','influence_retention']])}

Support is determined by opportunities/effective games, not outcome counts. It nevertheless disproportionately removes favorable-event information. The old 88.5%-opportunity/11%-correction problem is not reused here; the new table explicitly reports requests as the relevant event and the new target. Smoothing can borrow neighbors outside its target; retention is not a count of every contributing observation.

## Time, leakage and multiple testing

All measured histories use strictly earlier events. Both roles share team history; no current overturn or future count is a predictor. The scalar score and calendar controls are specified before fitting. Earlier forecasting encoded unseen months as a reference; changing to continuous time moves defense baseline test log loss from 0.061209 to 0.059833 and changes predicted prevalence from 1.98% to 2.95% against 2.66% observed. This is an encoding/extrapolation/specification change, not a new learning algorithm or proof of good calibration. Retrospective categorical-month association remains nearly unchanged.

Saved forecast scores, final test keys and chronological boundaries were audited; no new ML model was fit. June/July selection remained inside pre-August training, but the later games were already explored for other questions and are not independent scientific confirmation. Prediction intervals omit retraining/model-selection uncertainty.

Holm recalculations for the historical five- and seven-test families match independently. The current two extension tests form a separate exploratory Holm family:

{md(ex)}

A region's marginal RR can vary with baseline probability even with no additional conditional interaction. Larger favorable-region absolute gaps do not establish a boundary-specific strategy. No alternative phases, thresholds or extra subgroups were searched.

## Numerical and computational verification

Final code inspection found missing region main effects in Extension B. The initial p=0.860 omitted those explicit terms. The corrected fit follows the frozen all-lower-order specification, with region and role-by-region nuisance indicators plus the inventory interactions; its joint p={ex.loc[ex.extension.eq('B distance regions'),'p'].iloc[0]:.6f} remains inconclusive. The original incomplete fit is not used in figures or conclusions. This is an implementation correction, not an alternative cutoff or significance search. The primary model and all ten robustness specifications are unaffected.

Independent BFGS probability discrepancy <1.1e-8; independently reconstructed primary clustered SE agrees to 1e-10; finite-difference marginal gradient discrepancy <2.5e-9. The wild-score statistic is independently reproduced (24.793111) with p=0.00025 at Monte Carlo resolution 1/4,000; no inventory labels were shuffled. This is conditional model-based resampling, not exact randomization inference.

The participant fit's initial generic sparse Hessian computation was interrupted for runtime. An algebraically equivalent block/Schur Newton solver completed the same fixed objective; a real-data block-Hessian solve check has error below 1e-7. No statistical specification was changed, and all 10 final model gradients and 35 deletion fits passed. Raw execution history is preserved, including that interruption; completion JSON and result checks identify the successful final outputs.

`verification/final_checks.json` records final machine-readable checks, source hashes, exact plotted-value inputs, reproduction identities, image resolution, prior-file preservation and protected-game exclusion. Passing numerical checks does not authenticate unresolved eligibility or remove observational confounding.
''')
 write('FINAL_ASSESSMENT.md',f'''# ChallengeSides — final scientific assessment

## Recommendation: CONDITIONAL GO

Ready for a focused **TA scientific review** and, after resolving wording/assumption questions with the TA, assembly of a carefully qualified research presentation. This recommendation does not authorize poster or slide creation. The research topic stays fixed.

1. **Strongest finding:** the adjusted fielding/batting one-versus-two conditional inventory OR ratio is {cond.OR_ratio:.3f} [{cond.low:.3f},{cond.high:.3f}]. Standardized relative reductions are about 40% fielding and 21% batting in this proxy cohort.
2. **Across methodologies:** model-based regression, team hierarchy and wild-score inference agree; empirical smoothing agrees directionally with wider uncertainty. A strong precise effect under every approach is not established.
3. **Why smoothing is less conclusive:** a different shared-support target, fewer adjustment covariates/local functional assumptions, reduced informative event support, and repeated-team uncertainty. It estimates marginal risk ratios, not the historical conditional OR ratio.
4. **Robustness versus assumptions:** ten fixed specification estimates remain below one; all team and checked influential game/catcher deletions retain direction. Adequate outcome/context form, proxy eligibility and observational comparability remain assumptions.
5. **Absolute meaning:** each within-role decline is about one point (~10–11 requests per 1,000 standardized calls), potentially relevant to frequency. Their between-role absolute difference is {ci(dd,100)} pp, so a larger absolute fielding decline is not established. No run/win gain follows.
6. **Contextual extensions:** neither progression nor the two-df distance-region modification is supported after the separate Holm correction. Keep them exploratory; do not claim a mechanism.
7. **Most interesting result:** a larger adjusted relative association can coexist with similar absolute changes, and its precision depends on target/support/dependence choices.
8. **Contribution:** a direct cross-role relative/absolute comparison and reproducible scale/target/inference reconciliation, extending established ABS conservation work without claiming a new scarcity theory or independent replication.
9. **Legitimate conclusion:** in the audited tracked-call proxy cohort, adjusted models associate the last remaining challenge with a stronger relative reduction in fielding requests. Empirical evidence leaves the breadth/magnitude less precise.
10. **Not established:** scarcity causation, intent, perceptual ability, an optimal strategy, a larger absolute role difference, a validated leverage mechanism, or a census of every legally requestable pitch.
11. **TA scrutiny:** evaluate the scientific role comparison, official-eligibility gap, working multiway uncertainty and approximate Bayesian probability completion. The completion is optional supporting evidence, not necessary for the main frequentist result.
12. **Best figures:** 1 probabilities; 2 absolute/relative; 3 comparable marginal methods; 4 supported geometry curves; 5 complete fixed robustness/influence; 6 event retention/dependence. Supplement S1 transparently records inconclusive extensions.
13. **Ready for a poster?** The scientific material is ready for TA review. Assembly should use the narrow adjusted-association wording and state proxy eligibility, endogeneity, explored-data status, different role populations, and empirical-method uncertainty. If the TA requires certified legal eligibility or stronger inference before a headline, those remain concrete follow-up requirements; do not portray the current work as fully assumption-free validation.

## Conditions that must carry into any eventual presentation

- Label all headline probabilities **adjusted**, with their fixed target; distinguish raw rates and conditional ORs from marginal RRs.
- State that bank one follows a prior failed review and these observations were selected after extensive exploration.
- Show the empirical interval that includes one and the support/event losses; a p-value disagreement is not itself a sign reversal.
- Call the denominator an audited tracked-call eligibility proxy unless official exceptions are independently verified.
- Present Bayesian completion intervals as conditional normal approximations, not exact trial-level posterior probabilities of a causal claim.
- Keep the similarity of absolute changes prominent. No coaching or run-value recommendation is justified.
''')
 # Technical report: self-contained, with figures and equations, not submitted-course prose.
 report=f'''# ChallengeSides: Defensive versus Batting ABS Challenge Conservation

Technical research report for review · December 8, 2026 · **CONDITIONAL GO**

## A. Research question and motivation

Do MLB teams' request associations with one versus two remaining ABS challenges differ between batting and fielding? Both sides use the same team's bank. A successful review preserves inventory, and an unsuccessful one consumes a unit. “Conservation” here is a descriptive label for adjusted request behavior; intent and causal scarcity effects are not observed.

The selected topic is fixed. Existing research already examines geometry, remaining inventory and shared future review value. The present contribution is a direct relative/absolute comparison with transparent standardization, dependence and support auditing. This is exploratory reanalysis of previously studied games, not independent replication. No poster, slides, layout or final submitted course prose were produced.

## B. Data

The unit is an adverse original called pitch in the existing 2026 regulation exploration cohort. Batting opportunities are called strikes; fielding opportunities are called balls. Initial calls are recovered from the review ledger where post-review pitch descriptions changed. Outcome is an actual request by the eligible side; fielding includes 3,006 catcher and 97 pitcher initiations. Unchallenged pitches have no official ABS verdict.

{md(counts)}

There are 30 teams, 110 catchers and 812 pitchers with repeated observations. Dates run March 26–September 27. The source is cached authorized MLB/Statcast-style pitch and review records from earlier validated project extracts; no new database query or outcome download was used. All 483 reserved games remain excluded. Independent replay of a separate authorized review ledger matched all 390,457 parent regulation event rows, role/call assignments, request indicators and both pre-pitch banks. Strict history and rounded-geometry recalculations also matched.

The target is an **audited tracked-call eligibility proxy**, not a fully authenticated legal-opportunity census. The original same-game fielding-position proxy can miss nonpitcher appearances; a separate low-speed proxy flags 320 analytical calls/2 requests. Its exclusion barely affects the primary estimate. Technical outages and exceptional rules are not independently certified for every abstention. One legal review with missing location/zone geometry is excluded from modeling. Zero-bank and extra-inning calls are outside the target; regulation calls from games later entering extras remain eligible for this study. There are three previously documented count-anomaly nonrequests, retained in reproduction and excluded in a sensitivity check.

Geometry is physical distance to the rectangle expanded by a 1.45-inch ball radius, including rounded corners. Margin M is positive toward an overturn for each role. Mirrored horizontal and normalized vertical coordinates remain jointly attached to each actual pitch. Their reconstruction is not official ground truth on unreviewed pitches.

## C. Methods and assumptions

### Primary adjusted regression and estimands

For one-remaining indicator L and fielding indicator D:

`logit P(request)=alpha_role + f_role(geometry, context, history) + beta*L + gamma*L*D`.

The primary effect is `exp(gamma)`, the **conditional fielding/batting inventory odds-ratio ratio**. `f_role` uses fixed cubic bases for signed margin, horizontal/vertical coordinates, x*z and edge, and role-specific count, inning, outs, bases, clipped score, team, handedness, home status, season time, opponent bank, and strictly prior success/opportunity histories. Current review outcomes and future history are excluded. Review totals are not simultaneously conditioned on because they and successes mechanically determine bank. Nuisance coefficients receive fixed ridge penalty 1 after training/design standardization; tested inventory terms and intercepts are unpenalized. No tuning by significance occurs.

For a stated role target with weights w, compute `p_r(l)=sum_i w_ri * logistic(eta_i with L=l)`. Then `RD_r=p_r(1)-p_r(0)`, `RR_r=p_r(1)/p_r(0)`, `Delta_RD=RD_D-RD_B`, and `Q=RR_D/RR_B`. These are companion marginal estimands, not synonyms for `exp(gamma)`. Odds-ratio noncollapsibility and covariate mixtures can change conditional and marginal effects even without a model contradiction.

The main probability target is each role's fixed empirical covariate distribution, containing both inventories. Batting and fielding calls are inherently different; a pitch is not recoded into an incompatible role. A second target retains the old empirical common mask within each role. A third aligns count, three score bands, inning and oriented-margin grid weights across roles while preserving each role's finer actual geometry/participant mixtures. It is not exact pitch matching.

### Bayesian hierarchy and its probability completion

The earlier Bayesian analysis models 30 team log-OR contrasts `b ~ N(theta,S)`, `theta_j ~ N(mu,tau^2)`, `mu ~ N(0,1)`, `tau ~ HalfNormal(.5)`, with full first-stage game covariance. It estimates team-mean conditional contrast uncertainty and partial pooling, not a full pitch-level Bernoulli posterior. Tighter/wider priors were previously checked and retain the direction.

Its mean contrast alone does not determine four probabilities. The explicit completion uses joint first-stage coefficient Gaussian covariance V and contrast matrix G. Conditional on a hierarchy draw theta:

`A=V G (G' V G)^(-1)`

`beta_draw | theta ~ N(beta_hat + A(theta-G' beta_hat), V-A(G' V G)A')`.

Flat priors are assigned to the orthogonal coefficient directions. This produces coherent 1,200 joint draws whose team contrasts match the saved hierarchy to numerical tolerance, and propagates the associated approximate nuisance covariance into standardized probabilities. It remains a **normal-likelihood completion**, not exact trial-level Bayesian inference. Nonlinear probabilities/effects are calculated per draw before summarizing; differences/ratios of displayed posterior medians need not equal median differences/ratios.

### Empirical smoothing and wild-score inference

Empirical requests/opportunities are smoothed using fixed 1-inch margin and 1.5-inning neighborhoods, exact count/score strata and an all-four-group opportunity-only common mask (effective N≥30 and effective game N≥10). The fixed shared grid target is identical to the adjusted-model probability target. It omits finer outcome-model adjustments and relies on local smoothness. Game and crossed game/team resampling estimate uncertainty; the larger working envelope is retained. Historical smoothing also resampled target weights; its original interval is retained separately.

The wild-score test fits a restricted role-interaction null, removes nuisance-score dependence through the information projection and perturbs game scores with 3,999 fixed-seed Rademacher signs. Inventory labels are not exchangeable and are not shuffled. This is a conditional model-based asymptotic test, not random assignment inference. Its game result is checked against repeated-unit working inference.

### Dependence, robustness and testing history

Working intervals use game and two-way game/team, game/catcher and game/pitcher sandwich candidates, retaining the largest scalar variance with t29; additional batter/participant checks are documented. These are sensitivity procedures, not guaranteed finite-sample coverage. Primary probability intervals condition on fixed target weights; a separate empirical-target-variation sensitivity is saved. Bayesian and empirical uncertainty have their own conditioning assumptions. Penalty, smoothing bias, model selection and historical exploration are not eliminated by these intervals.

The frozen specification lists ten fixed model/data sensitivities, all 30 team deletions, all-game/player first-order influence and selected exact game/catcher deletions. Two exploratory extensions test progression and three broad margin regions. They have a separate two-test Holm family. The original five- and later seven-test Holm families are independently recalculated and remain historical families; neither accounts for the project's hundreds of explored questions. No new ML algorithm is introduced.

## D. Main statistical results

The primary conditional OR ratio is **{cond.OR_ratio:.6f} [{cond.low:.6f},{cond.high:.6f}]**. Conditional inventory ORs are about 0.722 batting and 0.465 fielding. The independently reproduced wild-score statistic is 24.793111, p=0.00025 at its Monte Carlo resolution floor. Historical seven-test Holm p=0.00175; the corresponding original five-test result was 0.000807.

|Quantity|Estimate [95% working interval]|
|---|---|
|Batting, two remaining (%)|{ci(row(full,'bat_two'),100)}|
|Batting, one remaining (%)|{ci(row(full,'bat_one'),100)}|
|Fielding, two remaining (%)|{ci(row(full,'def_two'),100)}|
|Fielding, one remaining (%)|{ci(row(full,'def_one'),100)}|
|Batting change (pp)|{ci(row(full,'bat_RD'),100)}|
|Fielding change (pp)|{ci(row(full,'def_RD'),100)}|
|Batting RR, one/two|{ci(row(full,'bat_RR'))}|
|Fielding RR, one/two|{ci(row(full,'def_RR'))}|
|Fielding-minus-batting absolute change (pp)|{ci(dd,100)}|
|Fielding/batting marginal RR ratio|{ci(rr)}|

The relative decreases are approximately 21.2% batting and 40.3% fielding. Absolute changes are about one point in both roles; a larger absolute fielding decline is not established. Approximately 10–11 fewer requests per 1,000 standardized opportunities may matter descriptively, but it does not demonstrate a coaching benefit, better judgment, or run/win value. Raw batting request rate is slightly higher at one remaining; the headline decrease is specifically adjusted for measured opportunity context.

**Figure 1** shows the four adjusted probabilities and their intervals. **Figure 2** separates the percentage-point and percent changes so the relative difference cannot be mistaken for an absolute one.

![Four adjusted probabilities](figures/01_challenge_probabilities.png)

![Absolute and relative changes](figures/02_absolute_relative_scales.png)

## E. Resolving the methodological discrepancy

{md(display[['method','bat_two_percent','bat_one_percent','def_two_percent','def_one_percent','RD_difference_pp','risk_ratio_ratio']])}

The important sequence is numerical, not a claim that every step is the same estimand:

- Primary conditional OR ratio: 0.643.
- Same model, full-role standardized **marginal OR ratio: 0.757**.
- Same probabilities, **marginal RR ratio: 0.758**.
- Same model, common-mask role distributions: RR ratio 0.732.
- Same model, shared grid: RR ratio 0.727.
- Bayesian probability completion, shared grid: RR ratio 0.711.
- Empirical smoothing, same shared fixed grid: RR ratio 0.823.

Thus most of the conditional-to-probability numerical movement happens on marginalization/mixing; changing marginal OR to marginal RR adds little at these rare probabilities. Target restriction alone does not explain the smoother's attenuation toward one: it strengthens the adjusted probability contrast. Finer covariate adjustment, local functional form, pooling and sampling uncertainty also differ. Partial pooling shifts the completed shared-grid point only modestly compared with the broad empirical uncertainty.

All methods point toward a stronger relative fielding association, with overlapping intervals on the common marginal scale. The smoother's interval includes one after repeated-team uncertainty. That is a limitation on breadth/precision, not evidence of a reversal or proof that the model effect is false. Nor does agreement prove that every shared modeling assumption is correct. Bayesian credible intervals are not frequentist confidence guarantees.

**Figure 3** compares marginal RR ratios only, with fixed targets and explicit Bayesian-completion labels. It does not plot the historical 0.622 OR ratio as if it were a risk ratio.

![Comparable marginal method effects](figures/03_method_reconciliation.png)

## F. Geometry and two contextual extensions

The empirical curves in **Figure 4** show how requests rise across challenger-oriented geometry, with pointwise game/team uncertainty and supported comparison regions. Positive M is reconstructed overturn-favoring geometry, not a verified ABS outcome for an unreviewed pitch. Sparse regions and local uncertainty prohibit precise perceptual thresholds or optimization rules.

{md(ex)}

The progression coefficient is +0.100 [−0.274,+0.475], with p=0.588. The joint boundary-region extension has p={ex.loc[ex.extension.eq('B distance regions'),'p'].iloc[0]:.3f}. Both Holm-adjust to 1. There is no credible new early/late or boundary-specific explanation. Supplement S1 shows all specified regional probability summaries. Marginal risk ratios and absolute gaps may vary by region solely because baseline probabilities differ; that does not override the null interaction results. No new secondary mechanism is selected for the main figures.

![Geometry and uncertainty](figures/04_geometry_curves.png)

## G. Robustness, support, influence and limitations

All ten fixed specifications retain conditional OR ratios below one, with point estimates {rs.OR_ratio.min():.3f}–{rs.OR_ratio.max():.3f}. Categorical month, quadratic season time, coarse score, histories, participant intercepts, common-mask refitting and the two data-audit exclusions are all displayed in **Figure 5**. Some specifications condition on different information or targets; this is sensitivity evidence, not ten independent replications. All team deletion estimates are {dt.OR_ratio.min():.3f}–{dt.OR_ratio.max():.3f}; exact influential game and catcher deletions retain direction. These checks do not establish invariance to unmeasured confounding.

The shared target retains 117,671 calls and 3,755 requests (~62.5% and ~65.8%), and disproportionately loses favorable-margin request information. It cannot represent every opportunity in the original cohort. **Figure 6** pairs opportunity/event retention with the uncertainty increase from repeated teams. Fine geometry, team, catcher, batter and history distributions are not identical across roles even under shared grid weights.

Bank one is endogenous to a previous failure. Unobserved confidence, umpire differences, coaching, participants and game dynamics remain possible explanations. Conditioning on geometry answers a within-measured-opportunity question, not the total effect of any resource policy. Eligibility is proxied; missing location removes a known review; extra innings and bank replenishment are outside the target. The source measurement and historical hypothesis-selection problems are not solved by successful software checks.

Forecasting audit confirms training-only preprocessing and June/July tuning before the August test, but those later games were already explored scientifically. The calendar representation change improves saved log loss from 0.061209 to 0.059833; it changes a model's extrapolation behavior and is not a nonlinear-learner improvement. No prediction-based operational claim is needed for this project.

![Complete robustness and influence](figures/05_robustness_influence.png)

![Support and dependence](figures/06_support_dependence.png)

## H. Existing research

[Lee et al., Section 6](https://arxiv.org/html/2609.25525v1#S6) already examine role-specific geometry and inventory-associated challenge use. [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452v1) already model shared future review value with separate role calibration. [Official Baseball Savant definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) distinguish legal opportunities, selected overturn performance and value. These sources motivate the comparison without identifying our causal mechanism. The full source-specific questions, samples, methods, limits and contribution audit are in [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md).

## I. Scientific contribution

The contribution is an explicit, uncertainty-aware cross-role comparison that reconciles conditional versus marginal effects, relative versus absolute scales, target composition, partial pooling, and event retention. It supports a model-adjusted relative fielding association while showing why empirical support gives less precision and why similar absolute decreases are compatible with different relative reductions. This is a methodological refinement on explored data, not first discovery of ABS conservation, a new Bayesian technique, independent replication, or evidence for a particular strategic mechanism.

## J. Conclusions and review recommendation

**Narrowest supported conclusion:** In this audited tracked-call proxy cohort, adjusted models associate the last remaining challenge with a stronger relative reduction in fielding requests than batting requests. Absolute declines are similar. Empirical smoothing agrees directionally but leaves the magnitude and generality less certain.

**CONDITIONAL GO for TA review.** Six standalone main figures and one transparent exploratory supplement are supplied; they have not been assembled into a poster. The TA should evaluate the role-specific opportunity comparison, eligibility qualification, conditional/marginal estimands and working inference. If the TA requires certified legal eligibility or a different dependence model, those are concrete remaining requirements before a stronger public claim. No figure or p-value licenses causal wording, an optimal conservation rule, a player-skill inference or a run-value recommendation.

Reproduction and exact numerical source tables are linked in [START_HERE.md](START_HERE.md). [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md) documents unfavorable checks and unresolved assumptions. [FINAL_ASSESSMENT.md](FINAL_ASSESSMENT.md) answers all thirteen requested assessment questions.
'''
 write('RESEARCH_REPORT.md',report)
 write('START_HERE.md','''# ChallengeSides — Defensive vs. Batting ABS Challenge Conservation

**Ready for technical TA review: CONDITIONAL GO.** No poster, PowerPoint, slide deck or poster layout has been created. All 483 protected games remain closed. The research topic is fixed.

## Review in this order

1. [TA_REVIEW.md](TA_REVIEW.md): 1–2 page brief and questions for the TA.
2. [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md): main estimates and scope.
3. Figures 1, 2, 3 and 5 in [figures/](figures/), with [FIGURE_GUIDE.md](FIGURE_GUIDE.md).
4. [RESEARCH_REPORT.md](RESEARCH_REPORT.md): self-contained technical report.
5. [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md), [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md), [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md), and [FINAL_ASSESSMENT.md](FINAL_ASSESSMENT.md).

The central evidence is a stronger **adjusted relative** inventory association in fielding, with similar absolute changes and less-conclusive empirical smoothing. This is not a causal scarcity estimate or independent confirmation. Denominators are audited tracked-call proxies; official eligibility exceptions remain a limitation.

## What is here

- `figures/`: six standalone 300 dpi PNGs and vector SVGs. `figures/supplementary/` records both inconclusive contextual extensions.
- `tables/`: exact probabilities, scales, targets, intervals, support, all fixed sensitivity estimates, all team deletions, contextual tests and numerical figure inputs.
- `code/`: computation, figure production, report generation and verification.
- `verification/`: independent data/optimizer/gradient/cluster checks, posterior/bootstrap draws needed for reproduction, source-preservation and final checks.
- `sources/`: request, source hashes, literature/figure manifest. Large datasets are read from existing directories and are not duplicated here.

## Reproduce

Run from `~/Documents/Classes/STC220` with the existing Python environment. Exact dependency versions remain in `abs_behavior_new_findings/results/environment.json`.

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/audit.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/analysis.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/reconciliation.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/robustness.py --fresh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/diagnostics.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/figures.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/verify.py
```

`--fresh` recomputes every fixed robustness model; without it, completed specifications can be resumed from the immutable-input cache. No significance-based selection occurs. The original validated geometry/model helpers are read without editing prior code. Figure regeneration reads numerical tables rather than fitting models during layout. A small numerical tolerance is appropriate across math-library/platform versions.

The completed machine checks are in `verification/final_checks.json`. Passing them verifies calculations and preservation, not causal identification, legal eligibility for every call, or all statistical assumptions. These are review materials, not submitted STC 220 prose.
''')
 # Add completed diagnostics to the early-created brief without expanding to a full report.
 ta=(OUT/'TA_REVIEW.md').read_text();marker='\n## Completed robustness update\n'
 if marker in ta:ta=ta.split(marker)[0]
 ta+=f'''\n## Completed robustness update

All ten fixed specifications retain the conditional direction; point estimates range {rs.OR_ratio.min():.3f}–{rs.OR_ratio.max():.3f}. All 30 team deletion estimates are {dt.OR_ratio.min():.3f}–{dt.OR_ratio.max():.3f}; selected game/catcher deletions retain direction. Neither progression (p=0.588) nor distance-region modification (p={ex.loc[ex.extension.eq('B distance regions'),'p'].iloc[0]:.3f}) supports an explanation; both Holm-adjust to 1. Figure 6 therefore presents support/dependence, not a manufactured secondary result. Raw batting request frequency is slightly higher at bank one; the lower batting headline is an adjusted-context association. Official eligibility remains qualified despite the stable low-speed-proxy exclusion.\n'''
 write('TA_REVIEW.md',ta)
 print('Technical report, TA brief, summary, audit and assessment completed.',flush=True)
if __name__=='__main__':main()
