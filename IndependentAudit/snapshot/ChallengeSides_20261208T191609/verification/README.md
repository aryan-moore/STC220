# Completed verification

Final numerical audit: **PASS — 287 automated checks**. Run `code/verify.py` from the project root using the existing environment; see `../START_HERE.md` for commands. Exact results are in [final_checks.json](final_checks.json) and [verify.log](verify.log).

- Independently replayed 390,457 regulation event rows against the separate authorized review ledger; no inventory, original-role/request, prior-success or prior-opportunity mismatches.
- Independently recalculated geometry, fit the primary objective with BFGS, reconstructed clustered SEs, and checked nonlinear gradients by finite differences.
- Recomputed standardization from saved coefficients, empirical points and intervals from grids/draws, posterior summaries from 1,200 coherent draws, and all effect identities.
- Verified all ten fixed specifications, all 30 team deletions, three game and two catcher deletions, the wild-score calculation, and all three named Holm families.
- Matched reconciliation tables to model outputs, checked figure inputs and PNG resolution/SVG validity, required documents and links, source hashes and the frozen specification.
- Preserved metadata for 8,233 pre-existing files, and matched content hashes for seven selected source inputs. All 483 protected game IDs remain outside the analysis; no protected outcome file or raw database was opened.

## Visual inspection

Individually inspected all six main figures and supplement S1 using reduced-size previews of the delivered PNGs. Checked units, role colors, error bars, labels, captions, support restrictions, and spacing. Corrected an overlapping Figure 1 annotation and the Figure 6 legend. Re-inspected both corrections and the final updated S1. Original 300 dpi PNGs and SVG companions remain in `../figures/`; `previews/` contains inspection copies only.

## Execution history and implementation correction

The first participant fit was interrupted because its generic sparse solve was slow. The equivalent Schur solver completed the unchanged objective and passed a real-data Hessian solve check. Historical `robustness.log` retains the interruption; completion JSON and final tables identify successful outputs.

Final inspection also found omitted region main terms in the first Extension B implementation. The corrected fit includes all four region/role-region nuisance terms required by the frozen specification. The final joint p=0.752099 (Holm=1); the initial incomplete p=0.860 is superseded. `distance_correction.log` and `distance_extension_fit.json` record the successful correction. The primary model and ten robustness results did not change.

## What remains unresolved

Passing these checks verifies recorded calculations and implementation consistency. It does not certify every official eligibility exception, identify a causal resource effect, correct the entire historical hypothesis search, guarantee clustered interval coverage, or turn the Gaussian Bayesian completion into an exact pitch-level posterior. The recommendation remains **CONDITIONAL GO for TA review**.
