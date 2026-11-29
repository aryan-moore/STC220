# SEC player and team value

Workbook-based player statistics, quality rankings, NIL value heuristics, team
summaries, and roster exports. The source remains
`Data/FictionalSEC2026.xlsx` at the repository root.

| File / directory | Purpose |
| --- | --- |
| [RANKING_ALGORITHMS.md](RANKING_ALGORITHMS.md) | Score definitions and interpretation |
| [player_stats.py](player_stats.py), [team_stats.py](team_stats.py) | Player and team statistics |
| [quality_analysis.py](quality_analysis.py), [rank_all_players.py](rank_all_players.py) | Quality and value calculations |
| [export_team_spreadsheet.py](export_team_spreadsheet.py) | Full roster workbook export |
| [outputs/](outputs/) | Exported team workbooks, roster previews, and conversion folders |
| [tests/](tests/) | Existing unit and workbook integration tests |

Existing analysis workbooks, CSVs, and text summaries are retained beside the
scripts that produced them. `preview_mlb.py` is an older database inspection
utility; it is not part of the workbook workflow.

From the repository root:

```sh
python3 -m unittest discover -s Research/player_value/tests -v
python3 Research/player_value/export_team_spreadsheet.py --list-teams
```

Use a Python environment with pandas, NumPy, and openpyxl installed. On this
machine those packages are available in the system `python3`; the separate ABS
environment at `analysis/.venv` does not currently include openpyxl.

Roster rendering additionally requires Node.js and `@oai/artifact-tool`; see the
export script's module documentation. The default export destination is now
`Research/player_value/outputs/team_rosters_2026/all_team_rosters.xlsx`.
