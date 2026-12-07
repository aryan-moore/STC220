from common import *
dg=json.loads((OUT/'logs/did_gate.json').read_text());rg=json.loads((OUT/'logs/rd_gate.json').read_text())
period=pd.read_csv(OUT/'tables/did_period_outcomes.csv');trend=pd.read_csv(OUT/'tables/did_pretrend_diagnostics.csv');delta=pd.read_csv(OUT/'tables/did_descriptive_contrasts.csv');power=pd.read_csv(OUT/'tables/did_precision.csv');rd=pd.read_csv(OUT/'tables/rd_bandwidth_support.csv');scenario=pd.read_csv(OUT/'tables/did_full_schedule_precision_scenario.csv')
def md(df):return df.to_markdown(index=False,floatfmt='.3f')
view=period[['league','post','games','requests','corrections','requests_per_team_game','success_percent','corrections_per_team_game']].copy();view['league']=view.league.map({112:'PCL',117:'IL'});view['post']=view.post.map({False:'Pre',True:'Post'});view=view.rename(columns={'post':'period'})
write('README.md',f'''# ABS causal-design feasibility: decision package

**NO-GO for replacing the current STC 220 poster with a causal result.** The Triple-A policy design has better research potential than the RD proposal, and the necessary basic data exist. The present pilot does not establish credible identification or fully reconciled measurement. Keep `abs_poster_final/` unchanged.

The historical pilot covers **{dg['observed_games']} Friday games, {dg['team_games']} team-games, all 30 clubs, eight pre-policy and four post-policy weeks**. Its official-counter arithmetic DiD is −1.005 requests and −0.552 source-reported corrections per team-game. These are descriptive, not established policy effects. No assignment-valid causal confidence interval is available.

Read `design_comparison.md` for the decision, `did_feasibility.md` for the prioritized results, and `data_availability.md` for measurement problems. `rd_feasibility.md`, `identification_assumptions.md` and `literature_gap.md` complete the requested assessment. All numerical tables are under `tables/`; six diagnostic figures are under `figures/`, each SVG/PDF/300-dpi PNG. Download ledgers and frozen provenance are under `logs/`.

## Reproduction

The freeze in `scripts/common.py` was executed once and must not be overwritten. Existing `analysis/.venv` supplies dependencies. From the repository root:

```sh
analysis/.venv/bin/python abs_causal_feasibility/scripts/inspect_local.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/fetch_pilots.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/fetch_pilots.py --compact
analysis/.venv/bin/python abs_causal_feasibility/scripts/fetch_pilots.py --summaries
analysis/.venv/bin/python abs_causal_feasibility/scripts/parse_feeds.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/rd_pilot.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/did_pilot.py
MPLCONFIGDIR=/private/tmp/stc220_causal_mpl XDG_CACHE_HOME=/private/tmp/stc220_causal_cache analysis/.venv/bin/python abs_causal_feasibility/scripts/figures.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/reports.py
analysis/.venv/bin/python abs_causal_feasibility/scripts/verify.py
```

Network steps require permission in a restricted environment; supplied caches make them unnecessary for reproducing the analysis. The targeted extension to 168 compact records was logged after the initial 12-game availability pilot. There was no season-wide pitch download, broad hypothesis screen, causal outcome RD, inventory IV, or longitudinal weighting model. Two small count regressions are explicitly descriptive team/calendar adjustments.

All 483 protected MLB games remain excluded. The MLB RD sample reuses already explored observations; the 2024 pilot estimates a different quantity and does not independently confirm the prior MLB inventory association. The preservation snapshot covers {preserve():,} pre-existing files, including the complete fallback poster package.
''')

