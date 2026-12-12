# Decision report

**Recommendation: retain the current STC 220 poster unchanged.** The extensions provide useful sensitivity checks and a descriptive waiting-time result. They do not establish a new substantive or causal finding that improves on the poster's existing population-selection audit. All results are exploratory; none uses the 483 protected games. No significance-based selection was performed.

## Inventory association

Question: how does the one-versus-two correction association vary with target population? Contrasts below are corrections per 1,000 opportunities; intervals are 95% working clustered intervals. Full standardization and AIPW target all observed role opportunities. Overlap and strict cells target different covariate populations, so their differences are not estimator bias estimates.

| role    | method                 |      n |   games |   estimate |   ci_low |   ci_high |
|:--------|:-----------------------|-------:|--------:|-----------:|---------:|----------:|
| Batter  | full_standardization   |  58503 |    1339 |     -6.251 |   -8.721 |    -3.780 |
| Batter  | doubly_robust_full     |  58503 |    1339 |     -6.792 |   -9.326 |    -4.259 |
| Batter  | overlap_full           |  58503 |    1339 |     -6.105 |   -8.851 |    -3.358 |
| Batter  | strict_cells           |  41612 |    1339 |     -1.107 |   -2.642 |     0.428 |
| Batter  | fixed_fit_selected     |  41612 |    1339 |     -1.082 |   -2.738 |     0.574 |
| Batter  | selected_refit_overlap |  41612 |    1339 |     -1.125 |   -2.654 |     0.404 |
| Defense | full_standardization   | 129786 |    1339 |     -5.244 |   -6.823 |    -3.665 |
| Defense | doubly_robust_full     | 129786 |    1339 |     -5.014 |   -6.811 |    -3.217 |
| Defense | overlap_full           | 129786 |    1339 |     -5.410 |   -6.785 |    -4.035 |
| Defense | strict_cells           | 114908 |    1339 |     -0.688 |   -1.243 |    -0.133 |
| Defense | fixed_fit_selected     | 114908 |    1339 |     -0.440 |   -1.072 |     0.193 |
| Defense | selected_refit_overlap | 114908 |    1339 |     -0.632 |   -1.182 |    -0.082 |

Maximum absolute SMD is 0.025 for batting and 0.016 for defense under overlap weights, versus 0.091 and 0.120 under strict cells. AIPW inverse residual weights give bank-one ESS of 4,323/16,567 for batting and 12,258/37,321 for defense, with maximum SMD 0.160 and 0.105; these are diagnostics rather than proof of adequate support. The full-target fits rely on outcome-model extrapolation; AIPW additionally exposes inverse-weight instability. Their purpose is to assess sensitivity, not to choose the most impressive estimate. The familiar overlap estimate was already in the finished poster. Ridge bias, historical exploration and incomplete decision information remain outside the intervals. `target_diagnostics.csv` reports observed bank sizes, ESS, target definitions and balance. Full standardization has no outcome-weight ESS; matching its prediction target does not create empirical support.

| role    | method             |   max_abs_smd |   columns_over_01 |   columns |
|:--------|:-------------------|--------------:|------------------:|----------:|
| Batter  | doubly_robust_full |         0.160 |                 4 |      1812 |
| Batter  | overlap_full       |         0.025 |                 0 |      1812 |
| Batter  | strict_cells       |         0.091 |                 0 |      1802 |
| Defense | doubly_robust_full |         0.105 |                 1 |      1828 |
| Defense | overlap_full       |         0.016 |                 0 |      1828 |
| Defense | strict_cells       |         0.120 |                 2 |      1826 |

| role    | method             |   bank |     n |       ess |   max_weight | note                                    |
|:--------|:-------------------|-------:|------:|----------:|-------------:|:----------------------------------------|
| Batter  | doubly_robust_full |      1 | 16567 |  4323.238 |      223.291 | inverse residual-weight diagnostic only |
| Batter  | doubly_robust_full |      2 | 41936 | 35418.941 |       14.439 | inverse residual-weight diagnostic only |
| Batter  | overlap_full       |      1 | 16567 | 14298.266 |        0.996 | outcome weights                         |
| Batter  | overlap_full       |      2 | 41936 | 23443.988 |        0.931 | outcome weights                         |
| Batter  | strict_cells       |      1 | 12711 | 12018.274 |        0.000 | outcome weights                         |
| Batter  | strict_cells       |      2 | 28901 | 21005.139 |        0.000 | outcome weights                         |
| Defense | doubly_robust_full |      1 | 37321 | 12258.153 |      161.648 | inverse residual-weight diagnostic only |
| Defense | doubly_robust_full |      2 | 92465 | 78138.006 |       19.969 | inverse residual-weight diagnostic only |
| Defense | overlap_full       |      1 | 37321 | 32082.111 |        0.994 | outcome weights                         |
| Defense | overlap_full       |      2 | 92465 | 52720.579 |        0.950 | outcome weights                         |
| Defense | strict_cells       |      1 | 33973 | 32226.763 |        0.000 | outcome weights                         |
| Defense | strict_cells       |      2 | 80935 | 58162.485 |        0.000 | outcome weights                         |

