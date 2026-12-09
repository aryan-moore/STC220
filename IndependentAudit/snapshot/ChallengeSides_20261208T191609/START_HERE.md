# ChallengeSides — Defensive vs. Batting ABS Challenge Conservation

**Ready for technical TA review: CONDITIONAL GO.** No poster, PowerPoint, slide deck or poster layout has been created. All 483 protected games remain closed. The research topic is fixed.

## Review in this order

1. [TA_REVIEW.md](TA_REVIEW.md): 1–2 page brief and questions for the TA.
2. [RESULTS_SUMMARY.md](RESULTS_SUMMARY.md): main estimates and scope.
3. Figures 1, 2, 3 and 5 in [figures/](figures/), with [FIGURE_GUIDE.md](FIGURE_GUIDE.md).
4. [RESEARCH_REPORT.md](RESEARCH_REPORT.md): self-contained technical report.
5. [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md), [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md), [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md), and [FINAL_ASSESSMENT.md](FINAL_ASSESSMENT.md).

The central evidence is a stronger **adjusted relative** inventory association in fielding, with similar absolute changes and less-conclusive empirical smoothing. This is not a causal scarcity estimate or independent confirmation. Denominators are audited tracked-call proxies; official eligibility exceptions remain a limitation.

## What is here

- `figures/`: six standalone 300 dpi PNGs and vector SVGs. `figures/supplementary/` records both inconclusive contextual extensions.
- `tables/`: exact probabilities, scales, targets, intervals, support, all fixed sensitivity estimates, all team deletions, contextual tests and numerical figure inputs.
- `code/`: computation, figure production, report generation and verification.
- `verification/`: independent data/optimizer/gradient/cluster checks, posterior/bootstrap draws needed for reproduction, source-preservation and final checks.
- `sources/`: request, source hashes, literature/figure manifest. Large datasets are read from existing directories and are not duplicated here.

## Reproduce

Run from `~/Documents/Classes/STC220` with the existing Python environment. Exact dependency versions remain in `abs_behavior_new_findings/results/environment.json`.

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/audit.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/analysis.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/reconciliation.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/robustness.py --fresh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/diagnostics.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/figures.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ChallengeSides/code/verify.py
```

`--fresh` recomputes every fixed robustness model; without it, completed specifications can be resumed from the immutable-input cache. No significance-based selection occurs. The original validated geometry/model helpers are read without editing prior code. Figure regeneration reads numerical tables rather than fitting models during layout. A small numerical tolerance is appropriate across math-library/platform versions.

The completed machine checks are in `verification/final_checks.json`. Passing them verifies calculations and preservation, not causal identification, legal eligibility for every call, or all statistical assumptions. These are review materials, not submitted STC 220 prose.
