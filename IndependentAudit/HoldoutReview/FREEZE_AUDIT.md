# Phase 1: Freeze audit

**Finding:** a real pre-access freeze existed. The protocol, code, transforms, ID lists and criterion were hashed at **2026-12-09 01:37:38 UTC**. The first query on reserved games ran 13 s later, at **01:37:51 UTC**. All sealed hashes still verify, and I found no evidence of reserved-outcome access or a holdout fit before the freeze.

**Main caveat:** every timestamp and event is recorded by Codex itself. Two independent sources back them up: Codex's own session transcript and file modification times. Neither is cryptographic proof against tampering. The reserved games were also not "never seen" (item C below).

## Specification checklist (from `pre_analysis/PROTOCOL.md`, `FREEZE.json` and the frozen design)

| # | Required element | Frozen? | Where / notes |
|---|---|---|---|
| 1 | Model formula, covariates, interactions, reference groups | Yes | `frozen_design.pkl/.json`: 190 columns. Role-specific intercepts, geometry splines, count, inning, outs, bases, team, stand, p_throws and edge (one-hot, `drop='first'`), home, score_own, day, opponent-bank indicator, `exhausted`, four history terms, `last`, `role_last`. The endpoint is the coefficient of `role_last`. |
| 2 | Transformations, standardization, regularization | Yes | Encoders, medians and scales are fixed from development and **not refit**. score_own is clipped to ±5; histories use log1p. Ridge penalty 1 on standardized nuisance terms. The intercepts, `exhausted`, `last` and `role_last` are unpenalized. |
| 3 | Eligibility, including position-player pitching | Yes | Regulation innings; ball, blocked_ball or called_strike; original B/S call; no pitchouts; finite geometry with top > bottom; own bank 1–2. Two position-player rules: the same-game fielder rule, plus the 30 development-verified IDs (`position_player_policy_ids.json`) at any velocity. The low-speed screen never excludes on its own. |
| 4 | Inventory reconstruction, count anomalies | Yes | Bank replay as in development, with histories formed before the extra exclusions. The three development keys (824212/43/5,7,9) are removed. Out-of-range counts halt execution. |
| 5 | Exact 483 IDs | Yes | `protected_before_unlock` = `permitted_primary_after_unlock` = the 483 `reserved_confirmation` IDs in `game_split.csv`, checked set-for-set. They are spread across all months (Mar 15, Apr 78, May 83, Jun 78, Jul 74, Aug 83, Sep 72), so the split is random, not chronological. |
| 6 | Primary OR ratio | Yes | exp(γ_role_last): the fielding/batting ratio of conditional one-vs-two inventory odds ratios. |
| 7 | Two-sided 95% CI and test | Yes | Two-sided t(G−1) Wald interval and test. |
| 8 | Clustering | Yes | Game-only, centered penalized-score sandwich with a G/(G−1) correction. |
| 9 | Missing / invalid handling | Yes | Invalid geometry is excluded (63 called pitches in the holdout). Unknown categories use the frozen `handle_unknown='ignore'`, and none occurred (`unknown_categories.json` is empty). Duplicates and out-of-range values halt execution. |
| 10 | Reproduction criteria | Yes | **Reproduced iff the upper 95% limit < 1.** Magnitude is called "compatible" iff the holdout CI contains the matched development point estimate, 0.639626 (descriptive). Adequacy gates: ≥50 games, and ≥100 opportunities and ≥20 requests in each role × bank cell. |

## Hashes and timestamps

- All **12 code files** and all **18 pre-analysis files** match the SHA-256 values in `FREEZE.json`, and `FREEZE.sha256` matches `FREEZE.json`.
- Every sealed file's mtime is at or before the freeze. The last one is `freeze.py`, 67 s before.
- `Data/MLB.sqlite` has the same size and mtime as in the first audit.
- The hash-chained `audit/events.jsonl` gives this order: preflight (01:33:02, "holdout records read 0") → freeze (01:37:38) → unlock (01:37:51) → queries → cohort (01:38:03) → fit start → result (01:38:05) → report → verification.
- **Codex session transcript** (`~/.codex/sessions/2026/12/08/rollout-…10-49-01…jsonl`), all tool calls after 00:00 UTC:
  - `execute_once.py` was run exactly once, at 01:37:50 UTC.
  - A second text match at 01:40:10 was a command that wrote `START_HERE.md`. It was not an execution.
  - Before the freeze, the flagged commands only wrote code (pipeline, support, report_once, freeze) or inspected the frozen design. I found no command that queried reserved games or fit a model to them.
- **Single-use guard:** `execute_once.py` refuses to run if `UNLOCK_STARTED.json`, `PRIMARY_FIT_STARTED.json` or `holdout_primary.csv` already exists, and it writes both markers in exclusive-create mode (`open('x')`). `PRIMARY_FIT_STARTED.json` records `primary_fit_number=1`.

## Does the frozen model match the corrected development specification?

**Yes**, with two disclosed differences, both fixed before unlock.

1. **Eligibility.** The 30-ID exclusion and the three anomaly keys are removed. That gives n = 188,046 in development, versus 188,289 historically.
2. **Inference.** Game-only t(G−1) instead of the development maximum multiway envelope with t29.

The matched comparator 0.639626 [0.537613, 0.760995] was computed before unlock, and I reproduce it exactly (`tables/indep_holdout_refits.json`). Under the old development inference, the same eligibility change gives 0.639626 [0.521416, 0.784635]. My first audit got the same number (0.6396).

## Items to qualify (not violations)

- **A. The frozen inference is less conservative than development's.** Game-only clustering ignores dependence across games from repeated teams, catchers and pitchers. It is prespecified and disclosed, and the comparator uses the same method. My non-prespecified sensitivity using the development-style envelope is in `RESULTS_COMPARISON.md`.
- **B. The success criterion is direction plus significance.** The magnitude rule is descriptive only. Neither is an equivalence test.
- **C. The reserved games were not pristine.** By the protocol's own disclosure, they appeared in early aggregate, full-season summaries before the split. I found no evidence that their outcomes were used to choose this endpoint or model, but this is not a never-observed or new-season replication.
- **D. One pre-freeze fix** to JSON serialization in `support.py` (01:32:46). It was a code fix, made before the freeze, and the fixed file is what was sealed.
- **E. Short protocol-to-execution window.** The freeze is real, but the whole protocol was written and sealed by the same agent minutes before running. No outside party held the hashes. Anyone citing it should call it "self-sealed," not externally registered.
