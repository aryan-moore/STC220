# PosterReadyFigures: figure guide

This is the final refinement pass of the ChallengeSides poster visuals. It contains **six main figures and one optional robustness figure**. These are figures only: no poster layout and no slides. Every number is read from saved, audited tables. No model was refit, no new test was run, and the consumed holdout was not reopened. Nothing in `PosterSectionAssets/` or `ResearchSummary/` was changed.

![Contact sheet](CONTACT_SHEET.png)

## Files

| # | Folder | Stem (each has `.svg`, `.pdf`, `.png`) | Print size | Status |
|---|---|---|---|---|
| 1 | `01_ABS_Challenge_System/` | `Fig1_ABS_Challenge_System` | 11.5 × 2.86 in | Essential |
| 2 | `02_Data_and_Methods/` | `Fig2_Data_and_Study_Design` | 11 × 5.05 in | Essential |
| 3 | `03_Raw_Challenge_Behavior/` | `Fig3_Observed_Challenge_Rates` | 11 × 6.0 in | Essential |
| 4 | `04_Inning_and_Context/` | `Fig4_Inning_Composition_Batting` | 11 × 5.85 in | Essential |
| 5 | `05_Adjusted_Main_Result/` | `Fig5_Absolute_vs_Relative_Decline` | 11 × 5.25 in | Essential |
| 6 | `06_Holdout_Validation/` | `Fig6_Reserved_Game_Validation` | 11 × 5.45 in | Essential (most prominent) |
| 7 | `07_Robustness_Optional/` | `Fig7_Sensitivity_Optional` | 11 × 7.0 in | Optional |

- `CONTACT_SHEET.png` shows all seven figures together, for review only.
- `scripts/style.py` holds the shared visual system and the verified data access. Its `D.verify()` stops the build if any headline number differs from the audited tables.
- `scripts/build_figures.py` builds all seven figures and writes `scripts/source_values.csv`, which lists every plotted number with its interval, the label shown and the source row.
- `scripts/contact_sheet.py` builds the contact sheet.
- Rebuild from `STC220/` with: `.venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_figures.py && .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/contact_sheet.py`

## Shared visual system

| | |
|---|---|
| **Size** | Figures 2–7 are **11 in wide** (Figure 1 is 11.5 in), for a poster column of about 11–12 in. Place them at 100% (or slightly larger), never smaller. PNGs are 300 dpi (3300 px wide). SVG and PDF are pure vector with live, editable text and no embedded raster. |
| **Type** | Avenir Next. Title 27 pt bold (Title Case, 4–8 words). Subtitle 18 pt gray. Axis/row labels 21 pt. Ticks 19 pt. Plotted values 22 pt bold. **No text below 16 pt.** |
| **Roles** | Batting = blue `#2f6db5` circle. Fielding = Princeton orange `#e77500` square. |
| **Inventory** | Hollow marker = 2 challenges left. Filled marker = 1 left. |
| **Neutral** | Charcoal for structure and cross-role ratios (diamonds). Hollow diamond = reserved games or a different estimand. Dashed interval = different estimand (smoother). |
| **Intervals** | 95% intervals with end caps, 3.6 pt stroke. Reference lines are gray dashed (0 for differences, 1 for ratios). |
| **Scales** | Probability axes start at 0. Ratio axes are log scale. |
| **Precision** | Rates and percentage points: 2 decimals. Relative changes: whole percent. Ratios: 3 decimals. p-values: 3 decimals. |
| **Header** | One title plus one subtitle that states the data status (raw / model-adjusted / reserved). Internal all-caps classification labels and explanatory paragraphs were removed. |

The terms "opportunity" and "adverse call" mean the same thing here: an original umpire call against the challenging side, made while that team had at least one challenge left. For batting this is a called strike; for fielding, a called ball.

---

## Figure 1: ABS Challenge System

