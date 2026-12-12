# STC 220 — Baseball Analytics (Aryan Moore, Fall 2026)

The final project is a research poster on MLB's 2026 ABS (Automated Ball-Strike)
challenge system:

> **How ABS Inventory Relates to MLB Challenge Decisions**:
> are teams more selective with their last challenge when **fielding** than when **batting**?

Everything is split into **the final project** and **the exploratory research that led to it**.

```
STC220/
├── FINAL_PROJECT/           ← the submitted poster, presentation docs, and the analysis behind them
│   ├── poster/                 final poster PDF (Dec 9) + draft
│   ├── presentation/           methods study guide + presentation script (+ earlier versions, build scripts)
│   ├── ChallengeSides/         analysis code, tables, poster figures, frozen holdout validation
│   └── IndependentAudit/       independent re-check of the ChallengeSides results
│
├── EXPLORATORY_RESEARCH/    ← everything tried before the final project, in chronological order
│   ├── 1_early_exploration_nov17-dec1/          first ABS studies, feasibility reports, shared analysis code
│   ├── 2_topic_screening_dec1-4/                100-idea screens, finalist checks, rejected alternative topics
│   ├── 3_last_challenge_inventory_poster_dec2-7/ the earlier poster topic ("The Last Challenge") and its revisions
│   └── 4_challenge_role_followups_dec7-8/       batting-vs-fielding follow-ups that became the final project
│
├── Assignments/             course prompts 1–3 and the team proposal
├── Data/                    local databases (MLB.sqlite, TM.sqlite, ...); git-ignored, ~24 GB
└── .venv/                   Python environment (git-ignored)
```

## Where to start

| Want to… | Open |
| --- | --- |
| See the final poster | [FINAL_PROJECT/poster/](FINAL_PROJECT/poster/) |
| Understand the final methods | [FINAL_PROJECT/presentation/01_Exact_Statistical_Methods.pdf](FINAL_PROJECT/presentation/01_Exact_Statistical_Methods.pdf) |
| Read the final results in detail | [FINAL_PROJECT/ChallengeSides/ResearchSummary/START_HERE.md](FINAL_PROJECT/ChallengeSides/ResearchSummary/START_HERE.md) |
| See how the topic was chosen | [EXPLORATORY_RESEARCH/README.md](EXPLORATORY_RESEARCH/README.md) |

## Running code

Run from this folder with the project environment, e.g.

```sh
.venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_fig5_clean.py
```

* **Final project scripts** have been repointed to the new layout. The exception is the frozen
  holdout code in `FINAL_PROJECT/ChallengeSides/HoldoutValidation/code/`, which is
  intentionally read-only and was designed to run once (Dec 8). It still refers to the old layout.
* **Exploratory scripts** are kept as a historical record. Many of them build paths relative to the
  old top-level layout, so expect to fix paths before rerunning one.
* **Data rule:** the 483 reserved games (`results/exploratory_directions/game_split.csv`, now under
  `EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/`) were used only once, for the final holdout validation.
