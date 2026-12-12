# ChallengeSides — final research package

**Completed December 8, 2026.** Start with the findings report, then use the methods report to understand or defend the analysis. Everything needed to read the results is here. Large source databases and original executable research remain in their existing locations.

We studied whether having one rather than two ABS challenges remaining relates differently to review requests at bat and in the field. The context-adjusted model finds a more downward inventory association in fielding. That relative association reproduced in the one-time 483-game reserved test: **conditional odds-ratio ratio 0.666, 95% CI [0.502, 0.883], two-sided p=0.00490**. This does not establish cause or optimal strategy. Raw batting rates rise slightly with one remaining; the modeled batting decline depends especially on adjusting for inning.

## Read these first

| File | Purpose |
|---|---|
| [FINDINGS_AND_TAKEAWAYS.md](FINDINGS_AND_TAKEAWAYS.md) | Accessible baseball interpretation, actual rates, six figure explanations, literature, audit status, and limits; sections A–I |
| [STATISTICAL_METHODS_REPORT.md](STATISTICAL_METHODS_REPORT.md) | Educational account of data construction, models, fitting, uncertainty, reversal, smoothing dispute, and exact frozen validation |
| [DATA/DATA_DICTIONARY.md](DATA/DATA_DICTIONARY.md) | How to read every table, units, missing values, sample labels, and supporting records |

## Numerical tables

| File | Contents |
|---|---|
| [summary_statistics.csv](DATA/summary_statistics.csv) | Four role/inventory cells for each of three labeled populations; games, opportunities, requests, and raw rates |
| [primary_results.csv](DATA/primary_results.csv) | Historical raw/adjusted probabilities, absolute and relative changes, conditional OR ratios, and frozen comparison estimates |
| [holdout_results.csv](DATA/holdout_results.csv) | Separate matched-development and holdout frozen results, with their observed role/inventory counts |
| [robustness_results.csv](DATA/robustness_results.csv) | All recorded fixed specifications, ladder steps, targets, exclusions, smoother comparisons, Bayesian summaries, cluster deletions, and labeled auditor sensitivities |

Each result points to its original source. Full precision is retained; prose and figures round for readability. Tables overlap in content for navigation and must not be concatenated as new observations.

## Six existing corrected figures

All are unchanged PNG/SVG copies. Use PNG to read on screen and SVG for scalable export.

| Figure | What to look for | Files |
|---|---|---|
| 1. Raw and adjusted request rates | Batting reverses direction after context adjustment | [PNG](FIGURES/Figure_1_Raw_and_Adjusted_Request_Rates.png) · [SVG](FIGURES/Figure_1_Raw_and_Adjusted_Request_Rates.svg) |
| 2. Absolute and relative changes | Similar percentage-point declines can have different proportional sizes | [PNG](FIGURES/Figure_2_Absolute_and_Relative_Changes.png) · [SVG](FIGURES/Figure_2_Absolute_and_Relative_Changes.svg) |
| 3. Development and reserved validation | Matched comparator and frozen holdout both have OR-ratio intervals below one | [PNG](FIGURES/Figure_3_Development_and_Reserved_Validation.png) · [SVG](FIGURES/Figure_3_Development_and_Reserved_Validation.svg) |
| 4. Model robustness and team influence | Named specifications and every team deletion | [PNG](FIGURES/Figure_4_Model_Robustness_and_Team_Influence.png) · [SVG](FIGURES/Figure_4_Model_Robustness_and_Team_Influence.svg) |
| 5. Why adjustment changes the batting result | The major shift occurs when inning enters | [PNG](FIGURES/Figure_5_Why_Adjustment_Changes_the_Batting_Result.png) · [SVG](FIGURES/Figure_5_Why_Adjustment_Changes_the_Batting_Result.svg) |
| 6. Support and smoothing uncertainty | Restricted target coverage and variance-method sensitivity | [PNG](FIGURES/Figure_6_Support_and_Smoothing_Uncertainty.png) · [SVG](FIGURES/Figure_6_Support_and_Smoothing_Uncertainty.svg) |

