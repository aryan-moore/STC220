# ChallengeSides — one-time 483-game reserved validation protocol

**FROZEN BEFORE RESERVED OUTCOME ACCESS: 2026-12-09T01:37:38.057540+00:00 (UTC).** Current authorization: the user's explicit one-time ChallengeSides validation instruction. No reserved outcome/feature records have been read during preparation. This fixes one hypothesis and one primary fit, not a new exploratory screen.

## Ownership and historical independence

The immutable split contains 1,339 exploration, 603 training and 483 reserved-confirmation IDs. The older protected483 draft concerned H3 late-game batter behavior; the trajectory draft concerned prediction. Neither is this endpoint. The current user instruction allocates this one-time reserved test solely to the ChallengeSides role×inventory interaction; old files are preserved, not treated as concurrent primary tests. The entire483 reserve is consumed on access, whether the result is favorable, unfavorable or unavailable.

The split's own `results/exploratory_directions/research_directions_report.md` states that these games appeared in initial aggregate/full-season summaries before assignment. Thus “reserved since splitting and excluded from the targeted development fits” is defensible; “historically never seen” is not. This is not a new-season external sample. These limitations are fixed now, not added selectively after results.

## Population, outcome and exact eligibility

Use exactly the483 original `reserved_confirmation` IDs, no redraw/replacement. Query complete2026 regular-season pitches, reviews and ABS-game metadata for these IDs only, read-only, after the freeze. Both roles enter one pooled model with fully role-specific nuisance effects. Batting opportunity=original human called strike; fielding=original human called ball. Y=actual review request by that side, including pitcher and catcher requests on defense.

Retain regulation innings1–9, stored ordinary descriptions `ball`, `blocked_ball`, `called_strike`, original recovered call B/S, pitch type not PO, finite x/z/top/bottom with top>bottom, own pre-decision bank1or2. Automatic pitches, swings, pitchouts, geometry-missing rows, exhausted own inventory and extras are out. Missing geometry is not imputed into opportunity eligibility. Zero-bank calls are not modeled abstentions. Restore reviewed original calls from the review ledger rather than corrected Statcast descriptions.

Position-player policy is exactly: (a) preserve the historical same-game identity proxy—exclude pitcher IDs appearing in fielder2..9 anywhere in that same game's stored sequence; (b) additionally exclude any pitcher ID in the frozen30-ID list `position_player_policy_ids.json` at every velocity. Those30 identities were development-verified before access; applying this list to development removes exactly240calls/0requests, identical to the corrected release's identified exclusion. Low speed alone never excludes a call: it had80genuine-pitcher false positives/2requests in development. No holdout-specific identity threshold, roster lookup, batting-PA screen, exclusion or velocity cutoff will be learned after access. Unknown position-player identities and technical outages may remain; no certified legal census is claimed.

Count anomalies: remove only exact keys (824212,43,5),(824212,43,7),(824212,43,9), without rewriting counts or inventing a pitch. They are known development records, absent from the reserved IDs. No new continuity anomaly is removed after access. Analytic stored counts must be within balls0..3/strikes0..2; out-of-range values halt the frozen execution. Histories are formed under historical upstream eligibility **before** the additional30-ID and three-key exclusions, reproducing the corrected development model's conditioning variables.

## Inventory, context and histories

Each team starts regulation at2. Reviews are ordered by game/PA/pitch; both batting and fielding use the shared team bank. Successful reviews retain it; unsuccessful reviews decrement only **after** that pitch. Bank2 means zero previous failures; bank1 one failure, with any number of retained successes. Exclude extra-inning records without modeling replenishment.

Count prior own/opponent successful reviews using strictly earlier review keys, including reviews outside geometry eligibility. `opportunities_before` counts strictly earlier historical ordinary geometry-valid adverse calls for that same team across roles. `since_review_opportunities` uses the prior review's location in that opportunity sequence, −1 before any own review; later log1p(clip(x,0)) preserves the existing coding. No current review result or future count enters predictors. Both histories and bank follow the source sequence; no causal scarcity or fully feasible-history interpretation is assumed.

## Frozen model and transformations

`logit P(Y_i=1)=alpha_role+f_role(X_i)+beta*L_i+gamma*L_i*D_i`, L=one remaining vs two, D=fielding.

The primary estimand is **exp(gamma)**: conditional fielding/batting ratio of the one-vs-two inventory odds ratios. It is not a risk ratio, marginal decline or RD comparison. Coefficients are fit on reserved outcomes alone, using the pre-frozen development design. No development rows enter the primary estimating equation; this is association replication, not forecast evaluation.

Continuous geometry: 17inch rectangle, signed Euclidean distance then1.45inch ball-radius subtraction, rounded corners; challenger M=D on batting and −D on fielding. Mirror x by batting side; z=(plate_z−bottom)/(top−bottom). Cubic B-splines: M knots[−3,−1,0,1,3], bounds[−12,12]; x knots[−1,0,1], bounds[−2.5,2.5]; z knots[0,.5,1], bounds[−.75,1.75]; clip before basis evaluation; include clipped x*z. Edge categories use the existing raw horizontal/vertical nearest-edge rule (Corner/Inside/Outside/Above/Below).

