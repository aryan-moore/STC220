# Data availability and measurement audit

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

Among the 322 Friday team-games ending by inning nine, source summaries and recovered records differ in 69 request and 46 correction totals. `did_measurement_summary.csv` reports all four league-period cells; `parser_issues.csv` records individual examples. The mismatch does not prove either representation is wrong. It is a barrier to treating either as independently verified truth.

`did_measurement_contrast_sensitivity.csv` compares both sources on those same 322 team-games. Both show negative descriptive contrasts: requests −0.964 (counter) / −0.912 (recovered records), corrections −0.597 / −0.529. That consistency preserves interest in the policy hypothesis, while leaving measurement and causal interpretation unresolved.

No large expansion or further causal fit is justified before independent game logs/video or an authoritative scoring specification resolves these discrepancies and the bank-accounting flags.
