# Robustness and statistical audit — corrected release

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

## Raw reversal and exact fixed-model ladder

| adjustment | bat_RR | def_RR | conditional_OR_ratio |
|---|---|---|---|
| Raw intercepts | 1.034 [0.944, 1.132] | 0.784 [0.711, 0.865] | 0.753 [0.654, 0.867] |
| Geometry + edge | 1.007 [0.919, 1.104] | 0.828 [0.755, 0.907] | 0.769 [0.651, 0.907] |
| Plus count | 0.997 [0.914, 1.087] | 0.816 [0.745, 0.895] | 0.755 [0.635, 0.897] |
| Plus inning | 0.791 [0.724, 0.865] | 0.617 [0.562, 0.678] | 0.682 [0.566, 0.823] |
| Plus game/team/time context | 0.758 [0.691, 0.831] | 0.585 [0.535, 0.639] | 0.658 [0.546, 0.794] |
| Plus opponent bank | 0.757 [0.689, 0.831] | 0.584 [0.535, 0.638] | 0.659 [0.546, 0.795] |
| Plus prior histories (full) | 0.788 [0.716, 0.866] | 0.597 [0.541, 0.658] | 0.643 [0.523, 0.792] |

The geometry/count model has batting RR≈0.997, not the unadjusted 1.034 or full 0.788. Adding inning shifts it to 0.791. Histories subsequently move ~0.757 to 0.788, attenuating the decline. The role OR ratio stays below one throughout. All gradients are <2e−4. This ladder uses the original ridge basis; the auditor's natural-spline/unpenalized model yields close but not identical numbers and reported some nuisance convergence issues. They must not be combined as exact reproductions.

| role | raw_two | raw_one | raw_RD | symmetric_within_inning_component | symmetric_composition_component | pooled_inning_standardized_two | pooled_inning_standardized_one | pooled_inning_RD | pooled_inning_RR | innings_one_rate_lower |
|---|---|---|---|---|---|---|---|---|---|---|
| Batter | 0.044091 | 0.0455725 | 0.00148153 | -0.0108121 | 0.0122937 | 0.0476572 | 0.036975 | -0.0106822 | 0.775853 | 7 |
| Defense | 0.0254907 | 0.0199887 | -0.00550198 | -0.00974166 | 0.00423968 | 0.0270798 | 0.0178847 | -0.00919509 | 0.660445 | 8 |

Bank-one batting mean inning is 6.188 versus 4.109 at bank two; fielding 6.094 versus 4.117. Batting one-bank raw rates are below two-bank rates in 7 of 9 innings. The direct pooled-inning standardization gives batting 4.766%→3.697%, explaining why an adjusted two-bank risk can exceed both raw group means: it applies the later pooled opportunity mix to the two-bank rate function. Full adjustment also changes geometry/context weighting. Decomposition is exact arithmetic, not causal mediation or a uniquely attributable confounder effect.

## Original test and hypothesis-selection history

This hypothesis was identified in exploration and re-tested on the same games. The subsequent plan designated the empirical smoother as primary frequentist H1; it was not significant (p=0.144291, seven-test Holm=0.865748). The model-based H2 was significant within that named family. H2 was also specified in that plan as an alternative primary test, rather than invented after H1 failed. Neither later Holm correction accounts for the full earlier search or converts these games into confirmation.

Source evidence: `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/Protocol.txt` and test3 in its `results/primary_tests.csv`; `EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/hypotheses_and_analysis_plan.md` §§1/3 and `scripts/reports.py` primary-test assembly; its saved `grid_results.csv`, `primary_tests.csv`. Only the role interaction survived the original five-test family; H1 did not reject in the subsequent seven-test family, while H2 did. The record supports post-selection status, not an inference about the user's sole motive for selecting the topic. No claim of global multiplicity control or multiple independent confirmations remains.

## Smoother variance derivation and numerical comparison

See the exact derivative and multiplier formulas in [METHODS_AND_ASSUMPTIONS.md](METHODS_AND_ASSUMPTIONS.md). Same smoother point=0.823480, unchanged bandwidth and mask. Results below are **post-audit sensitivities**, not rerun H1 decisions.

