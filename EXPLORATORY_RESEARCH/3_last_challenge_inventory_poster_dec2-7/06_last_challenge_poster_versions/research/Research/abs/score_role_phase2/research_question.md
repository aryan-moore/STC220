# Research question and estimands

**Question:** Does the leading-versus-trailing association in ABS challenge use change from early to late innings differently for hitters and fielding teams, and is that pattern consistent with changing call-reversal stakes and challenge selection?

This is an exploratory replication and extension. The question was refined after examining the original 603 training and 1,339 exploration games. All new hypothesis tests use those permitted games; none constitutes independent confirmation. The 483 reserved games remain owned by the earlier confirmatory project and are never accessed here.

## Population and roles

The observed population is regulation ordinary called pitches with positive reconstructed pre-pitch inventory. An initial called strike is a batting-side opportunity; an initial called ball is a fielding-side opportunity. Role therefore exists for unchallenged pitches and does not require observing an initiating player. Actual pitcher and catcher initiators share the fielding decision and inventory. The fielding actor is the receiving catcher, not necessarily the initiator.

Positive inventory is an eligibility proxy. The source lacks complete legal position-player-pitching and outage flags. This prevents claims about a fully verified legal-opportunity census. Original human calls are reconstructed before assigning roles; post-review descriptions are not substituted for initial calls. Pre-pitch margin is batting score minus fielding score for hitters, with its sign reversed for fielding opportunities.

## Primary standardized contrast

For role r, phase p, and absolute score magnitude m, compare model-based request probabilities at +m and −m with the same pitch, player, count, base/out, inventory, month, team, and home/away target distribution. Average m=1,2,3 with equal weights. Use the same within-role target across phases.

Let Δ(r,p) denote that leading-minus-trailing probability difference. Define:

- Hitter progression: C(B) = Δ(B,late) − Δ(B,early).
- Fielding progression: C(D) = Δ(D,late) − Δ(D,early).
- Primary role interaction: Ψ = C(D) − C(B).

The primary null is Ψ=0. The two role-specific progression contrasts, middle-phase results, and coefficient interaction tests are secondary. Directional expectations are evaluated against the data, not imposed. Results are reported in percentage points and requests per 1,000 opportunities, with joint game/person uncertainty. These are standardized associations, not effects of intervening on a score.

Early averages innings 1–3 equally. Late averages 7–9 for top-half target states and 7–8 for bottom-half states. A leading home offense in the bottom of the ninth has no opportunity because the game has already ended; its corresponding defensive deficit is also unavailable. We do not extrapolate to that impossible matched comparison. A sensitivity uses 7–8 for both halves. The models themselves retain observed ninth-inning opportunities.

Targets contain 29,942 hitter and 67,034 fielding opportunities with absolute margins 1–3. Role targets retain their own pitch/player composition; Ψ is not a same-player randomized comparison of batting versus catching. Exact magnitudes, common-actor support, fixed inventory, and reference-value strata are additional target diagnostics.

## Strategic and selection questions

An independent 2021–24 historical ruler supplies run stakes, pre-pitch win probability, and the modeled win-probability difference between a ball and a strike. Its 2025 validation is separate from all 2026 fitting. We ask whether the score/phase pattern aligns with this ruler and how standardized comparisons change when value terms are added consistently with the assigned game state.

We also report a diagnostic that holds value fixed while changing score and phase. Those combinations can be inconsistent with the historical value model. Its residual association cannot identify a direct psychological effect or demonstrate that strategy explains the pattern.

For #62, separate requests per opportunity from overturns per actual request. Compare geometry, inventory and count selection by role, phase and score. A descriptive composition decomposition uses official outcomes only on actual challenges; estimated unfavorable locations among unreviewed calls remain geometric estimates.

## Decision standard

A useful course project needs robust, interpretable heterogeneity, adequate common support, a bounded contribution beyond existing context models, and a realistic validation plan. Statistical significance alone is insufficient. This study cannot identify private perception, loss aversion, irrationality, the optimal future price of inventory, or actual wins gained from changing policy. Future-season data would be needed for independent validation of the refined hypotheses.
