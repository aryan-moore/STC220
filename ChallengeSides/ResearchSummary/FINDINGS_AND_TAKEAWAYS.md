# ChallengeSides: findings and takeaways

Final consolidation, December 8, 2026. The corrected development analyses, one-time reserved-game regression validation, and independent holdout review are complete. This report explains the evidence in baseball terms; the [methods report](STATISTICAL_METHODS_REPORT.md) explains the calculations.

## A. What is our research question?

Under MLB's ABS challenge system, eligible players can ask for an automated review of an umpire's ball/strike call. Teams have a limited challenge bank: unsuccessful reviews consume a challenge, while successful reviews retain it. Batting and fielding draw on their team's bank.

We ask: **Does having one rather than two challenges remaining relate differently to review requests at bat and in the field?**

For batting, we count original called strikes as opportunities. For fielding, we count original called balls. A request means someone actually sought review, whether or not it succeeded. Fielding includes catcher and pitcher requests. The analysis compares request rates per adverse called pitch; it does not simply compare totals, since the two roles have different numbers and types of opportunities.

“Conservation” is useful shorthand for a lower request propensity with one left. It does not establish a player's motive or distinguish resource management from the experience of an earlier unsuccessful review.

## B. Why does it matter?

An unsuccessful challenge uses a resource that might be valuable later. A player deciding whether to challenge must weigh the apparent error, the current situation, and future opportunities. Batting and defensive players encounter different calls, information, and incentives, so their response to a smaller bank need not be the same.

Describing these differences helps clarify actual behavior and the assumptions behind strategic models. Our data cannot tell a coach which specific calls to challenge or whether either side is using an optimal strategy. A lower request rate could reflect caution, different beliefs about the call, changed opportunity composition, or several factors together.

## C. What did we discover?

### The observations and their denominators

| Population | Games | Adverse-call opportunities | Requests |
|---|---:|---:|---:|
| Historical corrected development | 1,339 | 188,289 | 5,707 |
| Cleaned development for holdout comparison | Same 1,339 | 188,046 | 5,707 |
| Reserved holdout | 483 | 67,743 | 2,099 |

The two development rows are versions of the same sample. They are not additional independent evidence and must not be added. Holdout coefficients were estimated separately, with no development observations pooled into its primary test.

### Raw and adjusted rates tell different stories about batting

The arrows below always go from **two challenges remaining to one**:

| Historical development | Two remaining | One remaining | One minus two |
|---|---:|---:|---:|
| Batting, raw | 4.409% | 4.557% | +0.148 percentage points |
| Batting, adjusted | 4.787% | 3.770% | −1.017 percentage points |
| Fielding, raw | 2.549% | 1.999% | −0.550 percentage points |
| Fielding, adjusted | 2.756% | 1.645% | −1.112 percentage points |

Raw batting is a small, uncertain increase: its risk ratio is 1.034, with 95% working interval [0.944, 1.132]. The data therefore do not establish that batting requests fall with one left before adjustment.

Adjusted rates compare fitted probabilities under the same recorded mix of contexts within each role. They estimate declines in both roles. These are model-based summaries rather than additional observed groups. They belong to the historical 188,289-opportunity cohort, not to the cleaned comparator or holdout.

![Figure 1: raw and adjusted request probabilities by role and inventory.](FIGURES/Figure_1_Raw_and_Adjusted_Request_Rates.png)

**Reading Figure 1:** Compare two-left and one-left points within the same role and raw/adjusted series. The batting direction reverses after adjustment; the defensive direction does not. Bars show working 95% uncertainty. The printed request/opportunity counts refer to observed groups; adjusted points average predictions over a common within-role context mixture. [SVG version](FIGURES/Figure_1_Raw_and_Adjusted_Request_Rates.svg).

### A larger relative decline need not be a larger absolute decline

The adjusted batting decline is about 21% of its two-remaining rate; the adjusted fielding decline is about 40%. But both are about one percentage point, or 10–11 requests per 1,000 modeled opportunities. Fielding starts from a lower baseline, making a similar absolute change a larger fraction of that baseline.

The direct comparison of absolute changes is −0.095 percentage points, with interval [−0.543, +0.354]. That interval includes zero. We cannot establish a larger absolute defensive decline, and this uncertainty is not evidence that the declines are exactly equal.

![Figure 2: inventory changes on absolute and relative probability scales.](FIGURES/Figure_2_Absolute_and_Relative_Changes.png)

