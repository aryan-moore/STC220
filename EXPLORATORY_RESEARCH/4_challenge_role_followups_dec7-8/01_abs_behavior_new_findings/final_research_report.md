# ABS behavior: methodological triangulation of five existing findings

Technical research report for review · December 8, 2026

## Assessment

The strongest surviving statistical result is the **conditional relative inventory association across roles**. The new wild-score test survives the seven-test Holm family (adjusted p=0.00175), and a Bayesian team hierarchy gives median defensive/batting inventory OR ratio **0.622 [0.512,0.754]**, with 99.45% posterior probability below the declared 0.8 threshold. These methods support a narrow adjusted association on previously explored games. They do not establish why the relationship occurs.

The most informative methodological finding is that **support and repeated-team uncertainty change what can be claimed**. Empirical smoothing agrees in direction but yields marginal risk-ratio ratio **0.823 [0.632, 1.073]**, with an interval including one. Opponent exhaustion, earlier described as practically negligible under regression, is **not empirically equivalent** on the supported target: RD **0.218 [-0.318, 0.835] pp**. That target retains only 16.2% of defensive requests. The report therefore qualifies the earlier broad summary rather than presenting every alternative method as confirmation.

Catcher offsets exhibit conditional cross-sectional variation, yet posterior shrinkage adds a practically tiny later log-loss increment: **-0.000014 [-0.000312, 0.000283]**. A secondary log-loss equivalence check meets ±0.0005 for this frozen model/period, while the Brier criterion does not. Failure origin stays inconclusive (**0.442 [-0.253, 1.150] pp**). No tested nonlinear model establishes useful pitch-block information beyond context; logistic regression wins training-only selection and held-out scoring.

Nine focused analyses were selected before fitting, with seven primary frequentist tests. The [frozen plan](hypotheses_and_analysis_plan.md) records outcomes, denominators, target populations, assumptions, practical margins and stopping rules. All 483 protected games and all prior research/poster files were preserved. No submitted paper, poster or slides were produced.

## Evidence status and prior research

This is methodological triangulation of the same explored season, not replication using new games or independent confirmation. The [prior-work audit](prior_work_and_methods.md) documents the exact previous local models, denominators, coefficients, uncertainty, covariates and five-test correction. It also reviews the closest public ABS literature and distinguishes its populations and assumptions. Existing work already studies geometry, inventory, behavioral tendencies and shared future challenge value. Hypothesis novelty is neither required nor claimed; the contribution must come from changed assumptions, estimands, precision or interpretation.

The population is 188,289 audited regulation opportunities in 1,339 exploration games: 58,503 batting calls/2,604 requests and 129,786 defense calls/3,103 requests. Geometry is reconstructed; the outcome is requesting. There are 30 teams and repeated players. Nominal pitch counts are not independent sample sizes. Chronological prediction trains on 912 games and evaluates 427 later games (41,145 defense calls). [Data audit and support accounting](data_audit.md) give the full details.

## A. Relative inventory sensitivity: qualified support, no identified mechanism

### Question and previous method

The question is whether the one-versus-two request association differs between batting and defense. Earlier pooled ridge logistic regression with role-specific geometry/context estimated conditional OR ratio 0.644 [0.523,0.793], five-test Holm p=0.000807. Standardized relative declines were about 40% defense and 21% batting, while both absolute declines were about one percentage point. A larger absolute drop is therefore not the evidence for relative sensitivity.

### Alternative methods and why they add information

**Empirical smoothing** estimates local request numerators/denominators using fixed neighborhoods in oriented margin and inning, holding count and broad score bands exact. Common support requires effective N≥30 and effective game N≥10 in all four role/bank groups. Both roles are averaged to a shared grid distribution. This removes the logistic shape assumption but introduces local smoothness, a narrower target and fewer adjustment variables. It does not hold every earlier covariate fixed.

**The Bayesian team hierarchy** first estimates separate team/role inventory slopes in the context model and their full game covariance, then integrates a normal-likelihood hierarchy over the population contrast and between-team dispersion. This adds explicit variance/prior uncertainty and partial pooling across teams. It retains the logistic first stage and is approximate Bayesian inference conditional on that stage.

