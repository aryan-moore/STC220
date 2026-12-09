# FIGURE AUDIT

All PNGs in `ChallengeSides/figures/` were viewed. Values were checked against `tables/regression_probability_effects.csv`, `reconciliation_display.csv`, `robustness_conditional.csv`, `support_retention.csv`, `figure6_uncertainty_intervals.csv`, `extension_tests.csv`, and against my reproductions. **No plotted number disagrees with its source table.** Downscaled review copies are in `results/fig_previews/`; originals were not modified.

| Fig | Verdict | Main reason |
|---|---|---|
| 01 Challenge probabilities | **PASS WITH CHANGES** | Correct values; hides the raw batting increase |
| 02 Absolute vs relative | **PASS WITH CHANGES** | Correct and useful; same omission |
| 03 Method reconciliation | **PASS WITH CHANGES** | Inconsistent interval methods across rows |
| 04 Geometry curves | **PASS WITH CHANGES** (optional figure) | Misleading y-axis; wrong population line |
| 05 Robustness / influence | **PASS** (minor changes) | Accurate |
| 06 Support / dependence | **FAIL** (right panel) | Panel title asserts a false explanation |
| S1 Contextual extensions | **PASS** (minor) | Accurate, appropriately labeled exploratory |

## 01_challenge_probabilities — PASS WITH CHANGES
- Values 4.79 / 3.77 / 2.76 / 1.64 %, the 21.2 % / 40.3 % relative decreases and the 1.02 / 1.11 pp absolute decreases match the tables. Intervals match the working intervals.
- **Required:** add the raw rates (4.41 → 4.56 % batting; 2.55 → 2.00 % fielding), e.g. as markers. Readers will otherwise assume a raw batting decline. The adjusted batting two-left value (4.79 %) exceeds *both* raw batting rates, which needs explaining.
- **Required:** retitle from "Adjusted requesting decreases with one remaining challenge" (implies a within-team change) to an associational statement, e.g. "Adjusted request probability is lower with one remaining challenge."
- Caption: say "model-standardized to each role's own covariate distribution (different populations per role)."

## 02_absolute_relative_scales — PASS WITH CHANGES
- Values correct. Relative intervals equal 1 − RR intervals: batting [13.4, 28.4], fielding [34.2, 45.9]. Axes start at 0. Good.
- **Required:** add the between-role contrasts directly (RR ratio 0.758 [0.655, 0.876]; RD difference −0.095 [−0.54, 0.35]). Non-overlap of two marginal intervals is not the test of a difference.
- Note that both scales depend on inning adjustment (raw: +0.15 vs −0.55 pp).

## 03_method_reconciliation — PASS WITH CHANGES
- All rows are marginal RR ratios, correctly labeled. Values match `reconciliation_display.csv`.
- **Required:** the empirical row's interval uses the crossed game×team bootstrap, which double-counts the intersection (SE 0.133 vs 0.076 two-way; STATISTICAL_METHODS_AUDIT §E). The other rows use two-way sandwich intervals. Either show the empirical row with both intervals (game/team two-way [0.704, 0.963] and crossed [0.627, 1.082]) and label them, or state the asymmetry in the caption. **Do not silently swap** in the narrower interval: the pre-specified H1 used the crossed envelope.
- **Recommended:** label the Bayesian rows "Bayesian completion (approximate; derived from the same regression fit)." They are not an independent method.
- Recommended: add the unadjusted RR ratio (0.759) as a reference row. It is informative that raw data already show the role contrast.

## 04_geometry_curves — PASS WITH CHANGES (not scientifically necessary)
- **Misleading axis:** 0–100 % shared y-axis while batting never exceeds ~27 %. The batting one- vs two-left curves are visually flattened. Use independent y-axes (e.g. 0–30 % and 0–70 %) or a log-odds scale.
- **Wrong population statement:** the caption says "188,289 … calls," but the curves are the shared-support target (117,671 calls / 3,755 requests).
- Bands are crossed-bootstrap envelopes (same over-wide issue).
- The figure does not address the research question (role × inventory). Treat it as supplementary.

## 05_robustness_influence — PASS (minor)
- Left panel matches `robustness_conditional.csv` exactly. The right panel shows all 30 team-deletion refits (0.624–0.666).
- Minor: "Progression + late-close" is a different estimand (inning-5 contrast), which the caption says. "Exclude low-speed proxy" should read "Exclude low-speed screen (75 % confirmed position players)." Add the 240-verified-position-player row.
- Recommended: add the unadjusted and geometry+count rows from my ladder (0.753, 0.760). That is the most informative robustness check (adjustment dependence) and it is favorable.

## 06_support_dependence — FAIL (right panel); left panel PASS
- Left panel values match `support_retention.csv` (e.g. fielding bank-1 opportunities 52.3 %, requests 67.3 %).
- **Right panel title "Repeated teams widen uncertainty" is incorrect.** Team-only clustering gives SE 0.076, about the same as game-only 0.073. The wider interval comes from the crossed bootstrap's double counting, not from team dependence. The caption's "larger repeated-team envelope is primary" enshrines a conservative estimator as if it measured a real dependence feature.
- **Correction:** show game-only, team-only, two-way game+team ([0.704, 0.963]) and crossed ([0.627, 1.082]) intervals, titled e.g. "Empirical uncertainty depends on the variance estimator." State that the pre-specified H1 used the crossed envelope (p=0.144).

## S1_contextual_extensions — PASS (minor)
- Holm p=1 for both tests matches `extension_tests.csv` (p=0.588, 0.752). Correctly labeled exploratory and marginal RR.
- Minor: the panel titles carry conditional-test p-values above marginal-RR displays. Keep the caption sentence noting the scale difference.

## Hidden less-conclusive results?
Yes, two:
1. The raw batting rate *increases* with one remaining. It appears only in text.
2. The pre-specified primary test H1 (empirical, p=0.144) is presented as a "less conclusive" secondary method rather than as the failed primary test it was. No figure states its pre-specified status.
