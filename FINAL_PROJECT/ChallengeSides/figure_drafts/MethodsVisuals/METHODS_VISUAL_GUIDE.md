# Methods Visuals — guide

Five candidate visuals for the poster's Methods column. They are presentation only:

- No model was refitted and no test was rerun.
- The consumed reserved sample was not reopened.
- `PosterReadyFigures/` and `ResearchSummary/` were not changed.
- Every number shown is read from saved tables. `scripts/source_values.csv` lists each value with its source.
- Wording follows `ResearchSummary/STATISTICAL_METHODS_REPORT.md` (§§1–13).

**Style.** The style matches `PosterReadyFigures`:

| Element | Style |
|---|---|
| Batting | Blue circle |
| Fielding | Princeton-orange square |
| 2 left | Hollow marker |
| 1 left | Filled marker |
| Neutral elements | Charcoal or gray |

Font is Avenir Next. Every visual is 11 in wide. SVGs keep live text and contain no embedded raster images. PNGs are 300 dpi.

**Rebuild** from the STC220 folder:

```
.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/MethodsVisuals/scripts/build_methods.py
.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/MethodsVisuals/scripts/contact_sheet.py
```

`scripts/style.py` is a copy of the PosterReadyFigures style module. Its output path now points to MethodsVisuals. Every visual was inspected at full 300-dpi resolution after the final build. `CONTACT_SHEET.png` shows all five at their relative print sizes.

---

## A. From MLB Pitches to Statistical Findings
**Files:** `A_Analysis_Workflow/A_From_Pitches_to_Findings.{svg,pdf,png}`. Size 11 × 6.17 in.

**Concept.** Nine numbered steps in three labeled columns:

- **Data preparation** (steps 1–3): pitch data → eligible opportunities → reconstructed inventory.
- **Analysis** (steps 4–7): raw rates → adjusted model → role comparison R → robustness.
- **Validation** (steps 8–9), in dashed boxes: freeze → validate once.

The column headers give the sample sizes: 1,339 games / 188,289 calls, and 483 reserved games / 67,743 calls. A gray note says the reserved games come from the same season. They were kept out of the development model fits but appeared in earlier full-season summaries.

**Connection to the research.** This is the analysis map in Methods §1 and §§2–4, 12 and 13. It avoids repeating Figure 2's filtering funnel. It shows the order of work, not the exclusions.

**Sources.**
- `DATA/summary_statistics.csv`: `development_historical` and `holdout_frozen` totals.
- Methods report §1 (information barrier) and §13 (frozen procedure).

**Caveat.** The development work was exploratory and reused the same games. The freeze was self-sealed, not externally registered.

**Poster size.** Full column width, about 10–11 in. The step titles stay legible down to about 8 in wide.

**Suggested text.** "We reconstructed each team's challenges remaining before every adverse called pitch, modeled request rates in 1,339 development games, then froze the analysis and tested it once in 483 reserved games from the same season."

**Include?** Yes. It is the backbone of the Methods column.

## B. Accounting for Game Context
**Files:** `B_Context_Adjustment/B_Accounting_for_Game_Context.{svg,pdf,png}`. Size 11 × 6.92 in.

**Concept.**
- **Variables of interest** sit in a heavy box: challenges left (2 vs 1), role, and their interaction.
- **Context groups** sit in five lighter gray chips: pitch location, count, game situation, teams and players, challenge history.
- Both groups feed the logistic regression, whose context terms are fit separately for each role.
- The regression leads to an estimated request probability, then to the question "Does the 2 → 1 association differ by role?"
- A caveat sits under the model box: "Adjusts only for recorded factors. Not proof of cause; other confounding may remain."

**Connection to the research.** This is the model in Methods §4: logit(p) = α_r + f_r(X) + βL + γLD, with f fully role-specific. Each chip lists only covariates in the actual variable table:

