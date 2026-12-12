# Response to the independent audit

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

The audit's data rebuild and conceptual reproduction are valuable checks on implementation, not independent outcome confirmation. We read the scientific, statistical, data/eligibility, figure, literature, reproducibility and issue reports, plus scripts02/03/04/06/07 and the cited historical plans/results. Original files, including unsuccessful execution history, remain archived. No protected outcomes were opened.

## Finding-by-finding decisions

### H1 / user Issue2 — Accepted, with historical clarification

H1 was a designated primary frequentist test and did not reject: p=0.144291, Holm=0.865748. The question followed exploratory screening and uses the same games. The same frozen plan also designated H2 as an alternative primary, so it was not created only after H1 failed. We cannot infer the user's sole motive from file history. Global search correction and independent confirmation are absent.

**Evidence:** `sources/corrections_analysis_plan.md; original five/seven plans and test tables; TA_REVIEW.md; RESEARCH_REPORT.md §E`.

### H2 / user Issue1 — Accepted

Raw batting has a positive, uncertain point association; adjusted batting is negative. Independently recounted requests/denominators, fit one seven-stage fixed-basis ladder, and calculated exact inning decomposition. The major shift is on adding inning; histories attenuate the full decline. All stage role OR ratios remain below1. Adjustment is not automatically causally valid.

**Evidence:** `tables/raw_probability_effects.csv; raw_adjusted_comparison.csv; adjustment_ladder_*.csv; inning_decomposition.csv; Figures1,2,4`.

### H3 / user Issue3 — Partially accepted; original explanation withdrawn

The product bootstrap adds intersection variability and the old Figure6 interpretation was wrong. Analytic two-way SE 0.0780 and independent bootstrap-combination0.0770 match the auditor's~0.076 in kind; crossed~0.132. We dispute the blanket claim that crossed resampling is always invalid: formulas and fixed simulations show conservatism depends on variance structure. This is not double-counting target-weight estimation. Historical H1 remains nonsignificant; narrower intervals are post-audit sensitivities.

**Evidence:** `code/correction_variance.py; tables/smoothing_variance_*.csv; verification/smoothing_variance_diagnostics.json; METHODS_AND_ASSUMPTIONS.md; Figures3,6`.

### M1 / user Issue4 — Partially accepted; feasibility remains unresolved

Verified~65% of bank-two rows had no prior review; none of bank-one did. All bank-two regulation histories have no failure, so 65% specifically describes no review, not no failure. The auditor's0.766 is marginal RR ratio; our original-model target sensitivity gives0.763704 [0.663537,0.878991]. It retains101,078 calls/3,252 requests. A prior-review screen is insufficient for full feasibility because reviewed zero-success bank-one histories cannot also be bank-two histories. Nor does the old geometry common mask fix history support. We do not introduce another selected restriction.

**Evidence:** `tables/prior_review_target_*.csv; history_composition.csv; grid_history_overlap.csv; RESEARCH_REPORT.md §G`.

### M2 / user Issue5 Bayesian — Accepted, with model distinction

Bayesian results use the same outcomes and an overlapping regression family. Stage1 has team-specific slopes, so it is not literally the common-slope primary fit, but does not supply independent evidence. Reworded all comparisons as same-data summaries; completion remains explicitly approximate and optional. Direct quadrature/draws are not MCMC.

**Evidence:** `METHODS_AND_ASSUMPTIONS.md; RESEARCH_REPORT.md §§C,E; corrected Figure3`.

### M3 / user Issue6 position players — Accepted; identity check strengthened

Recomputed320 low-speed calls; official MLB identity metadata agrees with 30 position-player and 3 pitcher classifications, with permitted-game batting evidence. Only240 identified position-player calls are removed in the added sensitivity: OR 0.639626 [0.521416,0.784635], n188,049/all 5,707 requests. The80 genuine-pitcher calls contain both flagged requests and remain. Original full cohort and 320-screen sensitivity stay transparently historical; no silent primary-sample replacement.

**Evidence:** `sources/mlb_player_identity_response.json; tables/eligibility_identity_evidence.csv; position_player_excluded_records.csv; legitimate_pitcher_screen_records.csv; verified_position_player_sensitivity.csv`.

### M4 / user Issue5 wild precision — Partially accepted; bound claim disputed

