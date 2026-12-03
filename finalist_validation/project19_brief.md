# Project 19: corner-related defensive challenge selection

**Decision: do not choose this as the final main project.** A broad conditional association survives, but the local comparison, review-score comparison and alternative corner definition estimate materially different relationships. There is no robust, identified missed-correction or actionable training conclusion.

## Question and primary geometry

The primary question is whether defensive request probability differs between rounded-corner sectors and **adjacent** straight-edge sectors at comparable measured distance and game context. The protocol was recorded before these new outcomes were examined; the earlier broad signal was already known. All results remain exploratory.

Use inches, with ball center(x,z), half plate widthw=8.5, recorded bottom b and top t, and modeled ball radiusr=1.45. Define u=|x|−w and v=max(b−z,z−t). Signed distance from the base rectangle is

`s = min(max(u,v),0) + sqrt(max(u,0)^2 + max(v,0)^2)`;

the ball-center ABS distance is `d=s−r`, with d≤0 estimated strike. The ball-center boundary is a rectangle expanded by a disk, including four quarter-circle arcs. A primary corner has **u>0 and v>0**; a straight-edge sector has only one positive offset. This is not an independently chosen rectangular corner box.

Primary comparison: adjacent straight sectors within 3 in tangentially of a base vertex; common d∈[−1.25,+3]in; exclude |d|≤0.5 in. Arc sectors cannot have d<−r, so comparing them with arbitrarily deep straight-edge strikes would violate geometric support. The local comparator also avoids treating distant mid-edge pitches as interchangeable with corners. Each hitter's own bounds are used. The diagram's zone height is illustrative.

![Primary geometric definition](figures/01_primary_geometry.png)

Alternatives were fixed in advance: all straight edges in the common domain; strict arcs with both offsets≥0.25 in; a2 in two-boundary neighborhood; quarter-inch exclusion; quadratic location controls; game effects; and exclusion of the three largest corner-exposure catchers or teams. The neighborhood definition includes some straight-edge pitches and therefore changes the estimand.

## Sample, controls and uncertainty

Primary n=11,480:4,926 arc calls/107 requests/31 official wins and 6,554 adjacent-face calls/477 requests/213 wins. There are 1,339 games,110 catchers,741 pitchers,609 batters and 30 defensive teams. Information concentration corresponds to approximately 1,009 games,67 catchers,330 pitchers,336 batters and 29 teams; these are concentration diagnostics, not newly independent observations. Team-limited reference df=29.

Models include catcher, pitcher **and batter** fixed effects, count/stance, current pitch type/speed, throwing and batting hand, inning, score, bases/outs, both inventories, workload, month/park/team, quadratic/cubic position terms, signed-distance hinges and upper/lower×horizontal quadrant. Clustered uncertainty allows game, actor, pitcher, batter and team dependence. No umpire identity is available. A corner indicator is determined by position, so its conditional coefficient depends on the spatial working model and does not identify a causal treatment.

## Absolute results and sensitivity

| Comparison                        |     N | Effect_95CI           |
|:----------------------------------|------:|:----------------------|
| Primary adjacent-face comparison  | 11480 | -0.50 pp [-2.31,+1.31] |
| All straight edges                | 23665 | -2.35 pp [-3.53,-1.17] |
| Strict curved sector              | 10897 | -0.23 pp [-2.19,+1.74] |
| Two-boundary neighborhood         | 23665 | -4.36 pp [-7.10,-1.62] |
| Quarter-inch exclusion            | 12704 | -0.50 pp [-2.28,+1.29] |
| Quadratic location terms          | 11480 | -0.51 pp [-2.33,+1.30] |
| Add game effects                  | 11480 | -0.28 pp [-2.21,+1.65] |
| Remove3 highest-exposure catchers | 10630 | -0.90 pp [-2.81,+1.01] |
| Remove3 highest-exposure teams    | 10094 | -0.86 pp [-2.78,+1.07] |
| Review-score/context overlap      |  8338 | -2.59 pp [-3.33,-1.85] |

