# Six ABS ideas: exploratory feasibility findings

November 17, 2026 · STC 220 · All estimates are exploratory

**Prioritize #7 as a role-specific association study.** The proposed universal conservatism hypothesis is not supported: leading is associated with less hitter use, but more fielding-side use. After context, location, and regularized player/pitcher adjustment, the leading-minus-trailing difference is **-0.31 [-0.65, +0.02] percentage points for hitters** and **+0.26 [+0.08, +0.43] for the fielding side**. The hitter interval includes zero; the defensive estimate points opposite to the original hypothesis. #62 is the strongest alternative, framed around selection over available opportunities rather than a new discovery of declining late-game success.

The result is a useful feasibility outcome even though it does not confirm the favorite hypothesis. We have enough opportunity data to estimate moderate average associations, but not to identify a psychological risk preference, genuine learning, or an optimal policy. Several broad ABS questions already have direct prior work; see [literature_review.md](literature_review.md).

## Data and analysis scope

The study uses 273,270 positive-inventory called-pitch opportunities, 8,246 challenges, and 4,462 official overturns from 1,942 permitted 2026 MLB games. The 603 training games supply the earlier model fits and the new chronological training subsets; 1,339 exploration games supply descriptive and new #7 analyses. Their opportunity dates are March 26–September 27. The full local database's previously audited regular-season coverage starts March 25; the permitted subset starts a day later. Neither range establishes full-season completeness. All 483 reserved games remain excluded, and their earlier confirmatory role is preserved.

| split | role | opportunities | attempts | overturns | games | actors |
| --- | --- | --- | --- | --- | --- | --- |
| exploration | Batter | 58620 | 2605 | 1295 | 1339 | 645 |
| exploration | Defense | 130100 | 3103 | 1799 | 1339 | 110 |
| training | Batter | 26109 | 1101 | 514 | 603 | 620 |
| training | Defense | 58441 | 1437 | 854 | 603 | 106 |

Each initial strike is a batting opportunity; each initial ball is a fielding opportunity. Initial calls are recovered before ABS corrections. Inventory is reconstructed before filtering. The broader permitted sample contains 294,182 ordinary regulation takes, including 20,912 with exhausted inventory. Those zero-inventory pitches appear in the audit and cannot be actual available decisions. Technical outages and position-player pitching remain unmeasured legal exclusions. Official truth exists only on actual challenges. [data_audit.md](data_audit.md) lists source provenance and limitations; [methods.md](methods.md) gives models and uncertainty.

## #7 — Does leading predict more conservative challenge behavior?

**Question.** Does a team's current lead predict its challenge probability, comparing similar observed pitch/game conditions and separating offense from defense?

**Initial findings.** Unadjusted frequencies use all positive-inventory called opportunities on the relevant side:

| Side | Trailing | Tied | Leading |
| --- | --- | --- | --- |
| Batter | 1,111/22,275 (4.99%) | 568/15,798 (3.60%) | 926/20,547 (4.51%) |
| Defense | 1,073/48,004 (2.24%) | 744/35,092 (2.12%) | 1,286/47,004 (2.74%) |

![Score and challenge use](figures/01_score_descriptives.png)

The hitter raw gap is −0.48 pp; the defensive gap is +0.50 pp. A pooled team rate would obscure that reversal. Tied games have a different inning and inventory mix, so their lower raw rates do not directly establish special caution. Exact margins, with tails grouped at ±5, are in [idea7_score_margin.csv](results/idea7_score_margin.csv).

**Adjusted effects and confidence.** Separate logistic models add context, measured geometry, team, and then regularized actor/pitcher intercepts. Entries below are standardized probability differences, not log-odds coefficients. Pointwise intervals use two-way game/actor influence and include target-composition variation.