1. **Poster section:** Background.
2. **Main takeaway:** How a single ABS challenge works: left to right, pitch is thrown → umpire calls ball or strike → if a player challenges → ABS reviews tracked pitch → **Overturned** (call reversed, challenge kept) or **Call stands** (call confirmed, one challenge used). The figure is deliberately minimal. The shared team bank (2 per game, used by both batting and fielding), who may challenge (the batter for a called strike; the catcher or pitcher for a called ball), and the fact that unchallenged calls stay in the analysis all belong in the Background text.
3. **Data source:** Conceptual. The rules follow `ResearchSummary/STATISTICAL_METHODS_REPORT.md` §2 ("Each team begins regulation with two challenges. Both roles use that team's bank. A successful review retains the bank; an unsuccessful review reduces it") and `FINDINGS_AND_TAKEAWAYS.md` §A. Fielding requests come from catchers (3,006) and pitchers (97).
4. **Population / n:** None. This is a rules diagram, not data.
5. **Estimand:** None.
6. **Uncertainty:** Not applicable.
7. **Essential limitations:**
   - The figure deliberately leaves out extra-inning replenishment because the study excludes extra innings.
   - It does not say *when* a challenge must be requested, who signals it, or anything about technical outages. Those details are not in the research documentation.
   - The study's opportunities are a measurable *proxy*. Not every retained pitch is certified as legally challengeable; position-player pitching screens are imperfect (see the eligibility audit).
8. **Suggested caption:** *How a challenge works under ABS. Each team starts a game with two challenges, shared by its batters and its catcher/pitcher. An overturned call keeps the challenge; a confirmed call uses one.*
9. **Status:** Essential.

**Changes from 01C:** redesigned as a simple left-to-right flowchart that forks into two emphasized outcome boxes. Everything beside the main flow (bank, no-challenge branch, role labels, tokens) was removed for simplicity; those facts now go in the poster text. The figure is 11.5 × 2.86 in, a short strip with no internal title (the poster heading labels it), for the top of the Background section.

## Figure 2: From Pitches to Analysis Samples

1. **Poster section:** Data / Methods.
2. **Main takeaway:** Analysis units are adverse umpire calls with usable data and a positive bank. Each is labeled batting (called strike) or fielding (called ball). Games were split into a development sample and a reserved sample analyzed once.
3. **Data source:** `ResearchSummary/DATA/summary_statistics.csv` (`development_historical`, `development_matched`, `holdout_frozen`). Funnel stages: `HoldoutValidation/tables/development_pipeline_funnel.csv` and `holdout_funnel.csv`.
4. **Population / n:**
   - Development: 1,339 games, **188,289** opportunities, 5,707 requests.
   - Cleaned development for the frozen comparison: the same games, **188,046** opportunities, 5,707 requests. This is a *version of the same sample*, shown nested inside the development box. It is not an additional cohort and must not be added to anything.
   - Reserved: **483** games, **67,743** opportunities, 2,099 requests.
5. **Estimand:** None (counts).
6. **Uncertainty:** Not applicable.
7. **Essential limitations and intermediate counts moved out of the figure:**

   | Stage | Development | Reserved |
   |---|---:|---:|
   | All recorded pitches | 395,843 | 142,483 |
   | Regulation innings 1–9 | 390,457 | 140,775 |
   | Ordinary umpire-called balls/strikes | 202,636 | 72,575 |
   | Usable pitch geometry | 202,533 | 72,515 |
   | Own bank ≥ 1 (historical cohort) | **188,289** | 67,776 |
   | Excluding identified position-player calls | 188,049 | 67,743 |
   | Excluding 3 known count-anomaly keys (final) | **188,046** | **67,743** |

   - Each called pitch is adverse to exactly one side, so "ordinary called pitches" equals the pool of adverse calls before the bank screen.
   - Swings, automatic calls, extra innings and zero-bank calls are outside the analysis.
   - A further 603 games were reserved for earlier training work and are not analyzed here.
   - Same season (2026), with the same 30 teams in both samples.
8. **Suggested caption:** *Opportunities are umpire calls against the challenging side, with usable tracking data and at least one challenge left (called strikes for batting, called balls for fielding). The model was developed on 1,339 games and tested once on 483 reserved games from the same season.*
9. **Status:** Essential.

