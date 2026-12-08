# What the alternative methods add

## Separate scale, population and adjustment

The earlier conditional inventory OR ratio (0.644) and new empirical marginal risk-ratio ratio (0.823) are not interchangeable estimates. A ratio below one favors a stronger relative association on defense in both cases. The empirical uncertainty is wider, particularly after repeated-team resampling. It neither reverses nor independently confirms the earlier result.

The post-result diagnostic bridge holds the fitted outcome model fixed while changing its target. These are diagnostic point predictions, not newly selected primary estimates:

| direction | target | role | p_one | p_two | ratio | p_exhausted | p_available | difference | n |
|---|---|---|---|---|---|---|---|---|---|
| A | role_full | Batter | 0.0376975 | 0.0478671 | 0.787544 |  |  |  |  |
| A | role_full | Defense | 0.0164466 | 0.0275627 | 0.5967 |  |  |  |  |
| A | role_full | ratio_of_probability_ratios |  |  | 0.757671 |  |  |  |  |
| A | common_mask_role_distribution | Batter | 0.0279465 | 0.036446 | 0.766791 |  |  |  |  |
| A | common_mask_role_distribution | Defense | 0.0200672 | 0.0357502 | 0.561316 |  |  |  |  |
| A | common_mask_role_distribution | ratio_of_probability_ratios |  |  | 0.732033 |  |  |  |  |
| A | shared_kernel_grid_model_predictions | Batter | 0.0251847 | 0.0328315 | 0.767089 |  |  |  |  |
| A | shared_kernel_grid_model_predictions | Defense | 0.0208092 | 0.0373054 | 0.557807 |  |  |  |  |
| A | shared_kernel_grid_model_predictions | ratio_of_probability_ratios |  |  | 0.727174 |  |  |  |  |
| B | full_cohort | Defense |  |  |  | 0.0238998 | 0.0239288 | -2.90326e-05 | 129786 |
| B | kernel_common_target | Defense |  |  |  | 0.0103794 | 0.0104168 | -3.74135e-05 | 46365 |

For A, the adjusted model's marginal ratio of risk ratios is 0.758 on original role distributions, 0.732 on the common-mask role distributions, and 0.727 when model predictions are averaged through the shared kernel grid. The empirical grid gives 0.823. Therefore target change alone does not account for the attenuation toward one; smoothing, omission of finer geometry/history/team adjustment, and empirical sampling variation also matter. This is not an algebraic decomposition identifying one cause. Conditional versus marginal scale already moves the number substantially from 0.644 to 0.758.

For B, the adjusted model predicts a difference near zero both on the full target and the empirical common-support target (about −0.003 and −0.004 pp). The empirical difference is +0.218 pp with much wider uncertainty. The earlier narrow equivalence therefore relies on functional-form/covariate borrowing as well as the broad target. A small parametric interval is not empirical proof of whole-population stability.

## Method-by-method contribution

|Method|Assumption or estimand changed|Actual additional information|Contribution limit|
|---|---|---|---|
|Neighborhood empirical grids|Local smoothness with explicit common support; shared marginal risk target|Shows target/event losses and sensitivity of precision to repeated teams|Omits finer covariates; smoothing bias is outside intervals; supports only its retained target|
|Bayesian team hierarchy|Estimated between-team variance and explicit prior uncertainty|Role contrast remains below practical threshold across priors; team dispersion imprecise|Normal first-stage approximation and same logistic context assumptions remain|
|Wild score bootstrap|Conditional score sign perturbations under a restricted null|Role interaction survives a model-based alternative to the old Wald test|No label exchangeability or causal randomization; game independence remains approximate|
|Limited context interactions|Two defined departures from a common role contrast|No established inning/late-close explanation or edge concentration|Imprecision is not homogeneity/equivalence|
|Catcher offset hierarchy|Learned shrinkage/variance, heterogeneous trial probabilities|Some conditional heterogeneity; useful forecast gain is bounded and tiny|Conditional likelihood omits game random effects/context-fit uncertainty|
|Failure-origin overlap weights|Empirical weighted outcomes in overlap target, no outcome regression|Measured balance good, but interval remains wide with repeated-team uncertainty|Same observations, endogenous origin/survival and persistent reviewers|
|Chronological tree/forest/boosting|Nonlinear response classes, internal temporal selection|No tested class establishes extra pitch-block information; best baseline is simpler|Small fixed tuning grid and same explored season, not a theorem about all learners|
|Distributional distances|Direct comparison of continuous opportunity distributions|Large role geometry and opponent-inning differences explain why common support matters|Unconditional differences cannot establish a behavioral mechanism|

The most informative methodological change is the empirical support/dependence comparison: it changes how broadly the prior claims can be stated. Bayesian agreement is meaningful for conditional association but shares a first-stage model, so it is not independent corroboration of all assumptions.