write('did_feasibility.md',f'''# Design B: 2024 Triple-A allowance change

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

{md(view)}

The arithmetic IL-minus-PCL change is **−1.005 requests, −0.552 source-reported corrections per team-game, and −3.878 percentage points conditional success**. Team fixed effects, Friday-date fixed effects and a home indicator give **−0.983 requests and −0.524 corrections**. These lightweight regressions only check descriptive composition sensitivity. No causal p-value or team-clustered causal interval is supplied. Missing team-date appearances vary with scheduling; all sampled teams are retained.

The negative pattern is not solely an artifact of choosing counters over recovered records. On the same 322 non-extra team-games used for the measurement audit, counter versus recovered-record DiDs are **−0.964 versus −0.912 requests**, and **−0.597 versus −0.529 corrections**, per team-game. This is a measurement sensitivity comparison, not an independent replication; neither source is certified ground truth. The main sample keeps extra-inning games, rather than conditioning the policy comparison on how the game ended.

## Pre-trends and statistical precision

{md(trend[['outcome','pre_weeks','gap_slope_per_week','ci_low','ci_high','drift_resolution_per_week','within_resolution']])}

These are linear changes in the pre-policy IL-minus-PCL gap. Working intervals use HAC(1) across eight weeks and t(6). They are **not assignment-valid causal intervals**. None rejects a zero slope, but none confines drift to even the displayed diagnostic resolutions (0.05 requests/game/week, 0.025 corrections/game/week or 1 success point/week). Those resolutions are interpretive benchmarks, not validated equivalence margins. For requests, the interval admits a slope from −0.228 to +0.321 per week; six weeks of such drift can exceed the entire observed contrast. Thus the pilot does not establish reasonably close parallel trends. This is insufficient evidence, not proof that parallel trends are false. See [Roth’s caution on pretests](https://www.aeaweb.org/articles?id=10.1257/aeri.20210236).

{md(power[['outcome','idealized_independent_game_se','idealized_80pct_mde']])}

The 80%-power calculations assume independent games and the pilot’s estimated variance; they ignore common league shocks and serial dependence. The pilot could detect only about 1.00 request/game, 0.72 corrections/game or 19.8 success points under that optimistic sampling model. A hypothetical complete 1,149-weekend-game archive reduces the first two benchmarks to 0.38 and 0.27, but does not create additional policy-assignment units. Neither is a valid causal-power guarantee.

## Identification blockers

1. **One treated and one control league.** Thirty team IDs do not create thirty policy assignments. Standard team-clustered errors would omit league-wide shocks. A two-cluster bootstrap or team-label permutation does not repair this. The available twelve weekly points also provide weak support for time-series inference. [Few-policy-change methods](https://www.nber.org/papers/t0312) do not automatically work with one control league.
2. **A shared simultaneous system change.** Restricting Fridays fixes the immediate game mode, but both leagues begin using challenges on other weekdays. If that extra experience changes the leagues differently, the DiD includes it. Equal effects cannot be inferred from the shared implementation date.
3. **The second-half reset also occurs June 25.** [Official Omaha reporting](https://www.milb.com/news/omaha-storm-chasers-clinch-berth-in-international-league-championship-series) verifies the split. Playoff incentives, first-half champions, roster movements and opponent mix can change differently by league. Calendar effects remove common shifts, not differential ones.
4. **Composition and measurement.** IL has twenty teams and PCL ten, with distinct parks, climates and geography. Team effects remove stable differences, not differential seasonal trends. The unresolved counter/event discrepancies and rule-accounting exceptions may be differential as well.

No additional June 25 geometry change was independently verified. That is not proof no operational or rule change occurred; the actual 2024 experimental memo/rulebook and technical incident records are missing.

The arithmetic signal merits future research, but it does not answer “did the allowance reduction cause fewer corrected calls?” now. A credible follow-up needs independent counter validation, longer pre-period data, a defensible limited-assignment inference strategy and evidence about simultaneous changes. Expanding rows alone is not enough. Keep the existing poster for the course deadline.
''')

