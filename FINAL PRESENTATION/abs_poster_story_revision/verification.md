# Numerical provenance and interpretation

This revision preserves all existing estimates and original files. New calculations are limited to requested descriptive count-retention summaries, the point-magnitude reduction, and a descriptive location audit of previously explored official successful challenges. No new model, support rule or statistical test is fitted.

## Sources

- `abs_inventory_paper/tables/unified_outcomes.csv`: original overlap-weighted rates, differences and working confidence intervals.
- `abs_poster_final/tables/bridge_results.csv`: original before/restricted/refitted/cell-weight estimates.
- `abs_methods_extension/results/selection_bridge_changes.csv`: paired analytic restriction change and interval.
- `abs_poster_final/tables/retention_totals.csv`: opportunity/request/success retention counts.
- `abs_poster_final/tables/profile_summary.csv`: count-specific successful-challenge totals and retention.
- `FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv` and `protocol.md`: all nine predefined rules and their saved estimates.
- `abs_poster_final/logs/audited_rows_Defense.pkl.gz`: the already audited 129,786-row defensive exploration cohort, including saved reference-rule membership and tracked coordinates.
- `results/exploratory_directions/game_split.csv`: original split labels. Exactly 483 games are reserved for confirmation; only the 1,339 exploration game IDs occur in the displayed defensive cohort. No protected outcome is read.

Small source tables and protocol text are copied read-only into `sources/`. Original hashes are checked by `prepare.py` and `verify.py`. The saved full defensive cohort stays at its original path. Only successful-challenge coordinates and descriptive summaries are exported here.

## Absolute rates and differences

The first exhibit uses method `overlap_geometry`. Its absolute rates are weighted point estimates, rounded to one decimal. The confidence intervals shown belong to **one-minus-two differences**, rounded to two decimals. They are not marginal confidence intervals for the absolute rates. All original absolute-rate intervals are retained in `results/absolute_rates_and_changes.csv` for review.

| Outcome | Batting: two → one | Defense: two → one | Difference units |
| --- | --- | --- | --- |
| Requests | 58.21195 → 42.34615 | 33.03181 → 18.54749 | Requests per 1,000 opportunities |
| Selected success | 44.54003% → 46.81203% | 49.40547% → 58.82009% | Percentage points |
| Successful challenges | 25.92762 → 19.82309 | 16.31952 → 10.90965 | Successful challenges per 1,000 opportunities |

| One-minus-two difference | Batting, 95% interval | Defense, 95% interval |
| --- | --- | --- |
| Requests | −15.86580 [−20.21891, −11.51269] | −14.48431 [−16.56118, −12.40745] |
| Selected success | +2.27200 [−2.08325, +6.62725] | +9.41462 [+5.36626, +13.46297] |
| Successful challenges | −6.10453 [−8.85073, −3.35833] | −5.40987 [−6.78471, −4.03503] |

Differences use unrounded source values, explaining small apparent differences from subtracting the displayed one-decimal rates. `pp` is explicitly defined as percentage points. Success uses requested reviews as its denominator. Requests and successful challenges use all eligible opportunities. Their standardized accounting is compatible because the estimator uses the same opportunity weights and defines selected success as weighted successes / weighted requests.

These are **adjusted overlap-target rates**, not unweighted league-wide averages. The model uses measured pitch geometry, game context and player/team information. The ridge working model provides approximate measured balance, not perfect comparability or control of private confidence and prior feedback.

## Central retention exhibit

All counts refer to defense and the reference comparable-situation restriction:

| Quantity | Retained / original | Retained percentage |
| --- | --- | --- |
| Eligible opportunities | 114,908 / 129,786 | 88.53651% |
| Requests for review | 797 / 3,103 | 25.68482% |
| Successful challenges | 198 / 1,799 | 11.00611% |

Each percentage has its own explicitly displayed original denominator. Vertical bars use a common 0–100% scale. Observed cohort retention counts do not require invented sampling confidence intervals.

The restriction retains cells sharing exact inning, ball-strike count/batter stance, signed reconstructed-margin bin and score band. Each challenge-availability group must have at least five opportunities and three distinct games. It is coarsened common support, not one-to-one matching, and selection does not use review success.

For reproducibility, fine margin cutpoints are −3, −1, −0.5, 0, 0.5, 1 and 3 inches with infinite outer endpoints. Score bands are below −2, −2 through +2, and above +2. Bin boundaries follow the original right-closed pandas convention. These details are kept off the main reading path but remain in the frozen protocol.

## Change in the estimated association

