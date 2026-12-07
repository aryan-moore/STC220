# Statistical Methods for the ABS Inventory Project

We estimate how observed challenge behavior differs with one versus two challenges remaining and examine how that association changes across comparison populations. The analysis is exploratory and descriptive. Its central statistical task is to keep the outcomes, denominators, targets, and uncertainty compatible, then audit the observations removed by a support restriction. This paper describes the completed poster analysis and its later sensitivity supplement; the supplement supplies diagnostics rather than additional poster claims.

## Data construction and inventory timing

The permitted source contains 573,061 pitch and event rows from 1,942 games, divided into 603 training games and 1,339 exploration games. The poster uses only exploration games. All 483 reserved games are excluded, and their outcomes are not accessed. The retained poster cohort has 188,289 ordinary regulation adverse-call opportunities with valid tracking and one or two challenges available. It includes 58,503 batting and 129,786 defensive observations, 5,707 actual requests, and 3,093 official overturns.

Rows are linked by game, plate appearance, and pitch number. Review records recover the original call and official ruling. Batting opportunities begin with an original called strike; defensive opportunities begin with an original called ball. Both roles use their team's shared bank. Inventory is measured before the current decision: a failure reduces the bank after the review, while a success retains it. An independent replay checked 566,002 regulation rows and 8,246 reviews across permitted games without a bank discrepancy. Zero-bank pitches and extra innings are outside the poster population. One batting overturn lacking valid geometry is excluded consistently from all primary denominators.

These are eligible-opportunity proxies rather than a complete legal census. The cached fields cannot verify every technical outage or exceptional restriction in MLB's definition [1]. Reconstructed zone geometry is a measured covariate, not official ground truth for every unreviewed call. A known three-row plate-appearance anomaly is disclosed; its fixed-weight omission changes the defensive correction contrast by only 0.00120 per 1,000, without constituting a full refit.

## Outcomes and estimands

Let Z=1 indicate one remaining and Z=0 indicate two; let A be an actual request and Y an official correction, with Y≤A. Within each role and bank, use common opportunity weights to estimate request probability R, correction probability C, and selected success Q=C/R. Thus C=RQ exactly. Unrequested pitches have zero realized corrections without being classified as correct umpire calls. Contrasts are always one minus two: 1,000(C1−C2) and 1,000(R1−R2) per opportunity, and 100(Q1−Q2) percentage points among weighted requests. Each estimator's target must be stated; success compares the requests selected within each weighted opportunity population.

## Primary overlap adjustment

Fit a bank-state propensity e(X)=P(Z=1|X) separately by role. One-bank observations receive weight 1−e(X), and two-bank observations receive e(X), normalized within bank. This emphasizes the overlap covariate population proportional to f(X)e(X)[1−e(X)], rather than estimating an association for all league opportunities [2]. Request and correction means use these same weights, preserving their accounting relationship.

[[PAGEBREAK]]

## Adjustment design and diagnostic checks

The fixed ridge-logistic design includes inning, count by stance, outs, bases, clipped score, month, opposing inventory, handedness, starter status, workload, plate-appearance pitch order, and zone height. Geometry terms include fixed-knot location splines and their interactions, signed-margin hinges, side of the reconstructed boundary, location sector, pitch type, and speed. Penalized batter, pitcher, catcher, team, and home-team identity indicators represent participant and contextual differences. Bank exposure is removed from the predictor matrix. No current review result or future outcome enters it. Numeric features are standardized; the intercept is unpenalized, with C=1 regularization and no result-driven tuning.

We examine standardized mean differences, propensity distributions, and effective sample size, ESS=(sum w)^2/sum(w^2). ESS describes weight concentration and is not a count of independent observations. Maximum absolute feature imbalance falls from 0.659 to 0.025 for batting and from 0.664 to 0.016 for defense. Defensive overlap ESS is 32,082 with one remaining and 52,721 with two, compared with 37,321 and 92,465 observed rows. Penalization means balance is approximate; good measured balance does not demonstrate exchangeability or remove private decision information.

## Strict shared support and the population bridge

The strict comparator forms cells using inning, count by stance, signed-margin bins with inch cutpoints −3, −1, −0.5, 0, 0.5, 1, and 3, and score bands below −2, from −2 to +2, and above +2. Each retained cell must have at least five observations and three games in each bank. This is coarsened shared-cell weighting, not paired pitch matching. With counts n1c and n2c, a cell's harmonic target weight is h(c)=n1c*n2c/(n1c+n2c); a row in bank s receives h(c)/nsc. Cell indicators balance exactly, while continuous within-bin location and other covariates may remain imbalanced.

We audit retained and excluded opportunities, requests, and corrections independently. Defense retains 114,908/129,786 opportunities but only 198/1,799 corrections. All observed defensive corrections fall on the reconstructed side favoring overturn, which has particularly weak fine-cell retention. This is an observed geometry profile; it is not proof that unreviewed geometry gives official verdicts. Exclusion categories and count, margin, inning, score, participant, and team profiles identify where support is lost. Their overlapping contributions are not an additive causal explanation.

