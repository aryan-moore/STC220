# Validated preliminary analysis

**The reported primary result reproduces exactly.** Early estimated-correct batter challenges are 264/18,606 (1.42%); late 466/14,069 (3.31%). The unchanged within-batter model gives **+1.816 pp, two-way 95% CI[+1.384,+2.249]**, on 32,675 opportunities/730 challenges. This remains exploratory.

## Independent reconstruction and sample

All substantive SQL queries explicitly whitelist the original 603 training and 1339 exploration IDs. No reserved game records were read. Independent challenge-key joins, search-based pre-pitch inventory counts, and a separate signed-rectangle geometry implementation reproduce every opportunity key, initial call, actor, inventory, attempt, success and finite margin in the earlier sample. The source has 573,061 permitted raw pitch rows and 8414 challenges:168 occur in extra innings, leaving the 8246 regulation challenges retained among 273,270 inventory-supported opportunities. There were no unmatched/duplicate challenge keys, unresolved results, illegal inventories or batter/pitcher identity mismatches. Four thousand five hundred thirty-five descriptions reflect corrected calls and must be restored from the initial-call log; all final calls match the descriptions.

Full flow is in [detailed_sample_flow.csv](detailed_sample_flow.csv). Missing geometry excludes 115 opportunities from classification, without labeling them correct/incorrect. Two catcher discrepancies do not change the batter result or team inventory. Reviews are used to recover initial calls and identify attempts; the same geometry formula labels challenged and unchallenged pitches. “Unchallenged” does not mean “correct.”