write('rd_feasibility.md',f'''# Design A: narrowly won versus lost first reviews

**NO-GO for causal RD now.** A useful independent geometry proxy exists, but an exact, independently verified signed assignment margin has not been established. No subsequent-outcome RD or inventory IV was fit.

## Cohort and running-variable audit

The permitted MLB cache contains 1,942 games and 8,414 review records. Sorting the complete review sequence by game/PA/pitch and taking the first own-team review gives 3,554 team-game anchors; seven first occur in extras. The **3,547 regulation anchors span 1,922 games**, and each has two challenges immediately before the first review. No future-opportunity survival requirement was imposed. Review order pools batting and fielding because each club shares its bank.

The source `edge_distance_ft` is nonmissing, strictly positive and has 8,414 distinct values across the raw reviews. It is **unsigned**. Its sign convention and derivation are not documented. Multiplying it by `2*is_overturned−1` would construct the assignment variable from the treatment outcome and is prohibited. We did not do that.

For screening only, the independent proxy uses tracked `plate_x`, `plate_z`, `sz_bot`, `sz_top`, a 17-inch rectangle and the previously specified 1.45-inch modeled ball radius, including rounded corners. Challenging-team identity relative to batting-team identity orients the sign; review success never enters that calculation. Its agreement with the recorded original call is checked separately. Positive means overturn-favoring geometry. The proposed proxy threshold is zero, not a verified operational assignment threshold.

| Bandwidth, inches | Pooled | Batting | Defense |
|---|---:|---:|---:|
| ±0.25 | 427 | 163 | 264 |
| ±0.50 | 879 | 344 | 535 |
| ±1.00 | 1,684 | 658 | 1,026 |

The full signed proxy has 3,547 unique values with no visible 0.01-inch grid. Many saved decimals do not establish physical accuracy or the exact ABS measurement used. Its absolute distance differs from the source unsigned distance by a median **0.000331 inch**, maximum **0.006 inch**. One first-review outcome disagrees with the proxy classification, at +0.767 inch (game 825000, PA 31, pitch 3). Changing the assumed radius from 1.45 to 1.40 or 1.50 inches changes the side assignment of 43 or 48 anchors. The reviewed MLB feeds expose tracking and review objects but no independently documented signed ABS assignment-distance field.

## Density, balance and bandwidth diagnostics

Figure 5 displays histograms and observed overturn proportions by independently constructed proxy, separately for batting and defense. Symmetric-count diagnostics are in `rd_bandwidth_support.csv`; these are **not McCrary/rddensity tests**. The pooled left/right counts are 213/214, 436/443 and 805/879 in the three bands. Density continuity for the actual assignment variable remains unverified. Player selection into requesting a review, initial-call selection and boundary-mixture changes also require attention even if players cannot precisely manipulate ABS location.

Triangular local-linear fits for pre-review inning, balls, strikes, outs, score, runners and speed appear in `rd_covariate_diagnostics.csv`. Working intervals use the larger game- or team-cluster variance and t(29); all seven pooled ±0.5-inch intervals include zero, but they are broad and unadjusted across diagnostics. That does not establish balance or validate the running variable. No outcome-driven bandwidth was selected.

At ±0.5 inch, an independent-row local-linear binary-outcome benchmark at baseline risk 0.5 gives an approximately **20.5-point** 80%-power detectable discontinuity pooled, **34.0 points** batting and **25.9 points** defense. These benchmarks omit cluster dependence, bias correction and running-variable uncertainty; they do not establish power for realistic effects. Wider bands provide more rows at the cost of greater smoothness assumptions. Narrower bands are especially imprecise.

## What could a valid RD identify?

If the true signed assignment margin were verified and potential outcome limits were continuous among selected first-review pitches, the discontinuity could identify a **local total effect of narrowly winning rather than losing that review**. Winning retains two challenges, changes the ball–strike ruling and supplies different feedback. The estimand combines these consequences and their downstream game effects. It is not a pure effect of inventory scarcity. Using review outcome as an IV for remaining inventory has an immediately implausible exclusion restriction.

A future valid analysis would retain every index anchor and define requests, corrections and realized own-team adverse-call availability over the next 30 delivered game pitches, with game/regulation termination an absorbing endpoint. Zero future availability stays in the main sample. Regulation-remainder totals could be a sensitivity analysis. Never keep only anchors surviving K own opportunities, control away post-review count changes, or infer a behavioral effect from a selected survivor hazard. Report the discontinuity in opportunity availability alongside the request total. Neither availability nor follow-up effects were estimated here because the measurement gate failed.

If the measurement gate is later resolved, use [local-polynomial RD with robust bias-corrected inference](https://rdpackages.github.io/rdrobust/), role/boundary diagnostics and clustering appropriate to the reviewed team-game process. Working covariate intervals in this pilot are not a substitute for that outcome analysis.
''')

