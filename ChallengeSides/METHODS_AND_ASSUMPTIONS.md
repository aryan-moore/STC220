# Methods and assumptions — audit-corrected specification and scope

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

The original frozen specification is preserved verbatim in the backup, with its original hash in `verification/frozen_specification_sha256.txt`. This corrected document is not retroactive preregistration. The audit-driven comparisons were fixed before their fits in [sources/corrections_analysis_plan.md](sources/corrections_analysis_plan.md), with a separate SHA-256 record. Original analysis choices remain historical; the new ladder, variance diagnostics and identity exclusion are labeled post-audit sensitivities.

## Data, scope and lineage

2026, March 26–September 27, regulation only; unit=original adverse called pitch with recorded positive bank and usable reconstructed geometry. Called strike→batting; called ball→fielding; defense includes 3,006 catcher and 97 pitcher requests. Source split: 1,339 exploration / 603 training / 483 reserved. Only exploration games enter this study. The 603 were reserved for earlier training purposes and are not a new validation sample here. Reserved outcomes remain closed; identifiers are read only to gate exclusion. Existing authorized caches may include training records, which are filtered to the exploration game IDs before correction calculations.

Lineage: `Data/MLB.sqlite` → `results/pitcher_location_abs/permitted_pitch_events.pkl.gz` → the inventory/four-candidate/discovery caches → `abs_inventory_paper/logs/analysis_rows.pkl.gz` → `abs_poster_final/logs/audited_rows_*.pkl.gz` → `abs_spatial_challenge_extension/data/*.pkl.gz` → `ABS_FIVE_FOCUSED_2026_12_08/results/analysis_cache.pkl.gz`. Code reuses `abs_behavior_new_findings/scripts/common.py`, `grids.py`, `role_models.py`, and the original `ABS_FIVE_FOCUSED_2026_12_08/analyze.py`; the environment is `analysis/.venv`. These dependencies stay in place. No large dataset is duplicated or raw database opened by these corrections. The independent auditor's rebuild is separate evidence of label consistency, not a fresh sample.

Historical cohort: 188,289 calls / 5,707 requests. One regulation review lacks geometry and is omitted; zero-bank calls, extras and automatic calls are outside scope. The upstream same-game fielder screen removed 328 position-player calls. Our correction identifies 240 more using cached appearances, official MLB player positions and permitted-game batting evidence; its sensitivity retains 188,049 calls and all 5,707 requests. Official Savant metric exclusions and MLB's explanatory rule statement both exclude position-player pitching, but current identity metadata do not certify every historical roster designation or every outage.

## Estimands and original model

`logit P(Y_i=1)=alpha_role+f_role(X_i)+beta L_i+gamma L_i D_i`.

L=one remaining versus two; D=fielding. Primary historical model estimand=`exp(gamma)`, a conditional OR ratio. Role-specific f includes fixed cubic reconstructed-margin/x/z bases, x*z, edge, count, inning, outs, bases, clipped score ±5, team, handedness, home, continuous days since March 25 /100, opponent bank, and strictly prior success/opportunity histories. Standardized nuisance ridge penalty=1; intercepts and tested inventory terms unpenalized; no tuning. Review totals are omitted because together with successes they mechanically determine bank. Participant sensitivity uses fixed penalty 10.

Probability summaries: `p_r(l)=Σ w_ri logistic(eta_i with L=l)`; `RD_r=p_r(1)-p_r(0)`; `RR_r=p_r(1)/p_r(0)`; `Delta_RD=RD_D-RD_B`; `Q=RR_D/RR_B`. No odds ratio is relabeled as a risk ratio. Original role-specific targets, common-mask role targets and shared-grid targets remain distinct. Within-role target weights are fixed for primary intervals; a saved sensitivity allows target composition to vary.

Substitution of L in a fitted model does not create observed behavior or establish feasible causal counterfactuals. ~65% of bank-two rows have no prior review. The auditor's existing prior-review target (`since_review_opportunities>=0`) is evaluated without refitting the full model, with separate retention and intervals. It removes the never-reviewed violation but is insufficient for complete support: reviewed bank-one rows with zero successes have no bank-two counterpart with that same history. The geometry common mask does not remove this structural history issue. No newly selected restriction is used to hide it.

## Fixed adjustment and raw decomposition

Seven steps: raw role intercepts/exposures; +geometry/edge; +count; +inning; +remaining context/team/time; +opponent bank; +four success/opportunity histories. Same full-design feature bases and penalties; no order search. All stages and intervals are reported, not treated as independent tests. A stage's attribution depends on this order and correlated variables.

For inning weights w_lj and observed rates r_lj, exact symmetric decomposition is `p1-p2=Σ[(w1+w2)/2]*(r1-r2)+Σ[(r1+r2)/2]*(w1-w2)`. This separates within-inning association and composition arithmetically. Also report pooled-opportunity direct inning standardization. Neither is a causal explanation or proof that adjustment is superior.

## Smoother estimand, conditioning and variance

Keep the original four-group kernel estimator, Gaussian SD 1 inch and 1.5 innings, .5-inch margin bins, −12/+6 tails clipped; exact count×three score bands. Opportunity-only support requires effective N≥30 and effective games≥10 in all groups. The mask is fixed, not reselected per bootstrap. `n_kc=K N_kc`, `a_kc=K Y_kc`, `p_kc=a_kc/n_kc`, `r_k=Σ w_c p_kc`, `psi=log(r3/r2)-log(r1/r0)`. With groups B2,B1,D2,D1, derivative coefficients are c=(1/r0,−1/r1,−1/r2,1/r3).

