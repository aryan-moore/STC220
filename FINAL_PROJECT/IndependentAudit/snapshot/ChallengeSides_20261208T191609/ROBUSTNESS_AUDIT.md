# Statistical integrity, robustness and reconciliation audit

## Definitions and independent data checks

The fixed analysis includes 1,339 explored games / 30 teams / 188,289 tracked regulation adverse-call proxies / 5,707 requests. Batting and fielding original calls are mutually exclusive at a pitch key. The separate authorized review ledger independently reproduces pre-decision inventory on **390,457 regulation event rows**: 3,094 successes preserve the bank; 2,614 failures decrement it only after the challenge pitch. There were zero replay, role/request, success-history, prior-opportunity or elapsed-gap mismatches. The independent rounded-rectangle/radius geometry calculation agrees to 1.42e-14 inches numerically; this verifies code consistency, not measurement truth.

One of 5,708 parent regulation reviews is absent from the analysis because its pitch location/zone geometry is missing: game 823597/PA45/pitch1, a successful batting review. It is preserved in `tables/excluded_regulation_reviews.csv`, not imputed into a modeled geometry. Zero-bank calls are outside the requestable target; extra-inning calls and replenishment are not analyzed. The parent contains 121 games that enter extras; their regulation portions can contribute. Source funnel counts are in `tables/data_funnel.csv`.

**Eligibility is not fully observed.** The old proxy excluded pitchers appearing at a nonpitcher defensive position in that game. It can miss a position player who never fielded there. A separate median-speed proxy flags 320 analysis calls/2 requests and can also falsely flag real slow pitchers. There is no authenticated technical-outage/roster eligibility ledger for every abstention. The historical target is retained transparently, with an exclusion sensitivity. Do not call this a census of certified legal opportunities.

The known count anomaly contributes three nonrequest rows. Its exclusion and the low-speed exclusion were added in a documented pre-fit audit addendum. No primary observations are selectively removed.

## Raw versus adjusted rates

| role | own_inventory | opportunities | requests | request_rate_percent |
|---|---|---|---|---|
| Batter | 1 | 16567 | 755 | 4.55725 |
| Batter | 2 | 41936 | 1849 | 4.4091 |
| Defense | 1 | 37321 | 746 | 1.99887 |
| Defense | 2 | 92465 | 2357 | 2.54907 |

Raw batting frequency is slightly higher with one remaining; the lower batting probability in the main result appears after standardizing measured opportunity difficulty/context. Therefore “both roles conserve” must always be described as an adjusted association. Bank one follows an earlier failed review and differs in geometry, count and stage. Standardization is neither a randomized comparison nor proof that the measured variables explain all differences.

## Dependence and uncertainty

There are repeated games, teams, catchers, pitchers and batters. Component score-sandwich SEs are saved, rather than treating pitches as independent trials:

| cluster | conditional_logOR_se | marginal_logRRratio_se |
|---|---|---|
| game | 0.088515 | 0.0626252 |
| game_team | 0.0931513 | 0.0661514 |
| game_catcher | 0.101604 | 0.0711397 |
| game_pitcher | 0.087424 | 0.0615539 |

Additional traded/repeated participant sensitivity:

| cluster | conditional_logOR_se | marginal_logRRratio_se |
|---|---|---|
| game_batter | 0.0905543 | 0.0640149 |
| game_actor | 0.0941285 | 0.066058 |

The primary sensitivity envelope takes the largest specified variance with t29. This is a cautious working procedure, not guaranteed finite-sample coverage. Complete team deletion and selected exact game/catcher refits supplement, rather than replace, clustered inference. For the empirical method, crossed game/team resampling broadens uncertainty relative to game-only draws. Conditional Bayesian covariance accounts for game correlation in the first stage but retains approximate-likelihood and exchangeability assumptions; its intervals do not inherit the frequentist envelope automatically.

## Fixed model and target checks

| specification | n | features | gradient | OR_ratio | low | high |
|---|---|---|---|---|---|---|
| primary | 188289 | 190 | 5.08356e-08 | 0.643458 | 0.522724 | 0.792078 |
| no_history | 188289 | 182 | 1.97528e-06 | 0.658735 | 0.545732 | 0.795136 |
| categorical_month | 188289 | 198 | 1.87059e-06 | 0.643897 | 0.523059 | 0.792652 |
| quadratic_time | 188289 | 192 | 7.99676e-08 | 0.644084 | 0.523419 | 0.792567 |
| score_bands | 188289 | 192 | 2.83413e-08 | 0.640802 | 0.520632 | 0.788711 |
| progression_context | 188289 | 196 | 2.58602e-09 | 0.673509 | 0.539427 | 0.84092 |
| common_mask_refit | 117671 | 190 | 2.86616e-06 | 0.672622 | 0.528967 | 0.855289 |
| exclude_low_speed_proxy | 187969 | 190 | 2.87268e-09 | 0.641063 | 0.522876 | 0.785964 |
| exclude_known_count_anomaly | 188286 | 190 | 5.07289e-08 | 0.643458 | 0.522724 | 0.792078 |
| participant_intercepts | 188289 | 944 | 9.91034e-11 | 0.636915 | 0.516535 | 0.785351 |

