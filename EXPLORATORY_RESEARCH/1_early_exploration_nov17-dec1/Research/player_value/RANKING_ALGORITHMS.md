# Assignment ranking model

Run from the project directory:
`python3 Research/player_value/rank_all_players.py Research/player_value/player_rankings.xlsx`

## What changed
The original basic leaderboards sort raw OPS/BA/HR/RBI or ERA/WHIP/K-BB/K.
They have no qualification thresholds. Old team summaries use unweighted player
averages; the old efficiency calculation adds OPS/payroll to (10-ERA)/payroll.
Those legacy team summaries remain descriptive outputs in all_teams_analysis.py.
Use the new Team Management Rankings in player_rankings.xlsx for this assignment.
Raw leaderboards are retained for reference, with playing time and qualification.

## Source and identity
Only 2026 stats are used. Three sheets are loaded once per export. Names match
exactly after whitespace/case normalization; ambiguous duplicate names fail loudly.
All2026 defines current team membership and NIL, not historical stats-team labels.
Unmatched stats remain in individual leaderboards but not roster strength.
Roster players with no stats receive 0 demonstrated quality, labeled No Current
Stats. They must be researched before cuts; absence of data does not prove weakness.
Blank count fields in source stats are treated as zero; undefined rates remain blank.
Two-way players appear in both discipline leaderboards but count once on a roster,
using their stronger discipline score. This avoids double counting but omits extra
two-way utility. Roster identity changes, unqualified players, and missing prices
should be reviewed before decisions. Data Quality lists unmatched records.

## Hitter quality
Qualified: at least 100 AB and complete core metrics.
Reliability = AB/(AB+100). The 100-AB prior gives equal weight to player and
league rate at the qualification boundary; this is a tunable assignment heuristic,
not an empirically estimated stabilization point.
Adjusted OPS/OBP/SLG/K% = reliability*player rate + (1-reliability)*league rate.
League rates here are AB-weighted averages of valid current-season player rates.
K% = K/(AB+BB+HBP+SF); this PA approximation excludes sacrifice bunts.
Each component is converted to a league percentile within hitters; tied values
use average percentile ranks. Missing components receive zero contribution.
Blend: 50% adjusted OPS, 10% adjusted OBP, 10% adjusted SLG, 10% HR count,
5% RBI count, 5% adjusted contact (lower K%), 10% AB.
Hitter Score = 100*blend*sqrt(reliability). No AB/incomplete metrics gives 0.
OPS is primary; OBP/SLG overlap is intentional with modest supplementary weights.
HR/RBI totals reward sustained output; RBI has little weight due to opportunity.
Position does not receive an unsupported defensive-value bonus. Position Rank,
reported Positions Played, and team position coverage handle positional context.

## Pitcher quality
Qualified: at least 30 true innings and complete core metrics.
Baseball 12.2 IP means 12+2/3 innings, not 12.2 decimal innings.
Reliability = IP/(IP+30). The 30-IP prior mirrors the qualification boundary,
again a heuristic, not an empirical estimate. ERA/WHIP/K% regress to IP-weighted
league means. Adjusted K/BB uses (K+30*league K/IP)/(BB+30*league BB/IP), avoiding
infinite ratios when BB=0. Raw K/BB remains blank when BB=0.
Percentile blend: 35% adjusted ERA (lower better), 25% adjusted WHIP (lower better),
20% adjusted K/BB, 5% adjusted K%, 5% total K, 10% IP.
Pitcher Score = 100*blend*sqrt(reliability). No IP/incomplete metrics gives 0.
Role heuristic: starter if GS/App>=0.5, otherwise swingman if GS>=3, else reliever.
Thirty innings can exclude effective short relievers; inspect the unqualified sheet
and role depth. This model favors demonstrated workload, not pure per-inning talent.

## Tiers and draft value
Hitter and pitcher scores are calculated separately; cross-role comparisons are
heuristic evidence-strength comparisons, not WAR or projected wins.
Within each discipline's qualified score distribution: Elite >=90th percentile,
Strong >=75th, Useful >=50th, Replacement >=25th, Weak below 25th.
Ties at cutoffs are included, so counts need not equal exact 10%/25% quotas.
Unqualified players keep separate limited-evidence labels and remain visible.
All positive-evidence players can have Draft Value, with Qualified shown beside it.
Draft Value = quality * [0.75 + 0.25/(1+ln(1+max(NIL,10000)/10000))].
The $10,000 floor is a policy assumption, not a market estimate. It treats all
0-10k salaries alike, bounds the affordability bonus, and makes quality dominant.
Zero cost does not guarantee first place. Unknown/negative/nonfinite prices have
blank Draft Value and are excluded from Best Value sheets, never considered free.
Value Score is a compatibility alias for Draft Value, not raw performance/dollars.
Current payroll has zero weight in Team Management Score.

## Roster depth, concentration, and resilience
Each roster is validated against 36 players. Depth reports all quality tier counts,
top-quartile counts, medians, top-five averages, top-ten average, and population SD.
Concentration = quality in top 3 (or 5) divided by total demonstrated quality.
Quality after losing top 5/top 10 is the remaining quality SUM from the original
36. Sums measure lost depth; using means could improve a team after losing players.
The assignment stress test first cuts the eight lowest-quality players, then removes
10 from the 28 survivors, leaving 18 to accompany 18 redrafted players. This cut
rule is only a transparent scenario: it ignores positional constraints and is NOT
a recommended cut list. Team Player Detail flags bottom-eight candidates for review.
Weighted portal stress test: 1,000 draws per team without replacement, seeded at 220;
per-draw weights = 1+3*quality/100. Stronger players are more exposed. This is NOT
a prediction of the professor's unknown algorithm. Same random stream per sorted
team supports reproducibility. Report mean retained sum, 10th-percentile sum, and
mean retained hitter/pitcher quality sums. Also report a worst-core scenario after
8 cuts and removal of the top 10 survivors. No redraft talent is assumed.
All teams receive a $3M final budget; no current salary feasibility is assumed for
the future draft. Core strength is a starting-team diagnostic, not a final roster optimizer.

## Team Management Score
Team Hitting/Pitching Score = league percentile of mean roster quality in that role.
Depth Score = percentile of count of qualified top-quartile hitters plus pitchers.
Resilience Score = equal blend of percentiles of mean retained quality and the
10th-percentile retained quality outcome from the portal stress test.
Position coverage: 70% coverage of C/1B/2B/3B/SS/LF/CF/RF by qualified hitters
with source position usage; 20% coverage of three qualified starters; 10% coverage
of three qualified relievers. Usage is not defensive skill or guaranteed eligibility.
Balance Score = 50% position coverage + 50% inverse star-concentration percentile.
Final = 25% Hitting + 25% Pitching + 20% Depth + 20% Resilience + 10% Balance.
Weights are assignment priorities, not fitted predictions. Scores are relative to
this dataset; missing stats can materially depress a team's apparent strength.
Key Strength/Weakness identify largest/smallest component, not scouting conclusions.

## Output interpretation
Qualified sheets are the main performance leaderboards. Unqualified sheets retain
small samples. Sheet names are shortened because Excel limits names to 31 characters
and forbids slashes. Team Player Detail is the filterable, sorted per-team view.
Undefined raw ratios/missing prices are intentional blanks, not calculation errors.
Quality and team scores must be finite. Algorithms cannot estimate fielding quality,
injury risk, future player development, or the professor's undisclosed portal logic.
