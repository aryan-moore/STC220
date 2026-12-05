# Three simple baseball beliefs

Start with [final_decision.md](final_decision.md). H1 is a **CONDITIONAL GO for a narrow descriptive-null project**, while H2 and H3 are **NO-GO**. None currently provides a demonstrably stronger replacement for the finished ABS poster.

The requested [literature review](literature_review.md), [feasibility/estimands](feasibility.md), [raw and adjusted results](three_hypotheses_results.md), scripts and figures are included. There is one PNG/PDF scientific figure per hypothesis. All six seasons and all prespecified outcomes and robustness checks are reported; no subgroup or cutoff was selected from the estimates.

To reproduce from the repository root with the existing environment:

```sh
OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python simple_baseball_beliefs/scripts/run_all.py
```

This uses read-only `Data/MLB.sqlite` queries, processing each season separately, and the existing fixed-effects absorption function in `finalist_validation/scripts/models.py`. All writes stay in this folder. Six independent public-feed checks reuse cached feeds where available and download only individual 2025 games otherwise; they are sequence audits, not an extra effectiveness sample.

Scripts run in order:

1. `common.py` freezes pre-existing file metadata and poster hashes on first use.
2. `prepare.py` extracts actual PA sequences and context separately for 2021–2026, excluding all protected IDs before reading outcomes. The initial PA-opening extraction flow is retained. `event_states()` in `common.py` sets the terminal-event base-out transition used in the final models.
3. `models.py` fixes development support from covariates/exposure counts, fits raw differences and interpretable fixed-effects regressions, and repeats the same specifications by season. No predictive model or tuning sweep is used.
4. `sequence_audit.py` checks selected events against independent public feeds.
5. `report.py`, `figures.py` and `verify.py` produce the final artifacts and verification record. The verification step also refreshes the final event-state eligibility tables from keyed source rows.

`results/estimates.csv` contains coefficients, CIs, sample sizes, cluster counts, residual information, projection/absorption diagnostics and practical-null flags. `primary_results_readable.csv`, `raw_group_rates.csv`, `cohort_counts.csv`, `sample_support.csv`, `missingness.csv` and `development_composition.csv` provide direct review tables. Saved cohort/pair pickles preserve actual keys and permit independent arithmetic checks. These are repository-dependent reproductions, not a complete redistribution of the raw database.

Important limitations: an in-zone pitch is not necessarily well-commanded; contact tracking and scorer error labels are imperfect; same-pitcher continuation and state restrictions select observations; and the existing data cannot be certified as a genuinely unexamined validation sample. All estimates are exploratory associations. Later seasons are chronological replications, not independent confirmation.

The 483 previously protected games remain excluded. The finished poster is never rebuilt. `logs/verification.json` checks prior-file preservation, poster hashes, sequencing, raw arithmetic and regression diagnostics. `logs/protocol.json` records the pre-fit definitions and design clarifications. `logs/environment.json` and `logs/input_manifest.json` record environment/source fingerprints.