“Batter” means batting; “Defense” means fielding. Inventory comparisons run from two challenges to one. A probability of 0.04 is 4%; a change of 0.01 is one percentage point. Zero is the no-change reference for a difference; one is the reference for an odds ratio or risk ratio. Ratios of odds ratios and ratios of risk ratios are different scales. An interval crossing the reference is inconclusive under that test, not proof of equality. Team-deletion dots are point diagnostics without confidence bars.

Figures 1, 2, 4, and 5 primarily describe the historical development cohort. Figure 3 uses the cleaned matched comparator and frozen game-only inference. Figure 6 shows post-audit smoother sensitivities, not a new decision for historical H1.

## Findings and qualifications to keep together

- Historical raw batting: 4.409% → 4.557%; adjusted batting: 4.787% → 3.770%. Inning composition explains much of the reversal.
- Adjusted fielding: 2.756% → 1.645%. The relative decline is larger, but a larger absolute defensive decline is not established.
- Historical conditional OR-ratio ratio: 0.643 [0.523, 0.792]. Cleaned matched comparator: 0.640 [0.538, 0.761]. Their cohorts and inference conventions differ.
- The holdout primary association reproduced. Its magnitude is compatible with development under the frozen descriptive rule, without proving equality.
- The independent holdout review is **complete: conditional pass**. It exactly reproduced the primary result and found no detected integrity deviation. Its wider post hoc multiway interval [0.481, 0.921] is a sensitivity, not the frozen primary.
- Historical empirical smoother H1 remains nonsignificant (p=0.144; named-family Holm p=0.866). The Bayesian analysis uses the same development outcomes and is not independent confirmation.

Unresolved issues include impossible matched histories across inventory states, unobserved beliefs/confounding, imperfect position-player/outage eligibility, model and variance dependence, historical exploratory selection, and an imprecise effect size. The reserved games appeared in earlier aggregate summaries before reservation; they are a same-season split with recurring teams/players, not a pristine new-season replication. The freeze was self-sealed rather than externally registered.

The auditor did not independently rerun the optional Bayesian probability completion, every shared-grid regression interval, all 35 deletion refits, or seven of ten historical robustness specifications. Supporting results retain that qualification. Older original reports saying the reserve is still closed are historical; **the reserve is consumed and must not be tested again**.

## Sources, code, and verification

The original project root is:

    /Users/aryanmoore/Documents/Classes/STC220/

Key source locations relative to that root:

- Data/MLB.sqlite — original database; no raw database is copied here.
- results/exploratory_directions/game_split.csv — original split.
- EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz — inherited development analysis cache, gated to exploration IDs.
- ChallengeSides/code/ — corrected development model, reconciliation, correction, and robustness scripts.
- EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/ — inherited common design, smoother, and Bayesian hierarchy.
- ChallengeSides/HoldoutValidation/ — frozen protocol/design, hashed code, game IDs, single-fit results, audit trail, and original comparison figure.
- IndependentAudit/ and IndependentAudit/HoldoutReview/ — completed independent reviews and reproduction code.
- .venv/ — existing scientific Python environment.

The methods report identifies the corresponding code and output for each method. [source_manifest.csv](DATA/source_manifest.csv) records source paths, sizes, and SHA-256 hashes. [figure_manifest.csv](DATA/figure_manifest.csv) records the 12 copied image hashes. [figure_values.csv](DATA/figure_values.csv) and [explanatory_details.csv](DATA/explanatory_details.csv) preserve plot/decomposition values.

[assembly_verification.json](DATA/assembly_verification.json) records arithmetic/source checks, copied-figure identity, and preservation of the original research packages. [final_verification.json](DATA/final_verification.json) records the final package checks. The small scripts assemble_and_verify.py and verify_summary.py inside DATA consolidate and verify saved results only; they do not fit models. From the STC220 root, verification can be run with:

    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python FINAL_PROJECT/ChallengeSides/ResearchSummary/DATA/verify_summary.py

Recreating statistical fits requires the existing source data, caches, and environment; this package is self-contained for understanding, not a duplicate raw-data repository. **Do not execute HoldoutValidation/code/execute_once.py again.** No statistical fits, hypothesis searches, poster, or slides were created during this consolidation. The original packages and frozen holdout remain unchanged.
