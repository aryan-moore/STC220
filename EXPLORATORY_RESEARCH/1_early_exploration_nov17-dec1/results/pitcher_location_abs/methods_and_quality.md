# Methods, data quality and limits

## Access and preservation

Preparation selects explicit permitted game IDs in every database query, opens SQLite read-only with `query_only=ON`, and reuses `abs_inventory.reconstruct`. It reconciles team challenge counts to permitted `abs_games`, rejects inconsistent logs, and checks all 273,270 previously validated opportunity keys/inventories. Reserved IDs are read only as split metadata to reject access. Full-season pitch audit files are never opened.

Before work, all earlier project files were fingerprinted using size/mtime; earlier code and narrative files additionally have SHA256 hashes. Raw pitch-record artifacts are not opened merely to hash them. Protection checks run before and after each analysis stage. This guards preservation, while whitelist logs document data access. No reserved evaluation function exists.

## Population and measurement

Use regulation innings 1–9, delivered non-pitchout pitches, finite x/z and valid ABS bounds. Include all pitch outcomes, including HBP. Missing geometry removes 199 exploration delivered pitches before pitchout exclusion. The tracked sample has no missing pitcher, pitch-type or batter-hand values. The original 49,593/985 count included all initial Phase 1–2 games; permitted raw-delivery and tracked counts are saved separately, without re-reading those excluded games.

For each pitch, use the signed Euclidean distance to the 17-inch rectangle Minkowski-expanded by radius 1.45 inches, with rounded corners; positive means outside. The `abs_geometry` implementation is reused from the verified trajectory project. Horizontal/vertical/corner sectors use the nearest boundary normal, and absolute horizontal inches and batter-normalized height are separate continuous outcomes. Thresholds 1, 2 and 3 inches and radius endpoints `9/(2*pi)`, `9.25/(2*pi)` are fixed, not chosen by results. The primary ±2-inch/just-outside metrics do not exclude a gray band.

On 8,245 permitted tracked reviewed pitches, there are 4 reconstructed-versus-final-call disagreements, including 1 beyond half an inch. Reviewed-pitch agreement is a selected measurement check, not universal ground truth on unreviewed calls. Tracking uncertainty and observed location versus intended target remain material. No authoritative per-pitch position-player status or technical-outage flag is available; remaining inventory is not identical to legal availability. Blowout pitching and pitcher eligibility can therefore confound the relation. No speed-based legal classifier is invented.

## Fixed-effect calculations

Fit separate linear regressions for each outcome, with inventory 1 as the reference, and 0/2 indicators. Nuisance categorical levels come only from training games, with an explicit missing/other category. Within-pitcher and within-pitcher-game regressions subtract group means from both design and outcome. Pitcher-game absorbs game conditions that are constant for a pitcher appearance, but cannot absorb changing count, fatigue or opponents. The exact contexts are additive controls rather than saturated interactions; the support audit makes this extrapolation visible.

The controlled linear equations include exact count, inning, pitch type, batter hand, outs, base occupancy, clipped batting score difference, month, batting team, fielding inventory, starter proxy, workload/100 and its square, and ABS zone height. Pitching hand is constant within pitcher and absorbed. Batter characteristics are represented by hand, zone height and batting team; batter identity/skill is not fully controlled. Pitch type can be part of a strategic response, so the specified no-type sensitivity is also reported. Workload, count and score can themselves be affected by earlier review decisions: coefficients describe conditional associations, not total causal effects.

The cross-product pseudoinverse removes purely algebraic redundancy using a fixed eigenvalue tolerance. Rank/conditioning are saved. CR1 covariance clusters by game plus pitcher minus the game×pitcher intersection, with residual degrees of freedom accounting for absorbed groups. Report game-only and pitcher-only SEs alongside the joint SE. Normal 95% intervals and approximate `2.8*SE` detectable magnitudes are planning calculations, not post-hoc achieved power. No p-values are used to select a model. Functional-form and unmeasured-confounding uncertainty are not captured by these intervals.

## Support failure is a result

Contexts require >=10 observations and >=5 distinct games per state at exact inning/count/family/hand/score-group/starter. Score groups are batting minus fielding score below −2, within ±2, above +2. Joint support additionally requires >=5 pitches per state within pitcher-game, iterated until all retained restrictions hold. The first pass leaves 5,538 pitches; the second leaves zero. That failure is preserved. A context-only FE diagnostic and its fixed geometry sensitivities are explicitly supplemental and do not replace a winning primary specification. Family estimates use that same population with >=200 pitches per state; they are sparse exploratory diagnostics.

## Event design and uncertainty

An anchor is a failed batting-team challenge from inventory 1 (exhaustion), a failed batting-team challenge from 2 (first-loss control), or a successful batting-team challenge from 1 (alternative control). The anchor keeps its pre-pitch inventory and is omitted. Windows follow actual delivered slots; missing/excluded pitches, a different pitcher, a half-inning boundary or another review reject the whole window. There is no bridging of substitutions or missing tracking. Event selection is stringent and conditions on pitcher continuation; this changes the target population.

Match with replacement on inning phase, two-strike flag, at-least-two-balls flag, score group and starter status, then nearest exact inning within one, breaking ties by event ID. Treated and control games must differ. This coarse rule does not balance exact count, anchor location, batter skill or pitcher quality and is not random assignment. Saved context-change diagnostics show residual composition changes. First losses may change psychology or strategy too, and successful reviews change the ruling/count: neither control guarantees a valid counterfactual.

Compute equal-treated-event averages of pre/post changes and matched differences. Control reuse is summed at its source event before game/pitcher/intersection clustering. For event intervals use a t critical value with `min(treated games, control games, pitchers)-1` degrees of freedom. This small-cluster safeguard was chosen for interval calculation, without selecting point estimates. Negative multiway variance is reported as unavailable rather than a zero-width interval. Zero empirical variance in a tiny secondary cell is not evidence of equivalence. Matching and window selection are held fixed; causal uncertainty is unresolved.

## Interpretation

A just-outside pitch can be a miss, a chase pitch or an intentional target; its baseball value depends on count, pitch quality and the batter. The 1 pp yardstick is a transparent planning convention, not an estimated run value. No run-gain, optimality, intent or causal claim follows from these analyses. Absence of a robust association is not proof of no behavioral response, especially under restricted overlap.
