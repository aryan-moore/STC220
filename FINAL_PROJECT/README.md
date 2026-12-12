# Final project: How ABS Inventory Relates to MLB Challenge Decisions

**Question.** With one ABS challenge left instead of two, do teams cut back on challenges
more when fielding than when batting, after accounting for pitch location and game context?

**Answer (poster, Dec 9 2026).** Yes, in relative terms. In a ridge-regularized logistic regression
on 188,046 opportunities (1,339 development games), the ratio of odds ratios (fielding OR ÷
batting OR) was below 1, and it stayed below 1 in a single pre-registered test on 483 reserved
games. The result is associational. It does not show that teams deliberately save challenges.

## Folder map

```
FINAL_PROJECT/
├── poster/
│   ├── Aryan Moore STC220 Final Poster - Google Slides.pdf   ← SUBMITTED POSTER
│   └── Aryan Moore STC220 Research Poster Draft.pdf
│
├── presentation/
│   ├── 01_Exact_Statistical_Methods.pdf     ← in-depth methods study guide (final)
│   ├── 02_Presentation_Script.pdf           ← spoken walkthrough of the poster (final)
│   ├── earlier_versions/                    Dec 9 study guide + oral script (superseded)
│   └── build/                               scripts + page renders that generated these PDFs
│
├── ChallengeSides/                          ← the analysis
│   ├── ResearchSummary/       START HERE: findings, methods report, consolidated data tables
│   ├── START_HERE.md          technical release notes + how to reproduce
│   ├── code/                  main analysis pipeline (corrections, models, figures, verification)
│   ├── tables/                every numerical output (CSV)
│   ├── figures/               analysis figures (not the poster versions)
│   ├── HoldoutValidation/     frozen protocol + one-time test on the 483 reserved games (read-only code)
│   ├── poster_figures/        ← figures that appear on the final poster
│   │   ├── PosterReadyFigures/    Fig 3 observed rates, Fig 5 relative decline, Fig 6 holdout, model-complexity table
│   │   ├── ModelEquation/         the regression equation graphic
│   │   └── ActualRegressionCurves/ fitted challenge probability vs pitch location
│   ├── figure_drafts/         earlier figure iterations that did not make the poster
│   ├── sources/, verification/, releases/   analysis plan, check records, pre-audit archive
│   └── *.md                   reports: RESULTS_SUMMARY, METHODS_AND_ASSUMPTIONS, ROBUSTNESS_AUDIT, ...
│
└── IndependentAudit/                        independent rebuild and re-check of ChallengeSides
    ├── START_HERE.md, SCIENTIFIC_AUDIT.md, ...
    ├── HoldoutReview/         audit of the holdout validation
    └── snapshot/              frozen copies of the code that was audited (do not edit)
```

## Inputs from the exploratory research

The final analysis reuses saved outputs from earlier work instead of re-deriving them:

| Input | Location |
| --- | --- |
| Train / exploration / reserved game split, eligible pitch events | `EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/` |
| Opportunity denominator flow | `EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/` |
| Role models, Bayesian and wild-bootstrap tests, analysis cache | `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/`, `02_five_focused_investigations/`, `05_final_scientific_audit/` |
| Raw pitch data | `Data/MLB.sqlite` (git-ignored) |
