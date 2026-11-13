# Protected 483-game protocol — draft for review and freezing

**Status: not frozen and not executed.** This specifies one association test. The protected sample remains unopened. See [test-set ownership](test_set_ownership_decision.md); the old trajectory protocols are historical and are not concurrent primaries under this proposal.

## One primary question, model and endpoint

For batters on estimated-correct called strikes, test whether the late-inning coefficient is positive in

`challenge_i = batter_intercept[batter_i] + tau × late_i + X_i beta + error_i`.

`late=0` for innings 1–3 and `late=1` for innings 7–9. The primary effect is `tau`, reported as 100×tau percentage points. The null for the single two-sided test is tau=0; a statistically positive result requires a positive estimate and a95% interval entirely above 0. Alpha is 0.05. A statistically negative result contradicts the directional hypothesis. There is one primary, with no choice between model families, roles, buffers, endpoints or test directions after final access.

## Protected population and exclusions

Use exactly the original 483 `reserved_confirmation` IDs in the unchanged split; no redraw or replacement. At a future authorized run, load the complete pitch/challenge sequence for those games to reconstruct calls/inventories, then select 2026 regular-season regulation ordinary delivered takes (`ball`, `blocked_ball`, `called_strike`), **initial human called strike**, own pre-pitch inventory>=1, inning 1–3 or 7–9, and finite `plate_x`, `plate_z`, `sz_top`, `sz_bot` with top>bottom. Exclude automatic/non-delivered events, swings and extra-inning observations. Inventory reconstruction must use both teams' earlier challenges on offense and defense, with unsuccessful current-pitch challenges charged afterward. Each team begins regulation with two; success retains inventory.

The analysis population is deliberately **inventory-supported**, not every rulebook-legal opportunity. Authoritative per-pitch position-player pitching and technical-outage flags are unavailable. Retain the established proxy; do not invent a legal classifier after reading final outcomes. Prior in-game fielding and<=70mph exclusions are diagnostic sensitivities only. No player minimum challenge count applies; retain zero-event and single-phase players in the primary fitting population. Record both-phase support separately.

Use the exact `(game_pk,at_bat_number,pitch_number)` match. Restore challenged pitches from `original_call`; use the ordinary description for unchallenged pitches. A review outcome is the **attempt** label and is never used to decide geometric correctness. For actual batter requests, recorded challenger ID must equal the pitch's batter ID. Catcher discrepancies are flagged without changing the batter actor or team inventory. Unmatched/duplicate/unresolved/internally inconsistent logs, missing game starts or impossible inventory halt the primary pending a documented blinded source correction; do not silently drop unfavorable games.

## Fixed geometry and preprocessing

Use 2026 saved Statcast midpoint coordinates and ABS bounds exactly as stored, without replacing them using roster height or refitting a zone from calls. The rectangle is 17 in wide, centered at x=0. Compute signed Euclidean distance to that rectangle, then subtract a **modeled 1.45 in ball radius**, giving a rounded corner boundary. Distance<0 means the ball center is within the expanded strike region. Batter oriented margin equals that distance. The primary estimated-correct stratum requires margin **strictly below −0.5 in**. Exact±0.5 in observations belong to the omitted ambiguous band. Missing geometry is excluded and counted; it is not imputed into a correctness stratum.

Every transform is the saved original-training 603 correct-call stratum transform, fitted on all regulation innings, including middle innings, and independent of final games. [Exact numerical parameters](frozen_training_preprocessing.json), primary key `Batter_estimated_correct`, SHA256 `e5777761edcb8678b7be544bcf585ecb9256482e1a67d9562ada1a1459b08544`. No transformation, knot, scaling or category is learned from exploration or final games. The serialized contexts and immutable source checksums are retained.

`X` is the existing `Context(geometry=True,phase=False,month=True)` basis:

- 11 count indicators for all pre-pitch ball/strike states except 0–0, with valid balls 0–3 and strikes 0–2;
- own inventory=1; opposing inventory=0 or 1, reference 2;
- May–September indicators; March pooled with April;
- batting score minus fielding score clipped to[−5,5], outs and number of occupied bases;
- batter-right and pitcher-right indicators; other valid category is left;
- breaking, offspeed and other pitch-family indicators, with fastball reference. Fastball=`FF,SI,FC`; breaking=`SL,ST,CU,KC,SV`; offspeed=`CH,FS,FO`; all other/missing pitch types=`Other`;
- release speed linearly, training-median imputation for missing speed, and a missing-speed indicator;
- the existing five-column cubic B-spline of oriented margin, clipped to[−8,+8]in, using exact training knots;
- sector indicators left/right/top/corner, bottom reference, from the original nearest-face/corner convention.

