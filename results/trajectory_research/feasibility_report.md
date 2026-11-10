# Trajectory research: feasibility

## Data scope, availability and actual opportunities

The actual SQLite schema was re-inspected ([schema](schema_inspected.json)). All requested position, zone, velocity, acceleration, movement, release, spin, type and identifier fields exist. The join key is `(game_pk, at_bat_number, pitch_number)`. No table stores pre-pitch inventories: both are reconstructed chronologically with retained successes and losses debited after each challenged pitch, whether initiated on offense or defense.

Only **603 training and 1,339 exploration games** were queried. The 483 reserved games' records, outcomes and inventories were not queried or read. The current accessible sample has **564,659 regulation delivered pitches**. Earlier full-season totals are not re-used as evidence for this new hypothesis, and are not recomputed across protected games.

Inventory-supported ordinary-take opportunities, before motion requirements:

| split | role | sample | opportunities | attempts | successes | failures | games | batters | pitchers | catchers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| training | Batter | all_eligible | 26,109 | 1,101 | 514 | 587 | 603 | 620 | 721 | 107 |
| training | Defense | all_eligible | 58,441 | 1,437 | 854 | 583 | 603 | 627 | 728 | 106 |
| exploration | Batter | all_eligible | 58,620 | 2,605 | 1,295 | 1,310 | 1,339 | 645 | 807 | 110 |
| exploration | Defense | all_eligible | 130,100 | 3,103 | 1,799 | 1,304 | 1,339 | 649 | 816 | 110 |