**Changes from 03A:** six stage boxes with paired counts became three labeled stages plus two outcome boxes. The cleaned 188,046 is shown *inside* the development box.

## Figure 3: Observed Challenge Rates

1. **Poster section:** Results (raw patterns).
2. **Main takeaway:** Before any adjustment, fielding requests fall clearly with one challenge left. Batting requests show a small rise that is **not statistically established** (its interval includes 0).
3. **Data source:** `ResearchSummary/DATA/primary_results.csv`, rows `Raw_observed_{bat,def}_{two,one}` (rates) and `Raw_observed_{bat,def}_RD` (changes).
4. **Population / n:** Historical development cohort: 1,339 games, 188,289 opportunities.

   | Group | Requests / opportunities | Rate [95% CI] |
   |---|---:|---:|
   | Batting, 2 left | 1,849 / 41,936 | 4.41% [4.07, 4.75] |
   | Batting, 1 left | 755 / 16,567 | 4.56% [4.15, 4.97] |
   | Fielding, 2 left | 2,357 / 92,465 | 2.55% [2.38, 2.72] |
   | Fielding, 1 left | 746 / 37,321 | 2.00% [1.75, 2.25] |

   - Batting change: **+0.15 points [−0.26, +0.56]**.
   - Fielding change: **−0.55 points [−0.75, −0.35]**.
5. **Estimand:** Observed request probability per opportunity, and the raw within-role difference (1 left − 2 left, percentage points).
6. **Uncertainty:** 95% working intervals, using the largest scalar sandwich variance among game, game+team, game+catcher and game+pitcher clustering, with a t(29) reference. Pointwise and exploratory.
7. **Essential limitations:**
   - These are raw rates that mix game situations; one-left opportunities occur later in games (Fig. 4).
   - The raw batting increase is not established and must not be described as a finding. The raw batting risk ratio is 1.034 [0.944, 1.132].
   - The y-axis starts at 0, so the slopes are not exaggerated.
8. **Suggested caption:** *Raw request rates per adverse call in 1,339 development games (95% CIs). Fielding requests fell with one challenge left; the small batting increase is within sampling uncertainty.*
9. **Status:** Essential.

**Changes from 05B:** shorter title. The side commentary and duplicate end-of-line role labels were removed. Each line now carries one label, its role plus the raw change with its interval, and the plot area is larger.

## Figure 4: Teams Reach One Challenge Left Later in Games

1. **Poster section:** Results (between the raw and adjusted figures), or Methods as the motivation for adjustment.
2. **Main takeaway:** Batting opportunities with one challenge left are concentrated late in games (mean inning **6.2**). Those with two left are concentrated early (mean inning **4.1**). Comparing raw rates therefore compares different mixes of game situations.
3. **Data source:**
   - Per-inning counts: `ChallengeSides/tables/raw_inning_distribution.csv`. This is a saved descriptive output of the corrected release, not listed in the ResearchSummary manifest. The build verifies that its totals equal the audited group counts and that its means equal the audited mean innings.
   - Mean innings: `ResearchSummary/DATA/explanatory_details.csv` (`history_composition`, `mean_inning`).
4. **Population / n:** Development batting opportunities: 41,936 with 2 left and 16,567 with 1 left. Each line sums to 100%.
5. **Estimand:** Empirical distribution of opportunities over innings 1–9, within each inventory group (descriptive).
6. **Uncertainty:** None shown. These are complete descriptive counts of the analyzed sample, not estimates.
7. **Essential limitations:**
   - This shows **composition, not causation**. Inning is *one* documented source of the raw-vs-adjusted difference. In the fixed adjustment ladder, adding inning moved the batting risk ratio from 0.997 to 0.791. An observed-rate decomposition gives −1.081 points within innings plus +1.229 points from composition, which equals the +0.148 raw difference. However, ladder attribution depends on the order of entry, covariates overlap, and earlier failed reviews, beliefs and unobserved factors may also matter.
   - Fielding has a nearly identical shift (mean inning 4.12 with 2 left vs 6.09 with 1 left). It is omitted because it does not strengthen the point: fielding's raw decline holds both before and after adjustment. The two-role version remains available as `PosterSectionAssets/04_Methods/04C_Inning_Composition`.
   - In 7 of 9 innings, the batting rate with one left is lower than with two (`explanatory_details.csv`, `innings_one_rate_lower`).