| specification | Batter | Defense |
| --- | --- | --- |
| raw | -0.48 [-0.88, -0.08] | +0.50 [+0.30, +0.70] |
| context_team | -0.36 [-0.73, +0.02] | +0.31 [+0.09, +0.53] |
| geometry_team | -0.36 [-0.70, -0.02] | +0.29 [+0.11, +0.47] |
| geometry_players | -0.31 [-0.65, +0.02] | +0.26 [+0.08, +0.43] |
| geometry_players_penalty5 | -0.34 [-0.66, -0.01] | +0.28 [+0.10, +0.45] |
| geometry_players_magnitude | -0.39 [-0.76, -0.01] | +0.22 [+0.03, +0.41] |
| geometry_players_score_consistent | -0.33 [-0.67, +0.02] | +0.24 [+0.06, +0.42] |

![Score adjustment](figures/02_score_adjustment.png)

At the primary standardized rates, the hitter estimate corresponds to about 3.1 fewer requests per 1,000 opportunities and the defensive estimate to 2.6 additional requests. That is modest in absolute terms; frequency alone does not tell us how many wins or runs teams gain. Approximate 80%-power detectable differences are 0.48 pp and 0.25 pp respectively. These summarize current precision, not prospective power or evidence for the observed point estimate. Against an illustrative 0.5-pp planning yardstick, we cannot precisely resolve all smaller hitter effects. The hitter conclusion changes with nuisance specification/shrinkage, so significance is not robust evidence of conservatism.

**Inventory and inning.** All primary subgroup contrasts are shown below; phase 0=innings 1–3, phase 1=4–6, phase 2=7–9. They compare leading with trailing at a common observed covariate mix within the subgroup.

| role | target | n | Difference, pp [95% CI] |
| --- | --- | --- | --- |
| Batter | inventory_1 | 16612 | -0.14 [-0.74, +0.47] |
| Batter | inventory_2 | 42008 | -0.38 [-0.81, +0.04] |
| Batter | phase_0 | 21851 | -0.04 [-0.57, +0.49] |
| Batter | phase_1 | 19754 | -0.10 [-0.62, +0.43] |
| Batter | phase_2 | 17015 | -0.92 [-1.57, -0.27] |
| Defense | inventory_1 | 37438 | +0.39 [+0.14, +0.65] |
| Defense | inventory_2 | 92662 | +0.20 [-0.01, +0.41] |
| Defense | phase_0 | 48004 | -0.29 [-0.58, +0.01] |
| Defense | phase_1 | 45314 | +0.45 [+0.15, +0.74] |
| Defense | phase_2 | 36782 | +0.73 [+0.45, +1.02] |

These intervals must be read together: a negative estimate with one unit does not by itself prove an inventory interaction. A supplemental joint model check explicitly tests whether the leading-versus-trailing log-odds difference changes with the last unit:

| role | Log-odds interaction [95% CI] |
| --- | --- |
| Batter | +0.164 [-0.089, +0.417] |
| Defense | +0.002 [-0.238, +0.241] |

Both intervals span zero, so there is no clear evidence of *additional* leading-specific caution with the last unit. The positive hitter interaction point estimate suggests attenuation, not extra leading-specific caution. Inventory itself is strongly associated with reduced requests at a common target mix:

| role | contrast | One − two inventory, pp [95% CI] |
| --- | --- | --- |
| Batter | inventory1_minus2_Trailing | -1.44 [-1.91, -0.97] |
| Batter | inventory1_minus2_Tied | -1.49 [-2.31, -0.67] |
| Batter | inventory1_minus2_Leading | -0.91 [-1.43, -0.40] |
| Defense | inventory1_minus2_Trailing | -1.29 [-1.52, -1.06] |
| Defense | inventory1_minus2_Tied | -1.07 [-1.48, -0.66] |
| Defense | inventory1_minus2_Leading | -1.40 [-1.64, -1.16] |

The saved tables also show every phase×inventory combination and all phase-interaction tests. Inventory is endogenous to previous challenges, calls, and player quality; conditioning on it changes the descriptive question rather than removing that history. There are 601 hitters with both leading and trailing opportunities (449 with at least 10 in each) and 105 receiving catchers with both (104 with at least 10). Within-actor support is adequate for broad comparisons, less so for narrow high-leverage cells.

