# Reproduction

Run from the repository root with the existing `analysis/.venv`. Every script writes only inside `abs_inventory_paper/`; source packages are imported/read without modification. The frozen whitelist is checked before analysis caches are used. No database query, new MLB download, leaderboard data extraction or reserved-outcome access is required.

```sh
# Fresh package only;refuses to overwrite an existing frozen protocol.
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/freeze.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/audit_prepare.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/coverage_audit.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/reproduce.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/reproduce_three_participants.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/unified.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/support_tables.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/verify_analysis.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/audit_report.py
MPLCONFIGDIR=/private/tmp/stc220_inventory_paper_mpl OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/figures.py
# Review/retain the recorded paper gate before constructing a manuscript.
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/build_paper.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/format_markdown.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/final_verify.py
```

For the current frozen package, skip `freeze.py`. The manuscript builder requires a recorded GO gate and passed analysis verification; it cannot silently create a draft under NO-GO. The gate, contribution and literature documents are authored assessments rather than outcome-generated decisions. Their content is preserved with artifact hashes.

Inputs are the original whitelisted inventory-discovery caches and result tables, the original context/geometry/fixed-effect infrastructure, the existing covariance implementation and the unchanged game split. Full paths and SHA 256 values are in `logs/input_manifest.json`. The data audit independently replays regulation inventory, checks original outcome denominators/review keys, rebuilds next 10 outcomes, and verifies all 148 original multiplicity results without refitting 148 models.

Six existing fits were reproduced: two role-specific opportunity models, two context-only selected-success models and two existing three-participant selected-success checks. Two prespecified geometry-conditioned selected sensitivities and six fixed bank-propensity fits complete the added models. No predictive search or further hypothesis expansion follows the paper gate. Known-PA omission is a fixed-weight point check only. An initial incomplete weighting run required a stable endpoint calculation and Newton convergence check for the same objective; see `logs/execution_notes.json`. Its interim artifacts were superseded.

Joint four-probability influence records and opportunity weights are saved per method/role in `logs/weights_*.pkl.gz`. They support independent recalculation of rates, identities, paired contrasts and clustered intervals. Propensity models store feature names, coefficients, balance and optimization/gradient diagnostics. Exact-cell support and harmonic-weight influences are reproduced independently. The verification logs distinguish analysis checks from final artifact/figure checks.

The package preserves all 3,063 earlier files covered by the size/mtime snapshot; critical inputs additionally have SHA 256 checks. This is a declared-workflow audit, not an operating-system proof of all possible file accesses. The 483 reserved IDs are used solely to check exclusion. All study outcomes remain exploratory; the saved manuscript does not claim independent confirmation.

Before submission, the author should review the paper's assumptions and wording, verify citations and course formatting, and confirm that the course accepts an exploratory replication/extension. Independent confirmation and policy valuation are future projects, not missing models to keep running now.