**The wild score test** fits a restricted null, adjusts the interaction score for nuisance estimation, and perturbs game scores with Rademacher signs. Neither inventory nor role labels are exchangeable; no inventory permutation is performed. The method tests a conditional mean-model null, not random assignment. Its p-value is combined conservatively with repeated-unit working inference.

**Two contextual interactions** test progression and late-close jointly, with their lower-order terms. A validated leverage index is unavailable, so no operational leverage claim is made. Distributional distances and edge-specific checks are descriptive follow-ups, not dozens of searched subgroup tests.

### Findings, agreement and disagreement

The empirical shared target gives batting request probabilities 3.238% with two versus 2.624% with one, and defense 3.573% versus 2.384%. Its ratio of relative risks is 0.823 [0.632,1.073]. The game-only log-contrast interval excludes zero, but repeated-team uncertainty does not. Thus the direction agrees while precision does not support a method-general strong claim. Approximately 66% of requests enter this target; the full-role distributions differ substantially in oriented margin (Wasserstein 4.58 inches).

The Bayesian median OR ratio is 0.622 [0.512,0.754], essentially stable across the tighter/wider priors. Between-team log-contrast SD is 0.223 [0.013,0.488], so there is insufficient precision for strong team-specific conclusions. The wild score p=0.00025 is the 1/4,000 Monte Carlo resolution floor, not a claim of an exact population probability. It survives Holm at 0.00175. The joint context-extension p is 0.480 before Holm; neither early-game concentration nor a late-close explanation is established. Edge intervals are wide, and corner common support is absent.

The target bridge separates two numerical changes. Moving from conditional odds ratios to role-standardized relative risks moves the adjusted ratio from 0.644 to about 0.758. Holding that model fixed and changing to the empirical shared grid gives about 0.727, compared with empirical 0.823. Hence target change alone does not explain attenuation: adjustment, local smoothing and sampling uncertainty also differ. This is an informative refinement, not a reversal or a causal decomposition.

### Contribution, practical meaning and category

Relative role asymmetry is already scientifically motivated by existing inventory and shared-value work. These analyses add uncertainty-aware team pooling and a defensible resampling alternative, while exposing support/dependence limits. **Category 1: a strong but narrow methodological refinement of the conditional association.** The broader question of a uniform behavioral difference or its mechanism remains Category 2. It would be inappropriate to infer eyesight, conservation optimality, coaching thresholds or runs gained.

![Empirical shared-support probabilities](figures/01_empirical_probability_grids.png)

![Bayesian role posterior and context extensions](figures/02_bayesian_role_and_context.png)

![Opportunity composition and event coverage](figures/03_distributions_and_support.png)

## B. Opponent inventory: the earlier equivalence conclusion is model dependent

### Question and alternative approach

The earlier adjusted regression estimated a nearly zero exhaustion association with a 95% interval inside ±0.5 pp. The new method smooths empirical probabilities across geometry/progression, holds own bank/count/score bands exact, and uses only common support. An approximate Bayesian calculation combines this contrast's bootstrap-normal sampling likelihood with an explicit prior on the risk difference; its posterior mass within a margin is distinct from a TOST decision.

### Findings and robustness

The empirical target contains 46,365 calls and 503 requests. Available-opponent risk is 0.995%, exhausted risk 1.213%: RD **0.218 [-0.318, 0.835] pp**, p=0.412 before Holm. The 90% frequentist interval [−0.227,+0.663] pp crosses the upper practical bound. The primary approximate posterior gives 87.6% probability within ±0.5 pp; tighter/wider prior choices give about 92.0%/86.2%. This does not establish a precise practical null.

Only 15.5% of requests in the available group and 25.4% in the exhausted group enter the empirical target. Exhausted opportunities occur about 2.65 innings later on average-distribution distance. Bandwidth and own-bank/late/late-close comparisons remain uncertain. The adjusted-model bridge predicts nearly zero on both the whole cohort and the supported target, indicating that functional-form/covariate borrowing contributes to its apparent precision.

### Interpretation and category

