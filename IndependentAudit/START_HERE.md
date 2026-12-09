# START HERE — Independent Audit of ChallengeSides

Audited 2026-12-08, 19:16–19:40 EST, against a hashed snapshot (`results/snapshot_sha256.txt`; re-verified unchanged at 19:32). No source file outside `IndependentAudit/` was modified. The 483 reserved games were never accessed.

## Final decision: **CONDITIONAL PASS — specific fixes required**

The central comparative result is real in these data, reproducible, and robust. The package overstates *how* it is supported and hides one unfavorable fact from its figures.

## Critical issues
None. No implementation error, invalid inference, or irreproducible headline.

## Important issues (HIGH; see ISSUES_AND_RECOMMENDATIONS.md)
1. **Post-selection:** the hypothesis was the sole significant test of five, re-tested on the same games. Its **pre-specified primary test (empirical smoother, H1) failed** (p=0.144). ChallengeSides frames this as "methods agree; smoother less conclusive."
2. **Adjustment dependence hidden in figures:** raw batting request rate *rises* at bank 1 (RR 1.03). The "21 % batting / 40 % fielding" and "~1 pp each" appear only after inning adjustment. The role contrast itself is robust (OR ratio 0.65–0.77 under every adjustment set, including none).
3. **Smoother uncertainty misattributed:** the wide interval comes from a crossed bootstrap that double-counts the game×team component (SE 0.133 vs 0.076 two-way), not from real team dependence. **Figure 6 FAILS** on this point.

## Other notable issues (MEDIUM)
- g-computation switches inventory on impossible states (65 % of bank-2 rows have no prior review); feasible-row RR ratio 0.766, unchanged in direction.
- The Bayesian analysis is a two-stage summary of the same fit (≈ GLS mean 0.621), not independent corroboration.
- Low-speed position-player screen: 25 % of flagged calls are real relievers. The correct exclusion (240 verified position-player calls) gives OR ratio 0.640.
- Holm 0.00175 is 7 × the Monte Carlo floor; report it as a bound.

## Verified results
Cohort and labels (raw rebuild, 0 mismatches) · raw rates · adjusted probabilities 4.79/3.77/2.76/1.64 % · RDs −1.02/−1.11 pp · RRs 0.788/0.597 · **OR ratio 0.643 [0.523, 0.792]** (exact; independent 0.646) · marginal RR ratio 0.758 · **Bayesian 0.622 [0.512, 0.754]** (exact; independent 0.624) · **wild-score p 0.00025** (as a bound; game and team clusters both ≤ 1.4e-4 independently) · **empirical 0.823** (point, own kernels) · low-speed (0.641) and anomaly (0.643) sensitivities · count-anomaly cause (source mis-coding of one pitch).

## Unverified / not re-run
7 of 10 robustness rows (taken from table) · team-deletion refits · Bayesian probability completion (0.742 / 0.711) · regression shared-grid RR 0.727 · legal ABS status of position-player pitching (Savant excludes it from *opportunities*; rule text not obtained) · technical outages · Lee et al. Section 6 verbatim.

## Readiness for TA review
**Ready for TA review once the three HIGH items are disclosed in TA_REVIEW.md and Figure 6 is corrected or flagged.** Not ready for poster use of Figures 1, 2, 4 or 6 as currently drawn.

## Files
| File | Content |
|---|---|
| `TA_BRIEF.md` | One-page assessment for the TA |
| `ISSUES_AND_RECOMMENDATIONS.md` | Ranked issue register with fixes |
| `SCIENTIFIC_AUDIT.md` | Overall argument, model disagreement, overfitting, baseball relevance |
| `STATISTICAL_METHODS_AUDIT.md` | Estimands, regression, Bayesian, wild score, smoothing, dependence |
| `DATA_PIPELINE_AUDIT.md` | Raw rebuild, counts, construction rules, count anomaly |
| `ELIGIBILITY_AUDIT.md` | Position-player proxies, sensitivity refits |
| `REPRODUCIBILITY.md` | Result-by-result verification table and run order |
| `FIGURE_AUDIT.md` | Figure-by-figure PASS/FAIL with exact corrections |
| `LITERATURE_AUDIT.md` | Lee et al., Pipping-Gamón et al., Savant; narrowest contribution |
| `FILE_MAP.md` | Directory classification and provenance chain |
| `scripts/01–07` | Audit code (writes only here) |
| `results/` | All audit outputs; `snapshot/` holds the frozen ChallengeSides copy |
