# Statistical methods and estimands

## Population, unit and timing

The unit is a tracked, ordinary called pitch in regulation innings 1–9, in one of 1,339 previously explored 2026 regular-season games, with one or two challenges remaining for the eligible side. Batting opportunities are original called strikes; defense opportunities are original called balls. Swings, automatic calls, pitchouts, geometry missingness and a conservative position-player pitching proxy are excluded. “Eligible” is a proxy because per-pitch ABS outages and every exceptional legal condition are not authenticated. 603 training games are not in the primary target; 483 reserved games are excluded entirely from outcome reads. The split came from earlier trajectory research and is not an independent validation of these later hypotheses.

Review logs override final Statcast descriptions to recover the original umpire call. Each team starts with two shared challenges. A failed review consumes one AFTER its pitch; a successful one preserves it. A one-versus-two comparison avoids zero-state structural inability to review and extra-inning replenishment, but has an unavoidable history contrast: one prior failure versus no prior failure. Conditioning on the full prior-failure history would destroy exposure positivity. Prior successful reviews can occur in either group. Models cannot make this comparison equivalent to a randomized extra challenge.

## Outcomes and exact estimands

Let Z=1 mean one remaining challenge and Z=0 mean two. A is a review request; Y is an observed official overturn on a requested review, and zero on all other opportunities. Y≤A. No unreviewed pitch is given an official success/failure label. X contains measured covariates; e(X) is the fitted probability of Z=1. Overlap weights are w=1−e for Z=1 and w=e for Z=0. For a fixed support mask S and group z:

\[
R_z(S)=\frac{\sum_i S_i1(Z_i=z)w_iA_i}{\sum_i S_i1(Z_i=z)w_i},\quad
C_z(S)=\frac{\sum_i S_i1(Z_i=z)w_iY_i}{\sum_i S_i1(Z_i=z)w_i},\quad
Q_z(S)=\frac{\sum_i S_i1(Z_i=z)w_iY_i}{\sum_i S_i1(Z_i=z)w_iA_i}.
\]

Report R and C per 1,000 opportunities; Q as a percentage of weighted requests. Differences are ONE minus TWO. C=RQ holds exactly for each group. Success differences use percentage points, not relative percentages. The selected-review success estimand differs from success conditional on identical measured geometry and is not player judgment or an error-detection rate.

The full model-based overlap target emphasizes X with appreciable fitted probabilities of both challenge states. It is not the unweighted full pitch population. Under a correct propensity, the theoretical shared covariate density is proportional to f(X)e(X)(1−e(X)); without that assumption the result is still a well-defined fitted-weight descriptive contrast. Ridge fitting yields approximate finite-sample balance.

## Fitted weighting function

Recover the saved C=1 ridge logistic coefficient vector and feature ordering without refitting. Covariates are inning, outs, base occupancy, clipped score categories, month, eligible team, batter stance, pitcher hand, count×stance, opposing team's availability, starter proxy, pitcher game workload and square, zone height/missingness, PA pitch number and square, tensor splines of location, signed margin and fixed hinges, sector, pitch type, velocity and missingness. Batter, pitcher, catcher, eligible team and home-team indicators are included. Numeric design columns are standardized. The intercept is unpenalized; other coefficients have the fixed ridge penalty. No outcome regression is in the primary weighting estimator.

Predictors are measured before the review decision or describe the pitch that just occurred. Location can be a consequence of availability through pitch selection; conditioning on it does not identify a total causal inventory effect. Umpire identity, private beliefs, coaching and a fully measured history are absent. Identities and fitted covariates do not guarantee control of these omitted factors.

Balance uses the SAME full-cohort pooled within-group SD for each nonconstant design feature before/after weighting and across masks. ESS=(Σw)²/Σw². Request- and correction-weight ESS replace w by wA or wY and are diagnostic counts, not independent clusters. Weight distributions and propensity tails are reported.

## Exact comparison restriction