All models converged. These are sensitivity estimates, not ten newly selected discoveries. The progression-context coefficient is defined at inning 5 outside late-close, so its conditional contrast is not constant in every context. Participant intercepts describe the batter/catcher opportunity; 97 pitcher requests remain defense-side outcomes. The common-mask refit changes the population. Time/score/participant adjustments can change conditional estimands through noncollapsibility.

## Influence and coverage

All 30 leave-one-team-out fits use the frozen feature basis and penalty. Their OR-ratio range is **0.624274–0.665795**. Exact deletion of the three most influential games gives **0.637418–0.651272**; deletion of the two most influential catchers gives **0.617896–0.666164**. First-order influence for every game/team/catcher/pitcher is retained. Influence scores are diagnostics, not causal attribution of the coefficient to a context. No deletion replaces the primary fit.

| role | bank | n | requests | retained_n | retained_requests | opportunity_retention | event_retention |
|---|---|---|---|---|---|---|---|
| Batter | 1 | 16567 | 755 | 14528 | 519 | 0.876924 | 0.687417 |
| Batter | 2 | 41936 | 1849 | 36024 | 1183 | 0.859023 | 0.639805 |
| Defense | 1 | 37321 | 746 | 19506 | 502 | 0.522655 | 0.672922 |
| Defense | 2 | 92465 | 2357 | 47613 | 1551 | 0.51493 | 0.65804 |

Favorable-margin event coverage deserves separate inspection:

| role | own_inventory | n | requests | retained_n | retained_requests | event_retention | influence_retention |
|---|---|---|---|---|---|---|---|
| Batter | 1 | 788 | 195 | 472 | 91 | 0.466667 | 0.528843 |
| Batter | 2 | 1918 | 510 | 1128 | 194 | 0.380392 | 0.498094 |
| Defense | 1 | 556 | 219 | 317 | 100 | 0.456621 | 0.58573 |
| Defense | 2 | 1542 | 743 | 821 | 332 | 0.446837 | 0.580935 |

Support is determined by opportunities/effective games, not outcome counts. It nevertheless disproportionately removes favorable-event information. The old 88.5%-opportunity/11%-correction problem is not reused here; the new table explicitly reports requests as the relevant event and the new target. Smoothing can borrow neighbors outside its target; retention is not a count of every contributing observation.

## Time, leakage and multiple testing

All measured histories use strictly earlier events. Both roles share team history; no current overturn or future count is a predictor. The scalar score and calendar controls are specified before fitting. Earlier forecasting encoded unseen months as a reference; changing to continuous time moves defense baseline test log loss from 0.061209 to 0.059833 and changes predicted prevalence from 1.98% to 2.95% against 2.66% observed. This is an encoding/extrapolation/specification change, not a new learning algorithm or proof of good calibration. Retrospective categorical-month association remains nearly unchanged.

Saved forecast scores, final test keys and chronological boundaries were audited; no new ML model was fit. June/July selection remained inside pre-August training, but the later games were already explored for other questions and are not independent scientific confirmation. Prediction intervals omit retraining/model-selection uncertainty.

Holm recalculations for the historical five- and seven-test families match independently. The current two extension tests form a separate exploratory Holm family:

| extension | df | estimate | low | high | p | holm_p |
|---|---|---|---|---|---|---|
| A progression | 1 | 0.100426 | -0.274267 | 0.475119 | 0.587772 | 1 |
| B distance regions | 2 |  |  |  | 0.752099 | 1 |

A region's marginal RR can vary with baseline probability even with no additional conditional interaction. Larger favorable-region absolute gaps do not establish a boundary-specific strategy. No alternative phases, thresholds or extra subgroups were searched.

## Numerical and computational verification

Final code inspection found missing region main effects in Extension B. The initial p=0.860 omitted those explicit terms. The corrected fit follows the frozen all-lower-order specification, with region and role-by-region nuisance indicators plus the inventory interactions; its joint p=0.752099 remains inconclusive. The original incomplete fit is not used in figures or conclusions. This is an implementation correction, not an alternative cutoff or significance search. The primary model and all ten robustness specifications are unaffected.

Independent BFGS probability discrepancy <1.1e-8; independently reconstructed primary clustered SE agrees to 1e-10; finite-difference marginal gradient discrepancy <2.5e-9. The wild-score statistic is independently reproduced (24.793111) with p=0.00025 at Monte Carlo resolution 1/4,000; no inventory labels were shuffled. This is conditional model-based resampling, not exact randomization inference.

The participant fit's initial generic sparse Hessian computation was interrupted for runtime. An algebraically equivalent block/Schur Newton solver completed the same fixed objective; a real-data block-Hessian solve check has error below 1e-7. No statistical specification was changed, and all 10 final model gradients and 35 deletion fits passed. Raw execution history is preserved, including that interruption; completion JSON and result checks identify the successful final outputs.

`verification/final_checks.json` records final machine-readable checks, source hashes, exact plotted-value inputs, reproduction identities, image resolution, prior-file preservation and protected-game exclusion. Passing numerical checks does not authenticate unresolved eligibility or remove observational confounding.
