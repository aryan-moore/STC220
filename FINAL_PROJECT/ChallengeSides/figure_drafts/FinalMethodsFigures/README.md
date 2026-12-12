# M2 — How the Model Works (logistic regression)

**Files:** `M2_Logistic_Regression_Actual.svg`, `.pdf` and `.png` (300 dpi).

**Print size:** 11.0 × 5.7 in. Print at this native size, at full Methods-column width, so the smallest text stays about 13–14 pt.

**Rebuild** from the STC220 folder:

```
.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/FinalMethodsFigures/scripts/build_m2_logistic.py
```

`scripts/style.py` is a copy of the shared poster style, using the same palette and font as the other poster figures. No earlier figure folder was changed.

## What the figure shows (left to right)

1. **Inputs.** Two groups in one box:
   - **Main predictors** (dark, with the poster's symbols): role, batting ● vs fielding ■; challenges left, 2 ○ vs 1 ●; and the **role × challenges-left interaction**.
   - **Game context** (gray, below a divider): pitch location, ball–strike count, inning and game situation, team and prior challenges.

   The gray styling shows that these are controls, not the comparison of interest.
2. **Logistic regression.** The inputs are combined into a score *z*, shown by the label on the arrow. The panel contains:
   - The formula p = 1 / (1 + e^(−z)).
   - A real sigmoid curve. Its x-axis is the combined model score, z; its y-axis is the estimated probability, marked at 0, 0.5 and 1.
   - Two captions: *"Illustration only, not fitted to our data"* and *"Used because the outcome is yes / no: request or not."*
3. **Output.** "Predicted probability of a challenge request", shown by the arrow labeled *p*. An arrow then leads to the dark **Compare roles** box: "Is the 2 → 1 challenges-left association different for the two roles?"

## Layout choices

- **The curve is the focal point.** It replaces the earlier placeholder box and is the largest element, so a reader in 10 seconds sees the core idea: a yes/no outcome becomes a 0–1 probability.
- **Color is limited.** Blue and orange appear only as role markers. The model elements stay charcoal and gray, as the brief asked.
- **The arrows are labeled z and p.** This ties the formula to the flow without adding text.
- **The curve is honest.** It is the textbook function on a generic axis with no data points, no baseball values and no fitted slope. The italic caption says so explicitly.
- **No results.** There are no odds ratios, R values, confidence intervals or p-values; those belong in Results.

## How to use it in the Methods section (Objective 1)

Place the figure at full column width under 2–3 short bullets, for example:

- "We modeled whether the disadvantaged team requested a challenge (yes/no) on each eligible called pitch using logistic regression."
- "Main predictors were role, challenges left and their interaction; the model also adjusted for recorded game context, with context effects estimated separately for batting and fielding."
- "Our key comparison is whether the one-vs-two-challenges association differs between roles (see the R formula)."

Optional technical line, from STATISTICAL_METHODS_REPORT §4:

> logit(p) = α_role + f_role(context) + β·L + γ·L·Fielding, with L = 1 for one challenge left. In the figure, z is this combined score.

Other details belong in text, not in the figure: the spline coding of pitch location, the fixed ridge penalty, and why review totals were omitted.

## Accuracy notes

- **The context groups match the actual model specification:**
  - Pitch location: signed margin to the zone, mirrored horizontal and normalized vertical position (splines), and the nearest edge.
  - Count.
  - Inning and game situation: inning, outs, base state, score difference, home team and date.
  - Team and prior challenges: team, batter stance, pitcher hand, opponent's challenges left, and strictly prior challenge history.
- **"Prior challenges" is the accurate wording, not "recent".** The history terms are cumulative counts of earlier reviews and opportunities, not a recent-window measure.
- **Adjustment covers recorded context only.** It does not establish cause. Having one challenge left necessarily follows an unsuccessful challenge.
- **The comparison box asks about an association,** matching the conditional odds-ratio ratio. Neither the probability nor the role comparison is causal.