| Chip | Covariates |
|---|---|
| Pitch location | Margin, x and z splines; x×z; nearest edge |
| Count | Count |
| Game situation | Inning, outs, base state, score difference, home, day of season |
| Teams and players | Team, batter stance, pitcher hand, opponent inventory |
| Challenge history | Own and opponent prior successes, prior opportunities, gap since own review |

**Sources.** Methods report §4 (variable table and specification).

**Caveat.** This is an observational association. Omitted beliefs about call correctness, confidence and tactical intent remain. Review totals are deliberately left out of the model because they mechanically encode inventory.

**Poster size.** About 8–11 in wide.

**Suggested text.** "A logistic regression estimated each pitch's request probability from challenges left, role and their interaction. It also adjusted for pitch location, count, game situation, team and prior challenge history, with separate context terms for batting and fielding."

**Include?** Yes. It answers "what model did we use?"

## C. Comparing Inventory Effects Across Roles
**Files:** `C_Odds_Ratio_Ratio/C_Comparing_Inventory_Effects.{svg,pdf,png}`. Size 11 × 6.25 in.

**Concept.** The figure builds R in three steps:

1. A role × inventory table of "odds of a request". Batting is blue and fielding orange; 2 left is hollow and 1 left filled.
2. Each role row becomes a conditional odds ratio: OR_batting = 0.722 and OR_fielding = 0.465.
3. R = OR_fielding / OR_batting = 0.465 ÷ 0.722 = 0.643.

A number line then shows R with its 95% CI [0.523, 0.792]. The region R < 1 is shaded and labeled "more negative for fielding", with R = 1 marked "no difference". A last line gives the model equation and R = e^γ. It also states that R is not the −21% vs −40% change in average probability.

**Connection to the research.** This is Methods §4, where R_OR = OR_D/OR_B = e^γ. It is taken from the model coefficients, not from the standardized probabilities.

**Sources.**
- `DATA/primary_results.csv`: `scale_Batter` and `scale_Defense` (conditional inventory ORs).
- The same file's `Historical_adjusted_primary` row: 0.6435 [0.5227, 0.7921], with the historical development cluster envelope and t(29).
- The script asserts that 0.4646 / 0.7221 equals R within 5×10⁻⁴.

**Caveat.** These are conditional, model-based odds ratios, and R is a ratio of them. R < 1 does not mean a matching percentage drop in request probability. The CI shown is the development (historical) interval; the reserved-test value appears in D.

**Poster size.** About 9–11 in wide. The math labels are vector text in the SVG and PDF.

**Suggested text.** "Our key comparison is R, the ratio of the fielding to batting odds ratios for one vs two challenges left, adjusted for context. R = 1 would mean no role difference; R < 1 means the inventory association is more negative for fielding."

**Include?** Yes. It answers "what comparison answers the question?"

## D. Testing the Reliability of Our Findings
**Files:** `D_Reliability_Checks/D_Testing_Reliability.{svg,pdf,png}`. Size 11 × 7.81 in.

**Concept.** Three columns.

**Statistical uncertainty**
- Clustered 95% CIs.
- Development intervals use the widest of four clustering choices: game only, or game + team, catcher or pitcher.
- Reserved-test intervals use game clustering, fixed before access.
- The wild-cluster sign-flip test used 3,999 draws, giving p = 0.00025. That is the simulation's resolution floor.

**Robustness** (same development games)
- 10 alternative models: R from 0.637 to 0.674, all CIs below 1.
- Stricter eligibility (240 position-player calls removed): R = 0.640.
- Leave one team out (30 refits): R from 0.624 to 0.666.
- Bayesian team hierarchy: 0.622 [0.512, 0.754].
- Original smoother: risk-ratio ratio 0.823, p = 0.144, not significant. This item is shown in bold so it is not hidden.

**Reserved validation** (dashed border; 483 games, 67,743 calls)
- Frozen procedure.
- Decision rule: the entire 95% CI for R must be below 1.
- Result: met, R = 0.666 [0.502, 0.883].
- Scope: tests R only, not the −21% / −40% changes.
- Limits: same season and teams; self-sealed protocol.