| target | method | se_log | low | high | working_p |
|---|---|---|---|---|---|
| fixed_target | game_linearized | 0.0723056 | 0.710278 | 0.954722 | 0.0118379 |
| fixed_target | team_linearized | 0.0791017 | 0.700474 | 0.968085 | 0.0203117 |
| fixed_target | intersection_linearized | 0.0734913 | 0.708558 | 0.95704 | 0.0131224 |
| fixed_target | two_way_linearized | 0.0780014 | 0.702052 | 0.965909 | 0.0187571 |
| fixed_target | product_weight_first_order_approx | 0.129947 | 0.631292 | 1.07418 | 0.145825 |
| estimated_target | game_linearized | 0.0724763 | 0.710031 | 0.955055 | 0.0120178 |
| estimated_target | team_linearized | 0.079439 | 0.699991 | 0.968753 | 0.0208023 |
| estimated_target | intersection_linearized | 0.0736686 | 0.708301 | 0.957387 | 0.0133216 |
| estimated_target | two_way_linearized | 0.0783345 | 0.701574 | 0.966567 | 0.0192204 |
| estimated_target | product_weight_first_order_approx | 0.130347 | 0.630774 | 1.07506 | 0.147023 |
| fixed_target | game_bootstrap | 0.0717291 | 0.711116 | 0.953597 | 0.0112427 |
| estimated_target | game_bootstrap | 0.0719323 | 0.710821 | 0.953993 | 0.0114503 |
| fixed_target | team_bootstrap | 0.0786402 | 0.701136 | 0.967172 | 0.0196511 |
| estimated_target | team_bootstrap | 0.078488 | 0.701354 | 0.966871 | 0.0194359 |
| fixed_target | intersection_bootstrap | 0.0734801 | 0.708574 | 0.957018 | 0.01311 |
| estimated_target | intersection_bootstrap | 0.0737163 | 0.708232 | 0.957481 | 0.0133754 |
| fixed_target | crossed_bootstrap | 0.131613 | 0.629143 | 1.07784 | 0.150811 |
| estimated_target | crossed_bootstrap | 0.132331 | 0.62822 | 1.07943 | 0.152961 |
| fixed_target | two_way_bootstrap_combination | 0.0770066 | 0.703482 | 0.963946 | 0.0174122 |
| estimated_target | two_way_bootstrap_combination | 0.0768148 | 0.703758 | 0.963568 | 0.0171596 |

Fixed-target analytic game/team/intersection SEs are 0.072306/0.079102/0.073491; two-way SE=0.078001. Estimated-target two-way SE=0.078335. Target-weight variation changes little. The independent bootstrap combination is ~0.0770 fixed/~0.0768 estimated, close to Claude's B=600 ~0.0764. Our crossed SD~0.1316/0.1323 is close to Claude's ~0.1335. Kernel nonlinearities and finite resampling explain remaining small discrepancies; no estimator was selected by its p-value.

The difference is principally +intersection versus −intersection, not direct evidence of large team effects. It is more precise to say the product procedure overweights intersection noise for the present two-way target than to declare every crossed bootstrap invalid. Centering/finite-G corrections matter slightly. Its conditional variance is a property of chosen weights, not automatically the sampling variance of all possible data-generating processes. Multiway sandwich validity itself requires sufficiently many effective clusters and no unmodeled cross-cluster dependence; T=30 is limited.

Derivative finite-difference error is <3e−12 for both targets. All two-way scalar variances in this comparison are positive; none was silently truncated. B=1,000 each; approximate relative SE simulation error for a near-normal variance SD is ~1/sqrt(2(B−1))≈2.2%, not proof of exact precision. The raw 1,000-draw arrays are retained.

## Fixed simulation check

