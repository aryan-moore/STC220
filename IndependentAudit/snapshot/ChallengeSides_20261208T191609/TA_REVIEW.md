# ChallengeSides — TA review brief

**Question:** Do MLB teams' one-versus-two ABS challenge request associations differ between batting and fielding?

This is an exploratory observational study, not a causal scarcity experiment. The comparison matters because both roles share the team's review bank but face different adverse calls. This brief is technical review material, not submitted course prose.

**Data:** 2026 regulation portions of 1,339 explored games, 30 teams, 188,289 tracked adverse called pitches: 58,503 batting opportunities/2,604 requests and 129,786 fielding opportunities/3,103 requests. All 483 reserved games remain closed. Eligibility is an audited proxy, not an authoritative record of every outage or position-player restriction. Independent replay matched all 390,457 parent regulation events, original call/role assignments, request indicators and pre-pitch inventories. Prior histories and rounded-boundary geometry also matched.

**Methods:** Role-specific continuous-geometry/context ridge logistic model with a role-by-one-remaining interaction; game/repeated-team/player working uncertainty; normal-likelihood Bayesian hierarchy of adjusted team contrasts; restricted-null game wild-score test; empirical neighborhood smoothing with opportunity-only common support. Probability standardization uses explicitly named full-role or shared-grid targets. A Bayesian probability completion is an additional normal approximation, clearly separated from the historical Bayesian OR ratio.

## Numerical results to examine

- Primary conditional defensive/batting inventory OR ratio: **0.643 (95% working interval 0.523–0.792)**. Independently repeated wild-score p=0.00025; historical seven-test Holm p=0.00175. The original five-test Holm p=0.000807 addresses a different family. Neither accounts for the entire historical research search.
- On each role's full empirical target, standardized requesting is **4.787% → 3.770% for batting** and **2.756% → 1.645% for fielding**, comparing two → one remaining. Relative declines are approximately **21.2% and 40.3%**.
- Absolute changes are **−1.017 pp for batting and −1.112 pp for fielding**. The between-role absolute-change difference is **−0.095 pp (−0.543 to +0.354)**. There is no established larger absolute decline for fielding.
- On the same shared-grid probability estimand, adjusted-regression risk-ratio ratio is **0.727 (0.618–0.856)**; the empirical smoother is **0.823 (0.635–1.067)**. Their intervals overlap. The shared target retains about 66% of requests and differs from each role's original population.
- The historical Bayesian team-mean OR ratio is **0.622 (95% credible interval 0.512–0.754)**. This is not the empirical risk-ratio ratio. Derived probability-scale comparisons and fixed robustness/influence results are in the final report and tables.

**Narrow claim:** Within these fitted adjusted models, one remaining challenge is associated with a stronger relative reduction in fielding requests. The absolute declines are similar. Empirical smoothing agrees directionally but does not establish a method-general precise asymmetry or identify its cause.

**Contribution:** A direct relative-versus-absolute, standardized-versus-conditional comparison with transparent support and dependence accounting. Existing ABS research already examines conservation; this is a methodological refinement using explored observations, not first discovery or independent replication.

## Three biggest vulnerabilities

1. **Opportunity selection and eligibility:** batting called strikes and fielding called balls are inherently different. Even shared margin/count/progression support does not equate all covariates or authenticate legal eligibility. A second low-speed-appearance proxy flags 320 calls (2 requests); its exclusion is a disclosed audit sensitivity, not an official correction.
2. **Model and inference dependence:** empirical comparisons omit finer adjustment and lose informative support. Bayesian inference is approximate, and working clustered envelopes do not guarantee coverage. Team dependence matters. Completed fixed-specification and deletion diagnostics must be read alongside the headline.
3. **Endogeneity and exploration:** bank one follows a prior failure; history, confidence and game dynamics are not exchangeable. These games have supported extensive prior exploration. No causal coaching prescription or fresh confirmation follows from the p-values.

## Questions for the TA

1. Is the role comparison scientifically interpretable with distinct adverse-call populations and these standardization targets?
2. Is the conditional OR interaction an appropriate primary estimand, with marginal RR and RD as companions?
3. Are the dependence assumptions, wild-score test and approximate Bayesian completion acceptable for an exploratory technical project?
4. Does the scale/support/inference reconciliation constitute a useful methodological contribution, and how much practical meaning should be assigned to a relative difference with similar absolute declines?
5. Which claims or figures need narrower wording, especially given imperfect eligibility and the historical search?

**Review first:** Figures 1 (four probabilities), 2 (absolute versus relative changes), 3 (comparable marginal method estimates), then 5 (all fixed robustness and cluster influence). Figure 6 documents support/event coverage. See `START_HERE.md` and `RESEARCH_REPORT.md` for the complete package. No poster or slides have been produced.

## Completed robustness update

All ten fixed specifications retain the conditional direction; point estimates range 0.637–0.674. All 30 team deletion estimates are 0.624–0.666; selected game/catcher deletions retain direction. Neither progression (p=0.588) nor distance-region modification (p=0.752) supports an explanation; both Holm-adjust to 1. Figure 6 therefore presents support/dependence, not a manufactured secondary result. Raw batting request frequency is slightly higher at bank one; the lower batting headline is an adjusted-context association. Official eligibility remains qualified despite the stable low-speed-proxy exclusion.
