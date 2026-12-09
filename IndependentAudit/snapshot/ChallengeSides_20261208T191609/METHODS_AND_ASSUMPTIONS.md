# ChallengeSides — frozen scientific specification

December 8, 2026. Technical research for review; not submitted course prose. This plan is frozen after reviewing all known findings and code, before new robustness/extension fits. It is not preregistration or independent confirmation. The selected topic is fixed. No posters, slides, layouts, new outcome downloads or protected-game outcomes will be produced/accessed.

## Question, population and primary estimand

Do teams' request associations with one versus two remaining ABS challenges differ between batting and fielding?

Unit: one eligible adverse called pitch in the existing audited regulation exploration cohort. Batting opportunities are original called strikes; fielding opportunities are original called balls. Outcome Y=any actual request by that side (defense includes catcher and pitcher initiation). The cohort contains 188,289 calls / 5,707 requests in 1,339 games; all 483 reserved games are excluded by identifier gates. Eligibility inherits an ordinary tracked-call proxy: exceptional technical outages and every unusual legal restriction cannot be independently authenticated from the caches. Zero-bank calls cannot be requested and are excluded, not treated as comparable abstentions. Innings 10+ and replenishment are outside the target; games that later enter extras can contribute their regulation calls.

The primary statistical estimand remains the **conditional defensive/batting one-versus-two odds-ratio ratio**, exp(gamma). Retaining it avoids silently replacing the discovered conditional interaction with a different marginal null. Companion estimands are role-specific standardized p(two), p(one), RD=p(one)-p(two), RR=p(one)/p(two), the defensive-minus-batting RD, and the ratio of RRs. These are observational associations, not resource interventions or causal conservation effects.

## Primary model and fixed target

logit Pr(Y_i=1)=alpha_role + f_role(continuous geometry, count, inning, outs, bases, score, team, handedness, home, season time, opponent bank, strictly prior success/opportunity history) + beta L_i + gamma L_i*I(defense).

L is pre-decision inventory one. Geometry uses the existing fixed cubic bases for signed margin, mirrored horizontal location and normalized height, x*z and edge. Score is clipped at +/-5. Season time is continuous days since March 25 divided by 100. Context functions are role specific, including role-specific team intercepts. Summed Bernoulli loss has ridge penalty 1 on standardized nuisance coefficients; intercepts and tested inventory terms are unpenalized. No tuning by significance. Review totals are omitted because successes plus review totals mechanically determine bank.

Primary probability summaries average each role over **its own fixed pooled empirical opportunity distribution**, containing both bank states. Setting L in predictions preserves each actual pitch's jointly consistent geometry/context; no pitch is declared to be simultaneously an offensive and defensive opportunity. These role-specific targets differ by nature. Treat standardization weights as fixed for the primary working intervals; provide a direct empirical-target-variation sensitivity to connect with earlier estimates.

## Reconciliation targets and Bayesian limits

1. Full empirical target within each observed role.
2. The old common-mask subset within each role, with opportunity/event retention shown.
3. A shared count/score/inning/oriented-margin kernel-grid target: fixed pooled grid weights, all-four-group opportunity-only support. Within-cell horizontal/vertical geometry, team and player mixtures remain role specific; this is not pitch-for-pitch matching. Smoothing bandwidth 1 inch and 1.5 innings, display bins .5 inch, tails clipped -12/+6; effective opportunities >=30 and effective games >=10 in every role/bank group.

Recompute empirical and adjusted probabilities on the same shared fixed target. Separate scale, conditional-versus-marginal, target, adjustment, pooling and uncertainty changes numerically. Preserve the earlier empirical result with resampled target weights as a historical comparator.

The existing Bayesian analysis is a normal-likelihood hierarchy of 30 adjusted team log-OR contrasts, not a full pitch-level Bayesian model. Its mean contrast alone does not identify four challenge probabilities. For a clearly labeled probability completion, use the first-stage joint game-sandwich Gaussian approximation to all coefficients, flat priors on directions orthogonal to team contrasts, and the existing hierarchical posterior on those contrasts. Gaussian conditioning generates joint coefficient draws consistent with the saved contrast posterior. Priors and geometry remain unchanged. Derived credible intervals condition on fixed target and that completion; do not call them exact trial-level posterior intervals or directly substitute them for the historical team-mean OR ratio.

## Inference and multiplicity

Recompute game, two-way game/team, game/catcher and game/pitcher score-sandwich variances. The primary working interval uses the largest nonnegative contrast variance and t29. This sensitivity envelope is not a finite-sample guarantee. Save all component SEs. Audit the restricted-null, nuisance-adjusted game wild-score calculation independently with 3,999 fixed-seed sign draws; it is a model-based conditional test, not inventory-label randomization. Preserve both the seven-test Holm result and original five-test Holm result; neither covers the historical hundreds of explored ideas.

