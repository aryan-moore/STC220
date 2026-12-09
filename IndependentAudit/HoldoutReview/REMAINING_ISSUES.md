# Phase 4 review of the corrected release, and remaining issues

## Phase 4 checklist (corrected ChallengeSides release, docs 20:18, figures 20:17)

| Item | Status | Evidence |
|---|---|---|
| Raw batting 4.409% → 4.557% stated | ✅ | RESULTS_SUMMARY table (RR 1.034 [0.944, 1.132]); Figure 1 title "Raw batting rates are higher with one left" |
| Adjusted decline labeled model-dependent | ✅ | RESULTS_SUMMARY ("not a raw fact"; decomposition −1.081 + 1.229 = +0.148 pp); Figure 4 adjustment ladder |
| H1 nonsignificant, p = 0.144 | ✅ | RESULTS_SUMMARY, CORRECTION_LOG, Figure 3/6 notes (Holm 0.866) |
| Smoother uncertainty accurately described | ✅ | "Product weights add intersection noise"; two-way 0.823 [0.702, 0.966] vs. crossed [0.629, 1.078]. Mine: [0.704, 0.963]; the difference is within resampling and mask noise. Labeled post-audit, not a new H1 decision. |
| Corrected position-player estimate | ✅ | 240 calls / 0 requests; OR 0.639626 [0.521416, 0.784635] (mine 0.6396) |
| History-feasibility limitations | ✅ | UNRESOLVED_ISSUES #2, AUDIT_RESPONSE M1, TA_REVIEW ("does not guarantee fully feasible histories") |
| Bayesian not independent confirmation | ✅ | "Adds no independent sample"; Figure 3 rows labeled "same-data" |
| Bootstrap p without false precision | ✅ | 0/3,999 exceedances; "resolution floor", "not deterministic bounds"; one-sided MC tail bound reported |
| Figure 6 error removed | ✅ | New title "The crossed procedure adds variability; team clustering alone changes little"; game, team, two-way and crossed intervals shown |
| Poster-candidate figures accurate | ✅, with caveats | Fig 1, Fig 4 and `development_vs_holdout.png` match the numbers I verified. Captions say "associations", "odds-ratio ratios" and "not causal". Fig 3 is accurate but dense. |

**Minor documentation staleness (not errors in Codex's files, which I did not modify):**
- `ChallengeSides/RESULTS_SUMMARY.md` still says "all 483 protected games remain closed."
- That was true when written; `HoldoutValidation/TA_INTERPRETATION.md` explicitly notes the statement describes the earlier release state.
- Any poster or write-up should use the holdout wording instead.

## Remaining issues after the holdout

### Moderate (require qualification)

1. **Selection history.**
   - The endpoint was found during exploration. The originally designated primary (H1, the smoother) failed.
   - The holdout now supplies a clean, prespecified test of the *regression* endpoint. It does not rescue H1, and it does not validate the broader exploration family.
2. **Holdout not pristine.** The reserved games appeared in early full-season aggregate summaries (disclosed). It is a within-season random split, not an external or new-season replication.
3. **Self-sealed freeze.** The freeze is genuine by timestamps, hashes and session logs, but no third party held the hashes. The protocol was sealed by the same agent 13 seconds before unlock.
4. **Conditional, model-based estimand.**
   - The raw batting association is null or slightly positive in *both* samples.
   - The "both roles conserve" story depends on adjustment, especially for inning.
   - Only the *relative* fielding-vs-batting contrast is supported raw and adjusted.
5. **Imprecise magnitude.** The holdout CI (0.50–0.88) cannot distinguish the development size from a materially weaker effect.
6. **Dependence.** Game-only inference is less conservative. The development-style envelope still excludes 1 (upper 0.92, p = 0.016), but with less margin.

### Carried from the first audit (unchanged by the holdout)

- History feasibility and positivity: ~65% of bank-2 rows have no prior review.
- Position-player detection is a proxy.
- The penalty is fixed, not tuned (a feature, not a bug).
- Measurement: called pitch = "opportunity" is a proxy.
- No causal or strategic interpretation is supported.

### No integrity problems found

I found none of these: an implementation error, a protocol deviation, a post-hoc exclusion, a repeated test, or pooling.
