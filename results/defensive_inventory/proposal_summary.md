# Defensive ABS inventory and hitters' willingness to take

**Research question.** Does exhausted FIELDING-team challenge inventory reduce swings on borderline pitches? The proposed mechanism is that a called ball can no longer be reversed by a defensive challenge. The primary contrast is zero versus one defensive challenge; batting inventory is separately controlled.

**Data and feasibility.** Only 1,339 frozen exploration games are used. The 483 reserved games are excluded. Borderline pitches use the previously frozen 20–80% human-call uncertainty model, without retraining. Sample sizes:

| fielding_inventory | pitches | games | hitters | pitchers |
| --- | --- | --- | --- | --- |
| 2 | 37,070 | 1,339 | 637 | 760 |
| 1 | 14,739 | 1,145 | 605 | 728 |
| 0 | 3,916 | 501 | 525 | 486 |

**Design.** Compare common inning/count/batting-inventory/location cells; then add continuous location, pitch characteristics, handedness and game situation. Report separate supported within-hitter and within-pitcher checks, with game-clustered 95% intervals. A single specificity contrast compares borderline differences with an equal-weight average of clear-inside/outside differences.

**Pilot estimate.** Expanded zero-minus-one swing difference: **-0.52 pp (95% CI -2.57, +1.52)**. Approximate 80%-power detectable magnitude: **2.92 pp**. A 2-point shift means two changed decisions per 100 borderline opportunities, not necessarily a hitting benefit. Specificity contrast: **+0.00 pp (95% CI -2.12, +2.12)**.

![Pilot evidence](../../figures/defensive_inventory/proposal_figure.png)

**Decision.** Do not adopt this directional mechanism as the main STC 220 hypothesis with the current sample. The data support an exploratory association study, but the 2-point precision target, within-player interpretation, and specificity evidence are not strong enough to make it the clearest main project. This is a project-selection decision, not evidence that the effect is zero.

**Interpretation.** Inventory is endogenous and per-pitch legal eligibility is incompletely observed. Neither an observational association nor an interval containing zero proves or disproves the mechanism. Borderline definitions and all sensitivities are saved before estimation; the confirmation set remains excluded.