| Original diagnostic specification | Estimate [95% working interval], per 1,000 |
| --- | --- |
| Before restriction, original overlap weights | −5.4098689 [−6.7847109, −4.0350269] |
| After restriction, original weighting model held fixed | −0.4398170 [−1.0722160, +0.1925821] |
| After restriction, refitted model | −0.6323007 [−1.1822087, −0.0823926] |
| After restriction, cell weights | −0.6881930 [−1.2433046, −0.1330813] |

Point-magnitude reduction = `100 × (1 − abs(after) / abs(before))` = **91.8700992%**, displayed as **91.9% smaller estimated gap**. This is a descriptive transformation of point estimates. It is not a causal 91.9% reduction in real-world successful challenges, a statement that the association is zero, or a new ratio estimate with a validated interval.

The paired change is **+4.9700519 [3.6620252, 6.2780787]** per 1,000, displayed as +4.97 [3.66, 6.28]. This comes from paired fit-aware analytic influences, not subtraction of CI endpoints, independent estimates or a bootstrap. Original coefficients stay fixed for point calculations, while the saved influence calculation includes their fitting variation. Support and preprocessing remain conditional.

The primary plot identifies before as weighted and after as comparable situations. A changed comparison population gives a different estimand. Neither estimate is automatically invalid or preferable because it is larger, smaller or has an interval crossing zero.

## Count-specific retention: all twelve valid counts

| Balls–strikes | Retained / original successes | Retained % |
| --- | --- | --- |
| 0–0 | 181 / 482 | 37.55187 |
| 0–1 | 7 / 224 | 3.12500 |
| 0–2 | 0 / 111 | 0 |
| 1–0 | 10 / 159 | 6.28931 |
| 1–1 | 0 / 178 | 0 |
| 1–2 | 0 / 146 | 0 |
| 2–0 | 0 / 65 | 0 |
| 2–1 | 0 / 96 | 0 |
| 2–2 | 0 / 134 | 0 |
| 3–0 | 0 / 23 | 0 |
| 3–1 | 0 / 58 | 0 |
| 3–2 | 0 / 123 | 0 |

These counts are independently tallied from saved successful-challenge rows and checked against the original profile table. Summing all cells gives 198/1,799. At 0–0 the retention is 181/482 = **37.6%**. At other counts it is `(198−181)/(1799−482)` = **17/1,317 = 1.3%**. The heatmap includes every count with an explicit kept/original denominator and uses a labeled fixed 0–40% color scale. Observed zero retention is not proof that future success or retention probabilities are zero.

The original composition comparison is preserved in the caption: 482/1,799 = **26.8%** of all successes occur at 0–0; 181/198 = **91.4%** of retained successes do. These are composition percentages, with different denominators from within-count retention. No behavioral or causal count effect is claimed.

## Nine comparison rules

All nine defensive source rows are displayed. Minimums refer to opportunities per cell per challenge-availability group, with at least three distinct games per group in every rule. Wider distance bins merge the adjacent half-inch bands while preserving the sign boundary. Innings are grouped into 1–3, 4–6 and 7–9. Pooling score ignores score bands for support selection, without removing score from the unchanged weighting model. The combined rule widens margin bins and groups innings.

Every restricted point estimate has smaller absolute magnitude than −5.4098689. They range from −2.7510 to +0.0174 per 1,000. This is the finite tested grid, not universal matching robustness or independent replication. Some intervals exclude zero, others include it; none establishes exact zero or equivalence. Original opportunity retention ranges from 82.1–96.7% and success retention from 1.8–46.8%, so the exact 11% and near-zero estimate are reference-rule findings.

## Scientific scope and uncertainty

The poster is exploratory. In regulation, an earlier failure determines having one challenge left, preventing separation of scarcity, feedback, histories and private confidence. Eligibility and zone geometry are reconstructed proxies. Official overturns are observed outcomes; unreviewed pitches are not assigned observed error verdicts. There is no new optimal-strategy, run-value, umpire-accuracy or causal policy claim.

Saved intervals are pointwise 95% working clustered intervals using t(29) and the original variance procedure. They omit support/preprocessing selection, ridge bias and historical topic selection. The 483 reserved games remain excluded to preserve the original validation reserve. No independent validation result is presented.

Prior research already establishes conservation and frequency/success/value tradeoffs. The contribution here is a bounded event-coverage audit and its implications for interpreting a restricted comparison. This is not a verified first-discovery or new-method claim.

## Artifact checks

The original and revised predecessors remain hash-verified. The new PDF is one page, 40 × 30 inches, with embedded Arial fonts. The SVG uses editable grouped text and vector marks. The preview is 8,000 × 6,000 pixels. Full-page and actual-size column renders are visually reviewed after revisions. Automated checks cover text intersections, clipping, every chart denominator, retained correction IDs, point estimates, intervals, plot bounds and source preservation. Native PowerPoint/Illustrator rendering is not claimed.