write('data_availability.md',f'''# Data availability and measurement audit

## What was actually accessed

| Source | Pilot access | Verified content | Limitation |
|---|---|---|---|
| Existing permitted 2026 MLB pitch/review caches | 1,942 authorized games; no protected IDs | Ordered review outcomes and pitch/context geometry | Previously explored; unsigned source distance; exact signed ABS margin undocumented |
| [Official 2024 Triple-A schedule](https://statsapi.mlb.com/api/v1/schedule?sportId=11&startDate=2024-03-01&endDate=2024-10-01&hydrate=team,league) | One metadata response | IDs, dates, league IDs 112/117, clubs, postponements and scheduled length | Actual challenge mode and technical availability not fully certified by schedule |
| Full 2024 game feeds | 12 games, pre/post weekday and weekend, both leagues | Pitch-level reviews, play-level review objects, team IDs, outcomes, coordinates, counters | Selected for availability; not the trend sample by themselves |
| Filtered 2024 play-by-play | 168 preselected Friday games | Calls/counts and review objects at modest network cost | Some reviews cannot be anchored unambiguously; full legal eligibility absent |
| Filtered official ABS summaries | Same 168 games | Numeric successes, failures, remaining bank; all selected games covered | Counter semantics and outlying budget accounting need independent validation |
| Permitted MLB provenance feeds | Two known authorized game IDs | Public review/pitch fields | No verified signed margin field found; no new protected data |

Sources are cached under `sources/`. Each network request and SHA-256 is recorded in download ledgers. Compact PBP transfers used about 0.92 MB compressed and 14.02 MB expanded; summary files occupy about 0.15 MB. This was a staged feasibility pilot, not a full-season pitch acquisition. An initial sandbox DNS failure and one transient metadata failure were retried with approved network access; final selected-summary coverage is complete.

## Policy and game-mode evidence

Use the policy table and source links in `did_feasibility.md`. The initial twelve feeds directly distinguish pre-change Tuesday (no ABS challenge object) from Friday review games and June 25 review games. PCL June 25 counter accounting implies three starting challenges in the pilot; IL June 25 implies two. Most non-extra Friday records agree with the expected bank accounting, but seven IL exceptions do not. The precise reason is unverified.

The pre-period trend sample contains **only Friday games**, so full-ABS weekdays never enter as zero-challenge controls. Doubleheader, rescheduling and suspension metadata were used to restrict both periods consistently. The schedule originally lists duplicate records for some postponed/moved IDs; completed games are deduplicated by `game_pk`.

Two selected Friday games have populated zero counters with `hasChallenges=false`. That flag is not independently validated as an operational mode indicator, so those zero outcomes remain included. Do not infer a system outage from absence of a request. A flag that merely records whether any challenge occurred would create outcome-based selection if used to exclude games.

## What can be measured consistently now?

**Source-reported requests and corrections per team-game:** available with the same counter fields across leagues/periods. Accuracy is total successes divided by total requests in the aggregate, including zero-request games in game counts. Whole-game counters include extras, consistently. These fields still need reconciliation before serving as certified causal endpoints.

**Exact legal opportunities:** not verified. Calls, original-call restoration when a review is anchored, team identity and rough bank replay are possible. Historical outage records, reliable legal position-player-pitching exclusions and unambiguous pitch timing for all play-only reviews are missing. Current official [opportunity definitions](https://baseballsavant.mlb.com/abs-metrics-documentation) require more than a recorded called pitch and positive bank. Those 2026 definitions must not be silently assumed to establish every 2024 exclusion. We do not label our raw or bank-replayed called-pitch counts as exact legal opportunities or publish a causal correction yield per 1,000 such opportunities.

**Role-specific challenge totals:** possible for anchored reviews from challenging team versus batting team. Current counter summaries combine batting and fielding. Because unresolved play-only reviews may refer to earlier pitches, a certified role-by-location/time archive was not produced. Game-level policy totals are the more feasible endpoint.

## Why raw review-object counting is insufficient

The combined 173-game availability/compact archive has 820 conservatively recovered regulation requests and 350 overturned records, including 163 play-only anchors and three matched pitch/play duplicate locations. These are parser outputs, not certified totals. Some descriptions of a walk or strikeout refer to a challenge on an earlier pitch, so attaching every play review to the last pitch is wrong. The script records those anchoring problems and leaves the original call unknown rather than silently relabeling it. Unlabeled play reviews remain unresolved; replay and noncalled-pitch objects are separated.

Among the 322 Friday team-games ending by inning nine, source summaries and recovered records differ in {dg['nonextra_request_counter_parser_disagreements']} request and {dg['nonextra_correction_counter_parser_disagreements']} correction totals. `did_measurement_summary.csv` reports all four league-period cells; `parser_issues.csv` records individual examples. The mismatch does not prove either representation is wrong. It is a barrier to treating either as independently verified truth.

`did_measurement_contrast_sensitivity.csv` compares both sources on those same 322 team-games. Both show negative descriptive contrasts: requests −0.964 (counter) / −0.912 (recovered records), corrections −0.597 / −0.529. That consistency preserves interest in the policy hypothesis, while leaving measurement and causal interpretation unresolved.

No large expansion or further causal fit is justified before independent game logs/video or an authoritative scoring specification resolves these discrepancies and the bank-accounting flags.
''')

