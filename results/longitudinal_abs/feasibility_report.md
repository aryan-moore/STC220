# Final question decision: longitudinal ABS allocation

**Recommendation: neither the broad longitudinal adaptation question nor the existing H3 late-game question meets our stated originality priority.** Both are feasible empirical extensions, but the literature overlap is too direct. This recommendation is based on prior art and the estimand, not on whether our results exclude zero. No protected test was run or reassigned.

## The decisive literature finding

The full Pathak PDF is accessible through the direct `.pdf` link. Its Section 9, Table 8 and Figure 6 already examine within-season behavioral trends and monthly value captured, while acknowledging that the behavioral channel is unresolved. This is the proposed question's central territory. [Full-text audit](literature_audit.md). Our within-player adjustment, common run-value ruler and benchmark-refitting checks would be a methodological replication/robustness extension, not a new broad research question.

*Challenge or Pass?* provides a dynamic run-value policy and temporal evaluation; game progression and conservation incentives also make H3's broad interpretation familiar. The new longitudinal analysis is more demanding statistically than H3 and does not create enough additional novelty to justify selecting it as our final original project.

## Actual new analysis and findings

The original 603 training and 1339 exploration games are unchanged. Preparation queries only explicit permitted IDs. This analysis uses 258,709 tracked inventory-supported opportunities outside the inherited 0.5-inch ambiguous band, of which 178,788 are exploration observations:53,620 batter opportunities/2008 requests and 125,168 fielding opportunities/2293 requests. Near-edge exclusions remove many requests, so these rates differ from previous all-opportunity seasonal tables and are not full-season headline rates. Defense is collective fielding behavior assigned to the receiving catcher, not isolated pitcher skill.

Run weights use 160,513 pitches from 9648 completed training half-innings. They are held fixed for all months. The quantities below concern observed correction value under this common ruler, not actual runs caused, true optimality or private perceptions.

| Role    | Requests/opportunities, first→last   | Estimated miss value captured   | Raw runs/request   | Adjusted runs/request   | Adjusted change [95% CI]   |
|:--------|:-------------------------------------|:--------------------------------|:-------------------|:------------------------|:---------------------------|
| Batter  | 3.65% → 3.73%                        | 29.0% → 31.8%                   | 0.0840 → 0.0839    | 0.0860 → 0.0914         | +0.0054 [-0.0139, +0.0246] |
| Defense | 1.62% → 2.18%                        | 40.2% → 55.2%                   | 0.1059 → 0.1022    | 0.1022 → 0.1077         | +0.0055 [-0.0155, +0.0264] |

The clearest distinction is that **defensive estimated miss-value capture rises from 40.2% to 55.2%, while raw correction runs per request fall slightly from 0.1059 to 0.1022**. More frequent challenging can explain substantially more captured value without establishing more selective value targeting. After common-composition adjustment, neither role shows a clear per-request improvement. The estimates still permit meaningful positive or negative changes; they do not establish a precise zero.

![Frequency and value capture](figures/01_frequency_and_value_capture.png)

## Metric and composition checks

The partial allocation-quality metric is correction runs per request: total frozen run stake on actual successful reviews divided by observed requests. Its complement is estimated miss-value capture: corrected value divided by the frozen geometric miss value available on **actual inventory-supported opportunities**. The denominator is **not optimal-policy value**. Reporting both prevents success percentage or greater activity from being mistaken for higher allocation quality.

Two within-player models estimate request probability and correction-value flow over all opportunities. Month indicators and the same controls adjust for both inventories, geometry, count, exact runner occupancy, outs, score, inning phase, handedness, pitch family/speed, opening/replacement pitcher and a training-derived leverage proxy. Their moments are standardized to one common pooled opportunity/player composition, then divided. A separate frozen training-only request-policy benchmark has no calendar terms; variation in its expected monthly yield shows how composition alone can move raw yield. None of these models optimizes strategy.

Among endpoint-continuing players, the adjusted change is +0.0091 runs/request for batters [−0.0111, +0.0292] and −0.0011 for defense [−0.0243, +0.0220]. Incorrect-call-only sensitivities are also inconclusive. These checks weaken a simple roster-composition story, but remaining model dependence and time-varying confounding prevent a causal interpretation of experience or a claim that composition has been eliminated entirely.

![Value targeting and composition](figures/02_value_targeting_and_composition.png)

## Longitudinal support and practical precision

| Role    |   Players |   Both endpoints |   All six months |   Observed player-months |   Median monthly requests |
|:--------|----------:|-----------------:|-----------------:|-------------------------:|--------------------------:|
| Batter  |       645 |              335 |              258 |                     2742 |                    0.0000 |
| Defense |       110 |               54 |               40 |                      465 |                    4.0000 |

There is enough overlap for a pooled within-player calendar comparison:335 batters and 54 receivers span March/April and September. They contribute 80.9% and 77.5% of endpoint opportunities, respectively. Of 2742 batter-months with opportunities,1562 have zero requests;1128 additional calendar cells have no opportunities. Defense has 465 observed player-months,46 with zero requests. Individual trajectories are much less precise than the pitch totals suggest. Zero-event players are retained, and no favorable minimum-request threshold is selected.

The endpoint SE is about 0.010 runs/request for both roles, giving a rough 80%-power detectable change around 0.028–0.030 under the working model. Even the positive confidence bounds permit gains around one quarter of baseline yield. Thus an estimate near zero would be scientifically useful as a qualified replication, but is not tight evidence of no strategic change.

![Within-player contrasts](figures/03_within_player_changes.png)

## Statistical and data limitations

- Two-way game/person covariance accounts for correlated observations and fitting both moment equations. Ratio intervals use their joint covariance. They condition on the fixed training ruler and common target; individual pitches are not treated as independent.
- 100 training-game resamples refit the run-value/leverage rulers and the same exploration equations. Endpoint point-estimate SDs are 0.0027 batter/0.0022 defense runs per request. These distributions are ruler-fitting sensitivities, **not combined 95% confidence intervals**. No replicate or model was selected by sign.
- Empirical run stakes are negative before clipping in 26/288 cells, affecting 6289 opportunities overall. The predeclared nonnegative rule sets these to zero;101 exploration requests/53 overturns receive zero weight for this reason. This is material benchmark approximation, not ground-truth utility.
- Linear moment fits produce many negative individual request/value predictions; only the standardized aggregate moments are interpreted. All aggregate means are positive, but functional-form uncertainty remains. The detailed counts are in [working_model_diagnostics.csv](working_model_diagnostics.csv).
- Legal eligibility remains approximate because position-player/outage flags are unavailable. Geometry can misclassify unreviewed calls. The inherited buffer changes the population. Run values assume no concurrent runner movement when flipping a call and do not charge the future cost of losing inventory.
- Calendar and accumulated experience cannot be separated causally. Safe-date histories omit the 483 protected games and earlier leagues/seasons; they are not true exposure histories. Player effects cannot remove changing coaching, opponents, health or selective roster survival.

## Decision, including a zero effect

A well-estimated zero in a genuinely new question can be interesting: more use could fail to improve targeting despite a season of exposure. Here the intervals are not tight enough for a small-effect equivalence claim, and the broad question has already been studied directly. A null cannot supply originality that the question lacks.

H3 has cleaner measurement and stronger precision for its narrow risk difference; longitudinal allocation has a richer outcome but requires a noisy value ruler and more modeling. **Neither should be our final originality-led question in its current form.** Preserve these as transparent feasibility/replication work. A final original question needs a substantively different estimand or new information, not another significant contrast from this dataset. No confirmatory test or ownership change follows from this decision.
