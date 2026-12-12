# ISSUE REGISTER (ranked)

No **Critical** issue was found. No implementation error, invalid inference procedure, or result that fails to reproduce. "Blocks TA review" means the TA should not see the package without the fix. "Blocks poster" means do not use the affected claim or figure on a poster until fixed.

---
### H1 — The selected question is a re-test of a significant result; the pre-specified primary test failed (HIGH)
- **Where:** `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/primary_tests.csv` (test 3, p=0.00016); `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/hypotheses_and_analysis_plan.md` §1 (empirical smoother = "primary frequentist H1") and §3 (H2); `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/primary_tests.csv` (H1 p=0.144, H2 p=0.00025); `ChallengeSides/RESULTS_SUMMARY.md`, `TA_REVIEW.md`, `FINAL_ASSESSMENT.md` §2–3.
- **Evidence:** the role×inventory hypothesis was the sole significant test of five, was re-tested on the same rows as H2, and the empirical H1 for the same question failed. ChallengeSides calls H1 "less conclusive" and reports "methods agree."
- **Why it matters:** post-selection inference. Holm 0.00175 corrects only a 7-test family that already contained a known positive.
- **Fix:** in TA_REVIEW / RESULTS_SUMMARY state verbatim: "This hypothesis was identified in exploration, re-tested on the same games, and its pre-specified primary empirical test (H1) was not significant (p=0.144, Holm 0.87). The model-based test (H2) was significant. Confirmation requires the reserved games or a new season." Replace "methods agree" with "methods agree in direction; the pre-specified empirical test did not reach significance."
- **Changes conclusion?** No (the estimate stands). It changes its evidential status: exploratory, not confirmed. **Blocks TA review:** no, if disclosed. **Blocks poster:** any wording implying confirmation.

### H2 — Within-role magnitudes ("40 % vs 21 %", "~1 pp each") are created by inning adjustment; the raw batting reversal is hidden from all figures (HIGH)
- **Where:** `ChallengeSides/figures/01_*`, `02_*`; `RESULTS_SUMMARY.md` main table; `FIGURE_GUIDE.md`. Evidence in `IndependentAudit/results/indep_regression_ladder.csv` and `raw_rate_by_inning_group.csv`.
- **Evidence:** raw batting RR 1.034, after geometry+count 0.993, after +inning 0.789. Raw RDs are +0.15 / −0.55 pp. The OR ratio stays 0.65–0.77 throughout.
- **Why it matters:** a reader of Figure 1 will believe batting requests fall 21 % in the data. That is a model-standardized, inning-adjusted quantity.
- **Fix:** add raw rates to Figure 1 (or a companion panel); add one sentence plus a 3-row ladder table (none / +geometry+count / full) to the report; lead with the OR ratio (adjustment-robust) and present within-role RRs as "inning-adjusted."
- **Changes conclusion?** It strengthens the role-contrast claim and weakens the within-role magnitude claims. **Blocks TA review:** no. **Blocks poster:** Figures 1–2 as they stand.

### H3 — Smoother uncertainty is misattributed to "repeated teams"; Figure 6 is wrong and Figure 3 mixes variance methods (HIGH)
- **Where:** `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/grids.py` `Grid.run` (`gw*rng.poisson(1,...)[:,teamcodes]`); `ChallengeSides/figures/06_support_dependence.png` (right panel title); `03_method_reconciliation.png`; `RESEARCH_REPORT.md` §E; `FINAL_ASSESSMENT.md` §3; `TA_REVIEW.md` vulnerability 2.
- **Evidence:** `IndependentAudit/results/smoother_variance_parity.json` gives SE game 0.073, team 0.076, two-way 0.076, crossed 0.1335 ≈ √(V_g + V_t + V_pair) = 0.1276. Two-way interval [0.704, 0.963].
- **Why it matters:** the report's explanation of the key method disagreement is incorrect, and Figure 6 states it as a finding.
- **Fix:** retitle and redraw Figure 6's right panel with game, team, two-way and crossed intervals. Label the crossed estimator as conservative (double-counts game×team). In Figure 3 show both intervals for the empirical row or footnote the asymmetry. Keep H1's pre-specified result (p=0.144) as the formal result; do **not** re-declare H1 significant.
- **Changes conclusion?** No. It actually reduces the apparent disagreement, but that cannot be used post hoc as confirmation. **Blocks TA review:** Figure 6 should be corrected or flagged first. **Blocks poster:** yes, Figure 6.

