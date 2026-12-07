# Matching sensitivity audit

**The qualitative event-retention result survives all nine predefined rules in both roles. Its exact size and the restricted correction contrast depend on the specification.** This is sensitivity within already explored observations, not nine independent replications.

The protocol was frozen before computing alternative-mask outcomes; its hash is in `logs/input_manifest.json`. Fine-grid minimum counts of 3, 5 and 10, medium margin bins at those counts, inning bands, pooled score, and combined wider bins/inning bands were all reported. Every rule retains exact count/stance and at least three distinct games in each bank. F5 is the original primary reference. See `protocol.md` for complete cutpoints and rationale.

Across defensive rules, opportunity retention is **82.1-96.7%**, versus **1.8-46.8%** of corrections. Every rule retains most opportunities and excludes most corrections. The coarsest IM5 rule nevertheless retains 842 corrections rather than the original 198: saying matching always removes approximately 90% of corrections would be false. The restricted contrasts range from **-2.75 to +0.02 per 1,000**, compared with original full overlap -5.41. Every magnitude is smaller than the full contrast, but a claim that restricted contrasts are always approximately zero is unsupported.

The paired increase ranges from **2.66 to 5.43 per 1,000**. Every defensive paired working 95% interval is above zero; the smallest lower endpoint is 1.63. These are pointwise conditional intervals, not a simultaneous band or a post-selection confirmation guarantee. The prerecording covers only this audit, after earlier exploration.

The weighting function is the saved bank-propensity fit, not an outcome regression. Original coefficients, feature basis, ridge penalty and observed outcomes are unchanged. Original overlap weights are restricted and renormalized within bank. Fit-aware influence calculations include original fitted-coefficient and empirical target variation, with paired covariance, the original cluster candidates and t(29). Mask selection, preprocessing, shrinkage bias and historical research selection remain outside coverage. There is no new propensity/outcome fit and no paired bootstrap. F5 reproduces the prior point estimates, influences and SEs numerically.

## Batting

| rule   | Opportunities   | Corrections       | Restricted contrast [95% CI]   | Paired change [95% CI]   |
|:-------|:----------------|:------------------|:-------------------------------|:-------------------------|
| F5     | 41,612 (71.1%)  | 178/1,294 (13.8%) | -1.08 [-2.74, +0.57]           | +5.02 [+2.24, +7.80]     |
| F3     | 47,093 (80.5%)  | 297/1,294 (23.0%) | -0.31 [-2.23, +1.62]           | +5.80 [+3.20, +8.39]     |
| F10    | 33,848 (57.9%)  | 56/1,294 (4.3%)   | -0.20 [-1.42, +1.02]           | +5.90 [+3.07, +8.74]     |
| M3     | 48,786 (83.4%)  | 376/1,294 (29.1%) | -0.40 [-2.44, +1.63]           | +5.70 [+3.22, +8.18]     |
| M5     | 43,176 (73.8%)  | 252/1,294 (19.5%) | -1.31 [-3.18, +0.56]           | +4.79 [+2.08, +7.50]     |
| M10    | 35,571 (60.8%)  | 102/1,294 (7.9%)  | -1.45 [-3.10, +0.21]           | +4.66 [+1.89, +7.43]     |
| I5     | 51,768 (88.5%)  | 480/1,294 (37.1%) | -0.93 [-3.10, +1.24]           | +5.18 [+2.82, +7.53]     |
| S5     | 48,681 (83.2%)  | 398/1,294 (30.8%) | -1.17 [-3.21, +0.86]           | +4.93 [+2.53, +7.34]     |
| IM5    | 53,484 (91.4%)  | 586/1,294 (45.3%) | -2.02 [-4.31, +0.27]           | +4.08 [+1.95, +6.22]     |
## Defense