A footnote says the robustness and Bayesian checks reuse the development games.

**Connection to the research.** Methods §7 (clustering), §9 (smoother H1), §10 (Bayesian), §11 (wild score), §12 (robustness and deletions) and §13 (holdout).

**Sources.**
- `DATA/robustness_results.csv`:
  - `fixed_specification_*` (10 rows; the script asserts every upper CI < 1).
  - `delete_team_*` (30 rows).
  - `identified_position_exclusion_exclude_240_identified_position_player_calls`.
  - `bayesian_hierarchy_same_data`.
  - `historical_H1_original` (original crossed interval, not the post-audit two-way one).
- `HoldoutValidation/tables/holdout_primary.csv`.
- Methods report §11 for the 3,999-draw p.

**Caveat.** Team deletions are point diagnostics without intervals. The Bayesian and smoother results are supporting analyses on the same data, not independent validation. The smoother is a different estimand, a risk-ratio ratio on a restricted target. A post hoc auditor multiway interval for the holdout, [0.481, 0.921], exists but is not shown, because it does not replace the frozen primary.

**Poster size.** About 9–11 in wide. Its height of about 7.8 in is the largest of the five; crop the footnote if space is tight.

**Suggested text.** "We used clustered intervals because pitches within a game are not independent. We then checked the result against alternative models, eligibility rules, team deletions and a Bayesian team model. Finally, a frozen analysis was run once on 483 reserved games, and its whole 95% interval for R fell below 1."

**Include?** Yes. It answers "how was reliability tested?"

## E. What We Measured for Each Pitch (optional)
**Files:** `E_Observation_Variables/E_What_We_Measured.{svg,pdf,png}`. Size 11 × 7.45 in.

**Concept.** An abstract variable table for one observation. The subtitle defines a row: one umpire call against a side with at least one challenge left, innings 1–9. Rows are grouped as:

- **Outcome:** challenge requested, successful or not.
- **Main predictors:** role (called strike → batting, called ball → fielding), challenges left before the pitch, and challenges left × role.
- **Context covariates:** five groups, each with its coding (splines + groups, categories, mixed, log counts).

No real data row is shown.

**Connection to the research.** Methods §2 (opportunity and inventory construction) and §4 (variable table).

**Sources.** Methods report §§2 and 4.

**Caveat.** Being eligible is a measurable proxy, not proof that every pitch was legally challengeable. Inventory is measured before the decision, so the review that uses a team's second challenge still counts as a "2 left" observation.

**Poster size.** About 9–11 in wide.

**Include?** Optional. It overlaps heavily with B.

---

## Recommendation for one Methods column

Use these four, in order:

1. **A — Workflow:** what we did and with which data.
2. **B — Context adjustment:** which statistical model.
3. **C — Odds-ratio ratio:** which comparison answers the question.
4. **D — Reliability:** how reliability was tested.

**Why these four.**
- **Distinct purposes.** Each one answers exactly one of the four Methods questions.
- **Minimal overlap.** A shows sequence without model detail. B shows the model inputs. C shows how the comparison is built and read. D separates uncertainty, same-data robustness and the reserved test.
- **Complementary.** All four use the same marker and color grammar and share one consistent R, so a reader can follow from data to model, model to comparison, and comparison to checks.

**Leave E out** unless there is spare room. Its variable list duplicates B's context chips, and B already distinguishes the main predictors from the controls. If space is tight, keep A, C and D, and fold B's message into one sentence: "Logistic regression adjusted for pitch location, count, game situation, teams and challenge history, separately by role."

**Accuracy notes for captions.**
- This is an observational study. Having one challenge left always follows an unsuccessful challenge, so R is not the causal effect of scarcity.
- Keep these three quantities distinct:
  - Raw rates.
  - Model-standardized changes (−21% / −40%).
  - The conditional OR ratio R. Only R was validated.
- Development R: historical 0.643 [0.523, 0.792]; matched frozen comparator 0.640.
- Reserved R: 0.666 [0.502, 0.883], p = 0.0049.