Verified0 exceedances in 3,999 draws at both game and team units. Plus-one p_MC0.00025 and named-family Holm statistic 0.00175 are resolution-limited statistics, not deterministic upper bounds. A one-sided95% binomial conditional-tail bound is0.000748840; scaled sevenfold0.005241879. The auditor's different-model99,999draw experiment is reported separately, not pooled as additional draws or confirmation.

**Evidence:** `tables/wild_score_resolution_audit.csv; code/corrections.py wild(); METHODS_AND_ASSUMPTIONS.md`.

### L1 / user Issue7 Figure4 — Accepted

Geometry curves moved to SupplementS2, with explicit separate0–30%/0–75% axes,117,671-call/3,755-request target, and historical crossed-band caveat. Replaced main Figure4 with the more relevant adjustment ladder.

**Evidence:** `figures/04_adjustment_ladder.*; figures/supplementary/S2_geometry_curves.*; FIGURE_GUIDE.md`.

### L2 / user Issue7 Figures1–2 — Accepted

Figure1 now displays raw and adjusted four probabilities, observed request/call denominators and uncertainty, with associational wording. Figure2 shows signed raw/adjusted effects and direct between-role contrasts, rather than inferring a difference from separate intervals.

**Evidence:** `figures/01_challenge_probabilities.*; 02_absolute_relative_scales.*; tables/corrected_figure_plot_values.csv`.

### L3 / user Issue7 lineage — Accepted

Documented exploration-only scope,603 unused training games,483 protected outcomes, all cached data/code dependencies and the separate correction plan. No new raw-data rebuild was necessary or performed.

**Evidence:** `METHODS_AND_ASSUMPTIONS.md; START_HERE.md; sources/input_hashes.json`.

### L4 / user Issue8 literature — Accepted; direct source review completed

Re-read Lee §6 directly in the primary full-text HTML (not a summary): it reports146,725/7,381, role-specific geometry rates and modest pooled inventory differences, without our direct interaction test in that section. Re-read Pipping-Gamón's model/calibration. Contribution is narrow; no first-discovery claim.

**Evidence:** `LITERATURE_REVIEW.md; linked primary sections`.

### L5 / user Issue6 outages/rules — Partially resolved

Pitch-level outages and exhaustive roster eligibility remain unresolved. Beyond Savant's analytical definition, the official MLB/Savant dashboard explicitly states challenges are unavailable while a position player pitches; the audit had not found this source. Rulebook PDF search did not locate ABS text, so no rule number is invented.

**Evidence:** `LITERATURE_REVIEW.md; ROBUSTNESS_AUDIT.md; official dashboard and metric links`.

### User Issue6 count anomalies — Accepted

Rechecked the audit's context and three nonrequest rows at 824212/PA43/pitches5,7,9. Source miscoding is plausible but not rewritten as certified truth. Exclusion changes0.643457742 to 0.643457776. No missing record is fabricated.

**Evidence:** `tables/excluded_regulation_reviews.csv; original robustness_conditional.csv anomaly row; IndependentAudit/results/count_anomaly_*.csv`.

### User Issue7 remaining figures — Accepted

Figure3 shows historical H1 status, same-data Bayesian labels and both empirical procedures; Figure5 adds identified240-call exclusion and labels the 320-call screen; Figure6 is fully replaced. S1 keeps conditional-test/marginal-estimate distinction. Every numeric plot value is logged and checked; all eight rendered figures are inspected.

**Evidence:** `FIGURE_GUIDE.md; sources/figure_manifest.csv; tables/corrected_figure_plot_values.csv; verification/visual_inspection.json`.

## Additional mathematical clarifications

- A conditional OR interaction is a useful specified estimand, not the only “clean” comparative scale. Marginal RR and RD contrasts are also meaningful when their populations/targets are stated; no scale is immune to selection/confounding or makes two role populations exchangeable.
- In regulation, all bank-two rows have no failed review. The~65% number is specifically no prior review. Bank one does not imply the last review failed, because later retained successes can occur.
- The original two-stage Bayesian exp(mu) is the exponentiated **mean log-OR contrast**, not an arithmetic mean of team OR ratios. It remains a same-data model summary.
- Matching point directions or overlapping intervals is not a formal test of estimator agreement. No paired estimator-difference test or independent replication is claimed.

## Decision

**CONDITIONAL GO** for the corrected narrow exploratory project and TA review, with remaining issues in [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md). The raw reversal, historical H1 failure and uncertainty-method sensitivity are now central, not hidden in a supplement. Neither significance nor the selected topic was optimized during these corrections. No poster or slides were created.