| rule   | Opportunities   | Corrections       | Restricted contrast [95% CI]   | Paired change [95% CI]   |
|:-------|:----------------|:------------------|:-------------------------------|:-------------------------|
| F5     | 114,908 (88.5%) | 198/1,799 (11.0%) | -0.44 [-1.07, +0.19]           | +4.97 [+3.66, +6.28]     |
| F3     | 119,260 (91.9%) | 412/1,799 (22.9%) | -1.39 [-2.29, -0.48]           | +4.02 [+2.83, +5.22]     |
| F10    | 106,529 (82.1%) | 33/1,799 (1.8%)   | +0.02 [-0.28, +0.31]           | +5.43 [+4.02, +6.84]     |
| M3     | 121,207 (93.4%) | 577/1,799 (32.1%) | -1.90 [-3.03, -0.76]           | +3.51 [+2.23, +4.80]     |
| M5     | 117,017 (90.2%) | 329/1,799 (18.3%) | -0.93 [-1.76, -0.10]           | +4.48 [+3.19, +5.77]     |
| M10    | 107,835 (83.1%) | 117/1,799 (6.5%)  | -0.35 [-0.83, +0.13]           | +5.06 [+3.76, +6.36]     |
| I5     | 123,467 (95.1%) | 635/1,799 (35.3%) | -1.92 [-3.01, -0.84]           | +3.49 [+2.35, +4.62]     |
| S5     | 121,000 (93.2%) | 464/1,799 (25.8%) | -1.48 [-2.58, -0.39]           | +3.93 [+2.60, +5.25]     |
| IM5    | 125,544 (96.7%) | 842/1,799 (46.8%) | -2.75 [-4.00, -1.50]           | +2.66 [+1.63, +3.68]     |

## Event rates and balance

Rates below are raw observed corrections per 1,000 opportunities in the retained or excluded sample. Their ratio is a descriptive cohort contrast, not a causal risk ratio. In every rule, excluded opportunities have a much higher observed correction rate. Ratio intervals use joint raw-rate influences, the same cluster candidates and t(29), transformed on the log scale. Full rate-level intervals are in `results/retained_excluded_rate_intervals.csv`. All are working intervals conditional on the support mask, not intervals incorporating its adaptive selection. Full feature balance uses the original full-role pooled within-bank SD, fixed across rules. Maximum absolute SMD for defensive same-fit targets is 0.015-0.018; batting is 0.028-0.042. These diagnostics concern measured feature balance, not legal eligibility or causal identification.

| role    | rule   |   retained_rate |   excluded_rate |   retained_excluded_rate_ratio |   max_abs_smd | Ratio [95% CI]          |
|:--------|:-------|----------------:|----------------:|-------------------------------:|--------------:|:------------------------|
| Batter  | F5     |           4.278 |          66.071 |                          0.065 |         0.034 | 0.0647 [0.0532, 0.0788] |
| Batter  | F3     |           6.307 |          87.379 |                          0.072 |         0.031 | 0.0722 [0.0620, 0.0840] |
| Batter  | F10    |           1.654 |          50.213 |                          0.033 |         0.042 | 0.0329 [0.0239, 0.0455] |
| Batter  | M3     |           7.707 |          94.474 |                          0.082 |         0.030 | 0.0816 [0.0707, 0.0942] |
| Batter  | M5     |           5.837 |          67.985 |                          0.086 |         0.033 | 0.0859 [0.0723, 0.1019] |
| Batter  | M10    |           2.868 |          51.980 |                          0.055 |         0.040 | 0.0552 [0.0433, 0.0703] |
| Batter  | I5     |           9.272 |         120.861 |                          0.077 |         0.029 | 0.0767 [0.0677, 0.0869] |
| Batter  | S5     |           8.176 |          91.224 |                          0.090 |         0.029 | 0.0896 [0.0784, 0.1024] |
| Batter  | IM5    |          10.957 |         141.064 |                          0.078 |         0.028 | 0.0777 [0.0686, 0.0879] |
| Defense | F5     |           1.723 |         107.609 |                          0.016 |         0.015 | 0.0160 [0.0135, 0.0189] |
| Defense | F3     |           3.455 |         131.769 |                          0.026 |         0.018 | 0.0262 [0.0233, 0.0295] |
| Defense | F10    |           0.310 |          75.934 |                          0.004 |         0.016 | 0.0041 [0.0028, 0.0059] |
| Defense | M3     |           4.760 |         142.441 |                          0.033 |         0.017 | 0.0334 [0.0299, 0.0374] |
| Defense | M5     |           2.812 |         115.123 |                          0.024 |         0.017 | 0.0244 [0.0213, 0.0280] |
| Defense | M10    |           1.085 |          76.625 |                          0.014 |         0.017 | 0.0142 [0.0115, 0.0174] |
| Defense | I5     |           5.143 |         184.206 |                          0.028 |         0.016 | 0.0279 [0.0251, 0.0311] |
| Defense | S5     |           3.835 |         151.946 |                          0.025 |         0.016 | 0.0252 [0.0222, 0.0287] |
| Defense | IM5    |           6.707 |         225.601 |                          0.030 |         0.016 | 0.0297 [0.0271, 0.0326] |

