# Methods figures modeled on Trevor Fush's poster: placement guide

**Reference inspected.** `~/Downloads/trevorfush_poster_DRAFT2.pdf`, rendered and read at full resolution. The PDF is not inside the STC220 folder.

**What we borrowed from Trevor's Methods section.** The structure, not the layout:

- Methods are split by objective ("Objective 1:", "Objective 2:").
- Each figure sits **beside** short bullet text rather than containing it.
- There is one labeled technical illustration (his binary tree and ellipsoid plot).
- There is one large word-formula (his ρ = Σ Volumes of EOAs / Volume of Bounding Box).
- There is a schematic of a procedure (his sampling ellipses).
- There is one compact flowchart drawn as nested containers.
- All performance numbers stay in Results.

His combustion content, colors and exact layout were not copied.

**Rules these figures follow.**
- They contain **no fitted values, confidence intervals or p-values**. The only number is "483 reserved games", read from `ResearchSummary/DATA/summary_statistics.csv`.
- No model was rerun and the reserved games were not reopened.
- `MethodsVisuals/`, `PosterReadyFigures/` and `ResearchSummary/` are unchanged.

**Style.**

| Element | Style |
|---|---|
| Batting | Blue circle |
| Fielding | Princeton-orange square |
| 2 left | Hollow marker |
| 1 left | Filled marker |
| Neutral elements | Charcoal or gray |

Font is Avenir Next. Every figure exists as SVG (live text, no raster images), vector PDF and 300-dpi PNG.

**Rebuild** from the STC220 folder:

```
.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/TrevorStyleMethods/scripts/build_trevor_methods.py
.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/TrevorStyleMethods/scripts/contact_sheet.py
```

---

## M1 — Four Comparison Groups
`M1_Comparison_Groups/M1_Four_Comparison_Groups.{svg,pdf,png}`. Native print size **6.6 × 4.8 in**.

1. **Supports.** Objective 1: which groups we compared.
2. **Concept.** Every adverse call falls into one of four role × inventory cells, and the outcome for each is a yes/no request. The figure also teaches the symbol system the Results figures reuse.
3. **Explain in surrounding text.**
   - The 2026 MLB pitch-level data, regulation innings 1–9.
   - An opportunity is an *adverse original called pitch*: a called strike for batting, a called ball for fielding.
   - The original call is restored from the review ledger.
   - The side must have 1 or 2 challenges left.
   - Swings, automatic calls, extra innings and exhausted banks are excluded.
   - The outcome counts requests whether or not they succeeded.
4. **Belongs in Results.** Counts per cell and raw request rates (batting 4.41% → 4.56%; fielding 2.55% → 2.00%).
5. **Caveat.** Eligibility is a measurable proxy. It does not prove every pitch was legally challengeable.

## M2 — How the Model Works
`M2_Statistical_Model/M2_How_the_Model_Works.{svg,pdf,png}`. Native print size **10.5 × 5.1 in**.

1. **Supports.** Objective 1: the context-adjusted logistic regression.
2. **Concept.** The model has four boxes:
   - **Primary comparison** (heavy outline): role, inventory and their interaction.
   - **Game context** (gray): the recorded factors adjusted for.
   - **Logistic regression**, with an S-curve showing that predictions stay between 0 and 1.
   - **Outputs**: the estimated request probability, then the role comparison.

   The note "accounts for recorded differences only" sits under the model.
3. **Explain in surrounding text.**
   - Context terms are fully role-specific.
   - Pitch location is coded as a signed distance to the zone edge (spline), mirrored horizontal and normalized vertical position (splines) and the nearest edge.
   - Other covariates: count, inning, outs, base state, score difference, home team, day of season, team, batter stance, pitcher hand, opponent inventory, and strictly prior challenge history.
   - The fit uses a fixed ridge penalty.
   - Review totals are omitted because they mechanically encode inventory.

   Optional Methods text giving the full model, from STATISTICAL_METHODS_REPORT §4:

   > logit(pᵢ) = α_role + f_role(contextᵢ) + β·Lᵢ + γ·Lᵢ·Fieldingᵢ, where L = 1 for one challenge left and 0 for two.
4. **Belongs in Results.**
   - The raw-versus-adjusted reversal for batting.
   - The model-standardized relative changes: about −21% for batting and −40% for fielding (`Adjusted_full_role_*_RR_relative_reduction`).
5. **Caveat.** This is observational. Adjustment cannot remove unrecorded confounding such as perceived call correctness, confidence or communication. One challenge left necessarily follows an unsuccessful challenge, so the association is **not** the causal effect of scarcity.

## M3 — Primary Comparison
`M3_Primary_Comparison/M3_Primary_Comparison.{svg,pdf,png}`. Native print size **7.6 × 4.5 in**.

1. **Supports.** Objective 1: which statistic answers the question.
2. **Concept.**
   - The single formula: R = fielding inventory odds ratio / batting inventory odds ratio.
   - Each odds ratio compares the odds of a request with 1 vs 2 challenges left, in the same context.
   - An interpretation scale:
     - R < 1: the fielding odds ratio is smaller, a stronger downward association for fielding.
     - R = 1: no difference between roles.
     - R > 1: the fielding odds ratio is larger, a stronger upward association for fielding.

   R > 1 does not imply that either role increases.
3. **Explain in surrounding text.**
   - The odds ratios are conditional model coefficients: OR_batting = e^β, OR_fielding = e^(β+γ), so R = e^γ.
   - R is **not** calculated from model-standardized probabilities.
4. **Belongs in Results.**
   - Development R = 0.643, 95% CI [0.523, 0.792].
   - Reserved R = 0.666 [0.502, 0.883], p = 0.0049.
   - The role ORs: 0.722 for batting, 0.465 for fielding.
