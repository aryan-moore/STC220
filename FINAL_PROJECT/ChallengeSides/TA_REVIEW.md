# Defensive vs. Batting ABS Challenge Conservation — corrected TA brief

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

**Question:** Does the request association with one versus two remaining ABS challenges differ between batting and fielding? **Recommendation: CONDITIONAL GO**, as exploratory observational research.

**Data:** 188,289 tracked adverse called-pitch proxies / 5,707 requests in regulation portions of 1,339 previously explored 2026 games, 30 teams. Batting: 58,503 calls / 2,604 requests; fielding: 129,786 / 3,103. Batting faces called strikes; fielding faces called balls. The 603 training games are not added to this analysis. The 483 protected games remain unopened. The independent audit rebuilt all analytical records with no label mismatch.

## Five results that determine interpretation

1. **Observed batting sign differs from adjusted:** raw batting is 1,849/41,936=4.409% at two left, 755/16,567=4.557% at one. Raw RR=1.034 [0.944,1.132]; the positive point association is uncertain. Fielding is 2,357/92,465=2.549% versus 746/37,321=1.999% (RR=0.784 [0.711,0.865]).
2. **Relative role contrast exists raw and adjusted:** raw conditional OR ratio=0.753 [0.654,0.867]; adjusted=0.643 [0.523,0.792]. The seven fixed adjustment steps retain this direction. Batting RR changes 1.034 raw →0.997 after geometry/count →0.791 after adding inning →0.788 full. Inning composition accounts for most of the reversal; adjustment is not proof of causal validity.
3. **Adjusted magnitudes are descriptive:** batting 4.787%→3.770%, fielding 2.756%→1.645%, or 21%/40% relative reductions. Adjusted RDs are −1.017/−1.112 pp; their difference −0.095 [−0.543,+0.354] pp is inconclusive. These are predictions with substituted inventory labels on role-specific covariate targets, partly outside feasible recorded histories.
4. **The planned empirical H1 was nonsignificant:** p=0.144291, seven-test Holm=0.865748. It followed an exploratory positive finding and reused the same games. H2 was also planned as a model-based alternative and was significant within that family; no later family correction covers the entire earlier search. Bayesian analysis re-summarizes the same data/regression family, not independent evidence.
5. **Variance method matters:** empirical RR ratio=0.823. Historical H1 interval [0.632,1.073] uses its prespecified crossed envelope. Post-audit fixed-target two-way interval=0.823 [0.702, 0.966], crossed reproduction=0.823 [0.629, 1.078]. The product bootstrap adds intersection variability; “team dependence makes the interval wider” was an incorrect explanation. The narrower sensitivity does not rescue H1 retrospectively.

**Methods:** role-specific geometry/context ridge logistic, a fixed nested adjustment ladder, clustered working intervals, empirical neighborhood rates, two-stage normal Bayesian team summary, and restricted-null wild-score signs. Game wild score: 0/3,999 exceedances, plus-one p_MC=0.00025; Holm statistic=0.00175 is at the Monte Carlo floor, not a precise population-tail bound.

## Main claim and contribution

The relative inventory association is more negative for fielding on the stated raw and adjusted scales. Within-role conservation magnitudes are adjustment-dependent. Existing papers already study role-specific decisions and conservation; our narrower contribution is an explicit role × inventory comparison with transparent scale/composition/method sensitivity. This is not confirmation or a strategy recommendation.

## Three vulnerabilities and concrete checks

- **Selection:** substantial earlier exploration, reused games, and nonsignificant planned H1. No fresh confirmation has been performed.
- **History/selection:** ~65% of bank-two rows have no prior review; none of bank-one do. Prior-review-target RR ratio=0.764, but that restriction still does not guarantee fully feasible histories. Bank one follows a failure, so resource scarcity cannot be separated from feedback/learning.
- **Eligibility/inference:** excluding 240 identified position-player calls gives OR ratio=0.640; the 320-call screen incorrectly also removes 80 real-pitcher calls. Outages remain unidentified. Two-way and crossed uncertainty require different assumptions; only 30 teams are available.

Neither contextual extension is convincing (Holm=1). No secondary discovery is promoted.

**Questions for the TA:** Is the cross-role association meaningful despite distinct adverse-call populations? Are the adjusted estimand and extrapolation acceptable with explicit raw/history sensitivities? Is the two-way variance diagnostic convincing, and how should the historical H1 status constrain wording? Is the narrow interaction contribution worthwhile and practically meaningful? Which claims or figures need further qualification?

**Review first:** Figures 1 (raw reversal), 4 (adjustment ladder), 3 (methods/H1), and 6 (variance estimators). Figure 2 separates signed absolute/relative effects; Figure 5 records robustness. Full details: [RESEARCH_REPORT.md](RESEARCH_REPORT.md), [AUDIT_RESPONSE.md](AUDIT_RESPONSE.md). No poster or slides were produced.