8. **Suggested caption:** *Share of batting opportunities in each inning. Teams typically reach one remaining challenge later in games, which changes the mix of situations being compared. This motivates adjusting for game context; it does not show that inning causes the behavior.*
9. **Status:** Essential. (If space is very tight, it can become one sentence with the 4.1 vs 6.2 means, but the figure carries the batting reversal far better than text does.)

**Changes from 04C:** batting only. Grouped bars became two connected profiles (hollow = 2 left, filled = 1 left) with direct labels and mean-inning markers.

## Figure 5: Similar Absolute, Different Relative Declines

1. **Poster section:** Results (main finding).
2. **Main takeaway:** After model adjustment, both roles request about **1 percentage point** less with one challenge left. Because fielding starts from a lower rate, that is a **−40%** relative decline for fielding versus **−21%** for batting.
3. **Data source:** `ResearchSummary/DATA/primary_results.csv`:
   - `Adjusted_full_role_{bat,def}_RD` (absolute changes).
   - `Adjusted_full_role_{bat,def}_RR_relative_reduction` (stored as % reductions; plotted with sign flipped as % changes).
   - `Adjusted_full_role_RD_difference` (footnote).
4. **Population / n:** Historical development cohort, 188,289 opportunities, 1,339 games.
5. **Estimand:** **Model-adjusted** (standardized) probabilities from the role-specific penalized logistic regression. For each opportunity of a role, inventory is set to 1 or 2 while the recorded context is kept, then predictions are averaged within the role.

   | | Absolute (points) | Relative |
   |---|---:|---:|
   | Batting | −1.02 [−1.40, −0.63] | −21% [−28, −13] |
   | Fielding | −1.11 [−1.30, −0.92] | −40% [−46, −34] |
   | Fielding − batting | −0.09 [−0.54, +0.35] | — |

   The adjusted probabilities behind these changes are: batting 4.79% → 3.77%; fielding 2.76% → 1.64%.
6. **Uncertainty:** 95% working intervals, using the same largest-scalar multiway sandwich envelope with t(29) as Fig. 3.
7. **Essential limitations:**
   - **The absolute declines do not differ significantly.** The footnote reports the direct contrast, which includes 0. That interval is also not evidence that the declines are equal.
   - The −21% and −40% are **marginal probability (risk-ratio) reductions from the development model**. They were **not** validated in the reserved games, which tested only the conditional odds-ratio ratio (Fig. 6). The two quantities are not interchangeable: an odds-ratio ratio is not a probability ratio.
   - The adjusted batting decline depends strongly on game-context adjustment (Figs. 3–4). Raw batting rates do not decline.
   - Adjusted probabilities are model-based summaries, not additional observed groups. The adjusted 2-left batting rate (4.79%) can exceed both raw batting rates because it evaluates a different context mix.
   - These are observational associations. They say nothing about motive ("conservation" is shorthand only), causality or optimal strategy.
8. **Suggested caption:** *Model-adjusted change in request probability from two to one challenge left (development sample, 95% CIs). Both roles decline by about one percentage point. Because fielding starts lower, this is a larger relative decline (−40% vs −21%). These marginal probability changes come from the development model and were not themselves tested in the reserved games.*
9. **Status:** Essential.

**Changes from 06B:** the title is one line, and the plotted region and value labels are larger. Panel headers name the unit once. The interpretive sentence became a compact role-contrast footnote.

## Figure 6: The Finding Reappeared in Reserved Games

1. **Poster section:** Validation. Give it the most prominent results placement.
2. **Main takeaway:** The pre-specified cross-role comparison, **frozen before access** and run once on 483 reserved games, gave an interval entirely below 1 (0.666 [0.502, 0.883]). This is close to the matched development estimate (0.640 [0.538, 0.761]).
3. **Data source:**
   - Development: `HoldoutValidation/tables/development_comparator.csv`.
   - Reserved: `HoldoutValidation/tables/holdout_primary.csv`.
   - Both also appear in `ResearchSummary/DATA/primary_results.csv` (`Matched_development_frozen`, `Reserved_primary_frozen`).