Role-specific categorical effects: count, inning, outs, occupied-base bitmask, team, batter stance, pitcher hand, edge. Numeric: home, own score clipped[−5,5], continuous days since2026-03-25 divided100, log1p nonnegative prior own/opp successes, prior opportunities and gap. Opponent-bank-one and exhausted indicators are included. No categorical month, phase interaction, participant intercepts, team slopes, extra pitch variables, leverage index, new subgroup or alternative functional form.

All190 columns, categorical reference levels, development-fitted medians, centering, scaling and constant-column keep mask are serialized in `frozen_design.pkl` and independently listed in JSON/CSV. Unknown categories use the existing handle_unknown=ignore rule; no encoder, median, scale, knot or column decision is refit on reserved rows. Required core context/handedness/count/finite model fields fail explicitly rather than silently selecting new rows. Nuisance missing numeric values follow the frozen median/indicator design where supported.

Penalty: sum Bernoulli loss plus one-half Σpen_j beta_j², vector entries0or1, no tuning or sample-size reweighting. Unpenalized columns are exactly **Batter:intercept, Batter:exhausted, Defense:intercept, Defense:exhausted, last, role_last**. All other retained coefficients have penalty1 in standardized units. The opponent-exhausted exception is inherited from executable development code, made explicit here rather than changing the model to match prose shorthand. Newton/line search max60 iterations; accepted max score gradient<2e−4. Same fixed optimizer, no alternative solver/model if results are unfavorable.

## One test, game-clustered inference and success criterion

For fitted Hessian H (including the fixed penalty), contrast gradient e_gamma and scores, define `a_i=(x_i' H^−1 e_gamma)*(Y_i−p_i)` and center a by its overall mean as in development. For G contributing games, `U_g=Σ_i in g a_i`, `V=G/(G−1)*Σ_g U_g²`. SE=sqrt(V). Report `exp(gamma ± t_0.975,G−1 * SE)` and two-sided `p=2*t_sf(abs(gamma/SE),G−1)`.

**Reproduced iff the entire two-sided95% interval lies below1 (upper endpoint<1)**. An interval including1 is statistically inconclusive/not reproduced under this criterion, not proof of no effect. An interval entirely above1 supports the opposite direction. Alpha0.05, no one-sided substitution, Holm/wild selection, additional primary endpoints or post-result model comparison.

This game-only/t(G−1) method follows the current explicit instruction; it differs from the corrected release's historical largest-multiway/t29 envelope. Use the identical game-only convention for the matched development comparator, computed before access: OR=0.639625737, interval[0.537613311,0.760995079], n188046/5707requests/G1339. Historical primary0.643458[0.522724,0.792078], n188289, remains preserved for context. The known identity/count cleanup is fixed before access, not an outcome-dependent alternative.

Magnitude-compatibility rule, fixed now: describe the holdout magnitude as **compatible by this descriptive rule iff its95% interval contains the matched-development point estimate**. This is not a formal equality/heterogeneity test or equivalence margin. Report both points/intervals regardless; no pooling or testing of another magnitude threshold.

## Adequacy, integrity and single-use guard

Require all483 requested games to have source pitches and ABS metadata with has_abs=1; exact review totals agree. Require no duplicate/unmatched/unresolved/inconsistent challenge records, impossible bank, missing start or chronology reversal. Analytic minimums:≥50contributing games, all4 role/bank groups with≥100opportunities and≥20requests each. Require finite190-column frozen design and positive finite game-cluster variance. If a gate fails or the single optimizer fails, report primary unavailable/inconclusive and the failure; do not discard games, retune or promote another test.

One exclusive unlock marker is created before the first query, and one exclusive fit marker immediately before the only holdout optimization. Existing markers block repeat execution. Hash verification must pass at unlock. Arithmetic recomputation of the same fit's SE is allowed for numerical checking; it is not a second fit or alternative inference selection. No bootstrap, Bayesian, smoother, new subgroup, pooled model or alternative holdout exclusion is run. Reporting/plotting read the single result only.

## Artifacts, preservation and audit trail

Everything is written only below `ChallengeSides/HoldoutValidation/`. Snapshot/hash the corrected release before work; preserve all155 existing files byte-for-byte. Save full split IDs, before-access permitted/protected lists and after-access primary allow/prohibit lists, protocol timestamp, code/transform hashes, environment, database stat (without reading reserved bytes before the freeze), query SQL/parameters/result hashes, chained UTC audit events, source/funnel/inventory checks, all counts, coefficient/score tables, single primary estimate, concise TA text and one PNG/SVG comparison figure. No poster or slides.

The design-only preflight reproduced all188289 historical records/covariates before cleanup and passed; one pre-freeze JSON array-serialization error was corrected before sealing or access. No reserved data were used in debugging. Code snapshots change local import/output paths only. Read-only SQLite queries are restricted to the frozen483 IDs and occur only after this sealed manifest.