**Reading Figure 2:** Zero is the “no difference” reference for percentage-point changes; one is the reference for risk ratios. The figure includes direct between-role contrasts. Comparing those contrasts is more appropriate than deciding whether separate error bars overlap. [SVG version](FIGURES/Figure_2_Absolute_and_Relative_Changes.svg).

### The primary relative comparison reproduced in reserved games

The primary regression compares each role's one-versus-two **odds ratio**, then divides the fielding odds ratio by the batting odds ratio. An odds-ratio ratio below one means a more downward inventory association in fielding, conditional on the specified adjustment. It does not directly express a percent change in probability.

| Regression comparison | OR-ratio ratio | 95% interval | Two-sided p |
|---|---:|---:|---:|
| Historical corrected development | 0.643458 | 0.522724–0.792078 | 0.000158 |
| Matched development, frozen convention | 0.639626 | 0.537613–0.760995 | 0.000000514 |
| Reserved holdout, frozen primary | **0.665698** | **0.501669–0.883360** | **0.004904** |

The historical result uses 188,289 opportunities and a multiway uncertainty envelope with a 29-degree-of-freedom reference. The matched comparator removes 240 identified position-player calls and three known count-anomaly rows, retains all 5,707 requests, and uses the same game-only inference rule as the holdout. Its different interval therefore reflects both a changed cohort and a changed inference convention. It is not an upgraded estimate chosen for stronger significance.

The 240-call-only development sensitivity is 0.639625704 [0.521416, 0.784635], using the older multiway convention and n=188,049. It rounds to the same 0.640 but is not the matched comparator's interval.

The holdout's 483 games contain:

| Reserved group | Requests / opportunities | Raw rate |
|---|---:|---:|
| Batting, two | 672 / 14,787 | 4.545% |
| Batting, one | 277 / 5,996 | 4.620% |
| Fielding, two | 868 / 33,173 | 2.617% |
| Fielding, one | 282 / 13,787 | 2.045% |

The primary validation required the entire two-sided 95% interval below one. It passed. The interval also contains the matched development estimate, so magnitude is compatible under the predeclared descriptive rule. This does not prove equal effects or rule out a meaningfully smaller association.

The frozen holdout test validates the conditional cross-role regression association. It does not separately validate the adjusted 21% and 40% probability declines, the smoother, all earlier hypotheses, or an optimal-strategy claim.

![Figure 3: matched development and frozen reserved-game estimates.](FIGURES/Figure_3_Development_and_Reserved_Validation.png)

**Reading Figure 3:** Both points are conditional odds-ratio ratios with the same frozen eligibility and game-cluster inference convention. Both intervals fall below one. This figure intentionally uses the cleaned matched comparator, rather than the historical development interval shown elsewhere. [SVG version](FIGURES/Figure_3_Development_and_Reserved_Validation.svg).

## D. Why is the raw-versus-adjusted reversal interesting?

The inventory groups are different mixtures of game situations. Historical batting opportunities with one challenge remaining occur at mean inning 6.188; those with two occur at mean inning 4.109. Comparing their pooled rates mixes inventory with game progression.

The completed fixed adjustment ladder shows where the batting association changes:

| Adjustment stage | Batting one-versus-two risk ratio |
|---|---:|
| Raw | 1.034 |
| Geometry and edge | 1.007 |
| Add count | 0.997 |
| Add inning | 0.791 |
| Add other context, team, time | 0.758 |
| Add opponent bank | 0.757 |
| Add prior histories: full model | 0.788 |

The largest shift occurs when inning is included. A separate observed-rate decomposition shows the arithmetic:

**−1.081 percentage points within innings + 1.229 points from different inning composition = +0.148 points overall.**

Within seven of nine innings, the batting rate is lower with one remaining. Giving both groups the pooled inning distribution produces 4.766% with two versus 3.697% with one, even without the full regression. This also explains why the full adjusted two-remaining rate can exceed both raw rates: adjustment evaluates a different context mixture.

![Figure 5: the fixed adjustment ladder and inning decomposition.](FIGURES/Figure_5_Why_Adjustment_Changes_the_Batting_Result.png)

**Reading Figure 5:** Follow the batting series as the listed variables enter in a fixed order. Inning produces the major shift, while the relative fielding-versus-batting association remains below one across the ladder. The arithmetic decomposition above separates within-inning differences from inning composition. [SVG version](FIGURES/Figure_5_Why_Adjustment_Changes_the_Batting_Result.svg).

This is informative evidence about opportunity composition. It is not proof that inning caused the behavior or that all of the reversal has a uniquely identified explanation. Covariates overlap, and a sequential ladder's attribution depends on its order. Previous failed reviews, player beliefs, and other unobserved factors may still matter.