There is no established opponent-inventory effect, but the stronger statement that it is generally negligible is not robustly demonstrated. **Category 2: unresolved substantive association, with an important support/precision refinement.** The direction agrees with a small association; the empirical analysis qualifies confidence in equivalence. It neither disproves the old conditional model nor turns a nonsignificant result into a null. No causal competitive-response interpretation is justified.

![Opponent inventory and practical margin](figures/04_opponent_inventory.png)

## C. Catcher tendencies: shrinkage matters more than retrospective rankings

### Question, previous methods and alternative

Earlier work used fixed-penalty catcher effects and first-order adjusted residual correlations; raw beta-binomial shrinkage had also appeared in older local explorations. The present model uses each trial's context probability as an offset, integrates heterogeneous Bernoulli likelihoods over catcher offsets, and learns the between-catcher variance under three explicit hyperpriors. It therefore handles unequal opportunities and difficulty more directly than treating every trial as equal-risk. The context model remains fixed, and conditional trial independence is an important limitation.

Five prospective comparators include league rate, raw catcher rate, context, unpooled adjusted offsets and posterior-shrunk adjusted offsets. Early-only quartiles are followed later to describe regression to the mean. A raw beta-binomial fit is retained solely as a diagnostic, since contextual heterogeneity can masquerade as player variation.

### Numerical findings

Conditional posterior SD of catcher log-odds offsets has median 0.251 [0.157,0.354]; Pr(SD>0.2)=85.7%. This supports some variation under the model without near-certainty about a practically large dispersion. It is not a point-null test of zero variance: the continuous prior gives that exact point zero mass. At the 2.19% training reference risk, 50% conditional reliability requires a median 683 opportunities [351,1,677], and 80% requires about 2,733 [1,405,6,707]. Actual reliability also depends on difficulty/information, not count alone.

Context-only later log loss is 0.058688; posterior-shrunk catcher log loss is 0.058702, improvement **-0.000014 [-0.000312, 0.000283]**, primary p=0.923 before Holm. The secondary log-loss equivalence check at ±0.0005 is satisfied (TOST p≈0.0012), conditional on trained models and this period. Brier's interval slightly breaches its stricter margin, so broad two-metric equivalence is not claimed. Unpooled offsets worsen log loss by about 0.00113. Raw catcher rates also perform poorly compared with context, showing why frequency is not an individual decision-quality measure.

Early high-quartile excess requests move from +0.759 pp to +0.173 pp later, while the low quartile moves from −0.763 to −0.226 pp. Selection of extremes and sampling noise contribute to that regression; no training intervention or innate trait is identified. A repeated-game likelihood bootstrap inflates dispersion and is retained only as an adverse diagnostic, not valid Bayesian/frequentist bounds. The posterior intervals do not include a joint game-effect/context-fit uncertainty model.

### Contribution and category

This refines the catcher extension of existing hitter-history work: conditional heterogeneity, stable rankings, reliability and future usefulness are different questions. **Category 1 for the narrow reliability/predictive refinement; Category 2 for persistent catcher skill.** The practically bounded log-loss increment is useful negative evidence for the frozen forecast, not proof that catchers behave identically. Neither eyesight, correctness nor optimal challenge strategy is measured.

![Catcher shrinkage and conditional reliability](figures/05_catcher_shrinkage_reliability.png)

![Regression to the mean and prospective prediction](figures/06_catcher_regression_prediction.png)

## D. First failed challenge origin: balance does not resolve identification

The original +0.386 pp outcome-regression association was inconclusive. This analysis keeps its consistent follow-up window and changes to overlap-weighted empirical outcomes, using a propensity model for failure origin rather than a model for requests. Covariates include current geometry/context and measured prior/follow-up history; no claim of causal pre-treatment adjustment is made.

The 23,276-call cohort meets event/support thresholds. Overlap-weighted ESS is 7,486 after batting-origin and 7,862 after defensive-origin failure; effective games are about 431 and 418. Maximum weighted feature-mean imbalance is 0.00061. Nevertheless, fully refitted game/team bootstrap uncertainty gives **+0.442 pp [−0.253,+1.150]**, p=0.204 before Holm. Weighted risks are 1.931% versus 1.490%.