**Who initiates?** The table below uses the batting opportunity denominator for batters and the same shared fielding-opportunity denominator separately for catcher- and pitcher-initiated events. It describes competing actions, not three independent opportunity samples.

| initiator | status | n | events | Initiation rate (%) |
| --- | --- | --- | --- | --- |
| Batter | Leading | 20547 | 926 | 4.507 |
| Batter | Tied | 15798 | 568 | 3.595 |
| Batter | Trailing | 22275 | 1111 | 4.988 |
| Catcher | Leading | 47004 | 1244 | 2.647 |
| Catcher | Tied | 35092 | 715 | 2.038 |
| Catcher | Trailing | 48004 | 1047 | 2.181 |
| Pitcher | Leading | 47004 | 42 | 0.089 |
| Pitcher | Tied | 35092 | 29 | 0.083 |
| Pitcher | Trailing | 48004 | 26 | 0.054 |

Pitcher initiation is rare; a fully adjusted pitcher-specific score interaction would be poorly supported. Receiving-catcher effects in the main model represent collective fielding behavior and must not be described as pure catcher perception.

**Strategic interpretation.** Count/base/out context already absorbs some value differences. The score-magnitude sensitivity and exclusion of 34 score-transition-flag games leave the qualitative role difference intact. Nevertheless, count-run values alone do not measure win-probability leverage or the future price of a challenge. Position-player pitching can be related to blowouts, while bullpen use, umpire identity, private confidence, coaching instructions, and end-of-game continuation opportunities remain confounders. No causal lead effect or irrational decision is established.

**Contribution and next steps.** The defensible extension is the explicit challenging-side score orientation, role comparison, inventory interaction, and practical uncertainty. Score has appeared in prior challenge models, so do not claim a first discovery. Freeze a narrow role-specific contrast, verify actual legal eligibility and matched positive/negative score magnitudes, and replicate the joint inventory-interaction comparison. Add a genuinely pre-pitch win-value model trained on earlier seasons if strategic explanation is essential. Replicate on new-season data; the existing reserved games already belong to the earlier approach-direction study and must not be repurposed without a new analysis/test-ownership decision.

## #71 — Does Triple-A challenge skill transfer to MLB?

**Data and sample.** The saved official 2025 AAA boards contain 881 batters, 179 receiving catchers, and only five isolated pitcher entries. Stable IDs match 398 batters and 78 receivers to permitted MLB opportunities. Only 207 batters and 71 receivers challenged at least once in both leagues; 52 and 49 reach five each, and 13 and 36 reach ten each. Catcher totals attribute fielding decisions to the receiver and mix pitcher/catcher initiation. AAA game dates, opportunity locations, and complete legal-opportunity flags are absent from these aggregates.

**Findings and uncertainty.** Recomputed raw success correlations:

| role | min_challenges_each | players | r [95% player-bootstrap CI] | observed_correlation_mde80 |
| --- | --- | --- | --- | --- |
| batter | 1 | 207 | 0.097 [-0.036, 0.219] | 0.19 |
| batter | 5 | 52 | 0.457 [0.220, 0.640] | 0.38 |
| batter | 10 | 13 | 0.607 [-0.121, 0.881] | 0.71 |
| catcher | 1 | 71 | 0.011 [-0.148, 0.179] | 0.33 |
| catcher | 5 | 49 | 0.146 [-0.076, 0.453] | 0.39 |
| catcher | 10 | 36 | 0.341 [0.032, 0.584] | 0.45 |

![Cross-league samples](figures/05_transfer_samples.png)

The large increase in batter correlation after restricting to five challenges changes the population and cannot be selected as the headline. At ten challenges, only 13 batters remain. The reported detectable correlations are rough independent-player planning approximations; measurement error and shared-game dependence make them optimistic for latent skill.

**Chronological prediction.** A new test fits MLB models only on training games before July 1 and evaluates July–September exploration games. A context/geometry baseline is compared on identical observations with the same model plus a 2025-only EB usage or success feature. Positive log-loss gain is better, in nats per observation.

