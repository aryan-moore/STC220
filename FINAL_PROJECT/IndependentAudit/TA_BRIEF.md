# Independent Audit — TA Brief (ChallengeSides)

**Verdict: CONDITIONAL PASS — specific fixes required.** An independent audit (separate from the Codex agent that ran the analysis), Dec 8 2026. Review materials only.

**Research question.** Is the association between having one (vs two) remaining ABS challenges and requesting a review stronger for fielding teams than for batting teams? The cohort is 188,289 adverse called pitches (58,503 batting / 129,786 fielding; 5,707 requests) in regulation innings of 1,339 explored 2026 games. The 483 reserved games were never accessed.

**What is statistically established (independently verified)**
- The cohort was rebuilt from raw Statcast/ABS tables with my own code. Every row's role, team, pre-pitch bank and request label matches (0 mismatches).
- Conditional fielding/batting inventory OR ratio **0.643 [0.523, 0.792]**. Exact reproduction, plus an independent unpenalized reimplementation giving 0.646.
- The direction holds **with no adjustment at all (0.753)** and under every adjustment set, every team deletion (0.624–0.666), clustering by team (wild score p ≤ 1.4e-4), and the Bayesian team summary (0.624 [0.513, 0.758], prior-insensitive).

**What remains uncertain**
- **Within-role magnitudes.** "Fielding −40 %, batting −21 %, ~1 pp each" exists only after inning adjustment. Raw batting requests *rise* (4.41 → 4.56 %), a Simpson-type reversal because bank 1 occurs late in games. No figure shows this.
- **Evidential status.** The hypothesis came from exploration and was re-tested on the same games. Its **pre-specified primary test (empirical smoother, H1) failed** (p=0.144). Holm 0.00175 covers a 7-test family only and is a Monte Carlo floor.
- **Mechanism.** Bank 1 always follows a failed review, so scarcity and feedback after failure are not separable.

**Main strengths.** Correct inventory/role construction; careful conditional-vs-marginal estimand labeling; fixed, unpenalized target terms; conservative clustered intervals (dependence inflates SEs only ~15 %); extensive disclosed sensitivity checks; no evidence of specification shopping or future-information leakage.

**Main weaknesses.**
1. Adjustment-dependent within-role effects presented as headline facts.
2. The smoother's wide interval is attributed to "repeated teams," but it comes from a crossed bootstrap that double-counts (two-way SE 0.076 vs 0.133). Figure 6 states the wrong explanation.
3. The Bayesian layer re-summarizes the same regression; it is not corroboration.
4. The low-speed position-player screen is 25 % false positive (real relievers). Effect on the estimate ≤ 0.004.

**Most important correction.** Show raw vs adjusted rates (Figures 1–2) and lead with the adjustment-robust OR ratio. Correct the smoother-uncertainty explanation and Figure 6. State plainly that H1, the pre-specified primary test, was not significant.

**Three questions for the TA**
1. Given that batting raw rates rise and the batting decline appears only after inning adjustment, should the headline be the conditional OR ratio alone, with within-role RRs as secondary, inning-adjusted descriptions?
2. Is it acceptable to present this re-tested exploratory result, with its failed pre-specified primary test, as the project's main finding, provided it is explicitly labeled hypothesis-generating?
3. With bank 1 always following a failed review, should "conservation" be renamed (e.g. "lower request propensity after a lost challenge"), since scarcity and post-failure feedback cannot be separated?
