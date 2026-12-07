# Methods and identification limits

## Data integrity

All 2026 observations come from the existing hash-verified opportunity cache. It contains 273,270 positive-inventory ordinary called pitches from 603 training and 1,339 exploration games, with 8,246 requests and 4,462 official overturns. The original game split and pitch keys are unchanged. New main models fit the 188,720 exploration opportunities; two source catcher inconsistencies are excluded when relevant. There are no new 2026 database queries or downloads. Historical SQL is restricted to years 2021–2025 and regular-season games. Historical game IDs are checked against the entire 2026 split to enforce disjointness.

Previous outputs are protected by SHA-256 hashes, with database size/mtime checks. Bytecode caches are outside artifact preservation. The historical query ledger, source metadata, input hashes, fit diagnostics and verification outputs are saved under `tables/`. Full-season schedule and feed completeness remain unverified.

## Request models

Four fixed logistic specifications are fitted separately by role. Their inference is combined jointly across roles; this is equivalent to a fully role-interacted block design, not a comparison of unrelated confidence intervals.

M1 includes leading and tied indicators; their interactions with middle/late phase and last inventory; phase×last inventory; individual inning; month; all 12 pre-counts; exact base occupancy; outs; batting/throwing hand; pitch family, speed and missingness; home status; own team; other-team inventory; categorical absolute score magnitudes and leading×magnitude terms; geometry; and regularized actor and pitcher intercepts. Geometry uses clipped oriented distance, fixed hinges at −6, −3, −1, 0, 1, 3, 6 inches, boundary sectors and distance slopes, normalized height, horizontal position, missingness, and phase-specific distance/near-boundary slopes.

M2 adds historical run stake and its square, own pre-pitch win probability and its square, fixed piecewise-linear call-reversal win stake, and win-stake×last inventory. M3 fits M2 only in score margins within three runs, retaining ties in fitting. M4 fits M2 after excluding missing geometry and pitches within half an inch of the modeled boundary, with stronger player shrinkage. M4 combines two stress conditions and does not isolate which one changes an estimate. These were not selected for favorable results.

Player/pitcher intercepts use fixed L2 penalty 1 in M1–M3 and 5 in M4; nuisance stabilization is 1e−6. Leading, tied and intercept main terms are unpenalized. These are regularized intercept models, not conditional fixed-effects estimators. Saved coefficient vectors and deterministic feature construction allow Hessian reconstruction without serializing large raw-data/model objects.

## Standardization and interaction inference

Within each role, the common target is observed non-tied opportunities at absolute margins 1–3, with equal total mass for each magnitude. Score sign is changed at the same magnitude. Phase is changed using the same target and count, base/out, pitch, actor and inventory composition. Early averages innings 1–3; late respects common half-inning support as defined in `research_question.md`. Exact ±1/±2/±3, 7–8-only, common-actor, reference-value and fixed-inventory targets are shown separately. Some player/context combinations still require model extrapolation; the common-actor target checks one part of that limitation.

M2's main predictions recompute deterministic pre-win probability and call-reversal stakes for the assigned score and inning. Holding them fixed would answer a different, potentially unsupported question. Both versions are reported and labeled. The target distribution is role-specific, so cross-role contrasts do not create a common population of interchangeable hitter/catcher identities.

Delta-method influence includes fitted-parameter influence and empirical target variation within magnitude strata. Covariance clusters jointly by game and eligible actor ID, subtracting their intersection. Numeric actor IDs are shared across roles, allowing a person who both bats and catches to contribute cross-role covariance. A three-way game/actor/pitcher inclusion–exclusion covariance is reported as sensitivity. Intervals condition on the historical rulers, fixed penalties and feature specification. They do not cover shrinkage bias, all team-level dependence, multiple exploratory choices, historical-ruler uncertainty or causal identification. All p-values are explicitly exploratory.

Risk-scale early/late changes and their cross-role difference are tested directly. Joint coefficient tests of role differences in middle/late score terms provide a second scale-specific diagnostic. A small p-value on one scale does not imply invariant interactions on every scale. Formal model-change comparisons use paired influence, not independent standard errors.

Team/player robustness scans use first-order influence deletion for every eligible team/actor. Exact delete/refit/retarget checks remove the two teams with the extreme influence shifts and the most influential actor. Those selected diagnostics test sensitivity, not independent replication. A common-actor target requires at least five observed opportunities in each early/late×leading/trailing cell at margins 1–3. The four-cell support table also reports thresholds one and ten.

## Independent historical run and win values