| role | measure | training_n | n | events | Log-loss gain [95% two-way CI] |
| --- | --- | --- | --- | --- | --- |
| batter | usage | 6465 | 12834 | 595 | +0.001599 [+0.000148, +0.003051] |
| batter | success | 268 | 595 | 293 | +0.000544 [-0.000884, +0.001973] |
| catcher | usage | 17185 | 35275 | 959 | +0.000537 [+0.000119, +0.000955] |
| catcher | success | 380 | 959 | 556 | -0.000519 [-0.001533, +0.000494] |

AAA usage improves chronological prediction in both roles; AAA success does not clearly improve conditional-success prediction. The latter gains are small and intervals span zero, with a negative receiver point estimate. These results concern incremental prediction given tracked geometry, which already predicts much of the review ruling. They cannot show that AAA perception does or does not transfer in every sense. Intervals condition on training fits and AAA estimates, and receiver attribution is imperfect. [idea71_regression.csv](results/idea71_regression.csv) supplies the simple player-level regression; it lacks pitch-difficulty adjustment and is secondary to the prediction test. Earlier random-game predictive results are retained as verified historical outputs, but the chronological test above is the relevant forward-prediction evidence.

**Contribution, challenges, next step.** This is feasible as a restricted prediction replication, less attractive as a latent-skill project. Public carryover work already uses shrinkage and reliability methods. A stronger project needs a modest audited AAA pitch-context sample, consistent geometry/rules, challenge attribution, complete sample dates, and propagation of AAA estimation error. The one-game saved feed pilot establishes a possible source, not season coverage. Do not download the entire AAA season before a multi-game validation pilot.

## #56 — Are players improving, or changing selection?

**Findings.** March/April-to-September raw hitter usage changes 4.29%→4.35%, with success 46.17%→49.73%. Fielding usage changes 2.10%→2.80%, with success 58.41%→60.26%. The earlier fixed within-player/context models, independently verified in this run, give:

| role | outcome | n | Sep − Mar/Apr, pp [95% CI] |
| --- | --- | --- | --- |
| Batter | attempt | 58620 | +0.40 [-0.15, +0.96] |
| Batter | success | 2605 | -0.75 [-3.86, +2.36] |
| Defense | attempt | 130100 | +0.71 [+0.41, +1.02] |
| Defense | success | 3103 | +0.64 [-2.71, +3.99] |

![Monthly selection and success](figures/03_season_selectivity.png)

The evidence does not support a uniform increase in conservatism. Defensive usage rises after adjustment, while location-adjusted conditional success shows no clear improvement. For hitters, either a modest increase or decrease in adjusted success remains compatible with these intervals. Calendar change and private perceptual learning are different estimands.

The new [observed-experience table](results/idea56_observed_experience.csv) separates request frequency and success by strictly prior observed challenge counts. Those histories omit reserved games and earlier professional experience; a player with zero recorded AAA requests is not a novice. The earlier continuing-player and geometric-selection diagnostics are retained by reference and under `verified_prior_…` outputs. They show how to inspect roster and pitch-location composition without treating correlations with experience as causal learning.

**Contribution and next step.** A bounded project could describe within-player calendar change in an opportunity-based decision policy and evaluate common-context value capture. It cannot answer perception versus selectivity by success percentages alone. Major obstacles are changing opponent/umpire schedules, pitch distributions, coaching policy, feedback, incomplete exposure histories, and six months of common calendar support. Freeze one calendar comparison and a persistent-player sensitivity, evaluate chronological performance, and audit whether result sizes justify interpretation. Keep this secondary to #7/#62 rather than building a large learning model.

## #62 — Why does success change late in games?

**The premise is present.** Hitters overturn 375/711 early challenges (52.74%) versus 482/1,075 late (44.84%), a −7.91-pp difference with two-way CI [−12.35, −3.46]. Defense overturns 638/963 (66.25%) versus 556/1,104 (50.36%), a −15.89-pp difference [−19.92, −11.85]. Early means innings 1–3, late means 7–9. Middle innings remain in the saved full inning tables.

![Inning success and score](figures/04_inning_and_score.png)