Savant's [CSV definitions](https://baseballsavant.mlb.com/csv-docs) identify 2026 positions as middle-of-plate and 2026 bounds as ABS-defined. The saved top/bottom imply the same batter height to less than 0.000001 in under the 27%/53.5% rule, a consistency check rather than an independent height validation. The [official ABS specification](https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf) supports the 17 in rectangle, midpoint plane and any-ball-contact rule. A1.45 in modeled radius expands the rectangle with rounded corners; it is not a claim about every ball's exact diameter. [Rule 3.01](https://mktg.mlbstatic.com/mlb/official-information/2026-official-baseball-rules.pdf) gives circumference 9–9.25 in, corresponding to radii 1.4324–1.4722 in.

Measured classification agrees with 8241/8245 tracked review outcomes. Four disagreements are saved; three are within 0.005 in, one estimated-incorrect batter call at +0.7667 in was upheld. Beyond the 0.5 in band there is one disagreement among 6140 reviewed pitches, **none in the primary estimated-correct batter stratum**. This selected review sample cannot establish optical accuracy for all unchallenged calls. Source edge-distance magnitudes agree to tiny rounding differences and are not an independent measurement system.

Authoritative position-player-pitching and outage flags are absent. A prior in-game nonpitcher-fielding flag identifies 366 opportunities with zero challenges; 35 enter the primary sample. Excluding those 35 leaves +1.814 pp, almost unchanged. This incomplete diagnostic is not a legal classifier. A<=70mph exclusion also barely changes the result but cannot identify every position player. The proposal must continue to say **inventory-supported opportunities**, rather than claiming a fully rulebook-legal denominator.

## Four selection probabilities and changes

| Role    | Estimated call    | Period   |   Challenges |   Opportunities | Rate [95% CI]         |
|:--------|:------------------|:---------|-------------:|----------------:|:----------------------|
| Batter  | estimated_correct | early    |          264 |           18606 | 1.42% [1.22, 1.62]    |
| Batter  | estimated_correct | late     |          466 |           14069 | 3.31% [2.97, 3.66]    |
| Batter  | estimated_wrong   | early    |          292 |            1472 | 19.84% [17.52, 22.16] |
| Batter  | estimated_wrong   | late     |          360 |            1422 | 25.32% [22.89, 27.74] |
| Defense | estimated_correct | early    |          224 |           44529 | 0.50% [0.43, 0.58]    |
| Defense | estimated_correct | late     |          427 |           34609 | 1.23% [1.09, 1.38]    |
| Defense | estimated_wrong   | early    |          526 |            1483 | 35.47% [32.03, 38.91] |
| Defense | estimated_wrong   | late     |          405 |             902 | 44.90% [41.09, 48.71] |

All displayed intervals here cluster in both game and actor; they are slightly wider than the earlier game-only raw-rate intervals. Point rates and the primary adjusted interval do not change.

![Selection by inning](figures/01_rates_by_inning.png)

For batters the raw correct-call increase is +1.89 pp [1.53,2.26] and the raw incorrect-call increase +5.48 pp [2.42,8.53]. Under the unchanged separate within-player models, these become +1.82 pp [1.38,2.25] and +4.55 pp [0.19,8.92]. Pairing shared games/players across strata gives an adjusted difference between those changes of **+2.74 pp [−1.64,+7.11]**. The incorrect-call stratum is much less precise.

The raw wrong-minus-correct probability gap rises 18.42→22.00 pp, while wrong-versus-correct log-odds separation falls by 0.552 [−0.778,−0.327]. Those summaries use different scales and are not contradictory. More use on both strata supports a broad increase in observed challenge aggressiveness; a scale-invariant improvement in discrimination is not established. Neither these geometric groups nor their changes identify perceptual sensitivity, private confidence or decision quality.

Defense is secondary: adjusted correct-call increase +1.02 pp [0.83,1.21], incorrect-call increase +14.56 pp [9.49,19.63]. The receiver represents collective fielding behavior, not isolated catcher perception. No defensive endpoint is promoted to primary.

## Fixed-model reliability and support

The primary model uses 640 batters and 1339 games; 603 batters appear in both periods. They supply 32,609/32,675 opportunities (99.80%) and all 730 challenges. There are 498 batters with at least five opportunities in each period. The median batter has 39 primary opportunities and one challenge; 311 have none. All are retained. [Player support](primary_player_support.csv) includes phase-specific opportunities/challenges and design weights.

After absorbing batter effects, the retained design has 39 columns and condition number 101.94. Independent SVD coefficients and independently grouped two-way covariance match the primary implementation to numerical precision. The fitted linear equation includes 12,384/32,675 predictions below 0 or above 1 (37.90%); [model_audit.json](model_audit.json) gives the full range and breakdown. This is a working linear risk-difference association, not a calibrated individual probability model. Predictions are not clipped and no alternate primary is chosen.

The already defined training-only bounded logistic check reproduces **+1.56 pp [1.01,2.11]**. Its common-covariate predicted levels and approximate fit/target intervals have a different target and shrinkage bias; agreement is useful sensitivity evidence, not proof that either model is correctly specified.

Exact deletion of every game and every batter refits the estimating equation, holding training transforms fixed and reabsorbing remaining player effects. All 1979 primary coefficients remain identifiable. One deleted game removes a nuisance missing-speed indicator, handled algebraically; it does not justify dropping that deletion. Game-deletion estimates range 1.788–1.854 pp; player-deletion estimates 1.763–1.857 pp. Largest changes are 0.038 pp and 0.053 pp. No single cluster accounts for the finding. These refit distributions are influence diagnostics, not bootstrap confidence intervals.

Squared partialled-late design variation has inverse-concentration values 373.2 batters and 914.2 games; the largest shares are 0.657% and 0.296%. These summarize design concentration, not the number of independent observations or a formal effective sample size. Covariance remains two-way clustered.

![Support and cluster deletion](figures/06_support_and_influence.png)

## Alternative explanations — all new specifications exploratory

| diagnostic                          | term                          |     n |   events | Estimate, pp [95% CI]   |
|:------------------------------------|:------------------------------|------:|---------:|:------------------------|
| identity_only                       | late_minus_early              | 32675 |      730 | +1.92 [+1.56, +2.29]    |
| identity_count_inventory            | late_minus_early              | 32675 |      730 | +1.85 [+1.42, +2.29]    |
| full_minus_geometry                 | late_minus_early              | 32675 |      730 | +1.85 [+1.41, +2.28]    |
| fixed_primary                       | late_minus_early              | 32675 |      730 | +1.82 [+1.38, +2.25]    |
| full_plus_starting_pitcher_proxy    | late_minus_early              | 32675 |      730 | +1.50 [+0.79, +2.20]    |
| both_phase_players                  | late_minus_early              | 32609 |      730 | +1.82 [+1.38, +2.25]    |
| five_opportunities_each_phase       | late_minus_early              | 31870 |      718 | +1.81 [+1.38, +2.25]    |
| exclude_prior_fielding_pitcher_flag | late_minus_early              | 32640 |      730 | +1.81 [+1.38, +2.25]    |
| exclude_speed_le70_stress_only      | late_minus_early              | 32625 |      730 | +1.81 [+1.37, +2.24]    |
| late_inventory_interaction          | late_if_inventory2            | 32675 |      730 | +1.76 [+1.28, +2.24]    |
| late_inventory_interaction          | additional_late_if_inventory1 | 32675 |      730 | +0.24 [-0.51, +1.00]    |
| within_inventory1                   | late_minus_early              |  8808 |      235 | +2.03 [+1.23, +2.84]    |
| within_inventory2                   | late_minus_early              | 23867 |      495 | +1.76 [+1.28, +2.25]    |

Adding count/inventory, the other fixed controls and geometry changes the estimate modestly. Restricting to both-phase batters or those with five opportunities per phase also leaves it similar. Adding the first-recorded-pitcher indicator gives +1.50 pp [0.79,2.20], with more uncertainty. That indicator distinguishes the opening pitcher from replacements, not workload, pitcher quality or true starter role on opener days; early/late collinearity limits interpretation.

Separate adjusted inventory estimates are +2.03 pp with one remaining and +1.76 pp with two. The late×last-inventory interaction is +0.24 pp [−0.51,+1.00], so a distinct last-challenge amplification is uncertain. Inventory does not statistically remove the association. It also does not identify the proposed motive: inventory depends on previous choices and is shared between offense/defense. Less future value near the end is a plausible mechanism, alongside substitutions, changing pitch quality, leverage, fatigue and coaching.

[stratified_rates.csv](stratified_rates.csv) reports both geometric strata by count, score sign and closeness, inventory, pitch family, training-defined velocity terciles, boundary distance, month and opening/replacement pitcher. Sparse or zero-event cells retain counts but have explicitly unavailable asymptotic intervals; no such cell is hidden or used to choose a specification. All fixed primary controls remain unchanged. The primary uses linear clipped score/speed, count indicators, a distance spline and boundary sectors, not a fully saturated model of every game situation.

![Inventory patterns](figures/04_inventory_patterns.png)

## Geometry sensitivity — all ten planned checks

| scenario             |     n |   events | Difference, pp [95% CI]   |
|:---------------------|------:|---------:|:--------------------------|
| nominal              | 32675 |      730 | +1.82 [+1.38, +2.25]      |
| radius_min           | 32608 |      724 | +1.81 [+1.37, +2.24]      |
| radius_max           | 32777 |      741 | +1.81 [+1.37, +2.24]      |
| margin_minus_quarter | 33690 |      840 | +1.81 [+1.38, +2.24]      |
| margin_plus_quarter  | 31577 |      630 | +1.58 [+1.17, +1.98]      |
| margin_minus_half    | 34524 |      928 | +2.04 [+1.60, +2.48]      |
| margin_plus_half     | 30448 |      540 | +1.50 [+1.11, +1.89]      |
| z_minus_quarter      | 32612 |      714 | +1.76 [+1.33, +2.19]      |
| z_plus_quarter       | 32737 |      760 | +1.85 [+1.42, +2.28]      |
| robust_core_buffer1  | 30448 |      540 | +1.50 [+1.11, +1.89]      |

Regulation radius endpoints are independently defined. Symmetric quarter/half-inch signed-margin shifts bracket modest systematic displacement and the inherited buffer scale; vertical quarter-inch shifts check direction-specific error. They were specified before fitting and are stress scenarios, not estimated error distributions. MLB describes tracking error near one-sixth inch; our larger shifts are stress checks. [Technology overview](https://www.mlb.com/news/ball-strike-challenge-system-2026).

Across these scenarios the adjusted correct-call increase ranges **1.50–2.04 pp**. The robust core uses a1.0 in buffer, guaranteeing the label remains more than 0.5 in from the boundary under signed-margin error bounded by 0.5 in; it yields +1.50 pp [1.11,1.89]. Classification counts change, so the intervals do not form a combined measurement-error confidence band. Coherent shifts do not cover arbitrary differential error by inning, player or stadium. All incorrect-call results, including wider intervals crossing zero in some scenarios, remain in [geometry_sensitivity.csv](geometry_sensitivity.csv). No favorable radius, offset or buffer is selected.

![Geometric stress checks](figures/05_geometry_stress_checks.png)

## Assessment

The primary behavioral association is reproducible, has strong within-player phase support, survives these prespecified checks and is not driven by one cluster. Submission is defensible as a **focused empirical extension with an openly approximate eligibility/geometry definition**. It is not a new discovery that preserving inventory has value, nor evidence of deteriorating perception or suboptimal decisions. The newer dynamic-policy literature narrows novelty; see [literature update](literature_and_framing.md). No reserved evaluation has been run.
