# Project 46: same initiating player as catcher and batter

**Decision: stop. No additional outcome models were fitted.** The precision gate fails, and within-player effects cannot identify a pure change-of-viewpoint effect when role also determines original call direction and pitch selection.

## Gate applied before further modeling

Actual initiating IDs and official role labels, joined by game/PA/pitch, identify73 players with at least one batter request and one catcher request in exploration. The earlier reported estimate is reused rather than refitted.

|Quantity|Batting role|Receiving/catcher role|
|---|---:|---:|
|Inventory-supported eligible opportunities|6,638|108,573|
|Actual own initiated requests|293|2,548|
|Official wins|143|1,479|
|Median own requests per paired player|2|35|

Only 23 players have at least5 own requests in each role. There are 1,159 games among the paired selected requests and 73 paired individual units, not2,841 independent trials. Opportunity counts are a legal-availability proxy, not authenticated exclusions for every outage. Selecting players with requests in both roles also selects on realized behavior.

The most optimistic independent-binomial calculation has an80%-power detectable difference of 8.64 pp, but assumes iid trials and ignores adjustment. The existing adjusted model's detectable difference is **12.76 pp**, above the 10 pp target. Its selected-success difference is **+5.59 pp [−3.45,+14.64]**, leaving both no role difference and a substantial advantage compatible with the data. The optimistic calculation is not a reason to disregard the more realistic precision problem.

![Paired sample support](figures/04_paired_role_support.png)

## Pitcher initiation and attribution

There are 70 pitcher-initiated defensive requests while these paired catchers were receiving. They are counted as receiving-team activity in an exposure audit but **not** as the catcher's own initiating decisions. Receiver-ID versus actual initiating-catcher ID mismatches are zero for the paired requests. The catcher opportunity denominator can be used for a team-action rate, but cannot turn every defensive request into individual catcher behavior.

## What within-player comparison adds—and cannot add

Paired comparison removes stable differences among people from the broad role gap and can describe selected success for the same individual. It does not make a called ball on defense comparable to a called strike on offense. The umpire's selection, location/error direction, pitcher familiarity, game stakes, confidence and information change with role. Both the sign and availability of a favorable correction differ.

Matching absolute distance or controlling count is insufficient to isolate visual expertise. Conditioning on signed correctness would nearly encode the ABS rule itself, leaving a different residual outcome. A complicated hierarchical model cannot create the missing role-overlap or independent trials. No new shrinkage/interaction model was fitted to manufacture a result.

The published broad catcher advantage has direct prior art. An additional primary source also explicitly discusses catchers challenging from the batter's box([Branton,April2026](https://www.dugoutedge.com/articles/abs-challenge-analysis-2026)). A formal paired fixed-effects analysis is a refinement, not a new premise. That reduces the potential originality reward for overcoming this sample limitation.

## Additional data and paper viability

Substantially more own batting reviews from paired catchers, preferably independent seasons, would help precision. Under an unrealistic constant-information scaling, moving12.8 pp detectable precision to10 pp requires about 63% more information; resolving5 pp requires about 6.5times the present information. Repeated seasons do not guarantee that scaling. Actual initiator labels and complete opportunity context must remain consistent.

A controlled viewing/decision experiment or carefully designed common-stimulus study would be required to isolate a viewpoint mechanism. With current data, this is a short descriptive appendix or caution about sample size and attribution, not the main final paper. Full per-player counts and the stop decision are saved in `results/project46_player_role_support.csv` and `results/project46_gate.json`.
