# The Last Challenge - Maloof feedback revision

The revised review copy is **am3125_maloof_revision.pdf**, with editable **am3125_maloof_revision.svg** and a 300-dpi preview. It preserves the three-column, six-section direction. Every previous version remains unchanged.

This revision adds verified individual baseball cases and evaluates the methodology. It does not automatically rewrite the existing prose or claim that generated wording is student authored. The 22 existing narrative blocks remain intact. Final personal wording/approval is left to the student, as requested.

## Deliverables

- `methods_evaluation.pdf` / `.txt`: six pages covering construction, timing, estimands, all covariates, frozen model evaluation, overlap, balance, ESS, weights, support floors, sensitivity, uncertainty and limits.
- `case_study_analysis.pdf` / `.txt`: three pages on Hunter Feduccia’s excluded TB challenge, Tyler Heineman’s retained TOR challenge, exact support counts, source records and game chronology.
- `editorial_review.pdf` / `.txt`: concise flags and information each passage should communicate; no replacement essay.
- `feedback_response.pdf` / `.txt`: one-page response to all four priorities, with limits and author responsibility explicit.
- `author_review/poster_text.json`: editable narrative blocks. `editorial_targets.csv` identifies passages to consider.
- `figures/`: six poster exhibits plus a three-panel model-diagnostics supplement in PDF/SVG/PNG.
- `results/`: all case candidates, both selected cases, comparison support, plotted pitches, chronological bank transitions, fit/calibration/balance/weight/ESS diagnostics and verification records.
- `sources/`: complete read-only case-game query results, feedback brief, foundation text/code and prior supporting evidence.

## Case selection and inference

The prior audit already documented seventh-inning, R-batter, close-score, (0,0.5]-inch margin cells at 3-2 and 0-0. The earliest official success in each was selected by fixed chronological order; every candidate is published. The cases illustrate the algorithm, not player effects or an independent validation sample. The original fitted weighting function and population estimates are unchanged. The 483 reserved games were not opened for outcomes; no new model was fitted or hypothesis test added.

## Reproduction

Run from the STC220 root with the existing analysis environment:

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_maloof_revision/scripts/audit_numbers.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_maloof_revision/scripts/analyze_revision.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_maloof_revision/scripts/build_poster.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_maloof_revision/scripts/diagnostic_figures.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_maloof_revision/scripts/reports.py"
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python "FINAL PRESENTATION/abs_maloof_revision/scripts/verify_revision.py"
```

Inspect the actual PDF full-page and three close-ups and every report page in `build/`. The package script requires a visual-review record with matching artifact hashes. Local exploration caches and MLB.sqlite are source inputs, not bundled raw-data downloads. Fonts use macOS Arial. SVG text and JSON are editable; no native-editor round trip is claimed.

After writing your own text in `author_review/poster_text.json`, rebuild and inspect for reflow. The verifier reports changed narrative keys rather than blocking personal edits. It does not infer author approval from a successful numeric check.

## Requirements and source scope

The course schedule record in `sources/course_requirements.json` specifies 30 inches tall by 40 inches wide. Princeton’s design guide was consulted: https://libguides.princeton.edu/posters . The current Print Services instructions require a high-resolution, print-ready PDF at actual size: https://printservices.princeton.edu/academic-posters . The poster is vector with embedded fonts and a 300-dpi preview. No print order or external submission has been sent. The supplied attachment is the source for the four faculty feedback priorities; no separate faculty email was inspected.

Methods limits remain: endogenous availability, proxy eligibility/geometry, exploratory threshold choices, conditional working intervals and no independent confirmation. The 92% is a point-magnitude change under a different target, not bias removal. Conservation and changes of target have prior literature; the contribution remains a measured ABS event-support audit.
