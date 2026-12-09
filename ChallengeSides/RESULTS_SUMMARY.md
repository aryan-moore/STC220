# Results summary — raw, adjusted and historically selected evidence

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

**Decision: CONDITIONAL GO for a narrowly framed exploratory association project and TA review.**

## Directly observed versus adjusted

| analysis | role | two_percent | one_percent | RD_pp | RR |
|---|---|---|---|---|---|
| Raw observed groups | Batting | 4.409 [4.070, 4.748] | 4.557 [4.147, 4.967] | 0.148 [-0.261, 0.557] | 1.034 [0.944, 1.132] |
| Raw observed groups | Fielding | 2.549 [2.375, 2.723] | 1.999 [1.752, 2.245] | -0.550 [-0.749, -0.351] | 0.784 [0.711, 0.865] |
| Full model, role-specific targets | Batting | 4.787 [4.533, 5.040] | 3.770 [3.487, 4.053] | -1.017 [-1.404, -0.630] | 0.788 [0.716, 0.866] |
| Full model, role-specific targets | Fielding | 2.756 [2.640, 2.872] | 1.645 [1.503, 1.786] | -1.112 [-1.301, -0.922] | 0.597 [0.541, 0.658] |

The raw batting point estimate is an **increase**, +0.148 percentage points (RR=1.034 [0.944, 1.132]); its interval includes no difference. Fielding is −0.550 pp. The adjusted batting decrease is not a raw fact. Inning composition explains much of the sign reversal: symmetric decomposition gives batting **−1.081 pp within-inning association +1.229 pp composition =+0.148 pp raw difference**. These are descriptive accounting terms, not causal effects. Figure 1 makes the reversal visible; Figure 4 shows the fixed adjustment ladder.

The relative role contrast exists before adjustment: raw conditional OR ratio **0.753 [0.654,0.867]**; full adjusted conditional OR ratio **0.643 [0.523,0.792]**. All seven fixed ladder estimates remain below one. Adjusted relative decreases of 21.2%/40.3% and ~1 pp absolute declines are context/model-dependent. Adjusted fielding-minus-batting RD difference=-0.095 [-0.543, 0.354] pp; no larger absolute fielding decline is established. Raw RD difference is -0.698 [-1.154, -0.242] pp, a different description.

## Historical test status and corrected uncertainty explanation

This hypothesis was identified in exploration and re-tested on the same games. The subsequent plan designated the empirical smoother as primary frequentist H1; it was not significant (p=0.144291, seven-test Holm=0.865748). The model-based H2 was significant within that named family. H2 was also specified in that plan as an alternative primary test, rather than invented after H1 failed. Neither later Holm correction accounts for the full earlier search or converts these games into confirmation.

Empirical point RR ratio remains 0.823480. Historical H1 interval is [0.632,1.073], with estimated target weights and its prespecified crossed envelope. The earlier ChallengeSides fixed-target envelope was [0.635,1.067]. Post-audit **two-way fixed-target** SE=0.078001, interval **0.823 [0.702, 0.966]**, working p=0.018757; new crossed SE=0.131613, interval **0.823 [0.629, 1.078]**. The latter is a fresh-seed reproduction, not a change in point estimator. The major width difference is the variance procedure's intersection contribution, not evidence that repeated teams themselves materially widen uncertainty. These post-audit sensitivities do not retrospectively make H1 significant.

Bayesian 0.622 [0.512,0.754] is a two-stage team-contrast summary from the same observations and regression family. It adds no independent sample. Wild scores had zero exceedances in 3,999 game sign draws: plus-one p_MC=0.00025 (resolution floor), corresponding named-family Holm statistic=0.00175. These are not deterministic upper bounds for the underlying tail; see the methods.

## History and eligibility sensitivity

Prior-review target RR ratio=0.764 [0.664, 0.879]; the auditor's 0.766 was a marginal RR ratio from a slightly different model, not an OR ratio. This target retains 101,078 calls / 3,252 requests. It removes never-reviewed rows but does not establish complete history feasibility: reviewed bank-one rows with zero prior successes still lack a bank-two analogue with the same recorded history. The old geometry-grid mask also retains never-reviewed bank-two histories.

Excluding only the **240 identified position-player calls** (0 requests), retaining 80 low-speed genuine-pitcher calls (2 requests), gives OR ratio **0.639626 [0.521416,0.784635]**. Historical primary sample remains labeled for reproduction; its denominator is not a certified legal-opportunity census. Count-anomaly exclusion is negligible. Both contextual extensions remain inconclusive, with Holm=1.

**Narrow conclusion:** In these previously explored regulation games, the one-versus-two inventory association is relatively more negative for fielding than batting on the reported raw and adjusted odds/risk-ratio scales. The within-role 21%/40% declines and similar absolute changes are model-adjusted descriptions. They are not directly observed changes, causal scarcity effects, or independently confirmed findings.

Read [TA_REVIEW.md](TA_REVIEW.md), [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md), [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md), then the [technical report](RESEARCH_REPORT.md). No poster or slides were created; all 483 protected games remain closed.
