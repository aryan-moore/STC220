# Poster Figures — Guide

Poster-ready redesigns of the ChallengeSides results. **Presentation only:** every number is read from saved, audited tables; no model was fitted, no data were changed, and no interval was computed for these graphics. The original research figures in `ResearchSummary/FIGURES/` are unchanged.

- **Regenerate:** `.venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/PosterFigures/scripts/make_poster_figures.py` (run from the STC220 root). Before drawing, the script checks each value against the numbers in the figure brief and stops if any value does not match.
- **Format:** every figure is 10 × 6.25 in. PNGs are 300 dpi (3000 × 1875 px). SVGs keep text editable and use Avenir Next, falling back to Helvetica Neue or Arial.
- **Colors:** Batting is blue `#257de0`. Fielding is orange `#f47230`. Comparisons across roles are dark neutral `#2d2d2d`. The blue and orange pass a colorblind-separation check. Because the orange has low contrast on white, every value is also printed in dark text.

---

## ⚠ Keep visible: the original empirical smoother result

The original designated primary test (H1, the empirical smoother) was **not statistically significant: p = 0.144** (seven-test Holm p = 0.866). Its risk-ratio ratio was 0.823, with 95% working interval [0.632, 1.073]. That result stands and was not replaced. The regression results shown below are a separate, conditional analysis.
Source: `ResearchSummary/DATA/robustness_results.csv`, row `historical_H1_original`; `ResearchSummary/DATA/explanatory_details.csv` (`historical_test_families`, H1). See also `ResearchSummary/FINDINGS_AND_TAKEAWAYS.md`, "The smoother is a substantive qualification".

---

## Fig 1 — How often did players challenge?
`Poster_Fig1_Observed_Challenge_Rates_483_Reserved_Games.{svg,png}`

**Caption.** Observed challenge-request rates in the 483 reserved games, by role and challenges remaining. Batting: 4.5% with 2 challenges left and 4.6% with 1 left. Fielding: 2.6% with 2 left and 2.0% with 1 left.

| Group | Requests / opportunities | Rate |
|---|---:|---:|
| Batting, 2 left | 672 / 14,787 | 4.545% |
| Batting, 1 left | 277 / 5,996 | 4.620% |
| Fielding, 2 left | 868 / 33,173 | 2.617% |
| Fielding, 1 left | 282 / 13,787 | 2.045% |

**Source:** `ResearchSummary/DATA/holdout_results.csv` (`observed_role_inventory_counts`, `holdout_frozen`). Independently rebuilt in `IndependentAudit/HoldoutReview/tables/indep_holdout_raw_rates.json`.
**Caveats:**
- These are raw descriptive rates. A rate is requests divided by opportunities, where an opportunity is an adverse ball/strike call while the team had at least one challenge left.
- No raw interval for the reserved games is claimed.
- The small raw batting increase (+0.08 points) is **not** statistically established.
- Both panels share one y-axis that starts at zero.

## Fig 2 — Fielding shows a larger proportional decline
`Poster_Fig2_Adjusted_Relative_Decline_by_Role_Development.{svg,png}`

**Caption.** These are model-adjusted challenge rates from the **development sample** (1,339 games, 188,289 opportunities). Moving from 2 challenges left to 1 left, the adjusted batting rate falls from 4.79% to 3.77% (−21% relative to its own 2-left rate). The adjusted fielding rate falls from 2.76% to 1.64% (−40%). **Both absolute changes are about 1 percentage point:** −1.02 for batting and −1.11 for fielding.

**Source:** `ResearchSummary/DATA/primary_results.csv`, rows `Adjusted_full_role_{bat,def}_{two,one}`, `..._RR_relative_reduction`, and `..._RD`.
**Caveats:**
- These numbers are development-sample, model-adjusted relative changes. They were **not** independently validated in the reserved games: the holdout test validated only the cross-role regression comparison (Fig 3).
- Fielding does **not** have twice the absolute decline. The difference between the two absolute changes is −0.09 points, with 95% interval [−0.54, +0.35], which includes zero.
- The adjusted rates are standardized predictions over each role's own context mix. They are not observed groups.
- The figure shares one axis starting at zero, so the two arrows can be compared directly: they are about the same length.

