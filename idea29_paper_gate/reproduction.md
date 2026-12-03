# Reproduction and preservation

From `/Users/aryanmoore/Documents/Classes/STC220`, use the existing `analysis/.venv`. New scripts import the already-validated model functions; those source files are hashed and unmodified.

```sh
# Fresh package only: refuses to overwrite the frozen protocol.
analysis/.venv/bin/python idea29_paper_gate/scripts/freeze.py
analysis/.venv/bin/python idea29_paper_gate/scripts/remaining_interactions.py
analysis/.venv/bin/python idea29_paper_gate/scripts/standardized_rd.py
analysis/.venv/bin/python idea29_paper_gate/scripts/build_report.py
MPLCONFIGDIR=/private/tmp/stc220_idea29_gate_mpl analysis/.venv/bin/python idea29_paper_gate/scripts/figure.py
analysis/.venv/bin/python idea29_paper_gate/scripts/verify.py
```

For the existing frozen package, skip `freeze.py`; it intentionally refuses a second freeze. The other scripts deterministically replace files only within this package. The literature matrix is a manually reviewed reference document; it is not generated from outcome data. Logs record source hashes, frozen scope, numerical recovery diagnostics, old-file preservation and verification checks.

Only four missing joint interaction models were fitted. Two existing extended ridge fits were recovered once, with no retuning, solely to obtain coefficients/Hessians for standardized contrasts; saved evaluation probabilities matched exactly. The two baselines were not refit. No new inventory model, bootstrap loop, sequence definition or all-idea screen was run.

Reused inputs: `idea29_final_validation/logs/analysis_rows.pkl.gz`, `evaluation_predictions.pkl.gz`, prediction metadata, all prediction/equivalence/audit CSVs, and validated fitting functions. Existing inventory coefficient tables were copied for comparison only. Source hashes and the 144-check prior verification record are checked without rerunning its destructive/output-writing verifier. The prior package's audit and bootstraps remain available through `../idea29_final_validation/`.

All source observations are positively whitelisted. The 483 reserved game IDs are used only to verify exclusion, never to open their outcomes. The current package does not contain reserved outcomes and does not repurpose the reserved set. All results remain exploratory. `logs/final_verification.json` records preservation of the 3,015 earlier files covered by the snapshot, plus input and deliverable hashes. This verifies the declared workflow; it is not a sandbox-level audit of every possible file access.

The plot and Markdown tables are produced from CSVs. Reproduction requires the preserved source packages and existing software environment; it does not fetch new MLB data. Exact numerical compatibility is checked against saved predictions. No process automatically proceeds to a paper or future analysis after the final gate.