The positive direction agrees with the original result, while precision remains inadequate. Origin predicts role-cycle timing, one-bank survival is endogenous, and a failed defensive reviewer often remains a later eligible reviewer. The earlier distinct-reviewer audit retains only 11 versus 77 comparable requests. **Category 2 for role-origin association; a teammate-spillover interpretation is not feasible.** Good measured balance does not identify a psychological mechanism. Stop this direction without additional subdivisions.

![Failure origin and measured balance](figures/07_origin_overlap.png)

## E. Pitch characteristics: tested nonlinear models do not establish extra information

The comparison uses the same calls, fixed B/C feature blocks, training medians/encoders and continuous season time. June and July expanding validations select the baseline class and its parameters; C is tuned only within that class. Candidate classes are ridge logistic, shallow tree, forest and histogram gradient boosting. No final-test metric chooses a class or feature. Trees use finite leaf smoothing, and boosting does not early-stop on the test set.

Logistic regression is selected internally and achieves the best held-out log loss: B=0.059833, C=0.060387. The selected-class increment is **-0.000554 [-0.001727, 0.000551]**, p=0.314 before Holm. Test context log losses for tree/forest/boosting are approximately 0.067007/0.063511/0.060957. No class establishes a reliable improvement from adding the pitch block. Some weaker nonlinear models' increments are tightly bounded within the practical margins, but that cannot establish information absence for a better model or population. The tree simply selects identical B/C predictions.

Grouped pitch-block perturbation increases selected-model loss by about **0.000641 [0.000148,0.001191]**, despite the absence of an incremental B→C gain. The model uses the block, but shuffling can break correlations and make a fitted model worse without showing that adding the block helps. This distinction is a useful diagnostic lesson; importance is not a new hypothesis test or proof of unique information.

**Category 2 for the general incremental-information question.** The new classes test flexibility assumptions and agree with the previous lack of reliable gain; the best model still lacks symmetric practical equivalence. Mechanically duplicating a logistic fit, raw beta-binomial diagnostic, or identical tree prediction is Category 3 by itself. Agreement through meaningfully different classes is useful sensitivity evidence, not grounds to claim all pitch characteristics are irrelevant. The opportunity population also differs from prior hitter-only studies.

![Chronological predictive model comparison](figures/08_predictive_model_comparison.png)

## Multiplicity and numerical integrity

| hypothesis | direction | p | holm_p | reject_at_05 |
|---|---|---|---|---|
| H1 | A empirical shared-target risk-ratio contrast | 0.144291 | 0.865748 | False |
| H2 | A wild-score / repeated-unit role interaction | 0.00025 | 0.00175 | True |
| H3 | A joint progression and late-close modification | 0.480307 | 1 | False |
| H4 | B empirical opponent exhaustion difference | 0.412475 | 1 | False |
| H5 | C Bayesian catcher predictive improvement | 0.922587 | 1 | False |
| H6 | D overlap-weighted failure-origin difference | 0.203502 | 1 | False |
| H7 | E training-selected class pitch-information gain | 0.313553 | 1 | False |

Only the conditional role-interaction alternative survives this family. Posterior probabilities are not converted into frequentist significance claims. Secondary log-loss equivalence, edge/subgroup estimates, distributions and importance remain labeled. The old five-test correction is not reused as independent corroboration. All intervals are pointwise and omit historical search uncertainty.

Convergence, held-out row alignment, exact log-loss identities, CDF tie handling, posterior normalization, primary-family arithmetic, input hashes and prior-file preservation receive explicit checks. The [robustness record](robustness_checks.md) discloses numerical corrections and discarded alternatives. Passing those checks does not validate all scientific assumptions. The [limitations](limitations.md) distinguish conditional posterior intervals, bootstrap envelopes, smoothing bias and missing retraining uncertainty.

## Explicit answers to the twelve final questions

