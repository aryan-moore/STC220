# Independent holdout validation audit: start here

**Verdict: CONDITIONAL PASS.**

- Codex's one-time 483-game holdout test was genuinely frozen before access, executed once, and reproduced **exactly** by my independent code from raw data.
- Result: holdout OR ratio **0.666 [0.502, 0.883]**, p = 0.005, against development 0.643 [0.523, 0.792].
  - The direction reproduced.
  - The prespecified CI excludes 1.
  - The magnitude is descriptively compatible but imprecise.
- Qualifications:
  - The raw batting rate again does not decline.
  - The freeze was self-sealed.
  - The holdout is a within-season split.

## Read in order

1. [TA_SUMMARY.md](TA_SUMMARY.md): the seven questions and the verdict.
2. [FREEZE_AUDIT.md](FREEZE_AUDIT.md): Phase 1 (specification checklist, hashes, timestamps, session-log check).
3. [HOLDOUT_REPRODUCTION.md](HOLDOUT_REPRODUCTION.md): Phase 2 (cohort rebuild with 0 mismatches; refits).
4. [RESULTS_COMPARISON.md](RESULTS_COMPARISON.md): Phase 3 (questions A/B/C; raw-vs-adjusted batting, exploratory).
5. [REMAINING_ISSUES.md](REMAINING_ISSUES.md): Phase 4 release checklist and remaining limitations.

## Scripts (`scripts/`)

Run each from the STC220 root with `analysis/.venv/bin/python`.

- `H01_rebuild_holdout.py`: raw SQLite (read-only) → holdout cohort and row-level comparison with Codex.
- `H02_refit_holdout.py`: frozen-spec refit with my own optimizer and sandwich, a separate-implementation refit, the matched development comparator, and the multiway sensitivity.

## Tables (`tables/`)

- `holdout_comparison_summary.csv`: all estimates side by side.
- `indep_holdout_rebuild.json`: funnel and mismatch counts.
- `indep_holdout_counts.csv`, `indep_holdout_raw_rates.json`: raw counts and rates.
- `indep_holdout_refits.json`: all refits.
- `indep_holdout_cohort.pkl.gz`: my rebuilt cohort.
- `snapshot_sha256_ChallengeSides.txt`: 221 hashes. `ChallengeSides` still matches all of them at the end of the review.
- `fig_previews/`: downscaled review copies only; the originals are untouched.

## Scope compliance

- No Codex files were modified, and no new hypotheses, subgroups or tuned models were introduced.
- No pooled inference was run, and no poster was made.
- Two sensitivities are labeled non-prespecified:
  - the multiway-envelope uncertainty;
  - the separate-implementation refit, an implementation check only.
- The raw-vs-adjusted batting comparison is labeled secondary and exploratory.
