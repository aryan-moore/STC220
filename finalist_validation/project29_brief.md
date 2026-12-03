# Project 29: pitch-family transitions and challenge requests

**Decision: pursue this as a narrowly framed STC220 paper about bounded average associations.** It supplies the strongest combination of a distinct, feasible question and precision that answers more than a non-significant test. It does not establish that sequencing, deception or perception is irrelevant, and it does not rule out meaningful differences for every specific transition.

## Precise question and construction

Among eligible adverse called pitches, does a change from the previous delivered pitch's family predict the current request, conditional on players, current/previous pitch physics and baseball context? Consecutive pitches must share game,PA,pitcher and batter and have increasing pitch number/event order. First deliveries, unknown families and Other families are excluded. Swinging/foul pitches can be the preceding delivery; using the last called pitch instead would misstate the sequence.

Fastball,breaking and offspeed are the frozen families. The main exposure is any family change versus repetition. The two secondary contrasts are entering fastball from a nonfastball versus repeating fastball, and entering breaking/offspeed from fastball versus repeating that same nonfastball family. They were fixed before new outcomes, not chosen from an exhaustive transition scan.

## Data and effective information

|Role|Called opportunities|Requests|Games|Batters|Pitchers|Catchers|Teams|
|---|---:|---:|---:|---:|---:|---:|---:|
|Batting|31,246|2,122|1,339|636|774|110|30|
|Defense|93,900|2,313|1,339|643|783|110|30|

There are 14,600 batting and 51,914 defensive switch opportunities. Game-information concentration corresponds to about 1,167/1,268 effective games; batter information354/381,pitcher information370/399,catcher information72/71 andteam information29/30. These are not iid sample sizes. All participants recur; inference uses cluster dependence and df 29. The smaller33/125-row reduction relative to the old pilot follows the explicit three-family definition.

## Model and robustness

Separate role LPMs absorb hitter,pitcher and receiver identities. Controls include current type, prior family, current/prior speed and horizontal/vertical movement, location and boundary distance, hands,count,inning,score,base/out state,both inventories,workload and park/month/team. Current and prior speed/movement span their differences algebraically; no extra feature search is needed. This is a conditional comparison, not a total effect of strategically changing pitches.

| Comparison                      |     N | Effect_95CI           |
|:--------------------------------|------:|:----------------------|
| Batting: primary                | 31246 | +0.02 pp [-0.60,+0.64] |
| Defense: primary                | 93900 | +0.13 pp [-0.07,+0.33] |
| Batting: exclude±0.5 in          | 28343 | -0.19 pp [-0.81,+0.43] |
| Defense: exclude±0.5 in          | 90792 | +0.09 pp [-0.10,+0.27] |
| Batting: pitcher-game effects   | 31246 | +0.02 pp [-0.76,+0.81] |
| Defense: pitcher-game effects   | 93900 | +0.06 pp [-0.16,+0.28] |
| Batting: without speed/movement | 31246 | +0.05 pp [-0.58,+0.67] |
| Defense: without speed/movement | 93900 | +0.12 pp [-0.08,+0.32] |
| Batting: exact context overlap  | 29129 | -0.04 pp [-0.65,+0.56] |
| Defense: exact context overlap  | 92485 | -0.06 pp [-0.31,+0.19] |

The main contrasts are +0.02 pp [-0.60,+0.64] batting and +0.13 pp [-0.07,+0.33] defense. Removing the physics controls, excluding ambiguous boundary calls, absorbing pitcher-game context, and matching common count/current-family/hand/phase/inventory cells leave the overall associations bounded. The overlap comparison retains29,129/31,246 batting and 92,485/93,900 defensive opportunities. Different support and weights mean it is a robustness target, not an identical estimand.

## Equivalence and baseball importance

The prior decision report proposed±1 pp batting and±0.5 pp defense **before this validation**. They are approximately a fifth of the prior overall role-specific request rates. One extra request per100 batting or 200 defensive adverse calls is a substantial change; across this sample's opportunity density the bounds correspond to about 19 and 28 requests per162 team-games. This is a scale illustration, not a causal season forecast or added wins.

TOST uses clustered t tests with alpha.05 and the corresponding90% interval. Primary90% intervals are batting[−0.50,+0.54]pp and defense[−0.04,+0.30]pp. TOST p=.00160 and.000383 respectively; both pass the prior proposed bounds. Every listed overall robustness specification also passes those bounds. This establishes working-model equivalence at the declared coarse scale, not exact zero.

The stricter±0.5 pp batting test **fails**(p=.063; the overlap version also fails). The data therefore cannot dismiss roughly ten-request-per-season batting-scale differences, depending on opportunity mix. Defense does meet±0.5 pp. Choosing the wider batting margin after seeing these results would be unacceptable; its earlier provenance and the stricter failure are both disclosed.

![Effects and equivalence bounds](figures/03_sequence_equivalence.png)

## Specific transitions and limits on the null

| Comparison                    |     N | Effect_95CI           |
|:------------------------------|------:|:----------------------|
| Batting: entering fastball    | 20006 | +0.02 pp [-1.68,+1.72] |
| Batting: entering nonfastball |  9723 | +2.19 pp [-0.36,+4.75] |
| Defense: entering fastball    | 46200 | +0.37 pp [-0.26,+1.01] |
| Defense: entering nonfastball | 40486 | -0.12 pp [-0.67,+0.43] |

These intervals are wider. In particular, the batting nonfastball-entry interval allows an association as large as+4.75 pp. The pooled average can be small while particular transitions differ. No transition-specific equivalence or universal no-effect claim is supported.

The first restricted transition fits were unidentified because prior-family dummies exactly encoded switch status. Those diagnostics remain in the results. The repaired comparisons remove that redundant main-effect control only in the two predeclared restricted contrasts; they retain current type, prior physics and all other controls. This is an estimand/identification repair, not selection of a more significant model. None of the four repaired contrasts survives multiplicity as a discovered effect.

Other limits: family labels are coarse; no tunneling, perceived surprise or eye tracking is measured; pitch choice is endogenous; and restricting to called pitches can select a different subset after different sequences. Even the less-conditioned sensitivity still conditions on current type/location and eligibility. Thus this study does not estimate sequencing effects on swings, umpire calls, all pitches, or private perception. A linear conditional coefficient is a working association, not a randomized average treatment effect or a calibrated individual decision rule.

## Original contribution, paper scope and useful extra data

Pitch sequencing/visual-deception research already exists, as do ABS models using current pitch characteristics. The narrower contribution is an opportunity-based, participant-controlled test of whether a coarse prior-current family transition has an appreciable **average association with requesting a review**, with explicit equivalence and limits on transition-specific claims. No exact duplicate was located in the inspected primary sources; priority remains unverified. This is a modest original extension suitable for STC220, not proof of a new universal principle.

A coherent paper would have this question, one primary request estimand per role, the prespecified bounds, a short sensitivity table and the two planned transition contrasts. Do not broaden it into optimal pitch selection, success prediction, a pitch-mixing intervention or an expanded search for a positive sequence effect.

Independent seasons with the same legal-opportunity definitions would improve precision and external replication. More batting calls and requests would help resolve±0.5 pp and individual directions. Validated tunnel/surprise measures could support a **different** future question, not silently replace this exposure. Official availability flags and umpire identity would improve adjustment. See [literature comparison](literature_comparison.md) and[methods](methods.md).