All intervals are pointwise95%. Within-project Holm results are in the CSV. The primary is -0.50 pp [-2.31,+1.31]; it is neither a demonstrated deficit nor equivalence. A coefficient of−0.50 pp means roughly one fewer request per200 comparable calls under this working model; it is not one missed correction. The broad and local targets differ in sample, overlap and comparator; their difference cannot be attributed causally to adding any one control.

The primary official-correction contrast is +0.14 pp [-1.10,+1.38] per opportunity. The failed-request contrast is -0.64 pp [-2.00,+0.73]. Neither establishes a practically valuable intervention or an increase in recoverable runs.

![Corner sensitivity results](figures/02_corner_robustness.png)

## Similar estimated overturn probabilities

A distance-only ridge logistic score was trained on permitted **training** defensive reviews and applied to exploration. The comparison matched score decile,count,inventory,family,stance,throwing hand and phase, requiring at least5 pitches and 3 games per group per cell. It retained8,338/11,480 calls(72.6%) under harmonic overlap weights and found -2.59 pp [-3.33,-1.85].

This is important conflicting evidence, not an independent confirmation of a corner mechanism. The matched target has coarser location adjustment and no individual player effects; the primary spatial model conditions on more information. The score also comes from **selected reviews**, not an experiment on unchallenged calls. In the selected exploration reviews it has perfect ordering(AUC 1.00), reflecting how nearly deterministic the measured ABS boundary is in these records; its Brier score is0.0118. That is rule agreement, not proof it transports to unreviewed pitches or measures a player's private confidence. Conditional uncertainty in the match does not propagate calibration fitting/support uncertainty.

## Fewer requests versus missed opportunities

The primary sample contains 204 **geometrically estimated** corner errors and 782 estimated face errors. Raw request capture is31/204=15.2% versus213/782=27.2%; the descriptive, clustered intervals are saved separately. This difference mixes counts, players, location and opportunity selection. After the declared player effects and controls, the error-only model has only 12 residual degrees of freedom and is **not estimated**. We did not remove controls or add shrinkage to manufacture a useful result.

Official success exists only when a request occurred. Geometry agrees with the official outcomes on the selected primary reviews, but that does not certify all unreviewed labels or legal availability. The study cannot count known correctable mistakes, identify why a player abstained, value a coaching intervention, or estimate net game wins.

## Corners, successful requests and consistency

The four adjusted quadrant contrasts are: lower x-negative+0.80 pp [−2.70,+4.31]; lower x-positive−0.35 pp [−3.29,+2.59]; upper x-negative−1.07 pp [−4.01,+1.86]; upper x-positive−1.39 pp [−4.76,+1.98]. None isolates a clear corner-specific association. Horizontal labels use catcher coordinates; they are not claimed to represent one fixed batter-inside side across stances.

Arc sectors contain42.9% of primary opportunities,18.3% of actual requests and 12.7% of official successful requests. Different denominators and geometric-error prevalence produce different spatial distributions; a lower success share is not a performance ranking.

![Spatial distributions across different denominators](figures/05_successful_review_distribution.png)

Raw corner-minus-face differences are negative for all 30 teams and 84/110 catchers. Those are unadjusted shape/composition comparisons; they do not establish a universal adjusted player effect. Removing the three highest-exposure catchers or teams leaves primary estimates imprecise. Player and team support/intervals are reported without ranking skill.

## Contribution and additional data

Existing geometry-aware opportunity research and Savant's distinction between legal opportunities and reasonable challenges make the general premise established. The narrower potential contribution is a careful demonstration that a broad corner request deficit changes when the geometric comparator and target change. That could be a methods appendix, but present evidence does not justify a main baseball story about poor corner judgment or missed corrections.

Material improvements would be official unreviewed ABS classifications and complete legal-availability flags; many more corner errors across independent seasons; validated player information/confidence; and a spatial design with adequate overlap. More flexible models alone would not solve the missing-ground-truth or support problem. See [literature comparison](literature_comparison.md) and[methods](methods.md).