The reference mask uses exact inning, 12 ball-strike counts, stance, score bands (<−2, −2 through +2, >+2) and signed-margin intervals with cutpoints −3, −1, −0.5, 0, 0.5, 1, 3 inches. Intervals are right-closed. Each populated cell must have ≥5 opportunities and ≥3 distinct games at EACH challenge level. Counts and games are calculated on all eligible opportunities, never on only successful events. The same mask then applies to pitches, reviews and successes. This is coarsened exact common-cell restriction, not nearest-neighbor propensity-score matching. Its numeric thresholds are finite-support stress-test choices, not optimal or uniquely justified baseball constants.

The main before/after bridge keeps the ORIGINAL fitted function and renormalizes its weights over restricted pitches. Only the statistical target changes at the point-estimate stage. Uncertainty still includes variation in the original fitted coefficients. Refitting the same model on the selected rows changes both fitting population and weights; harmonic cell weighting uses cell mass n₁n₂/(n₁+n₂). They are supporting comparisons with different targets, not an accuracy ranking.

The point bridge is: full gap −5.4099 → fixed-fit restricted −0.4398 → restricted refit −0.6323 → harmonic cells −0.6882. Paired changes are +4.9701 [3.6620, 6.2781], −0.1925 [−0.5833, 0.1983], and −0.0559 [−0.4078, 0.2960]. The fixed-fit target change accounts for the dominant change along THIS chosen bridge. Components are order-dependent and must not be called percentages of causal bias.

## Mechanism and sensitivity questions

Primary new diagnostic estimands are observed retention fractions and fixed-fit restricted contrasts under each declared one-variable relaxation. All seven requested dimensions/requirements are reported, plus geometry-side-only. The full 32-subset exercise measures retention only; averaging incremental correction loss over all 120 dimension orderings gives a Shapley-style allocation that sums to total loss. This is a convention for interacting restrictions, not causal attribution. Existing nine-rule outcomes were known before this review. The new protocol is post-result, bounded and exploratory; neither it nor the earlier nine-rule protocol creates a never-examined confirmatory hypothesis.

## Uncertainty

Analytic first-order influences combine the empirical weighted ratio derivative and the fitted ridge-propensity score derivative, using the saved Hessian with its penalty. Scores are clustered with small cluster-count corrections. Candidate covariance structures are game, actor, pitcher, batter, eligible team, crossed game+actor, crossed game+team and crossed game+actor+pitcher. The maximum marginal variance for each reported quantity is paired with t(29), reflecting 30 eligible teams. This sensitivity convention is not proof of coverage for arbitrary dependence and need not be the variance of one coherent joint estimator across every outcome. Component/total intervals come from each quantity's joint delta-method influence, not adding CI endpoints.

Mask, feature construction, preprocessing, prior hypotheses and penalty choice are treated as fixed in these analytic intervals. They omit shrinkage bias and research selection. Paired change influences preserve covariance between the two estimates. The nine sensitivity intervals are not simultaneous confidence bands.

500 paired game-bootstrap replicates use seed 2201206, fixed fitted propensity and preprocessing, and compare frozen versus rebuilt support. Opportunity totals use sampled game multiplicities; distinct-game minima count distinct source games with nonzero multiplicity. Resampling copies are not new independent source games. Percentile ranges diagnose game-sampling/support instability only; they omit coefficient refitting and across-game player/team dependence. They are never advertised as full-pipeline uncertainty or substituted to obtain significance.

Exact retention percentages describe this observed sample; no sampling CI is needed to establish their observed arithmetic. A general-population retention parameter would need a sampling design and a specified support-rebuilding estimand. Similarly, no zero retained successes is evidence that the true success probability is exactly zero.

## Assumptions and reproducibility

Descriptive interpretation requires accurate local join keys, review outcomes, pre-pitch state reconstruction and adequate proxy definitions. Model-adjusted interpretation additionally depends on the fitted weighting/target choice. Causal interpretation would require a well-defined intervention, exchangeability, positivity and an appropriate treatment-history model, none established here. Practical importance is stated in corrections per opportunity; no conversion to runs/wins is attempted. All scripts, input hashes, cell ledgers, claims and resampling draws are included. The database is read-only and queried with an explicit exploration-ID whitelist. Reproduction uses the local database/caches and is not a standalone raw-data downloader.
