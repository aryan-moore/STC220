# ChallengeSides — audit-corrected research release

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

**CONDITIONAL GO for TA review.** Read the raw batting reversal, historical nonsignificant empirical H1, and uncertainty-method correction before using any figure. The selected topic remains **Defensive vs. Batting ABS Challenge Conservation**. All483 protected outcomes remain closed; no poster/slides were created.

## Review order

1. [TA_REVIEW.md](TA_REVIEW.md), then [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md).
2. Main Figures1,4,3,6 in [figures/](figures/) and [FIGURE_GUIDE.md](FIGURE_GUIDE.md).
3. [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md), [CORRECTION_LOG.md](CORRECTION_LOG.md), [UNRESOLVED_ISSUES.md](UNRESOLVED_ISSUES.md).
4. [RESEARCH_REPORT.md](RESEARCH_REPORT.md), [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md), [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md), [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md), [FINAL_ASSESSMENT.md](FINAL_ASSESSMENT.md).

## Versions and files

The root is the corrected release. The100-file original is preserved, not overwritten without recovery, in [releases/pre_audit_corrections_2026-12-08.zip](releases/pre_audit_corrections_2026-12-08.zip), with hashes in `verification/pre_corrections_manifest.json`. Original primary estimates and historical tests remain in their numerical tables. Added correction tables have explicit raw/adjustment/variance/history/identity names. Six main figures have300 dpi PNG/SVG companions; two supplements preserve all inconclusive contextual summaries and corrected descriptive geometry. Machine-readable plotted values: `tables/corrected_figure_plot_values.csv`.

No large dataset was copied. Code/data imports depend on the existing STC220 folders identified in the methods; this folder is a review hub, not a self-contained raw-data distribution. `IndependentAudit/` is read-only evidence; its source records/scripts are unchanged.

## Reproduce the audit corrections

From `~/Documents/Classes/STC220`, using the existing environment:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/corrections.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/correction_variance.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/reports.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/figures.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/code/verify.py
```

The correction plan was frozen separately before the new fits: [sources/corrections_analysis_plan.md](sources/corrections_analysis_plan.md). `corrections.py --finish-only` resumes an already completed immutable-input ladder, not selected statistical results. Full historical analysis scripts remain in `code/` and the pre-correction archive; regenerating old tables must not be confused with new confirmation. Identity evidence is saved from the official MLB people API, so numerical reproduction needs no new outcome download or protected query. Environment versions are in the existing `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/environment.json`.

Verification: [verification/README.md](verification/README.md), [verification/final_checks.json](verification/final_checks.json). Passing numerical/rendering/preservation checks does not resolve confounding, incomplete eligibility, cluster assumptions, selection or full-history positivity.