An initial called strike creates a batter opportunity if batting inventory is positive; an initial called ball creates one defensive team opportunity if fielding inventory is positive. Defense is not duplicated into separate catcher and pitcher denominators. Challenged pitches use `original_call`; final descriptions are not treated as initial judgments. Automatic calls, swings, HBP and pitchouts are excluded. Extra innings are excluded. The [official opportunity definition](https://baseballsavant.mlb.com/abs-metrics-documentation) also excludes position-player pitching and technical outages; the database cannot fully verify those per-pitch restrictions. Thus these are **inventory-supported**, not perfectly verified legally eligible opportunities. A training-speed/EP heuristic is only a sensitivity, not proof of player position.

| split | challenging_player_type | attempts | games | successes | failures |
| --- | --- | --- | --- | --- | --- |
| exploration | batter | 2,605 | 1,152 | 1,295.00 | 1,310.00 |
| exploration | catcher | 3,006 | 1,221 | 1,759.00 | 1,247.00 |
| exploration | pitcher | 97 | 95 | 40.00 | 57.00 |
| training | batter | 1,101 | 515 | 514.00 | 587.00 |
| training | catcher | 1,389 | 539 | 837.00 | 552.00 |
| training | pitcher | 48 | 44 | 17.00 | 31.00 |

Pitcher-initiated challenges are uncommon (97 exploration attempts across the full opportunity sample, versus 3,006 catcher attempts). The primary defensive model combines observed defensive attempts; a catcher-only sensitivity removes pitcher-attempt rows, with its changed target acknowledged. No separate high-dimensional pitcher-challenger model is justified.

## Measurement missingness and validity

| column | rows | missing | valid |
| --- | --- | --- | --- |
| plate_x | 273,270 | 115 | 273,155 |
| plate_z | 273,270 | 115 | 273,155 |
| sz_top | 273,270 | 115 | 273,155 |
| sz_bot | 273,270 | 115 | 273,155 |
| vx0 | 273,270 | 152 | 273,118 |
| vy0 | 273,270 | 152 | 273,118 |
| vz0 | 273,270 | 152 | 273,118 |
| ax | 273,270 | 152 | 273,118 |
| ay | 273,270 | 152 | 273,118 |
| az | 273,270 | 152 | 273,118 |
| pfx_x | 273,270 | 152 | 273,118 |
| pfx_z | 273,270 | 152 | 273,118 |
| release_speed | 273,270 | 154 | 273,116 |
| release_spin_rate | 273,270 | 569 | 272,701 |
| release_pos_x | 273,270 | 152 | 273,118 |
| release_pos_y | 273,270 | 152 | 273,118 |
| release_pos_z | 273,270 | 152 | 273,118 |
| pitch_type | 273,270 | 115 | 273,155 |
| p_throws | 273,270 | 0 | 273,270 |
| stand | 273,270 | 0 | 273,270 |

| split | role | sample | opportunities | attempts |
| --- | --- | --- | --- | --- |
| training | Batter | complete_motion | 26,105 | 1,101 |
| training | Batter | valid_motion | 26,102 | 1,101 |
| training | Defense | complete_motion | 58,433 | 1,437 |
| training | Defense | valid_motion | 58,424 | 1,437 |
| exploration | Batter | complete_motion | 58,578 | 2,604 |
| exploration | Batter | valid_motion | 58,578 | 2,604 |
| exploration | Defense | complete_motion | 130,002 | 3,103 |
| exploration | Defense | valid_motion | 130,002 | 3,103 |

There are 273,118 complete-motion eligible takes and 273,106 passing the physical validity checks. Missing original/final calls, challenge results, challenger role/team/ID and challenge keys are zero within the 8,414 queried challenge records, including extras. The [full missingness table](field_missingness.csv) specifies its scope. Two catcher-ID discrepancies are flagged and excluded from primary samples. No raw data were changed.

## Reconstructed trajectory and ABS geometry

With t=0 at y=50 ft, solve

`y(t) = 50 + vy0*t + ay*t^2/2 = 17/24 ft`.

Choose the physical near root. At that time `v_plate = v0 + a*t`. Release coordinates are at `release_pos_y`, so solve backward to that plane and infer `x50 = release_pos_x - vx0*t_release - ax*t_release^2/2` (and analogously z50). Propagate from x50/z50 to the midpoint and compare with recorded plate_x/plate_z. No endpoint anchoring is used to make this check succeed. An endpoint-anchored path can subsequently be drawn from the recorded crossing point and estimated velocities.

The rectangle is expanded by a modeled 1.45-inch baseball radius using Euclidean, rounded-corner geometry. Signed distance is negative inside the ball-center decision region. The nearest boundary point is `B = P - d*n`, with unit outward normal n. For an exterior rounded corner, n is radial; inside the rectangle it is the nearest outward face normal. Inside-face ties within 0.25 inch and corners are excluded from the primary analysis; corners enter a sensitivity.

**Primary approach:** `A = 12*(nx*vx_plate + nz*vz_plate)/(-vy_plate)`, in inches outward per foot of forward travel. Positive means the instantaneous transverse direction points outward relative to the local boundary; negative means inward. It is a direction ratio, not speed, curvature, total movement or a perception measurement. HAA/VAA are `atan2(vx or vz, -vy)` in degrees. A secondary fixed-normal curvature is `12*(a_normal/vy^2 - v_normal*ay/vy^3)` and late directional change is A(plate) minus A(10 ft earlier). Reported pfx_x/pfx_z are separate full-flight movement measures, never substituted for final-feet motion.


Coordinates follow [Statcast's 2026 definitions](https://baseballsavant.mlb.com/csv-docs); the constant-acceleration conventions are documented in [Nathan's movement analysis](https://baseball.physics.illinois.edu/Movement.pdf). Velocities are evaluated from their y=50-ft reference, not mistakenly attached to the release plane. The training midpoint prediction discrepancy is median **0.048 inch**, 99th percentile **0.080 inch**, on 175,074 pitches. Front/back alternatives show about one-inch median discrepancies. Primary quality requires discrepancy ≤0.25 inch, finite motion, negative plate vy, and physical flight time. This verifies **internal coefficient/coordinate consistency**, not true optical tracking precision or exact instantaneous acceleration. Fitted constant acceleration is an average model, and source tracking uncertainty remains.

Modeled ABS geometry agrees with **2,536/2,538** official training challenged rulings. Radius endpoints reduce that agreement to about 99.4%. Unchallenged ABS classifications are estimates, never official rulings. The [geometry uncertainty table](geometry_uncertainty.csv) records radius-induced classification changes and counts within 0.25/0.5-inch tracking buffers. Final midpoint classification is distinct from whether the center is inside the unexpanded rectangle.

![Reconstruction check](../../figures/trajectory_research/figure_06_reconstruction_check.png)

## Trajectory overlap before modeling

The primary region reuses the frozen training human-call uncertainty band (20–80%), not a band selected for this effect. Shared cells require similar side, signed distance (one-inch bins), tangential location (0.3 ft or 0.15 zone-height bins) and handedness. Require 15 opportunities/5 games in training, 30/5 in exploration, and training approach IQR ≥0.1 in/ft. Outcome labels do not define support. These are coarse overlap cells, not exact location matches; continuous splines subsequently adjust within them.

| split | role | opportunities | attempts | games | cells | median_local_approach_iqr |
| --- | --- | --- | --- | --- | --- | --- |
| exploration | Batter | 8,462 | 856 | 1,333 | 126 | 0.33 |
| exploration | Defense | 7,051 | 1,049 | 1,326 | 118 | 0.34 |
| training | Batter | 3,826 | 371 | 600 | 126 | 0.33 |
| training | Defense | 3,303 | 527 | 599 | 118 | 0.34 |

For the probability contrast, require additional same-pitch-type support (10 training opportunities/3 games, 15 exploration/3, and approach IQR ≥0.05 in/ft):

| split | role | opportunities | attempts | games | median_type_iqr |
| --- | --- | --- | --- | --- | --- |
| exploration | Batter | 1,956 | 213 | 1,011 | 0.15 |
| exploration | Defense | 1,772 | 276 | 970 | 0.15 |
| training | Batter | 989 | 98 | 472 | 0.15 |
| training | Defense | 899 | 140 | 452 | 0.15 |

The literal inward-versus-outward comparison is not available at every face: most pitches descend, so bottom and top have largely opposite signs for geometrical reasons. The tested contrast is **more versus less outward approach at similar locations**, using observed within-type quartiles. Side/location adjustment and training-only residualization prevent comparing a top-edge inward pitch with a bottom-edge outward pitch as though location were held fixed. [Direction-sign support](local_direction_sign_support.csv) makes this limitation inspectable.

![Sample availability](../../figures/trajectory_research/figure_01_sample_availability.png)

## Scientific feasibility conclusion

The kinematic measurement is sufficiently internally consistent, opportunities are observed, and there is within-location and within-type variation. The question is **testable as an observational prediction/association question** on a restricted supported population. Measurement validity does not identify a perceptual illusion. Strategic conservation, initial-call selection, catcher receiving, unrecorded umpire identity, rare-player pooling and unverified legality remain limitations. Official success/failure on challenged pitches is almost determined by final geometry, so a separate claim that trajectory causes ABS review success is not an informative branch. The executed secondary summaries quantify that near-determinism instead of forcing such a model.
