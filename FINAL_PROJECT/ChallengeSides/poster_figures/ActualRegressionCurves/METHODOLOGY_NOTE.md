# Fitted location curves — methodology note

**Figure:** `Fitted_Location_Curves.{svg,pdf,png}`. Print size 11.5 × 7.15 in; the PNG is 300 dpi and the SVG and PDF are vector.

**Data:** `curves.csv` holds every plotted value, with its band and support counts. `verification.json` holds the reproduction checks.

**Scripts** (run from the STC220 folder):

```
.venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ActualRegressionCurves/scripts/compute_curves.py   # ~10 s
.venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ActualRegressionCurves/scripts/plot_curves.py
```

## Which model

These are predictions from the **original primary development model**:

- Cohort: the historical corrected development data, 1,339 games, 188,289 opportunities and 5,707 requests.
- The cohort is loaded with the original loader (`common.load`), which asserts that none of the 483 reserved games are present.

**No model was refitted.** The script works in five steps:

1. It rebuilds the 190-column primary design with the original code (`ChallengeSides/code/core.py` → `Design(q, 'primary')`). That design includes the margin spline, the x/z splines, the x×z term, the edge category, the role-specific context terms, `last` and `role_last`.
2. It checks that the column names, centering means, scales and penalties exactly match `tables/primary_coefficients.csv`.
3. It applies the **saved** coefficients from that file. The score at the saved coefficients is 5.1×10⁻⁸, which confirms they are the converged fit.
4. It **reproduces the saved full-role standardized probabilities** from `tables/regression_probability_effects.csv` to within 10⁻¹⁷: batting 2-left 4.787%, batting 1-left 3.770%, fielding 2-left 2.756%, fielding 1-left 1.645%.
5. It **reproduces the saved clustered SE of the conditional log OR-ratio**, 0.1016040, from `tables/conditional_effect.csv`.

## X-axis: signed distance from the zone edge

The x-axis is **M**, the model's own margin variable. It is the reconstructed distance in inches from the strike-zone boundary, using the rounded ball-contact edge (ball radius subtracted). The model enters it through a cubic B-spline with knots at −3, −1, 0, 1 and 3 inches.

M is **oriented toward the challenging side**:

| Role | Original call | Positive M means | Negative M means |
|---|---|---|---|
| Batting | Called strike | Pitch **outside** the zone (the strike call looks wrong) | Pitch inside the zone |
| Fielding | Called ball | Pitch **inside** the zone (the ball call looks wrong) | Pitch outside the zone |

So 0 is the zone edge for both roles, and positive values always mean the evidence favours the side that could challenge. The raw request rates confirm this: they rise steeply with M for both roles. The scale has the same meaning for both roles, but the physical direction is mirrored. That is why the figure uses **two aligned panels**, with "inside zone / outside zone" labels under each axis.

## How each curve point is computed

The location variable cannot simply be substituted into every observed pitch. **M is a deterministic function of the same pitch coordinates that also set the horizontal and vertical position splines, the x×z term and the nearest-edge category.** Setting M = +2 on a pitch whose stored x/z place it deep inside the zone would create a pitch that cannot exist. Full-distribution substitution of M was therefore **not** used.

Instead, each point is a **location-local model standardization**:

1. For role r and location m, take every observed development opportunity of that role.
2. Give each one a Gaussian kernel weight in its observed M, with standard deviation 0.35 in, centred at m.
3. Compute the model's predicted probability for each of those real pitches with its own recorded geometry and context, setting inventory to **2 left** (`last` = 0) and again to **1 left** (`last` = 1).
4. Report the weighted averages.

So the two inventory curves in a panel use **the same pitches and the same weights**; they differ only in the inventory term. Every number is a genuine prediction from the fitted model at real covariate values. The shape is whatever the model produces: it is a smooth rise, not a forced S-curve. It reflects both the margin spline and the context mix of pitches at each location, such as count and inning.

Batting and fielding curves are averaged over different pitches (called strikes versus called balls). They are not two predictions for one identical pitch.

## Support

Each panel shows only locations where the ±0.5 in window around m contains:

- at least 300 opportunities,
- at least 30 requests, and
- at least 75 opportunities at **each** inventory level.

The supported ranges are −4.6 to +3.0 in for batting and −3.9 to +2.8 in for fielding. The left limit is set by the request requirement, because requests are rare when the call looks clearly correct. The right limit is set by the small number of pitches far on the "call looks wrong" side.

## Uncertainty bands

The 95% bands use the project's audited development convention (STATISTICAL_METHODS_REPORT §7):

1. Delta-method row influences come from the penalized Hessian at the saved fit, the same influence formula as the original code.
2. They are summed within clusters.
3. The standard error is the **largest** of the game, game+team, game+catcher and game+pitcher clustered variances.
4. The band is ± t₀.₉₇₅,₂₉ × SE.

The same code reproduces the saved primary SE exactly, which checks this machinery. No model was refitted and no hypothesis test was run.

**Limitation:** the kernel weights are treated as fixed, so the bands describe uncertainty in the fitted coefficients, not in where pitches happen to fall. They are pointwise bands, not simultaneous ones. They also inherit every caveat of the development interval: 30 teams, repeated participants, and a fixed ridge penalty whose bias the bands do not remove.

## How to read it, and what not to claim

- Request probability rises sharply as the pitch moves to the challenger's side of the edge. The rise is much steeper for fielding.
- At a given location, the 1-left curve sits below the 2-left curve in both panels. The gap is visibly larger for fielding, which is the same pattern summarized by the conditional odds-ratio ratio in Results.
- These are **model-based associations from observational data**. They do not show that location or remaining inventory *causes* the decision. One challenge left always follows an unsuccessful challenge, so the inventory gap may also reflect feedback, confidence or other unmeasured factors.
- The curves are development-sample estimates. The reserved validation tested only the conditional OR-ratio, not these curves.
- The vertical gap between curves here is in **probability**, averaged over local pitches. It is not the odds-ratio scale, so the headline R should not be read directly off this figure.

## Files and integrity

Nothing in `tables/`, `verification/`, `HoldoutValidation/` or `ResearchSummary/` was written or changed.

Importing the original code on the first run made Python write `__pycache__` bytecode folders inside `ChallengeSides/code/`, `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/` and `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/`. Those were deleted immediately, and the script now disables bytecode writing.
