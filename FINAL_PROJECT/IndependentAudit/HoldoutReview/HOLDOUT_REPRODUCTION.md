# Phase 2: Independent reproduction

**Result:** I reproduce the holdout cohort exactly and the primary estimate to ~10⁻¹² from raw data, using my own code. I found no model changes, post-hoc exclusions, repeated fits or result-dependent adjustments.

## 1. Cohort rebuilt from raw SQLite (`scripts/H01_rebuild_holdout.py`)

**Method**
- The database was opened read-only (`mode=ro`, `query_only`), filtered to the 483 `reserved_confirmation` IDs.
- My own loop-based bank replay: start at 2; a failed review decrements the bank after that pitch; regulation innings only.
- I then labeled roles, applied the frozen eligibility rules, and computed histories myself before the 30-ID exclusion, as the protocol requires.

**Source integrity**

| Check | Result |
|---|---|
| Raw pitches / games / reviews | 142,483 / 483 / 2,142, matching Codex's query ledger |
| `abs_games.has_abs` | true for all 483 games |
| Per-game review totals vs. `abs_games` | match |
| Duplicate pitches or reviews | 0 |
| In-progress reviews | 0 |
| Unmatched reviews | 0 |
| Chronology reversals | 0 |
| Challenger-role or zero-bank inconsistencies | 0 |

**Funnel**

| Stage | Mine | Codex |
|---|---|---|
| Regulation | 140,775 / 2,100 req | 140,775 / 2,100 |
| Ordinary original calls, after fielder rule | 72,515 / 2,099 | 72,515 / 2,099 |
| Own bank ≥ 1 (historical) | 67,776 / 2,099 | 67,776 / 2,099 |
| − 30 frozen position IDs | **67,743 / 2,099** | **67,743 / 2,099** |
| − anomaly keys (development-only keys) | 0 removed | 0 removed |

- My stage order differs (geometry before the fielder rule), but the end points agree. 80 rows were dropped by the same-game fielder rule, and 33 rows (0 requests) by the 30 IDs.

**Row-by-row comparison with Codex's `holdout_analysis_rows.pkl.gz`**
- 67,743 vs. 67,743 rows; 0 rows only in mine, 0 only in Codex's.
- **0 mismatches** in role, team, own bank, other bank, request, own successes, opponent successes, opportunities before, and opportunities since last review.
- Geometry M recomputed from plate and zone coordinates: maximum absolute difference 1.4 × 10⁻¹⁴.
- All 483 games contribute (966 team-games).

## 2. Raw counts (`tables/indep_holdout_counts.csv`)

| Role | Remaining | Opportunities | Requests | Rate |
|---|---|---|---|---|
| Batting | 2 | 14,787 | 672 | 4.545% |
| Batting | 1 | 5,996 | 277 | 4.620% |
| Fielding | 2 | 33,173 | 868 | 2.617% |
| Fielding | 1 | 13,787 | 282 | 2.045% |

- These are identical to Codex's `holdout_role_inventory_counts.csv`.
- All prespecified adequacy gates pass. The smallest cell is batting with one left: 5,996 opportunities and 277 requests.

## 3. Refits (`scripts/H02_refit_holdout.py`, `tables/indep_holdout_refits.json`)

| Fit | OR ratio | 95% CI | p | SE (log) |
|---|---|---|---|---|
| Codex primary (logged) | 0.665698 | [0.501669, 0.883360] | 0.004904 | 0.143975 |
| **Mine: frozen design, own L-BFGS + Newton optimizer, own Hessian/influence/game sandwich, t482** | **0.665698** | **[0.501669, 0.883360]** | **0.004904** | 0.143975 |
| Mine: separate implementation (own patsy natural-spline design, unpenalized GLM, own sandwich) | 0.6499 | [0.4898, 0.8624] | 0.0029 | 0.143992 |
| Matched development, my refit (Codex: 0.639626 [0.537613, 0.760995]) | 0.639626 | [0.537613, 0.760995] | 5.1e−7 | 0.088566 |

**How the refits were done**
- The "frozen design" fit loads Codex's sealed `frozen_design.pkl`, because that object *is* the frozen specification. Everything downstream is my own code: the optimizer, the score and Hessian, the influence function, the clustering and the t reference.
- The max gradient is 1.5 × 10⁻¹² and the log-OR agrees to 10⁻¹².
- The separate-implementation fit is an implementation cross-check, not a new hypothesis. It uses a different spline basis and no ridge penalty. statsmodels reported non-convergence from quasi-separation in nuisance terms (as in my first audit); the target coefficient is stable. It agrees within 0.016 on the OR ratio.

## 4. Process-integrity checks

- One `execute_once` run (session transcript and fit marker `primary_fit_number=1`), with a single-use guard.
- `numerical_check.json`: one primary fit, 0 alternative holdout models, 0 development outcomes in the primary fit. `decision.json`: `pooled_primary_analysis=false`.
- No post-hoc exclusions. The holdout used only the frozen rules, which removed 33 rows, and the frozen development-only anomaly keys, which removed 0.
- No unknown categories.
- `ChallengeSides/` is unchanged against my 221-file hash snapshot taken at the start of this review. I wrote nothing outside `IndependentAudit/HoldoutReview/`.

**Not independently verifiable:** whether Codex ran an unlogged script outside its recorded sessions. Nothing suggests it did. The database mtime is unchanged, but that cannot detect read-only queries.