Probability-scale comparisons receive clearly labeled pointwise intervals. They do not form new confirmatory discoveries. Sampling/penalty/support/normal-approximation assumptions remain explicit. No additional machine-learning fits are planned; audit saved chronological boundaries, tuning and prediction-score identities only. Compare existing month and linear-time forecast scores to quantify the coding/specification change without crediting it to an algorithm.

## Fixed robustness specifications

All use the same full cohort unless named as a target sensitivity:

- Primary model above.
- Omit the four success/opportunity history terms (simpler measured-context association).
- Categorical calendar month for retrospective association only; no unseen-month extrapolation claim.
- Add a fixed quadratic season-time term.
- Replace clipped linear score with the three fixed score bands (<-2, -2..2, >2).
- Existing joint inventory/role by linear inning and late-close context model, including lower-order terms.
- Add fixed-penalty opportunity-participant intercepts (batter on offense, catcher on defense), prior SD 1/sqrt(10), as supported; do not attribute pitcher requests to catcher initiation.
- Refit the primary model on the prespecified common-mask subset. Label the changed target and event retention; do not treat this as the same estimand automatically.

No specification is chosen by p-value. Save convergence and dimensionality. Compute complete 30-team leave-one-team-out refits, all-game/catcher first-order influence, exact refits for the three most influential games and two catchers (influence-based validation, not selective deletion). Report all diagnostics and distinguish influence approximations from refits. No observation is removed from the primary model.

## At most two exploratory extensions

A: progression. Reuse the existing joint linear-progression/late-close model; the prespecified extension test is the role*inventory*progression coefficient, with the old joint test labeled as historical context. Summarize absolute and relative effects for early (1-3), middle (4-6), late (7-9) observed-target phases without inventing leverage.

B: boundary distance. Add inventory interactions with two indicators defining three challenger-margin regions M<-1, -1<=M<=1, M>1 inch, and their role interactions, on top of continuous geometry and all lower-order terms. The single extension test is the joint two-df role*inventory*region term. Audit event/opportunity support first. Standardize within each region and report every region, including imprecise ones. Geometry remains reconstructed, not ground truth on an unreviewed pitch. No cutoff/edge search.

These two extension tests form a separate Holm family. Both are exploratory after extensive prior work. If inconclusive, retain the primary topic without claiming an explanation.

## Audits before interpretation

Independently replay pre-decision bank from the separate authorized challenge ledger on all feasible exploration regulation rows; successful reviews retain bank and failed reviews decrement only after their pitch. Cross-check analytic keys, original calls, request status and both team inventories. Recalculate rounded-boundary distance independently. Report missing/ambiguous exclusions from parent audited rows and distinguish cache consistency from independent measurement validation. Check lagged histories against strictly earlier review/pitch events. No new database scan is necessary.

## Six standalone figures and decision criteria

1. Four standardized primary probabilities with 95% working intervals and changes.
2. Absolute versus relative reductions, each with its own labeled units and intervals.
3. Comparable marginal RR-ratio reconciliation on full/shared targets; Bayesian completion labeled; conditional OR results kept separate.
4. Empirical distance curves with support and pointwise game/team bootstrap uncertainty.
5. All fixed robustness specifications and complete influence diagnostics.
6. Support/event-retention diagnostic, or the progression extension only if it supplies a credible new finding.

Each figure: consistent batting/fielding colors, real source tables, population/units/uncertainty, 300 dpi PNG and SVG, substantive caption, source-code/data manifest, visual inspection. No poster assembly.

GO requires defensible definitions, numerical reproduction and stable narrow conclusions. CONDITIONAL GO permits an honest model-dependent observational association with unresolved empirical breadth and explicit TA questions. NO-GO is appropriate if unresolved data/code errors or instability invalidate that claim. The decision affects wording, not the selected topic, and never authorizes poster creation.

## Pre-fit audit addendum: eligibility and count anomaly

The independent data audit passed inventory, history and geometry checks. It also found 320 calls (2 requests) in appearances flagged by a separately cached median-speed<75 mph proxy, although the original same-game nonpitcher-fielding proxy did not flag them. Neither proxy is an authoritative roster/eligibility record; the latter can miss a position player who did not field earlier in that game, and the speed flag can include legitimate slow pitchers. Retain the historical cohort for transparent reproduction and add two explicitly named audit sensitivities before fitting: exclude the 320 low-speed-appearance calls; exclude the 3 documented count-anomaly rows in game 824212 / PA 43. Neither exclusion defines a verified legal-opportunity cohort. Save both complete specifications regardless of direction. This is a documented pre-fit integrity addition, not a significance-based choice.