**Adjustment changes the comparison.** Earlier context/player adjustment without location yields −6.25 pp [−13.70, +1.21] for hitters and −17.64 pp [−23.05, −12.22] for defense. With location, those become +0.94 pp [−1.99, +3.86] and +1.07 pp [−1.01, +3.14]. Because the working linear models produce many out-of-range probabilities, the bounded training-only logistic check is more reassuring:

| role | Adjusted late − early, pp [95% CI] |
| --- | --- |
| Batter | +0.40 [-1.32, +2.11] |
| Defense | +0.09 [-1.36, +1.54] |

Late challenges have less favorable measured margins: early-to-late means are +0.085→−0.248 inches for hitters and +0.610→−0.020 for defense. Last-unit shares rise 8.9%→45.5% and 7.5%→40.9%. Thus the raw decline is associated with which pitches and contexts receive challenges. Location nearly determines ABS's ruling, so the small location-adjusted residual cannot establish equal perception or identify why players choose those pitches. Inventory, role mix, fatigue, relief pitching, count, and score also change.

**Contribution and next step.** Broad late-game decline is already public prior art. The promising extension models requests over all available opportunities, separates estimated-correct and estimated-wrong geometric strata, and tests inventory/time allocation without declaring private strategy irrational. Earlier opportunity-selection follow-up finds increased late use in both geometric strata, with greater uncertainty for incorrect-call hitter opportunities; see [the verified earlier report](../../../results/abs_research_candidates/preliminary_results.md). Keep its estimates exploratory. Refine one role, a fixed tracking buffer, and one primary early/late contrast, then replicate outside the previously explored games. This is the best fallback if #7's narrower contribution is judged insufficiently original.

## #41 — Is individual challenge skill repeatable?

**Samples and effects.** There are 509 active batter, 105 catcher, and 92 pitcher initiators in permitted games. Median challenges among active initiators are 5, 37, and 1. All fixed half-season thresholds are shown:

| role | min_challenges_each | players | r [95% player-bootstrap CI] |
| --- | --- | --- | --- |
| Batter | 1 | 326 | -0.014 [-0.129, 0.093] |
| Batter | 5 | 89 | -0.076 [-0.295, 0.142] |
| Batter | 10 | 14 | 0.020 [-0.518, 0.400] |
| Catcher | 1 | 78 | -0.039 [-0.249, 0.212] |
| Catcher | 5 | 68 | 0.090 [-0.102, 0.282] |
| Catcher | 10 | 53 | 0.261 [0.008, 0.493] |
| Pitcher | 1 | 17 | -0.144 [-0.555, 0.349] |
| Pitcher | 5 | 0 | Insufficient sample |
| Pitcher | 10 | 0 | Insufficient sample |

![Repeatability and sample sizes](figures/07_repeatability_and_support.png)

The ten-per-half catcher correlation is positive in raw rates, but the earlier context-adjusted counterpart is −0.008 [−0.328, +0.307]. Only 14 batters and 53 catchers qualify at ten per half; no pitcher qualifies at five per half. Raw leaderboards overstate how precisely we know individual performance.

**Shrinkage and out-of-sample test.** Earlier full-training beta-binomial fits put batter/pitcher concentration at the numerical binomial-limit cap, while catcher concentration is about 265 and median active catcher reliability about 12%. [Raw and shrunken rankings](results/verified_prior_H4_player_rankings.csv) include zero-request players without assigning them meaningful raw ranks. Estimated beta intervals condition on hyperparameters; the boundary fit does not establish zero skill or justify its artificially narrow individual intervals. Earlier alternative resampling diagnostics show considerable estimator instability.

The early-half EB versus league-rate forecast is recomputed from frozen late exploration predictions:

| role | n | events | Log-loss gain [95% two-way CI] |
| --- | --- | --- | --- |
| Batter | 1080 | 558 | -0.0014495 [-0.0051905, +0.0022915] |
| Catcher | 1403 | 829 | +0.0000006 [+0.0000001, +0.0000011] |
| Pitcher | 18 | 9 | -0.0000002 [-0.0000011, +0.0000006] |

