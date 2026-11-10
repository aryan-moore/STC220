# Pitch Approach Direction and ABS Challenge Decisions

Two pitches can cross home plate at nearly the same location while approaching the strike-zone boundary from different directions. Players see the flight before deciding whether to challenge, so approach direction may help explain their decisions.

**Hypothesis:** After accounting for final location, pitch type, velocity and game context, boundary-relative approach direction improves prediction of ABS challenge attempts in games excluded from model fitting.

The closest academic study in our review, Lee et al. [1], examines geometric opportunities and challenge decisions; my proposed contribution is a physical boundary-relative direction measure and its incremental predictive value, rather than pitch-type comparisons or challenge optimization. Movement comparisons already exist [2].

The saved season audit documents 705,016 delivered regulation pitches across 2,425 ABS games and 10,556 matched regular-season challenges. This study uses 603 training and 1,339 exploration games, excluding the 483 reserved games. Geometry-supported prediction samples contain 8,462 batter and 7,051 defensive opportunities. Batter opportunities follow initial called strikes; defensive opportunities follow initial called balls, with challenges remaining.

Using Statcast velocity, acceleration and release coordinates [3], I reconstruct approximate plate approach and project it onto the outward normal of the ball-radius-adjusted ABS boundary, divided by forward speed. Positive values mean more outward motion. Median internal reconstruction discrepancy is 0.048 inches; this checks consistency, not optical accuracy. The uncertainty region uses a frozen training-game model's 20-80% initial called-strike probabilities, rather than an arbitrary distance band.

Separate ridge-logistic models compare challenge attempts with and without approach direction, controlling flexibly for location, pitch characteristics, count, inning and remaining inventory. Contrasts compare prespecified local Q75 versus Q25 directions within geometry, handedness and pitch type. Game-clustered 95% confidence intervals and held-out log-loss comparisons assess uncertainty. For subsequent confirmation, I will freeze one paired log-loss comparison at a two-sided 0.05 significance threshold.

Exploratory quartile contrasts are -0.30 percentage points for batters (95% CI -0.70 to +0.10) and -0.58 for defense (-1.12 to -0.05). Adding direction improves held-out log loss by 0.000526 nats/opportunity (0.162% relative).

Effects are small, and the defensive estimate reverses after excluding pitches within 0.5 inch of the boundary. Confounding and imperfect legal eligibility remain; these associations establish neither causality nor practical importance.

![Figure 1. 2026 MLB ABS exploratory observations. Adjusted challenge-probability difference for prespecified training-game approach quartiles: local Q75 minus Q25 (more versus less outward), within boundary geometry, handedness and pitch type. Effect samples are 1,956 batter opportunities (1,011 games) and 1,772 defensive opportunities (970 games). Models adjust for flexible final location, pitch type, velocity and game context. Bars show approximate conditional game-clustered 95% confidence intervals. The defensive association reverses when pitches within 0.5 inch of the boundary are excluded.](trajectory_effect_figure.png)

**References**

1. Lee, K., Han, G., Lee, S., & Ko, J. (2026). [*When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*](https://arxiv.org/abs/2609.25525). Preprint.
2. Wilson, L. (2026, July 29). [*Lessons from the First Half: Examining The ABS Challenge*](https://replacementlevelrighty.substack.com/p/lessons-from-the-first-half-examining). Independent analysis.
3. MLB, Baseball Savant. [*Statcast Search CSV Documentation*](https://baseballsavant.mlb.com/csv-docs).
