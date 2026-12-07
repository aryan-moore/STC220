# Claim and figure verification

Snapshot date: December 6, 2026. Authors: Caleb Rosenfeld and Aryan Moore. Institution/course: Princeton University, STC 220, supplied explicitly in the brief and corroborated by the original submissions. No advisor or institutional seal was invented.

The poster describes a **semi-fictional course exercise**. Quantities are accounting totals and internal ranking comparisons. They are not causal estimates, observed 2027 wins, market valuations or statistically established improvements. No inferential tests, confidence intervals, new score weights or fitted projections were added.

## Source hierarchy

1. [Official STC220 Depth Charts](https://docs.google.com/spreadsheets/d/15xRAFqkeCKcJNtJ2cbAzLcAvBemUh-JrwTn7AU5h8Lw/edit): authoritative final membership, prices, eligibility and submitted assignments. Frozen in `sources/depth_*.json`.
2. [Caleb and Aryan Big Board](https://docs.google.com/spreadsheets/d/11-Zr3pXMOSkSDxSgG1jJp87cbM22SbPsSWH7WMU7e4A/edit): original internal ranking order, Bat/Mix scores, qualification flags, acquisitions, retained costs and direct draft log. The numeric audit uses `big_board_unformatted.json`. Some formatted small-sample score cells display as currency, so formatted strings must not be parsed as numerical scores.
3. [November 30 Draft Plan](https://docs.google.com/document/d/1eH66qeqj-JA7QU1RiYnyHnGRP_DB_lXlfycqAVTV1hs/edit): reported later metric definitions and actual pre-draft intentions. Frozen in `sources/draftplan.json`.
4. Original local `Data/FictionalSEC2026.xlsx`, sheets `All2026` and `Pitching`: historical payroll, roster counts and all-game pitching totals. Original Team Proposal, pages 1–5: initial ranking and rationale. Early score definitions remain in `Research/player_value/RANKING_ALGORITHMS.md` and `quality_analysis.py`.
5. [Team Draft Assignment](https://docs.google.com/document/d/1LYDQ-FZcTPZJAXS9NXudB_M_2iRJCGDYjyZI612ZyeA/edit) establishes the 34-player, $3M final constraint and 16-round draft. [Second-half Schedule](https://docs.google.com/document/d/1nofbQcEgG3dUAgcXChtksByg3r5pEIynlSRHsEcBIIA/edit) explicitly requires a 40-inch-wide, 30-inch-tall poster. These establish format and draft rules; they do not independently establish that this team case study satisfies the separate independent-research assignment.

## Major quantitative claims

| Poster claim | Source and exact verification |
| --- | --- |
| 16 initial teams, 576 roster players | `All2026`: 576 player rows, 16 team groups, each with 36 entries. The historical totals use roster membership here, not the legacy statistics-derived team counts. |
| Texas A&M was first choice | Original Team Proposal p. 1 ranking and p. 4 explanation. Its assignment to the authors is confirmed by the midterm strategy deck and official depth-chart tab. |
| Texas A&M began at 41–16 and $775K | `Pitching`, Season = 2026, Team = Texas A&M University: W = 41, L = 16, GS = 57. `All2026`, same team: sum NIL = $775,000. Winning percentage = 41/57 = 71.9298%. |
| 34-player roster and $3M cap | Assignment's 2027 roster/draft rules. Official Texas A&M player rows A33:M66 have 34 distinct names, with no duplicate membership. |
| 18 retained players at $420K | Big Board, `Pre Draft Roster` A5:L22. Sum K5:K22 = $420,000. Every retained name appears in the final official roster. |
| 16 additions at $2.555M | Final official names minus the 18 retained names. Matched to `Post Draft Roster` A6:K39 and Big Board `Drafted by` = TEXAS A&M. All 16 names and costs agree. |
| $2.975M spent, $25K remaining, 99.2% of cap used | Official Texas A&M M33:M66 sums to $2,975,000 and agrees with M67. $3,000,000 − $2,975,000 = $25,000. $2,975,000/$3,000,000 = 99.1667%, rounded to 99.2%. |
| Three of our four top-ranked pitchers acquired for $730K | Sort all 74 `Qualified` Mix entries by saved score. Top four: Hagen Smith 4.108; Kade Anderson 4.098; Gage Jump 4.090; Zach Root 3.736. The latter three joined Texas A&M at $250K + $215K + $265K = $730K. These are internal ranks, not a claim about objectively the league's four best pitchers. |
| Seven drafted pitchers cost $900K | Anderson 250, Jump 215, Root 265, Shores 45, Kohn 55, Farone 20, Quick 50, in $K. All seven are qualified Mix entries. |
| Four other drafted pitchers cost $170K | Shores 45 + Kohn 55 + Farone 20 + Quick 50 = 170, in $K. This is an accounting contrast, not performance per dollar. |
| Nine drafted hitters cost $1.655M | Sum the nine drafted Bat entries, including unscored Hunter Ensley: $2.555M − $0.900M = $1.655M. |
| Pitchers in three of the first four selections | `Round by Round` **direct entry log J:N**, orders 5, 8, 17, 20: Kade Anderson, Gage Jump, Andrew Fischer, Zach Root. Do not infer chronology from the generated projection table or checkbox-only ordering. |
| Gavin Casas: qualified bat at $0 NIL | Big Board row 70: Bat = 1.941, Qualified, NIL = 0, drafted by TEXAS A&M. Official Texas A&M roster independently confirms $0. |
| Hunter Ensley has no board score | Big Board row 481, Bat score blank, sample = Unscored. His $65K remains in all roster and payroll totals. |
| 789 board entries; chart n = 74 pitchers / 72 hitters | Numeric Big Board snapshot C5:U793 contains 789 distinct player names. Filter metric = Mix/Bat and saved qualification flag = Qualified. No extra outcome-dependent threshold was introduced. |
| 100 AB / 30 IP early qualification | Original Team Proposal p. 2 and early `quality_analysis.py` constants. |
| 82/18 Bat blend; 68/32 Mix blend; n/(n+150) shrinkage | November 30 Draft Plan, hitter and pitcher method paragraphs. These are **methods reported in the submitted plan**, not independently reproduced fitted coefficients. |
| 80 PA / 15 IP final board qualification | Big Board row 3 states the later rule and fallback to official sample when the model sample is unavailable. Charts use its saved flags, rather than claiming raw-model sample replication. |
| Every starting position assigned | Official Texas A&M A7:H15. Both right- and left-handed lineups have nine distinct players and batting-order spots 1–9; starter eligibility agrees with the official `May play` column. This does not claim all backup requirements are complete. |
| One unnamed backup-reliever slot | Official Texas A&M C30:D30: Backup reliever 3 is named as a role, with the player blank. Retained in the poster limitation and README. |

## Figure contracts

| Figure | Observations, transformations and source locators |
| --- | --- |
| 01 Historical spending | All 16 teams. X = sum NIL from `All2026`. Y = 100 × W/GS from 2026 `Pitching`. GS = W + L is checked for every team. This assumes complete pitching coverage. These are **all-game** records. No SEC-only cost-per-win, fitted trend or causal spending effect is displayed. Exact points: `results/historical_teams.csv`. |
| 02 Pitcher acquisitions | All 74 saved qualified Mix board entries. X = numeric NIL, Y = saved internal Mix score. Seven Texas A&M acquisitions have larger outlined maroon marks and direct labels. Others are gray. Both axis ranges include every observation. Exact points: `results/board.csv`; selected names: `drafted_players.csv`. |
| 03 Hitter acquisitions | All 72 saved qualified Bat entries. Eight Texas A&M acquisitions have larger outlined maroon marks. Direct labels identify Fischer, Amick, Casas and Aloy. Hunter Ensley is unscored, so the caption explicitly explains his absence. X begins at zero so $0 is retained without a log-price transformation or division by price. |
| 04 Budget comparison | All six completed official rosters, each 34 distinct players. Retained and drafted amounts come from `Team Needs` B24:G25 and agree with final official payroll sums. Unspent = $3M − total. Order is descending total committed, with equal totals retaining the source order. Every bar shares the same $3M scale. Exact components: `results/budgets.csv`. |
| 05 Submitted depth | Official Texas A&M A7:F15, A19:B22 and C19:D19. Shows nine starters vs right-handers, four rotation roles and closer. R/D marks distinguish retained/drafted without relying on color. This is the submitted usage plan, not observed playing time or a projection of wins. Full membership and all available backup roles remain in the source snapshot and numerical outputs. |

## Decisions that prevent misleading claims

- The original proposal's Alabama explanation says “third” despite ranking it second. No disputed ordinal or conference-only cost-per-win figure is used.
- Earlier team summaries use unweighted player rates and statistics-derived membership. They are not final-roster strengths or workload-weighted team projections. The poster does not reuse them as such.
- The early 0–100 quality heuristic and later Bat/Mix board scores are different systems. The poster explains their progression and never subtracts or pools their scores.
- `Post Draft Roster` and `Team Needs` contain older provisional assignments, including Nico Partida at SS. The official chart uses Wehiwa Aloy at SS, Grahovac at 2B, Hacopian at 3B, Amick at DH and Quick as midweek starter. Official assignments take precedence. Eligibility additions explicitly recorded as course rulings are honored.
- The direct typed draft log and the completed membership support the reported sequence. No simulated or reconstructed later rounds are presented as observed picks.
- Cut lists and two protected players in the midterm deck describe intended actions. Without a staff transaction log, the poster does not relabel every departure as a cut or claim a fully verified portal history.
- Model p-values, R-squared values and “90% predictable variance” language from the plan are omitted because the fitting code and raw validation pairs are unavailable. Bat/Mix values are preserved as internal decision inputs, not newly validated predictions. The hitter blend's scaling is not sufficiently specified to reconstruct a numerical formula from this record alone.
- No final simulation standings or MLB evaluator grades were found in the reviewed local files and targeted Drive searches. This is a limit of the accessible evidence, not proof no result exists elsewhere. No “best roster,” realized wins, market inefficiency or strategy superiority claim is made.
- The college injury citation in the plan is not used to imply injury risk is negligible. The completed budget has little remaining flexibility, and one backup role is unfinished.

## Print and editability

One 40 × 30-inch page, five vector figures, white background, charcoal/maroon palette and Arial typography. Main title 88 pt, key finding 43 pt, section headings 32 pt, body 25–27 pt, chart labels 20–23 pt and references 18 pt. All PDF fonts are embedded. The high-resolution preview is 8,000 × 6,000 pixels at 200 dpi.

The SVG source uses actual text and vector primitives. It is not a screenshot or a PowerPoint file. The PDF is generated from exactly the same measured text and geometry. The PDF has been inspected at full-page scale and in three close-ups. Structural checks and source hashes are recorded in `results/export_verification.json`. The workflow does not claim native PowerPoint or Illustrator application testing.

Original datasets, all earlier research outputs and ABS posters remain in place. Hashes of the relevant originals are verified by the data audit. Neither TM.sqlite nor MLB.sqlite was opened, and no protected ABS game outcome was accessed.
