# Explaining raw and adjusted comparisons

**The discrepancies have a defensible reweighting explanation. They are changes in the covariate distribution represented by an observational comparison, not evidence that adjustment recovered a league-wide or causal truth.** The raw batting request contrast is +1.48 per 1,000 with CI [-2.67, +5.64], so its positive point sign was not a precise positive association. The overlap contrast is -15.87 [-20.22, -11.51]. Defensive success changes from +0.44 [-3.69, +4.58] to +9.41 [+5.37, +13.46] percentage points; defensive correction yield changes from -3.10 [-4.72, -1.47] to -5.41 [-6.78, -4.04] per 1,000.

## Why the batting request sign changes

The one-challenge bank occurs much later in games: 50.1% of its raw batting opportunities occur in innings 7-9, versus 20.6% with two remaining. Request frequency is generally higher late in the observed data. The overlap weighting moves both banks to approximately 40.5% late-inning opportunities. It therefore downweights the late-heavy composition of bank one and upweights late opportunities with two remaining. Within the weighted comparable innings, the one-bank request rate is generally lower. Other covariates also change within innings, so inning alone is not a complete explanation.

The exact raw-to-overlap movement is -17.35 requests per 1,000. A symmetric decomposition by inning assigns -11.69 to changes in inning shares and -5.66 to changes in the within-inning weighted means. The former is approximately 67.4% of the net movement under this partition. This percentage is a descriptive decomposition, not a uniquely identified causal contribution. A partition by count or geometry produces a different allocation, with other covariate changes residing within its groups.

## Why adjusted defensive success differs by 9.41 points

Bank-one selected success changes only from 58.31% raw to 58.82% weighted. Bank-two success changes from 57.87% to 49.41%. The larger adjusted difference therefore mostly reflects a change in the represented bank-two requests, rather than evidence that one-bank players became much more accurate.

Among actual defensive requests, the fraction on the reconstructed overturn-favoring side changes from 58.45% to 58.95% for one remaining, and from 57.87% to 49.41% for two. Geometry almost determines the observed reviewed ruling, so this selected-request composition accounts arithmetically for nearly all of the raw-to-adjusted success movement when partitioned by geometry side: +8.971 points of the +8.974-point movement, with a +0.0025-point within-side term. This concerns **actual reviewed outcomes**. It does not establish the official verdict for every unreviewed pitch or measure private player confidence.

Crucially, this does not mean adding geometry predictors to the propensity caused the success gap. The existing context-only fitted overlap result is +10.89 points, versus +9.41 for the rich specification. Context reweighting also changes the geometry mix among selected requests. Statistical selection and correlated covariates prevent interpreting the separate marginal partitions as independent feature contributions.

## What the exact decomposition does

For each bank and each partition, weighted minus raw mean is the sum of (weighted group share minus raw share) times the average of the two group means, and (weighted group mean minus raw group mean) times the average group share. Subtract bank-two movement from bank-one movement. Request and correction outcomes use opportunities. Selected success uses actual requests. The identity is verified to floating-point precision.

All fitted coefficients, feature definitions and original weights remain fixed. The within-group term includes reweighting on other features, joint distributions and interactions; it is not an estimated coefficient effect. Each partition is a separate view, and components across partitions **must not be added**. No new model is fitted and no unique or causal attribution is claimed.

| role    | outcome   | partition       |   change |   composition |   within |
|:--------|:----------|:----------------|---------:|--------------:|---------:|
| Batter  | request   | inning          |  -17.347 |       -11.691 |   -5.656 |
| Batter  | request   | count_stand     |  -17.347 |        -1.109 |  -16.239 |
| Batter  | request   | margin_bin      |  -17.347 |        -1.328 |  -16.019 |
| Batter  | request   | geometry_side   |  -17.347 |        -0.716 |  -16.631 |
| Batter  | request   | score_band      |  -17.347 |        -0.740 |  -16.608 |
| Batter  | request   | pitch_type      |  -17.347 |        -0.032 |  -17.316 |
| Batter  | request   | team            |  -17.347 |        -0.520 |  -16.827 |
| Batter  | request   | other_inventory |  -17.347 |        -2.765 |  -14.582 |
| Batter  | request   | outs            |  -17.347 |        -0.150 |  -17.198 |
| Batter  | request   | bases           |  -17.347 |        -0.361 |  -16.986 |
| Defense | yield     | inning          |   -2.314 |        -1.127 |   -1.187 |
| Defense | yield     | count_stand     |   -2.314 |        -0.051 |   -2.263 |
| Defense | yield     | margin_bin      |   -2.314 |         0.957 |   -3.271 |
| Defense | yield     | geometry_side   |   -2.314 |         0.732 |   -3.046 |
| Defense | yield     | score_band      |   -2.314 |         0.046 |   -2.360 |
| Defense | yield     | pitch_type      |   -2.314 |        -0.010 |   -2.304 |
| Defense | yield     | team            |   -2.314 |        -0.236 |   -2.078 |
| Defense | yield     | other_inventory |   -2.314 |        -0.322 |   -1.992 |
| Defense | yield     | outs            |   -2.314 |        -0.020 |   -2.294 |
| Defense | yield     | bases           |   -2.314 |        -0.133 |   -2.181 |
| Defense | success   | inning          |    8.974 |         4.664 |    4.310 |
| Defense | success   | count_stand     |    8.974 |         0.482 |    8.492 |
| Defense | success   | margin_bin      |    8.974 |         8.978 |   -0.004 |
| Defense | success   | geometry_side   |    8.974 |         8.971 |    0.003 |
| Defense | success   | score_band      |    8.974 |         0.199 |    8.775 |
| Defense | success   | pitch_type      |    8.974 |         0.013 |    8.961 |
| Defense | success   | team            |    8.974 |         0.669 |    8.305 |
| Defense | success   | other_inventory |    8.974 |         0.721 |    8.253 |
| Defense | success   | outs            |    8.974 |         0.166 |    8.808 |
| Defense | success   | bases           |    8.974 |         0.218 |    8.756 |

Full raw/weighted group distributions are in `results/raw_weighted_covariates.csv`, including count/stance, inning, margin, geometry side, score, pitch type, team, opposite bank, outs and bases. Full-design balance is recovered from the original artifacts and tested for the restricted targets. Figure 3 compares raw/adjusted contrasts; Figure 4 shows the two most understandable composition examples.

## Answer to a professor

“One remaining is much more common late in games. Raw comparisons mix bank state with game stage. Reweighting makes the represented game situations more similar and changes the request mix. That explains much of the batting reversal. For defensive success, the weighted two-bank requests contain fewer pitches on the reconstructed overturn-favoring side. We are describing a different weighted comparison, not discovering that one-bank players suddenly became better judges.”