| scenario | method | ratio_to_truth | coverage_normal | negative_variance_fraction |
|---|---|---|---|---|
| independent_cells | game | 1.00005 | 0.950667 | 0 |
| independent_cells | team | 0.998359 | 0.942 | 0 |
| independent_cells | intersection | 0.999848 | 0.950667 | 0 |
| independent_cells | two_way | 0.998559 | 0.942667 | 0 |
| independent_cells | crossed_product | 2.96314 | 0.999 | 0 |
| game_effect | game | 1.00072 | 0.954833 | 0 |
| game_effect | team | 0.657337 | 0.882333 | 0 |
| game_effect | intersection | 0.666873 | 0.900167 | 0 |
| game_effect | two_way | 0.991185 | 0.949667 | 0 |
| game_effect | crossed_product | 2.30155 | 0.998 | 0 |
| team_effect | game | 0.0212838 | 0.217333 | 0 |
| team_effect | team | 0.997984 | 0.938167 | 0 |
| team_effect | intersection | 0.0216414 | 0.219 | 0 |
| team_effect | two_way | 0.997626 | 0.938167 | 0 |
| team_effect | crossed_product | 1.0069 | 0.939667 | 0 |
| both_effects | game | 0.0423345 | 0.319 | 0 |
| both_effects | team | 0.986392 | 0.9375 | 0 |
| both_effects | intersection | 0.0319364 | 0.278 | 0 |
| both_effects | two_way | 0.99679 | 0.939 | 0 |
| both_effects | crossed_product | 1.02703 | 0.943667 | 0 |

6,000 replicates per scenario using the observed 1,339-game/30-team/2,678-cell incidence. Under independent cell noise, mean crossed variance is ~2.96× true variance versus ~1.00× for two-way. Under strong team effects the crossed ratio is ~1.01× and two-way ~1.00×; with both effects ~1.03×/~1.00×. This shows why product weighting can be conservative rather than universally invalid. Normal 95% coverage is ~94% under team effects with only 30 teams, so the diagnostic does not certify asymptotic coverage; t29 is the reported working interval convention. This linear random-effects experiment does not address nonlinear kernel bias, rare cells, history endogeneity or the full dependence network.

## Prior-review target and support limits

| role | bank | n | requests | retained_n | retained_requests | opportunity_retention | request_retention | reviewed_zero_success_rows |
|---|---|---|---|---|---|---|---|---|
| Batter | 1 | 16567 | 755 | 16567 | 755 | 1 | 1 | 8736 |
| Batter | 2 | 41936 | 1849 | 14855 | 806 | 0.35423 | 0.435911 | 0 |
| Defense | 1 | 37321 | 746 | 37321 | 746 | 1 | 1 | 20153 |
| Defense | 2 | 92465 | 2357 | 32335 | 945 | 0.3497 | 0.400933 | 0 |

The target retains 101,078/188,289 calls (53.7%) and 3,252/5,707 requests (57.0%). Probabilities/effects:

| quantity | estimate | low | high |
|---|---|---|---|
| bat_two | 0.0559849 | 0.0522811 | 0.0596888 |
| bat_one | 0.0443692 | 0.0411349 | 0.0476034 |
| def_two | 0.030942 | 0.0292008 | 0.0326832 |
| def_one | 0.0187277 | 0.0173471 | 0.0201083 |
| bat_RD | -0.0116157 | -0.016179 | -0.00705247 |
| def_RD | -0.0122143 | -0.0144769 | -0.00995177 |
| bat_RR | 0.79252 | 0.72295 | 0.868786 |
| def_RR | 0.605251 | 0.55043 | 0.665532 |
| RD_difference | -0.000598598 | -0.00587984 | 0.00468265 |
| RR_ratio | 0.763704 | 0.663537 | 0.878991 |

The conditional coefficient remains the full-model 0.643 because this is a **standardization target change**, not a refit. RR ratio=0.764 [0.664, 0.879], compared with Claude's independently fitted ~0.766. Calling 0.766 an odds ratio is incorrect. Removing never-reviewed rows is necessary but insufficient to prove joint feasibility: 8,736 batting and 20,153 fielding bank-one rows have prior review(s) but zero successes; no bank-two prior-reviewed row has zero successes. The old grid mask retains 23,019 batting and 30,672 fielding never-reviewed bank-two rows. Geometry overlap is not history positivity. No extra post-hoc restriction was chosen.

Bank two in regulation means no prior failed review; bank one means exactly one prior failure, with any number of successes. It is false that bank one's **last** review necessarily failed: later successes may have occurred. Resource scarcity and feedback after failure remain inseparable in this design.