write('identification_assumptions.md','''# Identification assumptions and estimands

## Triple-A policy DiD

The causal target, if identified, is the IL policy ATT: expected team-game requests/corrections under a two-challenge initial allowance minus the expected outcomes with three, in the post-period full-time challenge environment. Success-rate effects compare the requests generated by each policy; they do not hold reviewed-pitch composition fixed. The source-counter differences currently measured are descriptive contrasts, not identified ATT estimates.

| Assumption | Current evidence | Consequence |
|---|---|---|
| Correct league/date assignment and well-defined policy | Announced contrast and initial feed accounting support it; some bank-accounting exceptions remain | ITT can tolerate documented exceptions, but exposure cannot be reconstructed by forcing every counter to the nominal allowance |
| Comparable challenge-system games | Friday-only in both periods; ordinary scheduled nine-inning games | Avoids treating full-ABS games as zero-request challenge games; does not eliminate mode/outage uncertainty |
| Parallel untreated trends | Eight weeks with broad gap-trend intervals | No convincing evidence of sufficiently close trends; non-rejection is not validation |
| No differential simultaneous change | Full-time review and second-half reset coincide; differential learning/incentives unresolved | A shared policy can still confound if effects differ by league |
| Stable measurement | Same counters exist, but event and bank-accounting disagreements remain | Requires independent reconciliation before a causal endpoint is certified |
| Credible assignment-level uncertainty | One treated and one control league | Team clustering, row bootstrap and team-label permutations do not account for unobserved league shocks |
| Composition and selection | All 30 teams retained; weekday fixed; schedule restrictions fixed before outcomes | Roster/opponent/venue trends and ambiguous zero-mode records still matter |
| Limited interference | Main outcomes total both roles for each club; opponents share the allowance policy | Estimate the league-policy environment, not an isolated club’s extra challenge holding opponent behavior fixed |

Time-invariant league differences are absorbed by team effects; common Friday shocks by calendar-date effects. Those controls do not remove differential time-varying league shocks. Adding team trends or a sophisticated count model would add assumptions without creating another independent policy comparison. No parallel-trends test can verify the post-policy counterfactual.

## Borderline-review RD

The possible causal quantity is a local total effect of a narrowly won versus lost first review among reviewed pitches at the true threshold. Continuity must hold for potential follow-up outcomes and selection into a review at that threshold. Precise signed assignment measurement, consistent rules, sufficiently dense support, no threshold manipulation/selection discontinuity and adequate local precision are required. Separate role/boundary checks are necessary because pooled signed distance mixes different pitch/context populations.

The current independent geometry is a proxy and its exact connection to the operational assignment measurement is not certified. An outcome-signed unsigned distance is never an acceptable replacement. Density symmetry or covariate non-significance cannot resolve this measurement issue.

Even a valid review-outcome RD would include changed ball–strike count, changed PA/inning termination, informational feedback and retained inventory. All can affect future behavior and availability. The exclusion restriction for an inventory-only IV is therefore not defensible. Controlling for those post-review changes would not automatically isolate inventory and could select on mediators/colliders.

Follow-up would include every eligible index anchor, zero future availability, and an absorbing game-end state. Requests/corrections and realized adverse-call availability over a fixed next-30-delivered-pitch window would be separate outcomes. A per-opportunity ratio under treatment-created availability or a model restricted to surviving K opportunities is a different, selected quantity.

## Secondary longitudinal extensions

An opportunity-indexed survival or recurrent-event model can describe how quickly teams request another review, with game termination as a competing event and zero-follow-up anchors retained. It could help distinguish longer waiting from fewer realized opportunities. Risk-set hazards condition on remaining in the process, so they are not marginal causal scarcity effects. It is feasible descriptively but adds limited conceptual novelty to the existing inventory work. No model was fit for this secondary question.

A marginal structural model would require a well-defined intervention, sequential exchangeability, positivity and correct longitudinal/censoring models. Inventory transitions are nearly deterministic given complete review history, making treatment positivity problematic. Private player confidence, communication and evolving strategy remain unmeasured confounders. Weighting measured history cannot remove them or manufacture support. “Grant one additional challenge at the index” is a possible policy intervention, but it is not the observed successful-versus-failed-review intervention. No causal MSM or weight search is justified here.

Protected games remain excluded. Reusing explored MLB observations is not independent confirmation, and new historical pilot data target a different policy question.
''')

