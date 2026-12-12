# SCIENTIFIC AUDIT — overall argument, selection history, baseball relevance

## 1. What the evidence supports
**Supported (verified, robust):** the one-vs-two-remaining association with requesting is relatively stronger for fielding than for batting.
- Conditional OR ratio: 0.643 (exact reproduction) and 0.646 (independent reimplementation).
- Every adjustment set from none (0.753) to full stays below 1, and every interval excludes 1.
- Every team deletion gives 0.624–0.666.
- The wild score test is significant at both game and **team** clusters.
- Dependence inflates SEs only ~15 %.

**Not robust / model-dependent:**
- *"Batting requests fall 21 %."* Raw batting rates *rise* (RR 1.03). The decline appears only after adjusting for inning (Simpson-type structure: bank 1 is concentrated late, and late innings have higher request rates).
- *"Absolute decreases are both ≈1 pp."* Raw: +0.15 vs −0.55 pp.
- The full-role standardization switches L on rows where bank 1 is impossible (65 % of bank-2 rows had no prior review). Restricting to feasible rows leaves the RR ratio at 0.766, so the direction is unaffected.

**Not supported (and correctly not claimed by Codex):** causation, scarcity mechanism, optimality, intent, run value.

## 2. Model disagreement
| | Point | Interval | Notes |
|---|---|---|---|
| Regression, shared grid | 0.727 | [0.618, 0.856] | two-way sandwich |
| Bayesian completion, shared grid | 0.711 | [0.617, 0.818] | derived from the same regression |
| Empirical smoother, shared grid | 0.823 | [0.635, 1.067] crossed / **[0.704, 0.963] two-way** | different estimator |

**The interval disagreement** ("smoother includes 1") is mainly a variance-estimator artifact: the crossed bootstrap double-counts. It is not real team dependence.

**The point-estimate gap** (0.727 vs 0.823) is within sampling error. Exact-inning smoothing does *not* close it (0.855). It likely reflects coarser adjustment and functional form (constant conditional OR vs. cell-varying RR).

Different effect scales are **not** the cause, because these are all marginal RR ratios. Partial pooling contributes little: Bayesian ≈ regression.

## 3. Overfitting, post-selection and multiple testing
Evidence from the file system and protocols:
1. **How the question was selected:** a long exploratory program on the same 1,339 games (`abs_research_100_ideas/`, dozens of `analysis/` and `results/` directories, `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/`, `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/07_abs_spatial_challenge_extension/`, causal feasibility work). The ABS_FIVE_FOCUSED protocol (Dec 8, "frozen after the support audit … earlier project inventory … results are already known") tested role × inventory as 1 of 5 (p=0.00016). It was the **only** one of five significant.
2. **Re-testing:** the same hypothesis on the same rows was re-entered as H2 in a new seven-test family the same afternoon (p=0.00025, the MC floor; Holm 0.00175). The pre-specified **primary frequentist H1, the empirical smoother, failed** (p=0.144). ChallengeSides was then created around the significant result. The user's own request text to Codex calls it "our established primary finding." **The final question was chosen because it was significant.**
3. **Specification changes after outcomes:** the month → continuous-day change was justified by a *prediction* defect and changes the estimate by 0.0004. The structural correction (dropping review totals) was made before new outputs, per the addendum. I found **no** evidence of specification shopping for the OR ratio, and robustness rows are all similar.
4. **Smoothing/support tuning:** fixed in the plan before fitting; ±25 % bandwidths reported. No evidence of tuning.
5. **Future information:** histories use strictly earlier reviews (searchsorted `left`; verified in Codex code). Bank is pre-pitch. No leakage found.
6. **Chronological validation:** not needed. No predictive claim is made. The prediction audits concern unrelated questions.
7. **Multiplicity scope:** Holm families of 5 and 7 cover only those families. **Neither the 0.00081 nor the 0.00175 adjustment accounts for the hundreds of earlier exploratory analyses or for re-testing the same hypothesis.** Reanalysis of the same games, by any method, is not validation.

Mitigating: the effect is large relative to its SE (z ≈ 4.3–5.0) and stable across all specifications. A naive Bonferroni over even ~200 looks (needs p < 2.5e-4) would be met by the asymptotic score p (≈1e-6), but only borderline by the reported Monte Carlo p of 0.00025, which is a resolution floor. Such a correction is illustrative only, because the number of earlier looks is not countable. The **only** valid confirmation is the 483 reserved games or the 2027 season. I did not open the reserved games.

## 4. Baseball relevance
- **40 % vs 21 % relative** sounds large. In absolute terms both are ~1 request per 100 adverse calls (~10–11 per 1,000), and the roles are indistinguishable on that scale. Each team-game has ~22 batting and ~48 fielding adverse calls, ~29 % of them at bank 1 (≈6 batting and ≈14 fielding). A 1 pp difference therefore amounts to roughly 0.06 + 0.14 ≈ 0.2 requests per team-game.
- **Different populations:** batting opportunities are called strikes and fielding opportunities are called balls. Base rates differ (4.4 % vs 2.5 %), geometry differs, and the decision-maker differs (batter vs mostly catcher). A larger *relative* drop on a lower base rate is partly a scale property. The OR-ratio interaction is the only cleanly comparative quantity.
- **Not actionable as is:** no measure of whether forgone requests would have succeeded, their leverage, or the future value of the saved challenge. Whether fielders over-conserve or batters under-conserve is undetermined. Pipping-Gamón's policy work suggests the binding constraint is overturn probability vs. option value. That would require modelling P(overturn | pitch) for unrequested pitches and the run value of each call.
- **Needed for strategic claims:** (i) overturn-probability calibration on unrequested calls, (ii) run/win value of each call and the remaining-inventory option value, (iii) a policy comparison like Pipping-Gamón's, split by role and inventory, (iv) out-of-sample confirmation.

## 5. Verdict
**CONDITIONAL PASS — specific fixes required.** The central comparative claim is reproducible, survives independent reimplementation, team-level inference and every adjustment set. No implementation error was found. But the package (a) presents adjustment-dependent within-role magnitudes as headline facts while hiding the raw batting reversal from all figures, (b) misattributes the smoother's uncertainty (Figure 6 is wrong), and (c) frames a post-hoc re-prioritization (failed pre-specified H1 → significant H2) as multi-method agreement, including a Bayesian layer that is not independent. All are fixable with wording, tables and figure changes, without new hypothesis searches.