## Why matching loses corrections

The defensive denominator is **129,786 opportunities**, **3,103 requests** and **1,799 successful corrections**. Retention is **114,908/129,786=88.54%**, **797/3,103=25.68%** and **198/1,799=11.01%**, respectively. Excluded rows contain 2,306 requests and 1,601 corrections. There is no denominator mismatch or outcome-label error.

Retained defense has 6.94 requests and 1.72 corrections per 1,000, compared with 154.99 and 107.61 among excluded rows. Conditional success is 24.84% versus 69.43%. This composition shift explains how a small fraction of rows contains most successful events; it does not establish a causal selection mechanism.

Fine-cell support excludes 662 corrections in cells with no opposite-bank row and 939 in cells with fewer than five rows per bank. No further cells fail only the three-game rule. Geometry is the strongest visible concentration: retained rows cover 91.89% of the side favoring the original call but only 14.97% of the side favoring overturn. That latter side contains all observed defensive corrections. Count further concentrates support: 181/198 retained defensive corrections occur at 0–0, versus 482/1,799 originally. Inning, margin-bin, score, pitch-type and team profiles are saved. These are intersecting covariate profiles, not additive causal attributions; sparsity arises jointly across the matching dimensions. All 30 teams and all 1,339 tracked games remain represented.

The paired bridge quantifies changes while holding the fitted function fixed before refitting. Positive changes mean the one-minus-two correction contrast moves upward toward zero.

| role    | before                 | after                  |   change |    se |   ci_low |   ci_high |
|:--------|:-----------------------|:-----------------------|---------:|------:|---------:|----------:|
| Batter  | overlap_full           | fixed_fit_selected     |    5.022 | 1.359 |    2.243 |     7.802 |
| Batter  | fixed_fit_selected     | selected_refit_overlap |   -0.043 | 0.334 |   -0.725 |     0.640 |
| Batter  | selected_refit_overlap | strict_cells           |    0.018 | 0.431 |   -0.864 |     0.900 |
| Defense | overlap_full           | fixed_fit_selected     |    4.970 | 0.640 |    3.662 |     6.278 |
| Defense | fixed_fit_selected     | selected_refit_overlap |   -0.192 | 0.191 |   -0.583 |     0.198 |
| Defense | selected_refit_overlap | strict_cells           |   -0.056 | 0.172 |   -0.408 |     0.296 |

| role    |   total_change |   selection_change |   selection_share |   refit_change |   cell_change |
|:--------|---------------:|-------------------:|------------------:|---------------:|--------------:|
| Batter  |          4.998 |              5.022 |             1.005 |         -0.043 |         0.018 |
| Defense |          4.722 |              4.970 |             1.053 |         -0.192 |        -0.056 |

The share is descriptive and path-dependent. It may exceed 100% if refitting reverses part of the selection shift. The cell step also changes target weights and conditioning. Paired intervals concern changes directly; conclusions do not come from comparing whether separate intervals cross zero. The existing poster already presents the central fixed-fit selection result.

## Waiting for another challenge

Target: role-specific post-request spells at the current positive bank, using complete authorized regulation trajectories from 603 training and 1,339 exploration games. A loss in the other role, game end or regulation end terminates the spell; a success in the other role leaves it running. Zero-follow-up spells are included. These eligibility proxies require no pitch-location data. They include the already-used training split and differ from the exploration-only tracked poster sample and exclude waiting before a first request. Independent inventory replay agrees at every regulation pitch. Game endings are inferred from the final cached pitch, assuming complete timelines and captured requests; exact legal eligibility remains unverified.

| role    |   bank |   spells |   games |   opportunities |   requests |   game_end |   regulation_end |   inventory_transition |   zero_followup |   median_followup |   cif10 |   cif10_low |   cif10_high |
|:--------|-------:|---------:|--------:|----------------:|-----------:|-----------:|-----------------:|-----------------------:|----------------:|------------------:|--------:|------------:|-------------:|
| Batter  |      1 |     3246 |    1759 |           24073 |       1073 |       1563 |              157 |                    453 |             336 |             6.000 |   0.245 |       0.229 |        0.260 |
| Batter  |      2 |     2544 |    1479 |           20849 |       1132 |        742 |               53 |                    617 |             142 |             7.000 |   0.318 |       0.299 |        0.336 |
| Defense |      1 |     3398 |    1759 |           54701 |       1099 |       1563 |              157 |                    579 |             245 |            12.000 |   0.149 |       0.136 |        0.162 |
| Defense |      2 |     2758 |    1479 |           45840 |       1395 |        742 |               53 |                    568 |              96 |            13.000 |   0.219 |       0.204 |        0.236 |

