# C. Sequential challenge-use policies

**Question:** How would alternative review-use policies change successful corrections and their value over a game? **Decision: NO-GO for an identified causal policy value with current information.** An illustrative simulation is possible, but overlaps directly with existing policy work and cannot be presented as an empirical causal effect.

## An actual intervention

Let A_t indicate a request at an original adverse call and I_t be pre-decision inventory. Let H_t contain observable pre-decision count, inning, outs/bases, score, role, player identities, inventory and past reviews. Numeric current-pitch ABS geometry and private confidence are excluded from the *policy input*, because players do not receive the completed ABS verdict before choosing to challenge. Geometry could be used as an adjustment proxy only with its measurement limitations stated.

Define e_t(H_t)=P(A_t=1|H_t,I_t>0). A concrete randomized policy is

`g_delta(1|H_t) = delta(H_t)*e_t(H_t) / [1-e_t(H_t)+delta(H_t)*e_t(H_t)]`, with request probability zero where the rules make review unavailable.

Compare δ=1 with δ=2 (double request odds), or δ(H)=0.5 when I=1 and 1 otherwise (conserve the last challenge). A coach could implement this using a frozen measured-history probability table and a randomized recommendation; no unobserved confidence threshold is an input. These are [established incremental interventions](https://arxiv.org/abs/1704.00211), not a new method. They preserve zero/one action support and need not impose the same positivity assumptions as deterministic “always challenge” policies. They still require causal exchangeability and consistency.

The target is `V(delta)=E[sum_t A_t^delta*S_t^delta(1)]` through game end under the entire intervention-generated history. A run-value target could weight by an explicitly defined state-dependent gain. Expected run gain, actual runs and wins are different outcomes. None of these values was estimated here.

## Empirical observation and support audit

There are **294,182 regulation original adverse takes**, including **273,270 with positive inventory**, 8,246 requests and 4,462 observed successful corrections. The **265,024 available calls not reviewed** have no official counterfactual review verdict. Geometry-based classifications are estimates, not ABS ground truth. In the fixed coarse history partition (role × count × inning phase × bank × own-score sign), 18/432 cells have zero requests, containing 1,724 opportunities; none has all requests. These are finite-sample diagnostics, not proof of structural positivity failure at every finer history.

Inventory itself is exactly `2 − prior own failures` in regulation; every row passes that identity. Treating remaining inventory as a freely assigned longitudinal treatment would therefore face deterministic transition support given full review history. This does **not** mean action-policy interventions are automatically nonidentified by deterministic bank transitions. It means policy analysis must intervene on A, propagate inventory/game states and check action support, rather than pretend I was randomized.

## Why no causal model was fitted

| Requirement | Assessment |
|---|---|
| Sequential exchangeability | Private pitch perception, confidence, communications and strategy are not observed; their relation to true pitch quality and later choices is not adequately captured |
| Time-varying confounding | Counts, prior feedback and bank both respond to earlier actions and influence future decisions; ordinary regression control is insufficient |
| Positivity | Coarse cells mostly mix actions; private/fine history may not. Incremental interventions improve support, but do not repair unmeasured confounding |
| Unchosen-action outcomes | Official success under a hypothetical request is missing for 265,024 available unreviewed calls. G-methods could infer it under suitable exchangeability/support; those assumptions are the missing justification |
| Future history | Reversing a call can change PA termination, baserunners, pitches, score and later reviews. Holding the recorded future fixed estimates a simulation quantity |
| Policy consistency and implementation | Measured-history randomized policies can be specified. Latent-confidence policies cannot be implemented from the supplied measurements alone |
| Reliable value endpoint | Successful-review indicators are observed only for actual requests. Run/win policy values require additional models and counterfactual game evolution |

[Longitudinal g-methods](https://miguelhernan.org/whatifbook) address measured time-varying confounding under identifying assumptions; they do not supply unobserved confidence or missing truth automatically. No propensity fit, inverse weights, weight ESS, balance-after-weighting or stability/sensitivity estimates were generated after that gate failed. The support tables are genuine data audits, not fitted causal weight diagnostics. We do not reuse the earlier bank-overlap ESS as if it were an action-policy ESS.

A defensible causal analysis would need much stronger decision-information measurement, validated potential-verdict inference and a credible model or experiment for future histories. A fixed-trajectory replay can be labeled as such, but [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452) already provide a richer dynamic-policy application. Model sophistication here would not establish originality or identification.