The bridge proceeds from full overlap, to the same fitted propensity restricted and renormalized on retained rows, to the same propensity specification refit there, to harmonic cell weighting. The defensive yield contrasts are −5.410, −0.440, −0.632, and −0.688 per 1,000. The first step changes rows and their target while holding the fitted function fixed. Later steps also change weights and the target. Paired changes use aligned row influences, and the steps telescope. Selection's +4.970 movement exceeds the total +4.722 because subsequent steps partly reverse it. This path-dependent arithmetic is not a causal partition.

## Dependence and uncertainty

Joint influences for request and correction means include empirical target variation and fitted-propensity coefficient variation through penalized Hessian solves. Cell estimates also include harmonic target-frequency variation. Influences are aggregated by game, decision actor, pitcher, batter, and team, with the declared crossed cluster candidates. Each reported scalar contrast uses the largest candidate variance and a t distribution with 29 degrees of freedom. Paired bridge uncertainty retains covariance instead of comparing separate intervals. These are working 95% intervals conditional on preprocessing, support rules, and model specification; they omit shrinkage bias and earlier research selection.

[[PAGEBREAK]]

## Compatible frequency and success decomposition

The symmetric identity splits the yield difference into (R1−R2)(Q1+Q2)/2 plus (Q1−Q2)(R1+R2)/2. The first term summarizes frequency and the second selected accuracy. Both use Q=C/R from the same joint standardized distribution. Independently standardizing a success regression and multiplying it by another request estimate would generally break the identity. Joint clustered delta-method intervals retain component covariance. In defensive overlap, frequency contributes −7.84 corrections per 1,000 and accuracy +2.43, summing to −5.41. These are accounting components, not separable behavioral interventions.

## Full target and doubly robust sensitivity

The supplement fits separate ridge outcome regressions within bank for requests and corrections and averages predictions over all observed role opportunities. This full empirical target differs from overlap and can require extrapolation. It has no directly comparable outcome-weight ESS. The augmented inverse-probability weighted estimator averages m_z(X)+I(Z=z)[Y−m_z(X)]/p_z(X), where m_z is an outcome regression and p_z the fitted bank probability. Its usual double-robust consistency requires appropriate support and a correct nuisance model [3]; these penalized fits supply neither a correctness guarantee nor causal identification. No cross-fitting is claimed. Full-target defensive correction contrasts are −5.24 per 1,000 for standardization and −5.01 for augmentation, compared with −5.41 for overlap. Similar estimates assess sensitivity within explored data.

## Opportunity clock survival supplement

A separate descriptive analysis uses complete authorized regulation trajectories, without requiring tracked geometry, from all 1,942 permitted games. It constructs 11,946 recurrent post-request spells, separated by role and current positive bank, including zero-follow-up spells. The clock counts subsequent role-specific adverse-call opportunities. Another same-role request is the event; a bank loss in the other role, game end, or regulation end terminates the spell as a competing endpoint. A success in the other role leaves inventory unchanged and the spell running. This avoids assuming that all spells have equal remaining opportunities or that game endings are ordinary independent censoring.

Observed competing-risk curves receive pointwise intervals from 500 whole-game bootstrap samples. A discrete-time logistic request-hazard model includes bank, elapsed-opportunity terms, their interaction, start inning, and score; calibration is checked by bank and elapsed-opportunity bands. Long batting spells show imperfect calibration. Bank-two anchors necessarily follow successes, whereas bank-one anchors mix failures and successes. Consequently, waiting distributions combine inventory, prior feedback, follow-up availability, and terminal events; they cannot isolate psychological conservation.

## Interpretation and reproducibility

One remaining mechanically follows an earlier failed review in regulation. Private confidence, persistent feedback, and eligibility error remain unresolved. All findings therefore describe associations. Earlier screens and related analyses prevent a claim of independent confirmation; Holm adjustment for the six primary role-by-outcome contrasts does not cover the entire research history. Scripts, keyed permitted caches, balance tables, fit diagnostics, numerical checks, and source hashes accompany the package. Reproduction uses the documented original repository paths and environment; packaging runs no new statistical models and opens no protected outcomes.

## Method references

[1] MLB Baseball Savant. [ABS Metrics Documentation](https://baseballsavant.mlb.com/abs-metrics-documentation).

[2] Li, Morgan, and Zaslavsky (2018). Balancing Covariates via Propensity Score Weighting. JASA, 113, 390–400. [Manuscript](https://arxiv.org/abs/1404.1785).

[3] Bang and Robins (2005). Doubly Robust Estimation in Missing Data and Causal Inference Models. Biometrics, 61, 962–972. [Article](https://www.math.mcgill.ca/dstephens/PSMMA/Articles/bang_robins_2005.pdf).