Batter forecasts do not show a useful improvement. The catcher gain is negligible in practical terms, even if its fixed-fit interval excludes zero. Context-adjusted player offsets in the earlier training model estimate zero extra variance. These are informative null/near-null results, not proof that skill is nonexistent.

**Contribution and next step.** Use shrinkage and repeatability as support for another project or a carefully scoped catcher-only reliability replication. More independent seasons and verified initiating IDs would help far more than a more complicated one-season player ranking. Uncertainty must include hyperparameter estimation and pitch selection; the invalid repeated-game beta-binomial bootstrap in the earlier study remains labeled an adverse diagnostic, never an ability confidence interval.

## #100 — Is perception or strategy more valuable to improve?

**What is feasible.** The study fits a count/base/out RE288 ruler using 116 training games through April 30 (30,941 completed-half pitch states), then applies it only to May–September exploration. There are 40 negative raw ball-minus-strike value states; those are truncated at zero, indicating noise and sensitivity rather than literal negative benefits from favorable corrections. [The full ruler](results/chronological_run_value_table.csv) and [count summary](results/idea100_count_values.csv) are saved.

| role | inventory | challenges | overturns | mean_stake | corrected_run_units |
| --- | --- | --- | --- | --- | --- |
| Batter | 1 | 609 | 282 | 0.1792 | 43.12 |
| Batter | 2 | 1500 | 784 | 0.1858 | 121.72 |
| Defense | 1 | 608 | 354 | 0.172 | 57.51 |
| Defense | 2 | 1954 | 1129 | 0.169 | 174.15 |

Corrected-run units are sums of observed official successes times the fixed stake. They are descriptive expected-run accounting, not causal added runs, wins, or net value after inventory cost.

For private success probability p, immediate correction value G, and the future cost C of losing one unit, a one-step decision model challenges when `pG − (1−p)C ≥ 0`, equivalently `p ≥ C/(G+C)`. The inventory cost should depend on remaining units and future opportunities. We illustrate that dependence by doubling an assumed C with one remaining unit; we do not claim that doubling is estimated or optimal. For example:

| role | assumed_success_probability | assumed_cost_with_two | assumed_cost_with_one | Requests clearing hypothetical threshold (%) |
| --- | --- | --- | --- | --- |
| Batter | 0.6 | 0.02 | 0.04 | 92.9 |
| Defense | 0.6 | 0.02 | 0.04 | 92.5 |
| Batter | 0.6 | 0.1 | 0.2 | 58.7 |
| Defense | 0.6 | 0.1 | 0.2 | 56.5 |

![Strategy threshold feasibility](figures/06_strategy_feasibility.png)

Those percentages change when assumptions change. They are not observed decision mistakes and provide no empirical improvement over actual player policy. We cannot observe players' private confidence, nor official ABS rulings on unchallenged pitches. An outcome model learned only from challenges is selected by the existing policy and cannot validate an alternative's success without transport assumptions. A geometric oracle has information players lack. A measured superiority claim would therefore be unsupported.

**Contribution, challenges, next step.** The proposed perception-versus-strategy comparison is presently unidentified. Dynamic policies and threshold metrics already exist, adding substantial novelty and scope barriers. A small threshold sensitivity appendix is useful; a main project claiming one training investment outperforms another is not defensible from these data. It would require validated perception information or an experimental intervention, legal opportunity coverage, a declared run/win objective, and credible future-inventory/counterfactual outcomes.

## Recommendation

Develop #7 around **how leading/trailing associations differ between batting and fielding decisions, conditional on observed location and inventory**. Report the modest, uncertain hitter association and opposite defensive association together. Use #62 as the strongest alternative or context chapter, #56 as a secondary calendar diagnostic, and #41 as a warning about player leaderboards. #71 is a bounded prediction replication; defer a full latent-transfer or #100 investment-value project.

The [ranking](feasibility_ranking.md) scores all six on data, power, feasibility, novelty, contribution, practical use, and complexity. Selection is based on estimand quality and achievable scope, not the smallest p-value. All intervals are exploratory and pointwise, and no final confirmation has been run.