## Fig 3 — The main pattern appeared again in reserved games
`Poster_Fig3_Development_vs_Reserved_Game_Validation.{svg,png}`

**Caption.** Fielding-to-batting comparison of the change from 2 challenges left to 1 left, with 95% intervals. Development (matched): 0.640 [0.538, 0.761]. 483-game validation: 0.666 [0.502, 0.883]. Both estimates are below 1 and similar to each other.

**Exact effect definition.** This is a conditional odds-ratio ratio: the fielding odds ratio for 1 left vs. 2 left, divided by the batting odds ratio for 1 left vs. 2 left. It comes from the frozen adjusted logistic regression. Below 1 means a more downward inventory association for fielding, conditional on the adjustment set. **It is not a percent change in probability.**
**Source:**
- Development: `HoldoutValidation/tables/development_comparator.csv` (188,046 opportunities, 1,339 games; p = 5.1e-7).
- Validation: `HoldoutValidation/tables/holdout_primary.csv` (67,743 opportunities, 483 games; p = 0.0049).
- Both are mirrored in `ResearchSummary/DATA/holdout_results.csv` and exactly reproduced in `IndependentAudit/HoldoutReview/tables/holdout_comparison_summary.csv`.

**Caveats:**
- Inference uses a game-cluster sandwich with t(G−1).
- The pre-specified criterion was that the upper 95% bound be below 1. It was met.
- The 483 games were reserved from the **same season**. This is not an independent new-season replication.
- It validates only the conditional cross-role association. It does not validate the 21%/40% figures, the smoother, or any strategy claim.
- An interval containing the development estimate does not prove the effects are equal.
- The x-axis uses a log scale, which is the natural scale for ratios.

## Fig 4 — Game context changes the batting comparison
`Poster_Fig4_Raw_vs_Adjusted_Batting_and_Inning.{svg,png}`

**Caption.** Batting, development sample. Raw rates rise slightly from 2 challenges left to 1 left (4.41% → 4.56%). After adjusting for game situation, the rate falls (4.79% → 3.77%). Batting opportunities with 1 challenge left come later in the game on average: inning 6.19, compared with 4.11 with 2 left.

**Source:**
- Rates: `ResearchSummary/DATA/primary_results.csv` (`Raw_observed_bat_*`, `Adjusted_full_role_bat_*`).
- Innings: `ResearchSummary/DATA/explanatory_details.csv` (`history_composition`, Batter, `mean_inning`).

**Caveats:**
- The raw batting change is uncertain: risk ratio 1.034 [0.944, 1.132].
- The report shows that inning composition **accounts for much** of the raw-versus-adjusted reversal. It does not show that inning causally explains all of the behavior.
- The full seven-stage adjustment ladder is intentionally omitted. See `ResearchSummary/FIGURES/Figure_5_...`.
- The y-axis starts at zero.

## Fig 5 (optional) — The result held up across model choices
`Poster_Fig5_Robustness_Model_Versions_and_Team_Deletion.{svg,png}`

**Caption.** Development sample, fielding-to-batting conditional odds-ratio ratio (same definition as Fig 3). The main estimate is 0.643 [0.523, 0.792]. Ten recorded model specifications had point estimates from 0.637 to 0.674, and every one of their 95% upper bounds was below 1 (largest: 0.855). Dropping one team at a time (30 refits) gave point estimates from 0.624 to 0.666.

**Source:** `ResearchSummary/DATA/primary_results.csv` (`Historical_adjusted_primary`); `ResearchSummary/DATA/robustness_results.csv` (`fixed_specification_*`, 10 rows; `delete_team_*`, 30 rows).
**Caveats:**
- The team-deletion dots are individual point estimates. They are **not** a confidence interval, and no interval is drawn for them.
- This uses the historical development cohort (188,289 opportunities, multiway uncertainty envelope, t29). That is not the matched comparator in Fig 3, so 0.643 and 0.640 differ slightly.
- Robustness within the development data does not replace the holdout test.

---

## Recommended poster emphasis
1. **Fig 3:** the validated main result. Give it the most space.
2. **Fig 2:** the headline role difference, with the guard against misreading the absolute changes built in.
3. **Fig 4:** the most intriguing "aha" for visitors.

Fig 1 works well as a small opening context panel. Fig 5 can be shrunk or omitted, since it partly repeats Fig 3.