Bank-specific row ESS, correction-weight ESS, observed correction counts, retained weight mass and maximum normalized weights are in `results/effective_sample_sizes.csv`:

| role    | rule   |   bank |     n |       ess |   corrections |   correction_weight_ess |
|:--------|:-------|-------:|------:|----------:|--------------:|------------------------:|
| Batter  | F5     |      1 | 12711 | 11010.655 |            61 |                  51.356 |
| Batter  | F5     |      2 | 28901 | 17129.439 |           117 |                  82.289 |
| Batter  | F3     |      1 | 14117 | 12220.473 |           110 |                  93.825 |
| Batter  | F3     |      2 | 32976 | 19125.319 |           187 |                 126.561 |
| Batter  | F10    |      1 | 10286 |  8911.015 |            24 |                  21.132 |
| Batter  | F10    |      2 | 23562 | 13953.482 |            32 |                  23.888 |
| Batter  | M3     |      1 | 14580 | 12620.627 |           134 |                 114.816 |
| Batter  | M3     |      2 | 34206 | 19805.844 |           242 |                 160.613 |
| Batter  | M5     |      1 | 13243 | 11474.897 |            85 |                  72.642 |
| Batter  | M5     |      2 | 29933 | 17797.289 |           167 |                 117.434 |
| Batter  | M10    |      1 | 10887 |  9429.893 |            34 |                  29.597 |
| Batter  | M10    |      2 | 24684 | 14707.676 |            68 |                  51.895 |
| Batter  | I5     |      1 | 15044 | 12996.166 |           169 |                 143.197 |
| Batter  | I5     |      2 | 36724 | 20671.406 |           311 |                 198.628 |
| Batter  | S5     |      1 | 14914 | 12900.765 |           145 |                 124.256 |
| Batter  | S5     |      2 | 33767 | 20207.487 |           253 |                 180.946 |
| Batter  | IM5    |      1 | 15512 | 13397.554 |           195 |                 165.925 |
| Batter  | IM5    |      2 | 37972 | 21391.042 |           391 |                 252.391 |
| Defense | F5     |      1 | 33973 | 29247.293 |            55 |                  50.207 |
| Defense | F5     |      2 | 80935 | 47192.522 |           143 |                  99.627 |
| Defense | F3     |      1 | 35116 | 30226.151 |           115 |                  98.295 |
| Defense | F3     |      2 | 84144 | 48840.138 |           297 |                 203.793 |
| Defense | F10    |      1 | 31757 | 27357.705 |            12 |                  10.974 |
| Defense | F10    |      2 | 74772 | 43880.857 |            21 |                  15.586 |
| Defense | M3     |      1 | 35665 | 30692.435 |           155 |                 132.514 |
| Defense | M3     |      2 | 85542 | 49660.135 |           422 |                 282.795 |
| Defense | M5     |      1 | 34569 | 29765.499 |            89 |                  78.361 |
| Defense | M5     |      2 | 82448 | 48027.273 |           240 |                 159.575 |
| Defense | M10    |      1 | 32164 | 27711.536 |            33 |                  29.943 |
| Defense | M10    |      2 | 75671 | 44475.016 |            84 |                  59.884 |
| Defense | I5     |      1 | 35881 | 30855.239 |           173 |                 145.740 |
| Defense | I5     |      2 | 87586 | 50156.143 |           462 |                 295.704 |
| Defense | S5     |      1 | 35677 | 30696.387 |           141 |                 119.786 |
| Defense | S5     |      2 | 85323 | 49711.060 |           323 |                 227.790 |
| Defense | IM5    |      1 | 36378 | 31281.033 |           216 |                 181.036 |
| Defense | IM5    |      2 | 89166 | 50998.390 |           626 |                 390.818 |

Correction-weight ESS measures concentration of weighted observed corrections. Neither ESS is a count of independent observations. Detailed feature-level diagnostics are in `results/balance.csv`. Figure 1 displays the defensive retention and contrast together. The narrow conclusion is robust within this grid: high retained-row coverage can coexist with low event coverage. The exact 11.0% correction retention and -0.44 contrast describe F5 only.