Continuous/design-column centering and scales are exactly the saved training values. The intercept and all-zero geometry-missing indicator are absorbed/redundant. Use the current deterministic two-pass Gram-Schmidt nuisance-pruning order, exposure column first, tolerance 1e−7, with no outcome-based selection. Constant/redundant nuisance columns may be dropped by this rule; the late indicator must remain identifiable. Batter intercepts use stable numeric IDs, not names. Unknown/nonfinite required core fields, invalid counts/handedness/month/team context or nonfinite transformed values halt the primary; do not quietly encode unknown hands as left. Missing speed uses the fixed rule; infinite speed is a data failure.

Fit this unpenalized model on protected observations only; do not append development outcomes. Its slopes/intercepts are estimated by the predeclared estimating equation, so the endpoint is an adjusted association rather than held-out forecast accuracy. The no-late model is the reference specification; no predictive-score contest decides the primary.

## Two-way fitting uncertainty and reporting

Absorb batter means, obtaining within-batter design `Z` and residuals `u`. Let `A` be the number of batter intercepts and `q` the rank of retained within columns including late. Define cluster scores `S_g=sum(Z_i u_i)` by game, by batter, and by game×batter intersection. With `B=(Z'Z)^−1`, use

`V = ((N−1)/(N−A−q)) B [G/(G−1) sum_g S_g S_g' + P/(P−1) sum_p S_p S_p' − H/(H−1) sum_h S_h S_h'] B`.

Here G/P/H are the respective observed cluster counts. Report tau±1.95996398454×sqrt(V_tau,tau), two-sided normal p-value, counts by phase, players/games, both-phase support, design rank/condition, and all out-of-range LPM predictions. This sandwich includes fixed-specification outcome-model fitting uncertainty, conditional on training preprocessing. Do not use independent-pitch SEs, clip individual fitted values, replace a negative variance by zero, apply an ad hoc PSD repair, or switch to one-way clustering for a desired conclusion. Team-level/serial dependence beyond these clusters remains a limitation.

## Adequacy and failure rules

Before primary inference, require at least 50 contributing games,50 batters,50 batters observed in both phases, at least 95% of primary opportunities from both-phase batters, at least 100 opportunities and 20 challenges in **each phase**, and N>A+q. These are fixed rare-event/cluster adequacy gates, not player selection filters and not formal power guarantees. Rank failure of the late column, within-design condition number>1e8, nonfinite quantities or nonpositive primary two-way variance also makes primary inference unavailable. A nuisance-only vanished category is pruned algebraically; it does not itself invalidate an estimable late coefficient.

If any gate fails, report descriptive counts and the point estimate if identifiable, label the primary **inconclusive due to inadequate support/inference**, and do not promote a secondary model. Document source corrections and reruns transparently; no adjustments based on whether outcomes favor the hypothesis. Primary LPM predictions outside 0–1 are reported as an expected working-model limitation; they do not trigger a model switch. The frozen bounded check remains a sensitivity analysis.

## Practical and statistical interpretation

The practical threshold is **+0.5 pp**, or five additional challenges per 1000 estimated-correct eligible calls. This is a behavioral scale, not an established run-value or rationality threshold.

| Result | Interpretation |
|---|---|
| Lower 95% bound>+0.5 pp | Positive association, with the prespecified material increase supported |
| Lower bound>0 but<=+0.5 pp | Positive direction supported; material magnitude remains uncertain |
| Interval includes 0 and upper bound>=+0.5 pp | Inconclusive about both direction and the material increase |
| Upper bound<+0.5 pp | The prespecified material increase is not supported and is ruled out under this model/interval; this is not proof tau=0 |
| Upper bound<0 | Negative association, contrary to the directional hypothesis |
| Any adequacy/numerical failure | Primary inconclusive, without substituting another endpoint |

Report the full interval so overlapping categories are clear: an interval can exclude a material increase while still allowing a small positive effect. Do not describe a nonsignificant result as proof of no difference. None of these cases establishes causation, worse perception, irrational choices or realized run consequences.

## Secondary analyses — never replacement primaries

Report the estimated-incorrect batter contrast and the jointly clustered difference between wrong- and correct-call changes; raw probability-gap and log-odds-separation summaries; collective defense; fixed inventory, month and first-recorded-pitcher diagnostics; all ten geometry scenarios; and the bounded logistic sensitivity. Secondary intervals are descriptive and unadjusted for multiplicity, with no additional confirmatory claims.

The bounded model is the already defined logistic specification trained on 603 training games restricted to the corresponding early/late geometric stratum, lambda 10 standardized slopes and lambda 50 actor intercepts, unpenalized intercept. Use the saved [training models](frozen_training_bounded_models.pkl) without refitting on protected outcomes, and standardize by toggling late over common protected covariates. New batters get the population actor contribution 0. Approximate two-way training-fit plus final-target influence intervals omit shrinkage bias; this differing estimand cannot overturn the primary classification by selection. No hyperparameter tuning or calibration uses final data.

Current code deliberately accepts only training/exploration IDs. No protected evaluator has been provided or executed. The source, transforms and this complete draft should be reviewed, assigned a version/date and cryptographic digest, and frozen **before** any future authorized access.
