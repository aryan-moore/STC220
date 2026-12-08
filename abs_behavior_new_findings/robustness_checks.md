# Robustness, unsuccessful approaches and execution record

## Prespecified sensitivities

- **A smoothing bandwidth:** 0.75/1/1.25 inches; log risk-ratio contrasts −0.224/−0.194/−0.182. All conservative repeated-team intervals include zero. Targets differ with support and are not silently treated as identical. Primary mask retains about 66% of requests.
- **A team priors:** hierarchical median ratios about 0.630/0.622/0.620 under tighter/primary/wider priors. All corresponding posterior intervals remain below 0.8. Between-team SD remains imprecise. First-stage maximum team-contrast SE=0.546; covariance minimum eigenvalue=0.085, with no covariance repair needed for that hierarchy.
- **A dependence:** empirical game-only log-contrast interval excludes zero, while crossed game/team uncertainty includes it. The separate wild-game score test retains its repeated-unit sandwich sensitivity. Both dependence structures are shown rather than choosing the smaller interval.
- **A context and edge checks:** two extensions entered together with all lower-order terms. Joint maximum working p=0.480; no additional significant explanatory pattern. Four boundary sectors have wide intervals; corner support is absent. No further edge subdivision is justified.
- **B bandwidth:** differences +0.135/+0.218/+0.250 pp, with all conservative intervals spanning zero and extending beyond a practical-margin boundary. Positive signs are not established effects.
- **B priors:** posterior mass inside ±0.5 pp is 86–92%, not enough for a strong equivalence statement. Own-bank/late/late-close comparisons remain uncertain. Empirical target includes only 503 of 3,103 requests.
- **C priors:** offset SD changes little between half-normal scales .25/.5/1.0. All shrunk-model log-loss increments are tiny; unpooled offsets overfit. Reliability counts are conditional information projections at 2.19% risk, not universal sample-size rules.
- **D weighting:** ESS exceeds thresholds, effective games exceed 400 per origin, weighted feature mean balance is excellent. Full propensity refitting in 300 game and 300 game/team bootstraps still gives a wide interval. No subgroup search follows.
- **E architectures:** June/July only select the context baseline architecture and within-class pitch model. The selected class is logistic. All models use the same rows, fixed feature blocks and training-only encoding/imputation. Categorical month is replaced in advance, not chosen from the final test. All four secondary algorithm log-loss tests also receive a separate descriptive Holm adjustment in `secondary_model_tests.csv`.

## Rejected or unsuccessful alternatives

1. **Naive inventory/role permutation:** rejected before fitting. The sequential bank process and role-defined call population violate label exchangeability. The wild score test does not repair causal identification.
2. **Full trial-level Bayesian MCMC:** PyMC/NumPyro/JAX were unavailable in the existing Python environment. No prior environment was modified. A tractable, explicit two-stage normal hierarchy was used for A; quadrature handles C's conditional offset model. These limitations are named rather than calling approximate inference exact.
3. **Naive beta-binomial skill inference:** rejected. Context creates heterogeneous trial probabilities and the same raw method had already been used locally. A raw EB diagnostic is saved but cannot establish skill.
4. **Catcher repeated-game likelihood bootstrap:** retained only as an **adverse sensitivity diagnostic**, not an interval or confirmation. Resampling whole games and reusing duplicated Bernoulli likelihood contributions shifts median SD upward (median of medians about 0.381 versus primary posterior median 0.251). The conditional model has no explicit game effect; this procedure can fold game-level sampling noise and duplication into player dispersion. Its posterior-envelope numbers must not be quoted as credible/confidence bounds. A joint crossed game/catcher model or new independent games would be more defensible for persistent variance. Predictive uncertainty instead uses paired game and repeated-unit inference directly.
5. **Fine corner/teammate comparisons:** unsupported; no new ranking or causal teammate model was fit. Earlier distinct-reviewer event support remains inadequate.
6. **More algorithms/PCA/clustering:** not added. There was no substantive need, and the selected comparisons already address flexibility and reliability.

## Numerical corrections (models and test family unchanged)

- Initial grid execution encountered pandas' stricter `factorize` list interface; arrays replaced lists before estimates were produced.
- An auxiliary bridge used integer counts in convolution, causing truncation and invalid probabilities. Counts were cast to float and probability-range assertions added. Only diagnostic bridge outputs were recomputed.
- A verification found differing log-loss clipping conventions between per-row comparison code and sklearn metrics. They now both use floating-point epsilon; saved test predictions and the frozen model selection were unchanged. A targeted numerical recheck regenerated paired intervals and perturbation importance, and catcher prediction intervals were refreshed.
- Bootstrap KS calculations now evaluate empirical CDFs at the ends of tied values; this corrected an artificial within-tie maximum for integer innings. Wasserstein distances and every primary hypothesis were unaffected.

All failed/rejected approaches remain documented. No specification was changed to obtain a smaller p-value. The post-result target bridge is explicitly diagnostic and does not replace a primary test.