write('literature_gap.md','''# Literature gap and originality

| Source inspected | Existing contribution relevant here | Distinction and priority limit |
|---|---|---|
| [Lee et al., When the Strike Zone Becomes Algorithmic](https://arxiv.org/html/2609.25525v1), RQ1/RQ3 and §§5–6 | Examines umpire responses following overturns and associations in players’ review decisions, including inventory conservation | The proposed RD targets subsequent review behavior after a borderline first review. It overlaps conceptually with feedback research; a new causal design would need validated assignment measurement |
| [Pipping-Gamón et al., Challenge or Pass?](https://arxiv.org/html/2610.39452), §§2–6 | Models imperfect location impressions, future bank value and dynamic allocation; evaluates correction/run-value tradeoffs along observed play | A historical initial-allowance policy ATT is a different empirical target from simulated policy value or endogenous remaining-bank associations. That difference is useful only if identified |
| [Technology adoption and bias in officiating: ABS implementation in Korean Baseball](https://doi.org/10.1080/16184742.2026.2681111), abstract/method description | Uses a KBO adoption/status comparison with DiD | Establishes adjacent causal-design prior art. It concerns automation and player status, not Triple-A initial challenge allowances |

The inspected Lee and policy papers do not report this June 25, 2024 IL-versus-PCL allowance DiD. Targeted searches for that exact policy comparison and ABS review-outcome RD did not identify a directly matching study. This is a bounded literature check, not proof that no paper, student project, club analysis or unpublished work exists. **Empirical priority remains unverified.** No claim of being the first causal ABS study is defensible.

The most promising potential contribution is separating an initial resource-allocation rule from the endogenous number of challenges left later in a game. A valid policy effect on corrected calls per game would be baseball-useful and potentially more distinctive than another conservation association. Current results do not yet supply that causal effect. Review-win RD would identify a bundle of inventory, ruling and feedback, so its baseball interpretation is less directly aligned with the resource-allocation question.

Methods are established. [Conley and Taber’s few-policy-change framework](https://www.nber.org/papers/t0312) emphasizes that a small number of policy changes needs special inference; its availability does not turn one control league into a large control pool. [Roth (2022)](https://www.aeaweb.org/articles?id=10.1257/aeri.20210236) explains why weak pre-trend tests and conditioning analysis on their results can mislead. [rdrobust](https://rdpackages.github.io/rdrobust/) supplies established local-polynomial/bias-corrected RD methods, but software cannot verify assignment-variable validity.

No survival-model or MSM technique would itself be a new contribution. The scientific value must come from a defensible question and assumptions, not greater model complexity.
''')