## E. How strong is our evidence?

### Reproducibility and sensitivity

Independent reconstruction checked the opportunity labels and inventory logic. The final holdout reviewer rebuilt all 67,743 opportunities with no substantive row, role, bank, request, or history mismatches and reproduced its primary estimate, interval, and p-value to numerical precision.

Ten saved historical model specifications produced conditional OR-ratio ratios from about 0.637 to 0.674, with working intervals below one. Removing the 240 additionally identified position-player calls gave about 0.640. Removing any one of the 30 teams left the point estimate below one, ranging from 0.624 to 0.666. These checks reduce concern that one recorded specification or single team accounts for the entire result.

![Figure 4: model sensitivities and all-team deletion diagnostics.](FIGURES/Figure_4_Model_Robustness_and_Team_Influence.png)

**Reading Figure 4:** The specification panel changes one documented feature or population at a time. It labels the identified 240-call exclusion separately from the imperfect 320-call velocity screen. The deletion panel shows every team deletion, not selected favorable teams; these are point diagnostics without deletion confidence intervals. [SVG version](FIGURES/Figure_4_Model_Robustness_and_Team_Influence.svg).

An audit rerun is an independent implementation on the same outcomes, not a new outcome sample. The auditor did not independently rerun every historical robustness specification, all 35 deletion refits, the optional Bayesian probability completion, or all shared-grid regression intervals. Those remain identified as analyst-verified supporting results.

### The smoother is a substantive qualification

The empirical smoother compares locally estimated probabilities on shared geometry/count/inning/score support. Its relative comparison points in the same direction, at a risk-ratio ratio of 0.823. Its original designated H1 test was **not significant**: p=0.144, seven-test Holm p=0.866. That result remains unchanged.

The uncertainty procedure mattered. The corrected analysis explained why a crossed product bootstrap produced a wider interval than two-way inclusion–exclusion clustering:

| Saved smoother calculation | RR-ratio interval |
|---|---:|
| Original H1, resampled target | Approximately 0.632–1.073 |
| Post-audit fixed-target two-way | 0.702–0.966 |
| Post-audit fixed-target crossed bootstrap | 0.629–1.078 |

Product game×team resampling adds an intersection variance term that two-way inclusion–exclusion subtracts. The difference is not simply evidence that adding team clustering reveals more uncertainty, nor is it explained by estimating target weights twice. Algebra, finite-difference checks, component bootstraps, and limited simulations clarified the discrepancy. They do not prove universal coverage for either procedure. The narrower post-audit interval does not retroactively turn original H1 into a successful primary test.

![Figure 6: support retention and smoother uncertainty procedures.](FIGURES/Figure_6_Support_and_Smoothing_Uncertainty.png)

**Reading Figure 6:** The support panel shows how much of each observed group contributes to the shared target. Only 117,671 of 188,289 opportunities remain as target observations, with substantially greater fielding loss. The interval panel holds the point estimate fixed while showing the effect of different uncertainty procedures. These are post-audit sensitivities; the historical H1 decision stays nonsignificant. [SVG version](FIGURES/Figure_6_Support_and_Smoothing_Uncertainty.svg).

### What the completed holdout audit found

The review's verdict is **conditional pass**. It found no evidence of a repeated analyst primary test, post-result retuning or exclusions, or pooled primary analysis. The model and policy were sealed before access, with timestamps, code hashes, game lists, and a single-use audit trail.

The auditor also tried a **post hoc** development-style uncertainty envelope. The same holdout point estimate then has interval [0.481, 0.921], p=0.0158. This remains below one but is wider than the frozen game-only interval. It is a sensitivity, not a replacement primary analysis. A separate-design check gave a similar direction but reported nuisance nonconvergence, so it should not be promoted as a cleaner preferred model.

Several qualifications still matter. The freeze was self-sealed, not externally registered; the reserved games appeared in earlier aggregate summaries; teams and players recur across samples; and the holdout interval allows a substantial range of effect sizes. The reserve is now consumed. Older original documents saying it is still closed describe their earlier creation date.

## F. How does this fit into existing literature?

The contribution is narrow. Existing researchers already studied challenge requests, role differences, inventory, and strategic decision rules. We should not claim to have discovered that challenge inventory matters or that batting and fielding differ.

Lee, Han, Lee, and Ko's *When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review* analyzes role-oriented request patterns near the zone and compares inventory groups. Section 6 includes separate role curves and pooled inventory comparisons, with modest inventory differences at high predicted overturn probability. The inspected section does not report our specific conditional inventory×role effect-ratio test. This is a distinction in the tested comparison, not proof of priority over every related analysis. [Original paper, §6, September 22, 2026](https://arxiv.org/html/2609.25525v1#S6).

