# Design B: 2024 Triple-A allowance change

**Decision: NO-GO for a causal STC 220 replacement now; data availability GO; research potential conditional.** The pilot shows a sizeable descriptive decline, but pre-trend precision, assignment-level uncertainty and measurement reconciliation do not support calling it causal.

## Policy contrast and target quantity

The [June 18 announcement](https://www.mlb.com/news/triple-a-abs-challenge-system) specifies June 25 implementation: full-time challenges and IL allowance reduction. [MLB’s July 13 report](https://www.mlb.com/amp/news/abs-system-futures-game-strike-zone-box-broadcast.html) confirms PCL retained three while IL used two.

| League | Pre-policy challenge games | Post-policy games |
|---|---|---|
| International | Three initial challenges | Two initial challenges |
| Pacific Coast | Three initial challenges | Three initial challenges |

The existing pre-policy challenge schedule was Friday–Sunday; Monday–Thursday used full ABS. An official [2024 PCL club rules note](https://img.mlbstatic.com/milb-images/image/upload/milb/wq282ixxgxn7r3k4puvb) documents that schedule. Before-and-after comparisons including the pre-policy full-ABS weekdays are invalid for this question: no request is possible there. We selected **Fridays in both periods**. Twelve initial full feeds include pre-policy Tuesday games with no ABS challenge object and Tuesday June 25 games with counters consistent with the announced assignments. No inference is made from a zero-review game that the challenge system was unavailable.

The intended causal estimand would be the **average total effect on IL team-games of assigning a two- rather than three-challenge initial allowance, while both leagues use full-time challenge review**. It includes policy-induced changes in exhaustion, selectivity and subsequent play. PCL supplies the counterfactual trend only under additional assumptions. Conditional success is success among requests selected under each policy, not a treatment effect on the same reviewed pitches. Opportunity-normalized yield would require an explicitly defined, validated denominator; this pilot instead reports corrections per team-game.

## Actual data pilot and measurement

The official schedule contains 194 PCL and 388 IL pre-policy weekend games, versus 190 and 377 post-policy weekend games: **1,149 calendar-eligible games** before exclusions and mode verification. These are metadata counts, not a verified challenge archive. We downloaded 12 full availability feeds and compact records for a fixed sample of 168 ordinary, completed, scheduled nine-inning Friday games, May 3–July 19. Doubleheaders, rescheduled and resumed games were excluded using schedule metadata before examining outcomes. Eight pre-policy Fridays and four post-policy Fridays remain; all 30 clubs are represented.

All 168 selected games have numeric official `gameData.absChallenges` counters. Requests are `usedSuccessful + usedFailed`; corrections are `usedSuccessful`. Whole-game counters, including extras where played, are used throughout. Zero-request games remain in the sample, including two with `hasChallenges=false` but populated numeric counters. Treating that flag as a reason to drop games would condition on a possible zero outcome. Friday mode is a schedule-based assignment; exact outage/mode exceptions remain unaudited.

The counters do not yet constitute independently validated ground truth. Among 322 team-games ending by inning nine, **69 request totals and 46 correction totals differ from conservative pitch/play review recovery**. Play-level-only reviews can refer to an earlier pitch in the PA, and some lack explicit pitch-result descriptions. Seven non-extra-inning IL team-games have `remaining + usedFailed` above the announced starting allowance; none of the sampled PCL team-games do. These could reflect reinstatements, scoring semantics or data problems; they do not prove the policy was ignored. Do not silently delete these outcome-related cases or force their counters to match the assumed rule.

## Descriptive results

| league   | period   |   games |   requests |   corrections |   requests_per_team_game |   success_percent |   corrections_per_team_game |
|:---------|:---------|--------:|-----------:|--------------:|-------------------------:|------------------:|----------------------------:|
| PCL      | Pre      |      40 |        241 |           107 |                    3.013 |            44.398 |                       1.337 |
| PCL      | Post     |      20 |        124 |            58 |                    3.100 |            46.774 |                       1.450 |
| IL       | Pre      |      73 |        403 |           181 |                    2.760 |            44.913 |                       1.240 |
| IL       | Post     |      35 |        129 |            56 |                    1.843 |            43.411 |                       0.800 |

The arithmetic IL-minus-PCL change is **−1.005 requests, −0.552 source-reported corrections per team-game, and −3.878 percentage points conditional success**. Team fixed effects, Friday-date fixed effects and a home indicator give **−0.983 requests and −0.524 corrections**. These lightweight regressions only check descriptive composition sensitivity. No causal p-value or team-clustered causal interval is supplied. Missing team-date appearances vary with scheduling; all sampled teams are retained.

The negative pattern is not solely an artifact of choosing counters over recovered records. On the same 322 non-extra team-games used for the measurement audit, counter versus recovered-record DiDs are **−0.964 versus −0.912 requests**, and **−0.597 versus −0.529 corrections**, per team-game. This is a measurement sensitivity comparison, not an independent replication; neither source is certified ground truth. The main sample keeps extra-inning games, rather than conditioning the policy comparison on how the game ended.

## Pre-trends and statistical precision

| outcome                   |   pre_weeks |   gap_slope_per_week |   ci_low |   ci_high |   drift_resolution_per_week | within_resolution   |
|:--------------------------|------------:|---------------------:|---------:|----------:|----------------------------:|:--------------------|
| requests_per_team_game    |           8 |                0.046 |   -0.228 |     0.321 |                       0.050 | False               |
| corrections_per_team_game |           8 |                0.010 |   -0.134 |     0.154 |                       0.025 | False               |
| success_percent           |           8 |               -0.361 |   -2.340 |     1.618 |                       1.000 | False               |

These are linear changes in the pre-policy IL-minus-PCL gap. Working intervals use HAC(1) across eight weeks and t(6). They are **not assignment-valid causal intervals**. None rejects a zero slope, but none confines drift to even the displayed diagnostic resolutions (0.05 requests/game/week, 0.025 corrections/game/week or 1 success point/week). Those resolutions are interpretive benchmarks, not validated equivalence margins. For requests, the interval admits a slope from −0.228 to +0.321 per week; six weeks of such drift can exceed the entire observed contrast. Thus the pilot does not establish reasonably close parallel trends. This is insufficient evidence, not proof that parallel trends are false. See [Roth’s caution on pretests](https://www.aeaweb.org/articles?id=10.1257/aeri.20210236).

| outcome                   |   idealized_independent_game_se |   idealized_80pct_mde |
|:--------------------------|--------------------------------:|----------------------:|
| requests_per_team_game    |                           0.357 |                 0.999 |
| corrections_per_team_game |                           0.259 |                 0.724 |
| success_percent           |                           7.071 |                19.800 |

The 80%-power calculations assume independent games and the pilot’s estimated variance; they ignore common league shocks and serial dependence. The pilot could detect only about 1.00 request/game, 0.72 corrections/game or 19.8 success points under that optimistic sampling model. A hypothetical complete 1,149-weekend-game archive reduces the first two benchmarks to 0.38 and 0.27, but does not create additional policy-assignment units. Neither is a valid causal-power guarantee.

## Identification blockers

1. **One treated and one control league.** Thirty team IDs do not create thirty policy assignments. Standard team-clustered errors would omit league-wide shocks. A two-cluster bootstrap or team-label permutation does not repair this. The available twelve weekly points also provide weak support for time-series inference. [Few-policy-change methods](https://www.nber.org/papers/t0312) do not automatically work with one control league.
2. **A shared simultaneous system change.** Restricting Fridays fixes the immediate game mode, but both leagues begin using challenges on other weekdays. If that extra experience changes the leagues differently, the DiD includes it. Equal effects cannot be inferred from the shared implementation date.
3. **The second-half reset also occurs June 25.** [Official Omaha reporting](https://www.milb.com/news/omaha-storm-chasers-clinch-berth-in-international-league-championship-series) verifies the split. Playoff incentives, first-half champions, roster movements and opponent mix can change differently by league. Calendar effects remove common shifts, not differential ones.
4. **Composition and measurement.** IL has twenty teams and PCL ten, with distinct parks, climates and geography. Team effects remove stable differences, not differential seasonal trends. The unresolved counter/event discrepancies and rule-accounting exceptions may be differential as well.

No additional June 25 geometry change was independently verified. That is not proof no operational or rule change occurred; the actual 2024 experimental memo/rulebook and technical incident records are missing.

The arithmetic signal merits future research, but it does not answer “did the allowance reduction cause fewer corrected calls?” now. A credible follow-up needs independent counter validation, longer pre-period data, a defensible limited-assignment inference strategy and evidence about simultaneous changes. Expanding rows alone is not enough. Keep the existing poster for the course deadline.