1. **Statistically strongest finding:** the adjusted conditional role-by-inventory contrast. Wild-score/repeated-unit p=0.00025, Holm=0.00175; Bayesian OR-ratio posterior is similarly below one. This is an exploratory association, not a mechanism.
2. **Most informative alternative method:** empirical neighborhood estimation with explicit support/event accounting and repeated-team uncertainty. It changes the strength and scope of claims; the Bayesian hierarchy is the most useful additional model-based view of between-team uncertainty.
3. **Any disagreement with previous findings?** There is no established sign reversal. Empirical role evidence is less precise, and empirical opponent equivalence is not established. Catcher shrinkage yields a more precise practically small predictive increment than the prior fixed penalty, conditional on a repaired time specification.
4. **Why the differences?** Conditional versus marginal scale, changed support/target, fewer kernel adjustment covariates, local smoothness, repeated teams and learned versus fixed shrinkage. Diagnostic bridges show target change alone does not explain the role attenuation. Same-data reanalysis cannot uniquely attribute every difference.
5. **Bayesian/frequentist compatibility:** yes for a negative conditional role contrast. The opponent posterior and empirical confidence interval both leave meaningful differences unresolved. Bayesian conditional catcher heterogeneity can coexist with no useful later prediction; these are different estimands.
6. **Surviving multiple correction:** only H2, the model-based role interaction. No newly established progression/late-close, empirical opponent, catcher superiority, failure-origin or selected pitch-information test survives Holm.
7. **Practical null/equivalence:** secondary catcher log-loss increment is inside ±0.0005 for the frozen shrunk model/period. Brier does not jointly qualify. Opponent empirical equivalence fails. Forest/boosting class-specific increments can be bounded, but the selected best class and general information claim remain unresolved. None is a universal behavioral null.
8. **Catchers distinguishable from sampling noise?** There is conditional cross-sectional dispersion under the heterogeneous offset likelihood, with substantial shrinkage and practical-variance uncertainty. Its intervals omit game effects/context estimation, so persistent skill is not demonstrated. Forecasting and regression-to-mean checks argue against confident individual rankings.
9. **Does machine learning establish information beyond simpler models?** No tested nonlinear class establishes a reliable extra pitch-block gain or outperforms the selected logistic context model. Perturbation importance does not contradict that result.
10. **Most interesting baseball-analytics contribution:** a careful refinement of shared-inventory behavior: stronger conditional relative association on defense is supported, while support/dependence and scale determine how broadly it can be stated. The catcher distinction between observable variation and useful future information is the strongest secondary lesson.
11. **Baseball explanation:** both batters and the defense request fewer reviews when the team is down to its last challenge. The adjusted relative reduction is larger on defense, even though the absolute drop is similar. But the clearest comparable empirical situations supply less certainty than the full statistical model, and the data do not tell us whether the difference is smart strategy, confidence or something else.
12. **Further research:** freeze one precise target/contrast and evaluate a genuinely new season or independently obtained future population. Improve official eligibility/geometry verification and collect validated pre-pitch leverage and initiating identities. For catcher persistence, fit a joint game/team/catcher model and validate on new opportunities/seasons. For failure origin, a credible design and substantially more distinct-reviewer support would matter more than additional algorithms. Keep the 483 protected games closed unless a separately authorized, genuinely frozen confirmation design is established.

## Final categorization and research priority

|Finding or output|Category|Reason|
|---|---|---|
|Conditional role asymmetry with Bayesian/wild checks and empirical boundaries|1, narrowly interpreted|Adds team/prior/dependence information and a clear distinction between conditional support and empirical generality|
|Catcher shrinkage versus later information|1 for predictive/reliability refinement; 2 for persistent skill|Adaptive pooling prevents overfitting; meaningful later log-loss gain is bounded, while individual persistence remains unresolved|
|Opponent exhaustion association|2|Earlier model-conditioned equivalence is not established on empirical support; coverage is poor|
|First failure origin|2; teammate mechanism infeasible|Balanced descriptive comparison remains imprecise and confounded|
|General pitch-characteristic information|2|No useful gain established across tested classes; best-class equivalence unresolved|
|Raw beta-binomial diagnostic, simple reruns and identical tree B/C prediction alone|3|Useful checks, but no additional baseball evidence by themselves|

The strongest credible research direction remains A with explicit scope limits; C offers a defensible secondary methodological refinement. No additional unrestricted search is justified by these results. The existing poster was not touched.
