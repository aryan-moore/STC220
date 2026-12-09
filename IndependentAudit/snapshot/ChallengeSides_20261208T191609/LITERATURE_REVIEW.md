# ChallengeSides — literature and contribution audit

Primary pages inspected December 8, 2026. This is a focused audit of directly related work, not an exhaustive priority search. The question is an observational comparison of request behavior, not a new optimal-review policy. Publications and public analyses can overlap our 2026 source season; agreement is not automatically independent replication.

## 1. Lee, Han, Lee and Ko (2026)

[*When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*, Section 6](https://arxiv.org/html/2609.25525v1#S6), arXiv:2609.25525v1, September 22, 2026, preprint.

- **Question/data:** player challenge decisions, alongside umpire behavior. The 2026 source period extends through August 24; Section 6 reports 146,725 opportunities and 7,381 requests.
- **Methods:** role-oriented 0.3-inch margin bins over ±4.2 inches with at least 50 opportunities; walk-forward geometry-aware and observable-information overturn predictions; challenge-rate curves by remaining inventory.
- **Role/interaction/standardization:** batting and fielding are distinguished. Inventory-specific curves are compared at predicted-success levels. The inspected section does not report our direct standardized inventory-effect ratio or formal role×inventory test. Its prediction-learner class is not fully specified there; it should not be invented.
- **Conclusion/limits:** inventory-associated conservation is existing prior work. Analyst geometry differs from players' information; unreviewed calls and observational comparisons limit interpretation.
- **ChallengeSides relationship:** adds explicit relative/absolute scales, target reconciliation, repeated-unit uncertainty and influence/support auditing. Agreement supports a narrow refinement, not first discovery of conservation.

## 2. Pipping-Gamón, Sissman, Dodson and Wyner (2026)

[*Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System*](https://arxiv.org/html/2610.39452v1), arXiv:2610.39452v1, October 29, 2026, preprint; §§2–3 and Appendix A.4.

- **Question/data:** when challenging is worthwhile in expected runs. Development: 1,442 pre-All-Star games, 211,596 opportunities, 6,042 requests; evaluation: 983 later games, 143,126 opportunities, 4,516 requests. Historical 2023–2025 data estimate run expectancy.
- **Methods:** pooled role/count margin priors, Bayesian location impressions, separate offense/defense probit calibration near the boundary, and dynamic programming for a shared bank.
- **Role/interaction/standardization:** roles are central to the policy and uncertainty calibration; context includes inventory and participants. The inspected sections do not estimate our standardized relative behavioral inventory contrast or practical equivalence. Conditioning policy values on states is a different target.
- **Conclusion/limits:** retained challenges have future value; selected overturn percentage does not determine decision quality. Sensory/action error allocation and recorded-sequence policy evaluation require assumptions.
- **ChallengeSides relationship:** observes associations and their methodological sensitivity. It neither identifies perception nor validates an optimal policy or modeled run gain.

## 3. Baseball Savant / MLB official ABS work

[ABS metric definitions](https://baseballsavant.mlb.com/abs-metrics-documentation), [expected-statistics release, February 26, 2026](https://baseballsavant.mlb.com/changelog/2026-02-26-abs-challenge-dashboard-leaderboard), and [October 8, 2026 leaderboard update](https://baseballsavant.mlb.com/changelog/2026-10-08-abs-leaderboard-update-frv).

- **Question/data:** operational opportunity, request, expected overturn and run-value accounting on changing official season dashboards.
- **Methods:** published definitions and expected-challenge models using location, inventory and game situation. Full learner/inference details are not supplied on these release pages.
- **Roles/contrasts:** batter/fielding metrics are distinct; situational and inventory context already exist. The pages do not establish our particular standardized conditional-versus-marginal interaction comparison or a formal equivalence result.
- **Limits/relationship:** legal opportunities exclude position-player pitching and technical unavailability. Our caches cannot authenticate every exception. Request probability is not overturn ability, decision quality or run value. The October update explicitly illustrates why selected success and use of available opportunities differ. ChallengeSides adds an uncertainty-aware behavioral comparison, not a replacement official metric.

## 4. Pascal Institute (2026)

[*The Challenge Threshold*](https://www.pascalinitiative.com/insights/the-challenge-threshold/) and its [methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/), September 2026 public analysis, snapshot through September 9.

- **Question/data:** hitter requests; 96,486 legal/classifiable called-strike opportunities in the descriptive population, with 10,755 reconstructed incorrect calls in the primary modeled population.
- **Methods:** logistic geometry/context/inventory models and chronological evaluation. Count and context add predictive information; the pitch-characteristic block does not reliably improve the selected baseline.
- **Roles/standardization:** hitter-only populations cannot supply a batting-versus-fielding interaction. A descriptive two-sided geometry curve differs from a model restricted to estimated incorrect calls.
- **Limits/relationship:** reconstructed unreviewed rulings are estimates. Its inventory result is uncertain, so our different population and estimand are not a direct contradiction. The study establishes prior use of geometry/context/inventory modeling; ChallengeSides' contribution is the explicit cross-role relative/absolute and target/inference reconciliation.

## What the contribution is

**ChallengeSides provides a direct, uncertainty-aware comparison of batting and fielding inventory associations, and shows how its interpretation changes between conditional odds, standardized probabilities, and empirical common support. Adjusted models support a larger relative fielding reduction; absolute reductions are similar, and empirical smoothing leaves broader uncertainty.**

The additional evidence comes from the reconciled estimands, partial-pooling/influence audit and explicit event-retention accounting. Adding a Bayesian label to the same regression would not itself be a contribution. These are methodological triangulations of explored observations, not independent confirmation, a new scarcity theory, a first ABS conservation finding, or a causal recommendation.

## Reference list for later manual citation

1. Lee, K., Han, G., Lee, S., & Ko, J. (2026). *When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*. arXiv:2609.25525v1. [Original source](https://arxiv.org/abs/2609.25525).
2. Pipping-Gamón, J., Sissman, Z., Dodson, L., & Wyner, A. J. (2026). *Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System*. arXiv:2610.39452v1. [Original source](https://arxiv.org/abs/2610.39452).
3. Baseball Savant. *ABS Metrics Documentation*. Accessed December 8, 2026. [Definitions](https://baseballsavant.mlb.com/abs-metrics-documentation).
4. Baseball Savant. (2026, February 26). *New ABS dashboard and ABS challenge leaderboard*. [Release](https://baseballsavant.mlb.com/changelog/2026-02-26-abs-challenge-dashboard-leaderboard).
5. Baseball Savant. (2026, October 8). *ABS leaderboard update / ABS in catcher FRV*. [Release](https://baseballsavant.mlb.com/changelog/2026-10-08-abs-leaderboard-update-frv).
6. Pascal Institute. (2026). *The Challenge Threshold: What Makes a Hitter Ask ABS?* [Article](https://www.pascalinitiative.com/insights/the-challenge-threshold/), [methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/).

Working-paper/public-analysis status and snapshot differences must remain visible. No claim of exhaustive literature coverage or publication priority is made.