4. **Population / n:**
   - Development: cleaned matched cohort, 1,339 games, 188,046 opportunities.
   - Reserved: 483 games, 67,743 opportunities, 2,099 requests.
   - Holdout coefficients were estimated separately; no development data were pooled.
5. **Estimand:** The **conditional fielding/batting inventory odds-ratio ratio**: (fielding odds ratio, 1 vs 2 left) ÷ (batting odds ratio, 1 vs 2 left), from the frozen penalized logistic regression with game-context adjustment. Below 1 means the inventory association is more downward in fielding than in batting, conditional on the specified adjustment. It is not a percent change in probability.
6. **Uncertainty:** 95% intervals from the frozen convention: centered penalized-score game-cluster sandwich, G/(G−1) correction, t(G−1). The pre-set pass rule (whole two-sided 95% interval below 1) was met. Two-sided p = 0.0049 (shown as 0.005).
7. **Essential limitations:**
   - **Same-season split, not external replication.** The reserved games come from 2026, and teams and players recur. The freeze was self-sealed, not externally registered. The reserved games appeared in earlier aggregate summaries. The reserve is now consumed.
   - The test validates **only** the conditional odds-ratio-ratio interaction. It does **not** validate the 21%/40% marginal declines (Fig. 5), the empirical smoother or a strategic claim.
   - The interval still allows a substantial range of effect sizes, including meaningfully smaller associations.
   - Development here is the *matched* comparator (0.640), not the historical estimate (0.643 [0.523, 0.792]). The two differ in cohort (−243 rows) and inference convention, not because a stronger estimate was chosen.
   - An auditor's **post hoc** wider uncertainty envelope on the same holdout gave [0.481, 0.921], p = 0.0158: still below 1, but wider (Fig. 7). It is a sensitivity, not a replacement.
   - The independent holdout review verdict was **conditional pass**.
8. **Suggested caption:** *Conditional fielding/batting inventory odds-ratio ratio (95% CI; log scale). Values below 1 mean the 1-vs-2 association is more downward when fielding. The specification was frozen before the 483 reserved games were analyzed once (p = 0.005). The reserved games are from the same season, so this is an internal holdout, not an independent replication.*
9. **Status:** Essential (headline evidence).

**Changes from 07A:** a shorter title and larger estimates and intervals. The labels are "Development" and "483 reserved games". The p-value sits in the row subtitle, and the rule and definition text moved to this guide. A direction cue (← more decline when fielding) was added beside the null line.

## Figure 7 (optional): Sensitivity to Analysis Choices

1. **Poster section:** Validation / Robustness, as a small supporting panel.
2. **Main takeaway:** The conditional odds-ratio ratio stays below 1 across representative model, eligibility and uncertainty choices. The original designated empirical-smoother test, which estimates a **different quantity**, was **not significant** (p = 0.144).
3. **Data source:**
   - `ResearchSummary/DATA/primary_results.csv`: `Historical_adjusted_primary`.
   - `ResearchSummary/DATA/robustness_results.csv`: `ladder_OR_L0`, `fixed_specification_progression_context`, `identified_position_exclusion_exclude_240_identified_position_player_calls`, `holdout_auditor_multiway`, `historical_H1_original`.
   - `HoldoutValidation/tables/holdout_primary.csv`.
4. **Population / n:** Development rows use the historical cohort (188,289), except the eligibility row (188,049). Reserved rows use 67,743.
5. **Estimand:**
   - **Upper panel:** conditional fielding/batting inventory **odds-ratio ratio**.
   - **Lower panel (separate axis):** the original empirical smoother's **risk-ratio ratio** on a shared geometry/count/inning/score support. These are different estimands, so they are kept on separate axes and must not be compared numerically as if identical.

   | Row | Estimate [95% CI] |
   |---|---:|
   | Main model | 0.643 [0.523, 0.792] |
   | No context adjustment (raw intercepts) | 0.753 [0.654, 0.867] |
   | Added game-progression terms | 0.674 [0.539, 0.841] |
   | Stricter eligibility screen (240 position-player calls removed) | 0.640 [0.521, 0.785] |
   | Reserved: frozen primary test | 0.666 [0.502, 0.883] |
   | Reserved: auditor's post hoc multiway uncertainty | 0.666 [0.481, 0.921] |
   | Original empirical smoother H1 (risk-ratio ratio) | 0.823 [0.632, 1.073], p = 0.144 |