At ten subsequent role-specific opportunities, the bank-one minus bank-two cumulative-incidence differences are:

| role    |   opportunity |   cif_difference |   ci_low |   ci_high |
|:--------|--------------:|-----------------:|---------:|----------:|
| Batter  |            10 |           -0.073 |   -0.096 |    -0.050 |
| Defense |            10 |           -0.070 |   -0.089 |    -0.050 |

All bank-two anchors follow successful requests; bank-one anchors include failures and later successes, so previous-outcome composition is structurally different. `survival_anchor_composition.csv` reports that diagnostic. These lower observed probabilities reflect request behavior, spell origins, remaining game opportunities and competing bank changes. They do not isolate conservation or a causal inventory effect. Figure 04 distinguishes observed competing-risk incidence from the hypothetical continuation implied by censoring-based Kaplan–Meier survival. Its pointwise intervals use 500 whole-game bootstrap samples; persistent team dependence across games is not covered.

The descriptive hazard model includes bank × log opportunity rather than assuming a constant bank association. Bank-one odds ratios below refer to the first subsequent opportunity, conditional on start inning and score. The interaction odds ratio describes how that association changes per unit log opportunity.

| role    | term                 |   odds_ratio |   ci_low |   ci_high |
|:--------|:---------------------|-------------:|---------:|----------:|
| Batter  | bank_one             |        0.729 |    0.595 |     0.894 |
| Batter  | bank_log_opportunity |        1.000 |    0.901 |     1.111 |
| Defense | bank_one             |        0.703 |    0.569 |     0.870 |
| Defense | bank_log_opportunity |        0.942 |    0.867 |     1.024 |

Both fits converge, but the simple hazard model is imperfect: at 21–40 batting opportunities with two remaining it predicts a 6.00% request hazard versus 8.59% observed (454 risk opportunities). No additional model search follows this diagnostic. Calibration by bank and elapsed-opportunity band is reported in Figure 06 and `survival_calibration.csv`; this is in-sample checking, not forecast validation. Start context, private perceptions, previous failures and informative game endings limit interpretation. The waiting-time comparison is new to this local analysis, but the conservation interpretation and future-opportunity modeling overlap prior ABS work. It does not yet justify poster space.

## Frequency and conditional success

The exact symmetric identity uses q=c/r from the same standardized joint means. Each frequency component plus its accuracy component equals the corresponding yield difference; clustered uncertainty retains covariance. Independently averaging conditional-success predictions would generally break this identity.

| role    | method               | quantity            |   estimate |   ci_low |   ci_high |
|:--------|:---------------------|:--------------------|-----------:|---------:|----------:|
| Batter  | full_standardization | frequency_component |     -5.984 |   -8.295 |    -3.674 |
| Batter  | full_standardization | accuracy_component  |     -0.267 |   -2.459 |     1.926 |
| Batter  | doubly_robust_full   | frequency_component |     -5.184 |   -8.102 |    -2.266 |
| Batter  | doubly_robust_full   | accuracy_component  |     -1.608 |   -4.588 |     1.371 |
| Batter  | overlap_full         | frequency_component |     -7.247 |   -9.323 |    -5.171 |
| Batter  | overlap_full         | accuracy_component  |      1.142 |   -1.048 |     3.333 |
| Batter  | strict_cells         | frequency_component |     -0.881 |   -1.778 |     0.017 |
| Batter  | strict_cells         | accuracy_component  |     -0.226 |   -1.540 |     1.088 |
| Defense | full_standardization | frequency_component |     -6.688 |   -8.050 |    -5.326 |
| Defense | full_standardization | accuracy_component  |      1.444 |    0.129 |     2.758 |
| Defense | doubly_robust_full   | frequency_component |     -5.954 |   -7.976 |    -3.933 |
| Defense | doubly_robust_full   | accuracy_component  |      0.941 |   -0.845 |     2.726 |
| Defense | overlap_full         | frequency_component |     -7.838 |   -8.998 |    -6.678 |
| Defense | overlap_full         | accuracy_component  |      2.428 |    1.354 |     3.502 |
| Defense | strict_cells         | frequency_component |     -0.960 |   -1.296 |    -0.624 |
| Defense | strict_cells         | accuracy_component  |      0.272 |   -0.242 |     0.786 |

The components quantify accounting contributions within each target. They are not independent behavioral mechanisms or interventions. This compatible identity was already implemented in the earlier paper and the qualitative success–value tradeoff is prior art. The new full-target sensitivity rows add no defensible claim of originality.

## Poster decision

None of the four methods establishes a genuinely useful additional finding deserving poster space. The most useful result remains the event-retention and fixed-fit population-selection audit, which the current poster already contains. Keep the finished poster unchanged. Retain this folder as an exploratory methods supplement; do not present any interval as confirmation on fresh data.

See `methods.md` for exact estimands, assumptions and uncertainty limits, and `literature_comparison.md` for direct source links. All figures have numerical source tables and reproducible scripts.
