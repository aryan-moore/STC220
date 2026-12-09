# LITERATURE AUDIT

Sources fetched 2026-12-08. Status key: **VERIFIED** = read in page text; **UNVERIFIED** = only a fetch summary was available.

## Lee, Han, Lee & Ko (2026), *When the Strike Zone Becomes Algorithmic…*, arXiv:2609.25525v1 (submitted 22 Sep 2026)
- **VERIFIED (verbatim):** title and authors; data through 2026-08-24; extra innings excluded "because MLB provides each team with an additional challenge in every extra inning"; challenge mechanics (2 challenges, retained on success; only the batter, pitcher or catcher may request).
- **UNVERIFIED (Section 6 summary only; re-read the PDF before citing):** 146,725 opportunities / 7,381 challenges; challenge rates computed separately for batting and fielding; fielding challenges more often across much of the predicted-probability range; inventory curves (one vs two remaining) "challenge at similar rates" except at the upper end, described as "modest conservation"; **inventory curves not split by role; no regression, interaction, OR or RR reported.**
- **Codex accuracy:** Codex says Lee et al. "already examine role-specific geometry and inventory-associated challenge use" and "do not report our direct standardized inventory-effect ratio or formal role×inventory test." That matches the summary. Codex's characterization of conservation as "existing prior work" is fair, though Lee et al. call it *modest*.

## Pipping-Gamón, Sissman, Dodson & Wyner (2026), *Challenge or Pass?…*, arXiv:2610.39452v1 (29 Oct 2026) — VERIFIED
- Normative dynamic-programming policy (Bellman equations, value iteration), with Bayesian location impressions and **separate offense/defense probit** challenge models (REML smoothing). Remaining challenges enter as a covariate within each role; **no role×inventory interaction; observed behavior is not broken down by inventory.**
- The policy needs more confidence with one remaining (home batter example: ~47 % → ~61 % overturn probability threshold). **No offense-vs-defense comparison of conservatism.**
- Policy gain mostly offensive (offense +0.061, defense +0.022 runs/game).
- Development data: 1,442 games, 211,596 opportunities, 6,042 challenges (through July 12). Extra innings included, with replenishment modeled.
- **Codex accuracy:** accurate.

## Baseball Savant, ABS metrics documentation — VERIFIED
- Opportunity = called pitch, adverse to the challenger, ≥1 challenge remaining; **"Exclusion: When a position player is pitching"**; "Exclusion: When a technical issue prevents ABS from functioning." No batter-vs-fielder inventory metric.
- **Codex accuracy:** accurate. This definition supports excluding the 240 verified position-player calls (ELIGIBILITY_AUDIT.md).

## Pascal Institute, *The Challenge Threshold* — NOT VERIFIED by me (not fetched; low priority, hitter-only).

## Answers
1. **Is conservation already established?** Partly. Lee et al. report modest inventory-associated conservation (summary-level). Pipping-Gamón et al. derive that optimal policy *should* conserve. The project's own earlier work on these games also established it.
2. **Offense vs defense previously compared?** Yes, for *overall* challenge rates (Lee) and policy value (Pipping-Gamón). **Not for inventory sensitivity** in what I could read.
3. **Inventory interactions modeled?** No role × inventory interaction was found in either paper.
4. **Relative role differences reported?** Not found.
5. **Do Bayesian/alternative methods add new information?** Only modestly. The Bayesian layer re-summarizes the same regression fit (team-mean OR ratio, τ). The smoother is a genuinely different estimator but is imprecise and was the failed pre-specified test.
6. **Is the claimed contribution accurately described?** Mostly. Codex's statement avoids "first discovery" claims. But "reconciliation … partial-pooling … event-retention accounting" is overstated as a *scientific* contribution. Those are analysis hygiene.

**Narrowest defensible contribution:** *In 2026 regulation innings of 1,339 previously explored games, after adjustment for pitch location, count, inning and game context, the one-versus-two-remaining odds ratio for requesting a review is lower for fielding teams than for batting teams (conditional OR ratio ≈ 0.64). The direction holds without any adjustment (≈ 0.75). Published 2026 analyses we checked did not test a role × inventory interaction.* The within-role magnitudes and the equal absolute changes are model-dependent descriptions.