For fixed weights: `hY_k=c_k K'[w/n_k]`; `hN_k=−c_k K'[w*p_k/n_k]`. Row influence is `u_i=hN[group,cell]+Y_i*hY[group,cell]`. For estimated pooled weights `w=mask*Σ_k N_k / S`, add to every group's hN the direct target term `mask*Σ_k c_k(p_k-r_k)/S`. Numerical finite differences verify both derivatives. Conditioning on the mask omits mask-selection uncertainty; kernel bias is not removed.

Let U_g, U_t, U_gt sum row influences by game, team, intersection. Finite-cluster corrected components: `V_g=G/(G−1) ΣU_g²`, analogously V_t and V_gt. The two-way working estimate is **V_g+V_t−V_gt**, allowing dependence through either shared game or shared team and treating distinct game/team intersections as otherwise uncorrelated asymptotically. Here G=1,339, T=30, intersections=2,678. Catcher/pitcher dependence crossing teams is not fully covered by this smoother comparison. Use t29 as a sensitivity, not a guaranteed coverage theorem.

The original product weights are `W_gt=A_g B_t`, A~Multinomial(G,1/G), independent B_t~Poisson(1). Their exact conditional covariance is `Cov(W_gt,W_hs)=1[g=h]−1/G+(1−1/G)1[t=s]+1[g=h,t=s]`. Thus linearized conditional variance is `ΣU_g²+(1−1/G)ΣU_t²+ΣU_gt²−(ΣU)²/G`. It approximately **adds** the intersection; inclusion-exclusion subtracts it. Relative to two-way it includes roughly two extra intersection terms. This can be conservative where cell noise dominates; product resampling is not universally mathematically invalid or “counting target-weight variation twice.” Fixed and estimated targets are compared separately.

Post-audit runs use 1,000 resamples of each of game, team, intersection and crossed schemes, same point/mask/bandwidth, and compare the bootstrap-combination Vg+Vt−Vgt to the analytic result. The auditor's B=600 variance combination has additional simulation error. A fixed 4-scenario diagnostic uses the observed two-team-per-game incidence, 6,000 replicates/scenario, `cell score=a_game+b_team+noise`, to compare estimated and known variance. It is not a full nonlinear-estimator coverage proof. Detailed results: [ROBUSTNESS_AUDIT.md](ROBUSTNESS_AUDIT.md).

## Regression, Bayesian and wild-score uncertainty

Regression working variance is the largest scalar candidate among game, two-way game/team, game/catcher, game/pitcher; t29. Raw effects use the same grouped-influence envelope. Fixed robustness and complete 30-team deletions are retained; three influential game/two catcher exact deletions are diagnostics. No primary cluster is discarded. Shrinkage, model bias, confounding and selection remain outside the interval calculation.

Bayesian stage 1 fits 60 team×role inventory slopes with overlapping geometry/context on the same data; stage 2 uses `b~N(theta,S)`, `theta_j~N(mu,tau²)`, `mu~N(0,1)`, `tau~HalfNormal(.5)`, game covariance S. Quadrature and direct draws, not MCMC; R-hat/ESS are inapplicable. It is a related regression summary, not independent corroboration. The probability completion uses `A=V G(G'VG)^−1` and `beta|theta~N(beta_hat+A(theta−G'beta_hat),V−A(G'VG)A')`, with flat orthogonal directions and 1,200 draws. This is optional approximate supporting information, not an exact trial-level posterior.

Restricted-null wild scores project nuisance scores out, sum by game (and team sensitivity), center cluster scores, and use 3,999 independent Rademacher sign draws. Inventory labels are not shuffled. For K exceedances, report **p_MC=(K+1)/(B+1)** and resolution 1/(B+1). With K=0, p_MC=0.00025 and historical Holm statistic=0.00175. These are finite Monte Carlo statistics, not deterministic bounds on the underlying conditional tail q. Under independent simulation, one-sided 95% binomial upper limit is `q<=1−0.05^(1/3999)=0.000748840`; scaling by seven gives an upper limit 0.005241879 for this named-family comparison, not a full-search correction. This bound addresses simulation error only, not statistical model validity or cluster independence.

## Historical selection and conclusions

This hypothesis was identified in exploration and re-tested on the same games. The subsequent plan designated the empirical smoother as primary frequentist H1; it was not significant (p=0.144291, seven-test Holm=0.865748). The model-based H2 was significant within that named family. H2 was also specified in that plan as an alternative primary test, rather than invented after H1 failed. Neither later Holm correction accounts for the full earlier search or converts these games into confirmation.

Keep original H1 p/interval prominently unchanged; all post-audit variance/adjustment/population checks are sensitivities. There is no valid numerical global correction with an unknown historical search. Bayesian/wild/regression reanalyses share data and substantial modeling assumptions. Reserved games remain closed; independent evidence would require separately authorized fresh outcomes. No further hypothesis search, alternative cutoffs, new ML models or poster creation is performed. Both contextual extensions remain exploratory with a separate two-test Holm family and inconclusive results.