The source contains regular-season pitches from 2021–2025. Historical games reaching at least inning nine with a non-tied recorded final score are retained. This excludes shortened games, including historical seven-inning doubleheaders, as well as some incomplete/rain-shortened feeds; it is not a complete-game verification. Outcomes are reconstructed from historical score maxima. Those historical post-scores and outcomes are training responses only; no 2026 post-pitch value, eventual winner, or subsequent state enters predictors.

RE288 averages runs remaining from each base/out/count state using completed historical half-innings 1–8, with the next half observed. State means shrink with 100 pseudopitches toward base/out means. Run stakes compare ball and strike successor values, including forced walks and strikeout outs; two negative estimated stake states are truncated to zero and retained as diagnostics.

The win model fits 2021–24: 18 half-inning intercepts and nonnegative half-inning slopes for pre-home score margin and batting-signed RE288. Score margins are clipped at ±10; this is a transparent coarse baseline without team-strength or lineup adjustment. Its 2025 validation uses 702,460 regulation pitch states from 2,425 retained games. Validation is temporal and independent of 2026, but repeated pitches in a game are dependent and calibration plots are descriptive.

The call-reversal win stake is the batting-side difference between modeled home-win probability after a ball and after a strike. Fourth balls force runners; third strikes add an out; third outs move to the next half, with game-ending states handled explicitly. Tied regulation completion uses the historical extra-inning home-win rate (about 49.0%, 849 games). Routine walk/strikeout transitions are assumed, without future runner movements or actual pitch outcomes. Dropped-third-strike exceptions, simultaneous runner events, team strength and lineup changes are not modeled.

Negative estimated win stakes, produced by imperfect run/half-inning consistency, are truncated to zero and counted. The stake is **not conventional leverage index**: it measures only a potential ball/strike reversal. It excludes private overturn probability and the future cost of losing inventory. Calibration of state win probability does not validate every hypothetical count-transition difference. Observed corrected-win units sum official overturns times this ruler; they are neither causal wins added nor net policy improvement. Request differences cannot defensibly be multiplied by average win stakes and called attainable gains.

## #62: selection and composition accounting

All-opportunity descriptions report request frequencies by phase, score, inventory, training-defined win-stake quartiles and fixed oriented-distance bands. The half-inch tracking buffer is retained as ambiguous; a pitch more than half an inch unfavorable to the challenger is a geometric estimate, not an official upheld result unless actually reviewed. Official success descriptions always condition on a real request.

The decomposition fits fixed working success models to pre-May **training-partition challenges only**: 204 hitter and 261 fielding requests. Evaluation uses May–September exploration requests in innings 1–3 or 7–9: 1,459 and 1,704. Therefore training outcomes precede every evaluation observation. This smaller chronological sample differs from the original full-season descriptive comparison.

Four measured blocks are location, inventory, count and game state (including historical values and pitch attributes). Time/phase is excluded from the success predictors. For each subset of blocks, the model predicts success in the observed early and late challenge compositions. The full-model predicted late-minus-early gap is the measured-composition accounting term; observed minus predicted gap is residual association/model error.

Shapley allocation averages the incremental predicted gap across all 24 block-inclusion orders. The empty model's composition difference is zero. The four components sum exactly to the full predicted gap; adding the residual reproduces the observed gap. All order-specific allocations are saved. This is an allocation across working predictive models, not causal mediation or a claim that factors can be manipulated independently. Small training samples, ridge shrinkage, dependence between blocks, measurement error and model misspecification affect the components. Thirty small nonempty-subset nuisance fits implement the allocation; they are not a search among thirty candidate research models.

Uncertainty propagates nuisance-fit and target-composition influence jointly, clustered by game/actor, conditional on the historical rulers and fixed ridge penalty 5. Models are calibrated only on reviewed pitches and cannot establish ground truth or perception for unreviewed ones. A remaining late residual may reflect calibration error or unmeasured selection; it is not evidence of deteriorating eyesight.

## Interpretation and validation

A surviving interaction establishes an adjusted association in already explored data. It does not establish risk preference, rationality, irrationality, loss aversion or a causal effect of leading. Pre-win probability and call value are deterministic functions of score and game state; holding them constant while changing those states can create inconsistent comparisons and severe functional-form dependence. That limitation is quantified rather than treating attenuation as proof of explanation.

A defensible final project would freeze one role-interaction estimand, a legal/common-support population and an independent historical value specification, then replicate on a future season. The existing 483 reserved games remain unavailable for this refined question. No final confirmatory test is performed.
