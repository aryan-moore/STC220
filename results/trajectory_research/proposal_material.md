# Pitch Approach Direction and ABS Challenge Decisions

ABS evaluates where a pitch crosses the zone, but players decide whether to challenge after watching its flight. Two pitches can reach a similar location along different paths. I want to test whether approach direction helps explain which initial calls players dispute, beyond final location and game situation.

**Hypothesis:** Adding the pitch's boundary-normal approach direction improves out-of-game prediction of challenge attempts after controlling for final location, pitch type, velocity, count, inning, remaining inventory and relevant game context.

I reconstructed both teams' pre-pitch inventories and approximate pitch paths using the actual 2026 Statcast velocity, acceleration and release measurements. The accessible training/exploration data contain 273,270 inventory-supported called-pitch opportunities. Legal eligibility is not perfectly observed. Batter challenges of initial strikes and defensive challenges of initial balls are modeled separately. The 483 reserved games remain excluded.

My primary measure projects the estimated plate velocity onto the local outward normal of the radius-adjusted ABS boundary and divides by forward speed. It is a direction measure in inches per forward foot, not a pitch-type label or a measurement of perception. Midpoint reconstruction agrees internally with recorded locations to about 0.048 inch median. The analysis reuses the frozen training uncertainty region, with explicit corner, tracking and geometry checks.

I compare a flexible location/context/type/speed logistic model with the same model plus approach direction. Ridge shrinkage limits sparse-control estimates. Models are fitted in training games and evaluated in exploration games. Game-clustered probability contrasts stay within observed local pitch-type trajectory ranges. This extends prior broad movement and ABS-decision analyses with a specified physical variable and incremental held-out evaluation; it is not a first-ever claim.

**Established so far:** The supported prediction sample contains 15,513 exploration opportunities. More-outward versus less-outward approach quartiles differ by −0.30 percentage points for batters (95% CI −0.70 to +0.10) and −0.58 for defense (−1.12 to −0.05). Combined log loss improves by only 0.16% relative to baseline. Defense is sensitive to removing pitches closest to the boundary. These are exploratory associations, not proof of a trajectory illusion.

**Next test:** Before using reserved games, freeze the feature, supported population, fitted models and one primary paired log-loss comparison. Test zero mean log-loss improvement with a two-sided game-clustered test at 0.05, report its 95% interval and absolute probability changes, and compare effects with a one-percentage-point practical benchmark. A new-season replication would be preferable to repeated hypothesis searches.

**Recommended figure/caption:** [Marginal effects](../../figures/trajectory_research/figure_05_marginal_effects.png). “Adjusted change in challenge-attempt probability between local within-type approach quartiles, with conditional game-clustered 95% intervals. Models preserve final location and measured context; the half-inch exclusion shows the main measurement sensitivity.”
