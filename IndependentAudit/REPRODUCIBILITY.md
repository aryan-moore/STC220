# REPRODUCIBILITY

Environment: `analysis/.venv/bin/python` (Python 3.14; numpy 2.5.4, pandas 3.1.1, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0). All audit scripts write only to `IndependentAudit/results/`. Codex code was imported with `PYTHONDONTWRITEBYTECODE=1`, and a post-run `find -newer` confirmed no files changed in Codex directories.

Run order (from `~/Documents/Classes/STC220`):
```sh
analysis/.venv/bin/python -I IndependentAudit/scripts/01_rebuild_from_raw.py          # ~18 s
analysis/.venv/bin/python -I IndependentAudit/scripts/02_low_speed_proxy_and_anomalies.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python IndependentAudit/scripts/03_exact_reproduction.py   # ~40 s
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python -I IndependentAudit/scripts/04_independent_regression.py  # ~2 min
analysis/.venv/bin/python -I IndependentAudit/scripts/05_bayes_independent.py
analysis/.venv/bin/python -I IndependentAudit/scripts/06_smoothing_independent.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python IndependentAudit/scripts/07_smoother_variance_parity.py
```

**E** = exact reproduction with Codex's code or saved draws. **I** = independent implementation (conceptual replication on the same data).

| Result (as reported) | Status | My value | Type |
|---|---|---|---|
| Cohort 188,289 rows; role, bank and request labels | **VERIFIED** | identical, 0 mismatches | I (raw SQLite rebuild) |
| Raw rates by role × bank | **VERIFIED** | 4.41 / 4.56 / 2.55 / 2.00 % | I |
| Requests 1,849 / 755 / 2,357 / 746; overturns 942 / 352 / 1,364 / 435 | **VERIFIED** | identical | I |
| Adjusted probabilities 4.79→3.77 %, 2.76→1.64 % | **VERIFIED** | 4.787 / 3.770 / 2.756 / 1.645 (E); 4.79 / 3.77 / 2.76 / 1.65 (I) | E + I |
| Absolute changes −1.017 / −1.112 pp; difference −0.095 pp | **VERIFIED** | −1.017 / −1.112 / −0.095 (E); −1.02 / −1.11 / −0.085 (I) | E + I |
| Relative decreases 21.2 % / 40.3 % | **VERIFIED** | 21.25 / 40.33 (E); 21.4 / 40.2 (I) | E + I |
| OR ratio 0.643 [0.523, 0.792] | **VERIFIED** | 0.6434577 [0.5227, 0.7921] (E); 0.646 [0.526, 0.794] (I) | E + I |
| Marginal RR ratio 0.758 [0.655, 0.876] | **VERIFIED (point)**; interval taken from Codex table | 0.7577 (E); 0.760 (I) | E + I |
| Bayesian 0.622 [0.512, 0.754] | **VERIFIED** | 0.622 from saved draws (E); 0.624 [0.513, 0.758] by quadrature (I) | E + I |
| Wild-score p 0.00025; Holm 0.00175 | **VERIFIED, as a Monte Carlo upper bound** | T=24.79 (Codex); my T=24.32, p ≤ 1e-5 (game) and ≤ 1.4e-4 (team) | I |
| Empirical smoothing 0.823 | **VERIFIED (point)** | 0.82348 | I (own kernels on saved counts) |
| Empirical interval [0.632, 1.073] / [0.635, 1.067] | **REPRODUCED IN KIND** | crossed bootstrap SE 0.1335 → [0.627, 1.082] (different seed, B=600) | E-method, own draws |
| Low-speed exclusion → 0.641 | **VERIFIED** | 0.6411 | E |
| Count-anomaly exclusion → 0.643 | **VERIFIED** | 0.6435 | E |
| Ten robustness specifications 0.637–0.674 | **PARTLY VERIFIED** | Primary, low-speed and anomaly rows re-run exactly. The other 7 rows are read from `tables/robustness_conditional.csv`, not re-run. | E (partial) |
| Team-deletion range 0.624–0.666 | **NOT RE-RUN**. Consistent with my influence/cluster checks | — | — |
| Bayesian completion (0.742, 0.711) | **NOT INDEPENDENTLY VERIFIED** (optional supporting layer) | — | — |
| Regression shared-grid RR ratio 0.727 | **NOT INDEPENDENTLY VERIFIED** (taken from table) | — | — |
| Histories strictly lagged (no future info) | Verified by **Codex's** audit code (read and checked); not re-derived by me. Histories do not drive the result (ladder L5 → L6: 0.663 → 0.646) | — | Code review |

**Exact vs. conceptual:** a match under "E" shows the code does what the tables say. A match under "I" shows the result is not an artifact of Codex's particular spline/penalty/optimizer implementation. **Neither is independent replication.** Both use the same 1,339 games that generated the hypothesis.