## Eligibility and count anomalies

Official MLB player-position metadata agrees with all 33 classifications: 30 position players, three pitchers (Carson Palmquist, Tom Cosgrove, Ryan Yarbrough). Cached exploration batting appearances independently support the position-player identities; the auditor's PA evidence additionally uses permitted training games. Appearance-median speed was recomputed from cached exploration events; it exactly flags 320 calls. Of these, 240 calls/0 requests involve identified position players; 80 calls/2 requests involve the three genuine pitchers. Identity response and exclusion pitch keys are saved; current primary-position metadata are not a complete historical roster audit and screen recall above 75 mph is unknown.

Excluding only the 240 gives n=188,049, requests=5,707, OR ratio **0.639626 [0.521416,0.784635]**; all convergence checks pass. Keep the historical 320-call exclusion as a mislabeled-screen sensitivity, not an eligibility correction. The original primary cohort is retained explicitly to avoid silently changing the target after observing results.

Savant's metric definition excludes position-player pitching; its official dashboard separately states that MLB challenges are unavailable in that situation. This directly supports the substantive restriction beyond a mere metric convention. The 2026 rulebook PDF search did not locate an ABS appendix; cite the official explanatory page rather than invent a rule number. Pitch-level outages remain unavailable.

Three analytic records, game824212/PA43/pitches5,7,9, are nonrequest fielding calls. Source context suggests pitch3 was mislabeled as a swinging strike, creating later counts one ball short; this is a plausible source-error diagnosis, not a verified corrected feed. All three are tabulated. Excluding them changes OR ratio only from 0.643457742 to 0.643457776. No source record is rewritten or missing opportunity invented.

## Wild-score precision and Bayesian overlap

| cluster | clusters | B | exceedances | statistic | plus_one_MC_p | MC_resolution | binomial_tail_upper95 | holm7_plus_one | holm7_tail_upper95 |
|---|---|---|---|---|---|---|---|---|---|
| game_pk | 1339 | 3999 | 0 | 24.7931 | 0.00025 | 0.00025 | 0.00074884 | 0.00175 | 0.00524188 |
| team | 30 | 3999 | 0 | 22.7865 | 0.00025 | 0.00025 | 0.00074884 | 0.00175 | 0.00524188 |

Both game and team score sensitivities had zero exceedances in B=3,999 signs. A plus-one MC statistic at its floor is not a deterministic upper bound; the binomial upper limits above describe Monte Carlo uncertainty in the conditional sign-tail probability. The auditor's 99,999-draw results use a different model, so they are neither extra draws from this test nor independent scientific evidence. Thirty team clusters and game/team non-independence remain assumptions; no exact randomization interpretation is warranted.

Bayesian stage 1/2 and probability completion use the same games and related regression design; the team slope extension is not literally the same fit as the common-slope primary. The posterior summarizes team contrasts/heterogeneity, not corroboration from new outcomes. Direct-draw quadrature has no MCMC convergence statistic to report. Approximate Gaussian likelihood and game-only first-stage covariance remain limitations.

## Other robustness, extensions and computation

All ten historical fixed specifications and all 35 deletion refits remain stored unchanged. The corrected seven-step ladder and identified exclusion are additional audit sensitivities, not a new family of selected discoveries. The independent auditor did not independently rerun all of those historical checks; our previous numerical checks and source tables remain the evidence for them. Progression p=0.588 and distance-region p=0.752 (Holm=1) remain inconclusive. The first boundary implementation omitted region terms; the prior release already corrected that, and its execution history remains archived.

Correction execution encountered an over-restrictive cache-membership assertion: the authorized parent cache includes training as well as exploration games. It was fixed by checking reserved exclusion then filtering exploration IDs, as the original audit pipeline did. No protected outcomes were accessed. A simulation-output `abs(list)` error was fixed to operate on arrays and the complete variance script was rerun successfully; the diagnostic results above come from that successful run. No specification or cutoff changed.

[verification/final_checks.json](verification/final_checks.json) records the completed corrected checks. Preservation includes the pre-audit archive plus external-file metadata/content hashes. Numerical consistency is not causal validation or resolution of the remaining scientific assumptions.
