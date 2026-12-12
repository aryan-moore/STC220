> **Note (Dec 11 reorganization):** this was the repository's top-level README through early December.
> This folder holds that whole original layout (`Research/`, `analysis/`, `results/`, `figures/`, `reports/`,
> `docs/`), so the relative links below still work. The Python environment moved from
> `analysis/.venv` to the repository root (`.venv/`). `STC221_old_repo_copy/` is an older, separate
> git checkout of this same material, kept unchanged.

# STC 220 — baseball analytics

Course assignments, SEC player-value tools, and ABS research. Start with the
[research index](Research/README.md) for study locations or the
[report index](reports/README.md) for finished PDFs and proposals.

## Recent feasibility reports

| Study | Report | Code and detailed results |
| --- | --- | --- |
| ABS availability and two-strike swing decisions — November 28 | [PDF](reports/pdf/abs_swing_insurance_feasibility_2026_11_28.pdf) | [Run instructions](results/abs_swing_insurance_2026_11_28/RUN.txt) |
| Early failed ABS challenges and subsequent team coordination — November 28 | [PDF](reports/pdf/early_abs_coordination_feasibility_2026_11_28.pdf) | [Run instructions](results/early_abs_coordination_2026_11_28/RUN.txt) |
| Four Statcast project candidates — November 28 | [PDF](reports/pdf/project_selection_2026_11_28.pdf) | [Code](analysis/project_selection_2026_11_28/) · [Results](results/project_selection_2026_11_28/) |

Each report retains its own recommendation and limitations. Older proposals and
decision packages are historical work, rather than a single current paper draft.

## Repository layout

| Location | Contents |
| --- | --- |
| `Data/` | Local source databases and workbook (now at the repository root) |
| [Research/abs/](Research/abs/README.md) | Self-contained ABS exploration, score/role study, and November 17 decision package |
| [Research/player_value/](Research/player_value/README.md) | SEC player/team analysis, tests, workbooks, and exported rosters |
| [analysis/](analysis/README.md) | Shared ABS methods and study scripts |
| [results/](results/README.md) | Saved research tables, audit records, designs, and study-specific artifacts |
| [figures/](figures/README.md) | Earlier shared figures; newer study figures also live beside their results |
| [reports/](reports/README.md) | Feasibility PDFs and proposal submissions |
| [docs/](docs/REPOSITORY.md) | Layout conventions and the November 28 reorganization audit |
| `STC221_old_repo_copy/` | Separate nested Git checkout; left unchanged |

## Working here

Scripts in this folder were written to run from the old repository root, with `analysis/`,
`results/` and `figures/` at the top level, so expect to fix paths before rerunning them.

For ABS work, only the original **603 training and 1,339 exploration games** are
authorized. The **483 protected games remain excluded**. The frozen split is
`results/exploratory_directions/game_split.csv`. Some early full-season audit
scripts predate that restriction; their presence is not authorization to run them.