Pipping-Gamón, Sissman, Dodson, and Wyner's *Challenge or Pass? A Dynamic Policy for MLB's Automated Ball-Strike System* models offensive and defensive decisions with inventory and context, including separate probit models, and develops a dynamic policy using future challenge value. Their strategic policy question differs from our descriptive cross-role inventory interaction. Our observational result does not establish optimal behavior or validate their policy assumptions. [Original paper, October 29, 2026](https://arxiv.org/html/2610.39452v1).

The Pascal Institute's *The Challenge Threshold* methodology predicts requests among reconstructed incorrect called strikes using hitter-side logistic models. Count and context improve prediction; the extra inventory block's improvement remains uncertain because its game-cluster interval crosses zero. This narrower hitter population differs from our adverse-call denominator and direct cross-role contrast. [Original methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/).

Official Savant documentation defines challenge opportunities using adverse calls with positive inventory and excludes position-player pitching and technical outages. Our proxy follows that conceptual denominator but cannot certify every exclusion. [Savant ABS metrics documentation](https://baseballsavant.mlb.com/abs-metrics-documentation).

Our useful addition is an explicitly scaled fielding-versus-batting inventory comparison, accompanied by the raw batting reversal, direct absolute-versus-relative contrasts, uncertainty-method reconciliation, and one frozen reserved-game regression validation. The evidence is strongest when those qualifications remain part of the finding.

## G. What can we conclude?

With the specified context-adjusted model, the one-versus-two inventory odds association is more downward in fielding than in batting. This relative regression association reproduced in the 483-game reserved sample. Its magnitude is compatible with development under the prespecified descriptive rule.

The raw data also point toward a more downward relative fielding association. However, a decline within batting appears after adjustment, particularly for inning; it is not a raw fact. Adjusted absolute declines are similar in size, while their proportional declines differ because the baseline rates differ.

The consistency across the frozen validation, recorded model set, and team-deletion diagnostics supports a limited observational conclusion. The original smoother's unsuccessful primary test and its uncertainty sensitivity remain part of the evidence.

## H. What can't we conclude?

We cannot infer that losing a challenge causes the change. Inventory one necessarily follows a failed review; previous feedback, learning, confidence, or the circumstances of that review may explain part of the association. Model substitution cannot make impossible histories feasible. About 65% of bank-two observations had never had a review; none of the bank-one observations can have that history. Even restricting to prior-review observations does not create complete history overlap.

We cannot certify all retained calls as legal opportunities. The position-player screen was improved and fixed before holdout, but exhaustive roster and outage information remains incomplete. Geometry and original-call reconstruction also depend on recorded data quality.

We cannot treat every pitch as independent, regard all model choices as settled, or claim the entire historical search has a valid multiplicity correction. Bayesian and frequentist reanalyses of the same outcomes provide different summaries, not additional independent confirmations. The holdout validates one specified regression endpoint, with imperfect historical isolation.

We cannot conclude that defense has a larger absolute probability decline, that the two roles have equivalent changes, or that the estimated magnitude is precise. We did not measure run value, win value, optimal thresholds, wasted challenges, player intent, or causal scarcity effects. Generalization to future seasons requires additional evidence.

## I. What should someone remember?

1. **The relative association reproduced:** the frozen holdout OR-ratio ratio is 0.666 [0.502, 0.883], p=0.00490.
2. **The batting story depends on context:** raw rates rise slightly with one left; adjusted rates decline, with inning composition explaining much of the reversal.
3. **Relative and absolute changes differ:** modeled declines are about 21% versus 40%, but both are roughly one percentage point; a larger absolute defensive decline is not established.
4. **Method sensitivity stays visible:** original smoother H1 was inconclusive, and the Bayesian analysis uses the same development outcomes.
5. **This is qualified observational evidence:** prior-review histories, eligibility, model dependence, historical selection, and imperfect holdout isolation limit causal and strategic claims.

All six figures are copied unchanged from corrected sources, in PNG and SVG. [DATA/primary_results.csv](DATA/primary_results.csv), [DATA/holdout_results.csv](DATA/holdout_results.csv), and [DATA/robustness_results.csv](DATA/robustness_results.csv) retain full precision and source labels. See [DATA/DATA_DICTIONARY.md](DATA/DATA_DICTIONARY.md) for units and [START_HERE.md](START_HERE.md) for navigation.