5. **Caveat.** R < 1 does not mean a matching percentage drop in request probability. Keep R separate from the −21% / −40% probability changes. Only R was tested in the reserved games.

## M4 — How We Tested the Findings
`M4_Testing_Findings/M4_How_We_Tested.{svg,pdf,png}`. Native print size **10.5 × 5.1 in**.

1. **Supports.** Objective 2.
2. **Concept.** Three stages, with development and reserved work kept visually separate:
   - **(1) Measure uncertainty.** Clustered 95% CIs, illustrated as pitches grouped by game.
   - **(2) Check alternatives.** Model specifications, leave one team out, eligibility rules, the Bayesian team model and the original smoother.
   - A **"freeze"** arrow leads from stages 1–2 into the reserved stage.
   - **(3) Validate once.** The frozen primary procedure was run once on 483 reserved games from the same season. The pre-set rule: the 95% CI for R must lie entirely below 1.

   Stages 1–2 sit inside a solid "Development games" container; stage 3 sits inside a dashed "483 reserved games" container.
3. **Explain in surrounding text.**
   - **Development intervals:** the largest variance among game-only, game+team, game+catcher and game+pitcher clustering, with t(29).
   - **Reserved and matched-comparator intervals:** game-clustered sandwich with t(G−1).
   - **Robustness:** 10 fixed alternative specifications, 30 leave-one-team-out refits, and a 240-call position-player exclusion.
   - **Bayesian:** two-stage team hierarchy, a supporting analysis on the same data.
   - **Original smoother:** empirical, on a restricted shared target.
   - **Reserved validation:** the 190-column design and inference were frozen and sealed before access, then fit to the reserved outcomes alone.
4. **Belongs in Results.**
   - All robustness estimates: specifications 0.637–0.674, team deletions 0.624–0.666, Bayesian 0.622 [0.512, 0.754].
   - The reserved result and the frozen rule being met.
   - The smoother result.
5. **Caveats that must not be omitted.**
   - **The original alternative smoother test was not significant: risk-ratio ratio 0.823, p = 0.144** (original crossed-bootstrap interval ≈ [0.632, 1.073]). Report this in Results or Limitations. Do not quietly replace it with the narrower post-audit two-way interval, which is only a sensitivity analysis.
   - The robustness and Bayesian analyses reuse the development games. They are **supporting evidence, not independent confirmation**.
   - Reserved validation is a **same-season** test with the same 30 teams. It is not an independent external replication.
   - The freeze was self-sealed, not externally registered.
   - The reserved games appeared in earlier aggregate full-season summaries.
   - The test validates R only, not the −21% / −40% probability changes.

## M5 (optional) — Challenges Left Before Each Call
`M5_Optional_Inventory_Timeline/M5_Challenges_Left_Before_Each_Call.{svg,pdf,png}`. Native print size **10.5 × 3.1 in**.

**Why it exists.** The PosterReadyFigures ABS background (Figure 1) shows *what happens* after a challenge. M5 shows something different: *how inventory was assigned to each observation*. Inventory is recorded **before** each decision, so the call on which a team uses up a challenge (call 2) still counts as a "2 left" observation. An unsuccessful review lowers the bank to 1 for later calls; a successful one keeps it.

1. **Supports.** Objective 1, inventory reconstruction.
2. **Explain in surrounding text.** Reviews are ordered by game, plate appearance and pitch. B_after = B_before − 1{unsuccessful review}. Bank 1 means exactly one earlier failed review in regulation.
3. **Caveat.** Inventory is the product of earlier outcomes, not randomly assigned.

**Use only if the column has space.** It is the first figure to drop.

---

## Arranging the Methods column

The column is about 11–12 in wide. Print each figure at its native size so the labels stay large (the smallest figure text is about 13–14 pt). Pair the narrower figures with text, as Trevor does.

**Objective 1**
1. Bullet text (left, about 5 in) **beside M1** (right, 6.6 × 4.8 in). The text covers data, eligibility and the outcome.
2. **M2** at full column width (10.5 × 5.1 in). Under it, 2–3 bullets on context adjustment and the "association, not cause" caveat.
3. Bullet text (left, about 4 in) **beside M3** (right, 7.6 × 4.5 in). The text defines the odds ratios and gives the optional full model.

**Objective 2**
4. 2–3 bullets introducing reliability, then **M4** at full width (10.5 × 5.1 in). Under it, bullets on the clustering choices, the frozen rule and the same-season limits.

Total figure height is about 19.5 in plus text. Add M5 (3.1 in) only if the column has room after the text is set.

**Recommendation: use M1, M2, M3 and M4.** Each answers one Methods question:

| Figure | Question |
|---|---|
| M1 | Which groups? |
| M2 | Which model and what information? |
| M3 | Which statistic? |
| M4 | How was reliability checked? |

The set mixes the same kinds of graphic Trevor uses: an illustration (M1), a process diagram with a technical sketch (M2), one formula (M3) and a nested-container flowchart (M4).

## Final check against Trevor's Methods

- **One concept per figure.** Yes. No figure carries a covariate table or a results table.
- **Readable without a paragraph inside.** Each figure uses short labels; the explanations go in the surrounding bullets listed above.
- **Mix of graphic types.** There is one formula (M3), one technical illustration (M1, plus the M2 S-curve and the M4 game clusters), and process diagrams (M2, M4).
- **Results stay in Results.** No estimate, interval or p-value appears in any Methods figure.
- **Accuracy is preserved.** The figures keep these distinctions:
  - Raw rates vs adjusted probabilities.
  - Conditional ORs vs standardized changes.
  - Development robustness vs reserved validation.
  - Association vs cause.
  - The nonsignificant smoother vs the significant conditional interaction.