write('design_comparison.md','''# Research decision

**Keep the current inventory poster for STC 220. NO-GO for a causal replacement with either proposed design now.** The 2024 policy comparison is the better candidate for later research, and the pilot found a meaningful descriptive signal. Its identification is not yet strong enough to justify a causal poster before the verified December 6 draft / December 9 final schedule. Those dates come from the existing connected course-schedule record; the current Canvas assignment was not checked again.

## What we learned

The 168-Friday-game pilot uses all 30 Triple-A clubs, with eight pre-policy and four post-policy weeks. Source-reported IL requests fall from 2.760 to 1.843 per team-game; PCL rises from 3.013 to 3.100. Corrections fall from 1.240 to 0.800 in IL and rise from 1.338 to 1.450 in PCL. Arithmetic DiD is −1.005 requests and −0.552 corrections per team-game; team/date/home-adjusted descriptive contrasts are −0.983 and −0.524. Conditional-success DiD is −3.878 points. No valid causal confidence interval is available.

These patterns are consistent with an allowance effect. They are also compatible with counter inconsistencies or differential league/time changes. Pre-trend intervals are too wide to establish close parallel trends. One treated league and one control league prevent treating 336 team-game rows or thirty teams as independent policy experiments. A small conventional p-value from team clustering would not resolve the central question.

For RD, 3,547 first regulation reviews have two challenges before the index, but the stored source distance is unsigned. Independent geometry screening gives 427, 879 and 1,684 anchors within ±0.25, ±0.5 and ±1 inch. It does not establish the exact operational signed threshold. Local binary-outcome precision is weak, and even a valid design would estimate the total effect of winning a review, not inventory alone.

## Comparison

| Criterion | Triple-A allowance DiD | Borderline-review RD | Current inventory poster |
|---|---|---|---|
| Originality potential | Highest: initial allowance policy, different from endogenous bank | Moderate: local review-outcome/feedback effect; overlaps prior feedback work | Limited conceptual novelty; distinctive audited selection diagnostic |
| Identified causal quantity now | None established; conditional target is IL initial-allowance policy ATT | None established; possible local bundled review-outcome effect | Explicitly descriptive, no causal quantity |
| Measurement | Official counters available; event/counter and budget flags unresolved | Independent proxy available; exact signed assignment measure unverified | Existing analysis and selection audit already verified |
| Sample and precision | 168 games / 336 team-games / 12 Fridays; two assignment clusters; pilot MDE about 1.00 request and 0.72 corrections per game under optimistic sampling assumptions | 879 anchors at half-inch; independent-row local-linear binary benchmark ~20.5 points pooled, worse by role | Larger explored MLB cohort, with model/population limitations stated |
| Baseball usefulness | High if validated: effect of changing the rule on reviews/corrections | Useful feedback question; cannot isolate scarcity | Useful caution about measuring selectivity and event retention |
| Feasibility by deadline | Data pilot feasible; credible causal validation not finished | Fails running-variable gate; no outcome fit warranted | Ready for instructor review |
| Three-minute explanation | Policy contrast is clear; honest causal qualification currently dominates | Several mechanisms and measurement caveats make it harder | Clear existing figure narrative |

## GO / NO-GO

- **Current poster: GO.** Preserve it as the submission/review path. This task made no poster changes.
- **Design B causal poster now: NO-GO.** Data availability is a GO, but inferential and measurement gates remain unmet. The observed decline is not a demonstrated causal effect or evidence that the policy is inferior. A larger archive alone does not repair one-control-league identification.
- **Design A causal RD now: NO-GO.** Do not sign distance with review outcome or reinterpret the review discontinuity as an inventory IV.
- **Opportunity survival extension: optional descriptive GO, not a recommended deadline pivot.** It may clarify waiting versus availability but supplies little new causal leverage.
- **Longitudinal causal MSM: NO-GO with current information.** Unmeasured confidence and almost deterministic bank transitions undermine exchangeability/positivity.

For later work, prioritize B: reconcile official counters with independent game logs, document actual 2024 rule exceptions and operational changes, extend the pre-period, and develop a defensible comparative-time-series or additional-policy/control design. More granular pitch data should follow a specific remaining measurement need. Do not launch a new broad search or fit a more elaborate model to compensate for these blockers.

All 483 protected MLB games remain excluded; all previous files and the fallback poster are preserved. This pilot is exploratory, not independent confirmation of the prior MLB inventory association.
''')
print('Wrote requested six feasibility reports and README; preserved',preserve(),'prior files')
