# Final decision: return to the challenge-inventory project

**I am revising the earlier recommendation. #29 is statistically defensible as a bounded validation note, but it is not our strongest main STC220 paper under the stated goal of a meaningful baseball-analytics contribution. Return to inventory, focusing on defensive selectivity and the observed request-quality/correction-rate tradeoff.** Do not frame either project as a causal coaching intervention or a first discovery of scarcity effects.

The new prediction test was the missing evidence. The family-change flag has not demonstrated useful incremental prediction beyond a rich current-pitch baseline. The original equivalence results are real but coarse:they exclude roughly 15–20% average rate changes, not all practically interesting differences. Quarter-point effects and important directional relationships remain unresolved. The exposure is a crude family-label change, not surprise, tunneling or perceptual adaptation. Its scientific motivation is plausible, but the result does not resolve those mechanisms.

## What the focused validation established

**Construction is sound within the measured proxy population, with a disclosed anomaly.** We rebuilt immediate within-PA delivery transitions, verified family definitions and unique review keys, and independently replayed regulation inventories without discrepancy. Of425,819 count-timing checks, one raw foul-row anomaly was found. That row is outside the modeled calls, but three later defensive nonrequests in the same PA enter the original cohort. An explicit sensitivity quarantines the whole PA:the association remains+0.13 pp[−0.07,+0.33], and the primary defensive forecast results remain effectively unchanged on exactly the same later evaluation rows. The original31,246/93,900 exploration samples remain visible. Complete technical availability/legal eligibility still cannot be authenticated.

**The average association is bounded, but not universally negligible.** Batting+0.02 pp[−0.60,+0.64] and defense+0.13 pp[−0.07,+0.33] meet the original±1/±0.5-point margins. Batting±0.5 fails;both primary±0.25 tests fail. In absolute terms, the 95% intervals allow roughly−6.0 to+6.4 batting requests and−0.7 to+3.3 defensive requests per 1,000 opportunities. That is a useful limit, not proof that every remaining effect is too small to matter.

**The flag adds little measured forecasting value.** The identical chronological evaluation samples contain14,574 batting opportunities/995 requests and 44,062 defensive/1,180. The baseline/extended primary scores and paired gains are:

| Role    | Variant                | Metric   |         Gain | Cluster95CI                | Upper95_relative_baseline   |
|:--------|:-----------------------|:---------|-------------:|:---------------------------|:----------------------------|
| Batter  | current_pitch_baseline | log_loss |  2.29594e-05 | [-3.88853e-05,8.4804e-05]  | 0.0494%                     |
| Batter  | current_pitch_baseline | brier    |  2.75583e-06 | [-1.67662e-05,2.22778e-05] | 0.0447%                     |
| Defense | current_pitch_baseline | log_loss | -3.50771e-06 | [-1.61034e-05,9.08797e-06] | 0.0145%                     |
| Defense | current_pitch_baseline | brier    |  1.83436e-06 | [-1.77714e-06,5.44586e-06] | 0.0303%                     |

Absolute log-loss gains are about 0.000023 batting and−0.0000035 defense. The two-sided conditional95% upper limits correspond to less than 0.05% and 0.015% of baseline log loss, respectively. The wider paired model-refit ranges have upper percentiles corresponding to about 0.094% and 0.061% of baseline log loss;they also do not demonstrate a stable useful increment. Brier gains are similarly tiny. No general score-equivalence margin was invented. These are limits for fixed pipelines, not guarantees about all models or future MLB seasons.

**Calibration remains imperfect.** Both role baselines underpredict the later average request rate and have calibration slopes around 0.8. The extension scarcely changes those diagnostics. We have not established a deployable request model, let alone an improvement over official Savant metrics. The point of the comparison is incremental feature value on identical rows.

**A small mean does not settle subgroups.** No formal role, direction or late-close interaction survives the five-test Holm correction. Some intervals allow meaningful differences. The late-close analysis is only a pressure proxy;we cannot claim an actual leverage-index result. These unresolved relationships prevent the sweeping conclusion that sequencing never influences challenges.

## Originality and the five substantive questions

1. **Direct prior study?** No exact matching transition-to-request incremental-prediction/equivalence study was located in inspected primary sources. That is provisional novelty, not proof of priority. Sequencing/expectation studies and geometry/context ABS prediction already exist.
2. **Beyond Savant?** We add a focused prior-current feature test and uncertainty analysis, not a replacement for its legal opportunities, expected decisions or value metrics. There was no official per-pitch head-to-head performance comparison.
3. **Meaningful question resolved?** We constrain large average request associations and one model increment. We do not resolve perceptual adaptation, surprise, all specific transitions, or the value of a sequencing strategy. The remaining claim is narrower than the motivating baseball story.
4. **Useful to an MLB analyst?** As a negative feature-screening result, possibly. As a tactical or player-development recommendation, no useful decision improvement has been established. Internal analysts could reproduce this small feature test readily.
5. **Strong undergraduate paper?** It could make a sound methods/equivalence paper if that were the priority. It does not offer the strongest substantive baseball contribution available to us, and dressing it up as a perception finding would exaggerate the evidence.

## Why inventory is the better alternative

Inventory addresses an actual scarce team resource and a direct behavioral tradeoff:how often teams request review, how successful selected requests are, and how many official corrections occur over available opportunities. Existing evidence finds fewer requests with one rather than two remaining(about−1.55 pp batting and−1.30 pp defense) and higher defensive selected success(+9.49 pp[4.45,14.53]). Strict common-context request gaps are much smaller, about−0.37/−0.45 pp. Those qualifications are part of the result, not appendices to hide.

The advantage is baseball relevance, not work already invested or a smaller p-value. Inventory has stronger prior-art overlap, and its broad premise is not novel. The defensible contribution is a careful descriptive replication/extension separating **selected accuracy from actual correction rate and opportunity composition**. Endogenous challenge history and unobserved confidence prevent an optimal-saving or causal scarcity claim. Returning to it does not magically establish originality;it gives us a more consequential, coherent measured question for this course.

**Suggested main-paper title:** *Challenge Scarcity and Defensive Selectivity in MLB's ABS System*.

**Central argument:** Raw challenge success cannot be interpreted alone:when inventory is low, requests are rarer and selected defensive success is higher, but those patterns must be evaluated alongside actual correction frequency, context overlap and endogenous game history.

**Focused outline:**(1) Scarce-review question and closest literature;(2) legal-opportunity proxy, original calls and inventory timing;(3) request frequency and selected-success contrasts;(4) observed correction frequency and strict common-context sensitivity;(5) practical interpretation, noncausal limits and independent replication. Use existing evidence;this decision does not authorize another broad inventory search.

Keep #29 as a short validation appendix or separate negative-result note. Its draft abstract and complete numerical package are retained. Do not keep expanding transitions until one becomes significant.

## Independent confirmation

All current results remain exploratory. Neither the July split nor a new model makes these previously inspected observations independent. Preserve all 483 protected2026 games assigned to the earlier project. A genuinely independent study would freeze hypotheses, definitions, bounds, model choices and evaluation window before collecting2027 MLB regular-season data, then verify rule/measurement comparability. The size needed for quarter-point batting precision must be planned explicitly;one new season is not guaranteed to resolve it. No future data were collected here.

The decisive assessment is therefore: **do not make #29 the main paper. Its null is legitimate, but its demonstrated contribution is too narrow to carry the larger baseball story we wanted. Return to the inventory selectivity/correction tradeoff with honest replication/extension framing.**
