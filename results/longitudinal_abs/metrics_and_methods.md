# Reproducible metrics and estimation

All specifications were saved in [analysis_design.json](analysis_design.json) before new longitudinal fits. All new artifacts are isolated here and in`analysis/longitudinal/`.558 earlier artifacts are fingerprinted. The original split is unchanged; reserved IDs are used only to enforce exclusion.

## One ruler for all months

Only 603 training games construct the ruler. Completed half-innings 1–8 must have a following half observed; the final recorded batting score minus the pre-pitch score is the remaining-run target. This avoids walk-off truncation and yields 9648 halves/160,513 observations. All 288 base–out–count cells have data. We estimate `RE288=(sum remaining runs+100*base-out mean)/(n+100)` with a fixed, unsearched 100-observation pooling strength. Repeated foul-count states remain observations; game resampling handles their dependence in ruler sensitivity.

The favorable-call stake is `G=max(V_ball−V_strike,0)`. For nonterminal calls, advance the count. Ball four resets the count and forces only required runners, adding one run with loaded bases. Strike three adds an out and resets the count; three outs have value 0. Runners otherwise stay put. These are modeled count-state values, not the actual causal effect of changing a ruling in a live game. Negative raw stakes in 26 cells are reported and clipped by the predeclared rule, not removed after inspecting month effects.

A leverage proxy estimates expected absolute Statcast win-expectancy movement using training games only, with fixed hierarchical pooling by inning phase, score bin, outs, occupancy and count, divided by the training mean absolute movement. It is an approximate conditional leverage measure, not official LI. Actual exploration win-expectancy changes are never predictors. Pre-pitch batting win-expectancy closeness and close-score/late context supplement it. No value coefficient, regularization or pooling choice uses exploration outcomes.

## Partial strategy-quality metrics

Let`A` indicate an observed request,`S` an actual successful request (zero for unchallenged pitches), and`M` estimated call error outside the 0.5-inch band. Then:

- request frequency=`sum A/N`;
- success percentage=`sum S/sum A`;
- correction-value flow=`sum G*S/N`;
- correction value per request=`sum G*S/sum A`;
- estimated miss-value capture=`sum G*S/sum G*M`.

The last denominator follows actual observed inventory availability and a fixed recorded opportunity stream. It is not the attainable value of a truly optimal dynamic strategy. A geometric numerator `G*M*A` is saved separately as a consistency diagnostic; actual review outcomes define the main numerator. The metrics deliberately keep opportunities, value yield and request volume separate. Per-request yield can rise through excessive caution, so it must be read with capture and frequency. None subtracts future inventory cost or identifies private beliefs.

## Common-composition within-player comparison

Separate roles use the same two linear moment equations:

`A_i = actor intercept + month effects + fixed context + error`;
`G_i*S_i = actor intercept + month effects + same fixed context + error`.

March/April is the reference; May–September have five indicators. Fixed context includes the inherited training-defined count, inventory, geometry spline/sector, inning phase, score, outs/runners, handedness, family/speed controls plus exact base occupancy, starter proxy, pre-pitch win-expectancy closeness, close-score/late indicators, training leverage, run stakes and estimated available value. Redundant columns are pruned algebraically without outcomes. Train-only spline/scaling is preserved. Dynamic ruler columns can be partially regressed using a Schur complement; a separate SVD audit validates the full fit.

For outcome`Y`, pooled common-context month means are `mu_m=mean(Y)+(e_m−mean(month indicators))'gamma`. The same observed opportunity/player distribution is used for both equations and every month. Standardized yield is `mu_flow/mu_attempt`; the development contrast is September minus March/April. This estimates a working-model calendar association, not the effect of giving players experience. Endpoint-continuers and incorrect-call-only variants were specified in advance, and all are reported.

Uncertainty uses joint influence for both equations, including their covariance, clustered by game and actor with the game×actor intersection subtracted. The finite-sample factor is `(N−1)/(N−actor_count−within_rank)` with separate cluster-count corrections. Delta-method 95% intervals condition on the training ruler and fixed pooled target. We do not clip individual linear fitted values to manufacture probabilities; all aggregate means are positive, but many individual predictions are negative:

| role    |      n |   rank |   condition |   negative_attempt_predictions |   above_one_attempt_predictions |   negative_flow_predictions |
|:--------|-------:|-------:|------------:|-------------------------------:|--------------------------------:|----------------------------:|
| Batter  |  53620 |     49 |    112.5913 |                          20213 |                               1 |                       28300 |
| Defense | 125168 |     48 |    204.5985 |                          53323 |                              22 |                       60707 |

## Additional fitting uncertainty

One hundred whole-training-game resamples refit run-value/leverage rulers and the same exploration equations. The static design is cached; the changing three-column ruler block and both outcomes are refitted exactly. All replicates are retained. The resulting endpoint point-estimate variation is:

| role    |   mean |     sd |     low |   high |
|:--------|-------:|-------:|--------:|-------:|
| Batter  | 0.0044 | 0.0027 | -0.0008 | 0.0102 |
| Defense | 0.0051 | 0.0022 |  0.0009 | 0.0099 |

Those quantiles are ruler-fitting sensitivities, not confidence intervals combining exploration sampling with training fitting. The primary conditional interval and this sensitivity should be read together; there is no selected replacement interval. The frozen ridge request-policy benchmark has fixed lambda 10, uses only training games and no calendar terms. Its curve is an unbanded composition diagnostic, not an inferential or optimality benchmark.

## Coverage and experience

Two-way uncertainty recognizes dependent opportunities; player counts and actual requests, not pitch totals alone, limit information. The incomplete prior-observed history is constructed from strictly earlier permitted dates and includes all prior supported calls, not just the buffered analysis subset. Reserved-game and prior-league histories remain missing. Calendar and exposure are closely related, so this is not an identified test of experience causing improvement.

Legal availability remains a proxy; position-player pitching and technical outages are not fully observed. The geometry buffer excludes many actual challenges. The inference is conditional on surviving players and a common additive model, and does not identify sensory learning, optimality, motive, or causal changes in game wins.