6. **Uncertainty:**
   - Development rows: largest-scalar multiway sandwich, t(29).
   - Frozen holdout: game-cluster sandwich, t(G−1).
   - Auditor row: post hoc development-style multiway envelope.
   - Smoother: the original pre-specified crossed game×team bootstrap envelope. It is shown unchanged; the post-audit narrower two-way interval [0.702, 0.966] is *not* substituted, per the figure audit.
7. **Essential limitations:**
   - Rows were chosen to be representative and distinct, not favorable. They include the least-adjusted model, the widest holdout interval and the non-significant smoother.
   - The full set: ten saved specifications range 0.637–0.674, and 30 leave-one-team-out estimates range 0.624–0.666. These appear in `ResearchSummary/FIGURES/Figure_4_*` and `PosterSectionAssets/07_Validation_and_Robustness/07B_*` / `07C_*`.
   - The smoother's seven-test Holm p = 0.866. Its narrower post-audit intervals do **not** retroactively make H1 significant.
   - Same-data robustness checks are not independent confirmations.
8. **Suggested caption:** *Sensitivity of the fielding/batting comparison (95% CIs; log scale). Upper panel: conditional odds-ratio ratios across model, eligibility and uncertainty choices. Lower panel: the originally designated empirical-smoother test estimates a different quantity (a risk-ratio ratio) and was not significant (p = 0.144).*
9. **Status:** **Optional.** Include it if the poster has a robustness panel. If space is tight, exclude it and put this sentence in the Validation text instead: *"The conditional ratio stayed below 1 across ten model specifications and all 30 leave-one-team-out refits; the originally designated empirical-smoother test, which estimates a risk-ratio ratio, was not significant (p = 0.144)."* Do **not** drop the p = 0.144 caveat from the poster.

**Changes from 07B:** nine rows became six odds-ratio-ratio rows in two labeled groups. The smoother moved to its own panel and axis, and values sit in a right-hand column.

---

## Statements the poster text must keep

- Raw batting rates **do not decline** (+0.15 points [−0.26, +0.56]).
- The adjusted batting decline **depends strongly on game-context adjustment**, especially inning.
- Absolute (≈ −1 point each, difference not significant) and relative (−21% vs −40%) changes are **different quantities**.
- The −21% and −40% are development-model marginal probability declines. The reserved games tested **only** the conditional odds-ratio ratio.
- The original empirical-smoother H1 was **not significant (p = 0.144)**.
- The reserved sample is a **same-season split**, not pristine external replication.
- The findings do **not** establish causality, motivation or optimal strategy.

## Recommended order (traditional scientific poster)

| Poster section | Figure | Role |
|---|---|---|
| **Background** | Fig. 1: ABS Challenge System | The shared bank and the two outcome rules |
| **Research Question** | (text only) | "Does having one rather than two challenges left relate differently to requests at bat and in the field?" Fig. 1's "2 left / 1 left" states lead into it. |
| **Data / Methods** | Fig. 2: From Pitches to Analysis Samples | Units, roles and the development/reserved split |
| **Results** | Fig. 3: Observed Challenge Rates → Fig. 4: Teams Reach One Challenge Left Later in Games → Fig. 5: Similar Absolute, Different Relative Declines | Raw pattern, then why adjustment matters, then the adjusted finding |
| **Validation** | **Fig. 6: The Finding Reappeared in Reserved Games** (prominent); optional Fig. 7 beside or below it | The frozen holdout test, then robustness and the smoother caveat |
| **Conclusions** | (text only) | Limited observational conclusion, with the statements listed above |
