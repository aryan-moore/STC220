# Late-game ABS research package

All new work is isolated here and in `analysis/late_game/`. Earlier artifacts remain unchanged; the 483 reserved games were not accessed.

- [Research proposal](research_proposal.md) — submission draft in a direct undergraduate voice.
- [Validated preliminary analysis](validated_preliminary_analysis.md) — reconstruction, all four probabilities, fitting uncertainty, alternative explanations, geometric checks and limitations.
- [Protocol draft](frozen_protocol_draft.md) and [machine-readable draft](frozen_protocol_draft.json) — ready for review/freezing; not executed.
- [Test-set ownership decision](test_set_ownership_decision.md) — one proposed H3 primary; earlier trajectory protocols preserved.
- [Literature and framing](literature_and_framing.md) — includes the newer dynamic-policy paper and narrower novelty claim.
- [Submission assessment](submission_assessment.md).
- [Verification report](verification_report.md), [data-quality audit](data_quality_audit.json), [query ledger](query_ledger.json), [design](validation_design.json), and [source manifest](source_manifest.json).

## Reproduction

Use the existing `analysis/.venv`; exact versions are recorded in [requirements.txt](requirements.txt). No network download or protected-data access is needed. Run from repository root:

```sh
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
analysis/.venv/bin/python analysis/late_game/late_game_prepare.py
analysis/.venv/bin/python analysis/late_game/late_game_analyze.py
analysis/.venv/bin/python analysis/late_game/late_game_report.py
analysis/.venv/bin/python -m unittest discover -s analysis -p 'test_*.py'
analysis/.venv/bin/python -m unittest discover -s analysis/late_game -p 'test_*.py'
analysis/.venv/bin/python analysis/late_game/late_game_verify.py
```

Preparation opens SQLite read-only with explicit 1942-game whitelists and reconstructs calls/inventories independently. Analysis rejects any ID outside training/exploration and never implements a final-evaluation stage. Frozen numerical transforms, bounded training models and all tables are retained. Late-game code is in a subdirectory so earlier top-level-source protection checks continue to work.

Publication figures are PNG plus editable SVG under `figures/`, with individual text captions. They show inning rates, early/late selection, raw/adjusted contrasts, inventory patterns, all geometric checks and support/influence. Main diagnostic outputs are `exploratory_adjustment_diagnostics.csv`, `geometry_sensitivity.csv`, `classification_transitions.csv`, `stratified_rates.csv`, `primary_player_support.csv` and all 1979 exact cluster-deletion refits.

Byte hashes protect 493 earlier files. Source DB size/mtime and original split hash are checked, rather than rereading or hashing the entire multi-gigabyte DB. Check manifests record current code/outputs and make no claim that statistical assumptions or causal identification have been proven. Deterministic numerical results should reproduce within floating-point tolerance; platform-dependent pickle/image/gzip metadata need not be byte-identical.