### M1 — g-computation switches inventory on structurally impossible rows; bank contrast entangled with prior-review outcome (MEDIUM)
- **Where:** `ChallengeSides/code/core.py` `components()` (holds `since_review_opportunities`, `own_successes` fixed while setting L).
- **Evidence:** 64.9 % of bank-2 rows have no prior review, 0 % of bank-1 rows. On feasible rows (≥1 prior review) the RR ratio is 0.766 (`results/positivity_reviewed_target.json`). In that subset bank 2 = "last review succeeded," bank 1 = "a review failed."
- **Fix:** report the feasible-row standardization as a sensitivity. In limitations, state that the contrast cannot separate scarcity from feedback after a failed review.
- **Changes conclusion?** No. **Blocks:** neither.

### M2 — Bayesian analysis presented as corroboration; it re-summarizes the same fit (MEDIUM)
- **Where:** `FINAL_ASSESSMENT.md` §2 ("model-based regression, team hierarchy and wild-score inference agree"); `TA_REVIEW.md`.
- **Evidence:** posterior 0.622–0.624 equals the GLS fixed-effect mean of the stage-1 team estimates (0.621). Stage 1 is the same data and the same covariate model (`results/indep_bayes.json`).
- **Fix:** describe it as "a team-level summary of the same regression showing modest between-team heterogeneity (τ≈0.22)," not as independent agreement. Note that it is a two-stage normal approximation, not a pitch-level hierarchical model, and that ESS/R-hat do not apply (no MCMC).
- **Changes conclusion?** No. **Blocks:** poster wording only.

### M3 — Low-speed "position-player" proxy is 25 % false positive; the sensitivity is mislabeled (MEDIUM)
- **Where:** `analysis/abs_inventory_pitch_behavior_2026_12_01/prepare.py` (`possible_position_pitching`: median speed < 75); `ChallengeSides/code/robustness.py` spec `exclude_low_speed_proxy`; `RESEARCH_REPORT.md` §B.
- **Evidence:** 80/320 calls (and both of the 2 requests) belong to genuine pitchers with 0 PAs (Palmquist, Cosgrove, Yarbrough). 240 calls are verified position players with 0 requests. Savant excludes position-player pitching from opportunities.
- **Fix:** replace the sensitivity with "exclude 240 verified position-player calls" (OR 0.640 [0.521, 0.785]). Consider making it the primary exclusion, justified by the Savant definition, not by the estimate. Retitle as "low-speed screen."
- **Changes conclusion?** No (Δ ≤ 0.004). **Blocks:** neither.

### M4 — "Holm p = 0.00175" is a Monte Carlo resolution bound (MEDIUM)
- **Where:** `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/role_models.py` `wild_test` (B=3,999); `ChallengeSides/tables/historical_test_families.csv`.
- **Evidence:** p=1/(B+1); no bootstrap draw exceeded T. My B=99,999 run gives p ≤ 1e-5 (game) and ≤ 1.4e-4 (team).
- **Fix:** report "wild-score p < 0.0003 (no exceedances in 3,999 draws); Holm-adjusted < 0.002" rather than a point value. Add the team-cluster wild result.
- **Changes conclusion?** No. **Blocks:** neither.

### L1 — Figure 4 y-axis and population line (LOW)
- `figures/04_geometry_curves.png`: shared 0–100 % axis flattens the batting curves. The caption cites 188,289 calls, but the curves use the 117,671-call shared target. Fix: separate axes and a correct population line. Move to supplement. **Blocks poster:** yes, as drawn.

### L2 — Figure 1 and 2 titles imply within-team change (LOW)
- "Adjusted requesting decreases with one remaining challenge" → "Adjusted request probability is lower with one remaining challenge." Add between-role contrasts to Figure 2.

### L3 — Scope and lineage documentation (LOW)
- The 603 "training" games are unused and unexplained. The data lineage spans 8 derived files across 7 directories (FILE_MAP.md). Fix: one paragraph in METHODS listing the chain and stating exploration-only scope.

### L4 — Literature details from Lee et al. Section 6 unverified verbatim (LOW)
- The figures (146,725 / 7,381; "modest conservation"; inventory not split by role) came via a fetch summary. Re-read the PDF before citing. Lee calls conservation "modest," which tempers "established."

### L5 — Technical-outage eligibility unresolvable (LOW, data limitation)
- No pitch-level outage field. Keep it as a stated limitation.

---
**Most important single correction:** H2 + H3 together. Show raw vs adjusted rates, and fix the explanation and Figure 6 for the smoother's interval. Then state H1's pre-specified failure plainly (H1).
