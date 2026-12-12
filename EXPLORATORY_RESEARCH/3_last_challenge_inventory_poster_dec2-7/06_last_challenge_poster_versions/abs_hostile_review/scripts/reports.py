from common import *
import importlib.metadata

def write(name,text):(OUT/name).write_text(text.strip()+'\n')
def table(a,cols=None):return (a[cols] if cols else a).to_markdown(index=False,floatfmt='.3f')
def main():
 r=pd.read_csv(OUT/'results/restriction_relaxations.csv').query('role=="Defense"');e=pd.read_csv(OUT/'results/relaxation_estimates.csv').query('role=="Defense"')
 sizes=pd.read_csv(OUT/'results/target_ess.csv').query('rule in ["full","reference"]')
 bb=pd.read_csv(OUT/'results/support_bootstrap_summary.csv').query('role=="Defense"')
 raw=pd.read_csv(OUT/'sources/raw_counts_rates.csv');d=json.loads((OUT/'results/poster_data.json').read_text())
 rel=json.loads((OUT/'results/rule_relationship.json').read_text())
 write('academic_review.md',r'''
# Ruthless academic review

## Judgment

The previous poster is not yet an A+ scientific argument. Its numerical headline is reproducible, but it treats an extreme result of an analyst-designed support rule as the central discovery before explaining the rule's failure to retain the situations in which corrections occur. Visual consistency and many fitted models do not compensate for a poorly defended target population. The strongest honest project is an exploratory **audit of a baseball comparison**, with challenge behavior as motivation and replication, rather than a new discovery of challenge conservation.

There is one coherent question: **When comparing one versus two challenges remaining, does a seemingly well-covered pitch sample still represent the situations in which ABS actually corrects calls?** Every main exhibit should answer either the motivating behavioral comparison, its event coverage, the source of coverage loss, or its effect on the reported association. Treating behavior and methodological selection as two coequal discoveries would fracture the story.

This question is answerable as an observed-sample and adjusted-association problem. A claim about the causal effect of an additional challenge is not answerable from these models. One challenge means one prior failed review; two means none. These are different histories, not randomized inventories. A baseball analyst can use the coverage audit to avoid an uninformative comparison, but cannot use it to tell a catcher when to challenge, how many runs are lost to restraint, or whether the rule should change.

## Priority order

| Priority | Weakness | Scientific consequence | Completed response | Remaining limit |
| --- | --- | --- | --- | --- |
| Major 1 | Endogenous availability | Prior failed reviews, player judgment, umpire, coaching and game history can distinguish groups | Independently replayed states before each pitch; explicit causal prohibition | Neither weighting nor matching identifies an extra-challenge intervention |
| Major 2 | Fine cells remove the outcome-relevant region | High total pitch retention gives false reassurance about correction coverage | Rebuilt cells from raw keys; all one-variable relaxations and 32 partition subsets; count × geometry audit | No universally optimal grouping rule established |
| Major 3 | Originality is overstated if called conservation research | Behavior, rate accounting and target changes are established concepts | Focused primary-source comparison, including general overlap literature | Exact empirical case may be a useful extension; publication priority unproven |
| Major 4 | Absolute attenuation can be mistaken for bias removal | Corrections become rarer in the restricted population; absolute gaps shrink with scale | Added both group's absolute correction rates and existing rate ratios | Smaller gap does not establish a truer scarcity association |
| Major 5 | Same data have been repeatedly explored | Conditional intervals are not protection against the prior idea search | Explicit exploratory status; preservation of all 483 games; no validation claim | A fresh confirmatory result has not been obtained |
| Major 6 | Uncertainty is conditional and dependence complicated | Naive pitch independence would be grossly optimistic | Recovered fit-aware influences, all variance candidates, ESS; 500 paired game resamples with support rebuilt | No complete refitting/bootstrap of preprocessing, model/rule selection, or arbitrary crossed dependence |
| Major 7 | Geometry and legal eligibility are proxies | Apparent opportunity and error labels need qualification | Raw database reconciliation, review coverage, independent rounded-zone calculation | Technical outages and every exceptional legal restriction are unavailable |
| Presentation 1 | ABS and “opportunity” unexplained at first sight | A fan cannot identify the denominator or decision | Define ABS, keep/lose mechanics and role-specific opportunities before results | Requires user testing to establish actual comprehension |
| Presentation 2 | Forest plot lists procedures without explaining their effect | Reader sees a list of estimates rather than a reason for movement | Retention-versus-gap plot; all nine rules preserved and decoded | Dependent specifications are not nine replications |
| Presentation 3 | Three outcome blocks do not explain the trade-off | Higher success can be misread as higher overall effectiveness | Compatible product example; frequency/accuracy accounting in report | Conditional success is selected among requests, not judgment at identical geometry |

## What the new audit changes

No incorrect join, duplicate key, count encoding error, inventory timing error, or inconsistent event mask explains the 88.5% / 25.7% / 11.0% pattern. The raw reconstruction matches all 188,289 analysis keys and labels. One pre-existing within-PA count transition anomaly remains disclosed; it does not create the defensive pattern.

The central limitation is instead the construction of the comparison. Of 129,786 defensive opportunities, only 5,657 (4.36%) favor overturn in our geometric reconstruction. They occupy 1,416 populated fine cells; only 40 pass the five-opportunity/three-game requirement in both groups. The other side of the geometry is plentiful and has 876 retained cells. Every observed defensive correction is in the overturn-favoring region. Consequently, counting all retained pitches mostly counts easy original-call-favoring balls, while the events of interest live in sparse cells.

Pooling geometry bands alone retains 98.1% of corrections and produces a fixed-fit gap of −5.32, close to the full −5.41. Pooling counts or innings also recovers most corrections. This is a much stronger explanation than the original “first-pitch successes survive” caption. It also weakens any effort to sell the original 11% as a general baseball regularity: it is a property of that fine grouping rule in this cohort.

## Scientific significance and practical importance

The useful result is a concrete demonstration that **abundant uneventful pitches can mask poor support for rare, correctable situations**. A researcher using a pitch-retention threshold alone could conclude that an observational comparison remains broadly representative when it has almost eliminated the relevant correction events. Here, the loss is concentrated by geometry and count, not spread randomly over pitches. This extends a general, familiar statistical concern into a measured ABS example; it is not a new statistical theorem.

The original adjusted defensive gap is about 5.4 corrections per 1,000 opportunities, with 95% working interval 4.0–6.8 fewer. That is a reasonably precise association for its weighted target. It is not an estimate of runs, wins, regret, optimal strategy, or the causal cost of the final challenge. The restricted gap is approximately 0.44 fewer, with an interval from 1.07 fewer to 0.19 more. It is neither an equivalence result nor a league-wide null. The estimated yield ratio changes from 0.669 to 0.796 with substantially less precision. The change is not solely an absolute-scale phenomenon, but the changed baseline rate is essential context.

## What would still prevent an exceptional grade

The contribution is narrow and was developed after extensive exploration. There is no independently validated behavioral finding or policy consequence. The support thresholds are transparent stress tests, not uniquely justified scientific cutoffs. The model's excellent balance covers its fitted features, not unobserved history or every joint distribution. Formal confidence coverage under the actual dependence structure has not been established. The course's exact grading rubric and current Canvas assignment were not available locally; the verified course schedule specifies dimensions, not an A+ criterion.

An exceptional defense should acknowledge these limits immediately and argue for the quality of the audit. More arbitrary models would not solve them. The most useful next week would be to define a scientifically motivated target before seeing another sample, obtain independent measurements of eligibility/zone and history where feasible, and lock a small validation plan. Do not spend the protected games to rescue a dramatic narrative.
''')
 write('additional_analyses.md',f'''
# Completed additional analyses

All results are exploratory. These analyses use actual observed data and the previously explored 1,339-game cohort. No protected outcomes were opened. `protocol.md` was frozen before the new ablation and bootstrap results, after the old headline was already known.

## 1. Raw data and event sequencing

The read-only, explicitly game-whitelisted database query returns 395,843 exploration pitch/event rows and 5,831 challenge records (including extra-inning reviews). Pitch and review keys are unique and nonmissing; every review joins once; game challenge and overturn totals agree with `abs_games`. Original calls are recovered from review logs because Statcast descriptions can reflect the final ruling. Team availability is shared across offense and defense and is recorded BEFORE applying the current failed review.

The independently constructed ordinary regulation, valid-location, one/two-challenge cohort exactly matches 58,503 batting opportunities (2,604 requests, 1,294 corrections) and 129,786 defensive opportunities (3,103 requests, 1,799 corrections). Independent rounded-rectangle distances differ by at most 2.2×10⁻¹⁴ inches. This validates the implementation against the local database, not the database against broadcast video or a second location provider.

Among 294,091 adjacent within-PA count transitions checked, one is anomalous: game 824212, PA 43, pitch 3 is a swinging third strike followed by another 0–2 pitch. It was already documented in prior work. The original estimate retains its records; none of this PA's three analysis opportunities is a defensive review. All first pitches start at 0–0. Review table counts are not independently available, so count validation uses source Statcast plus sequencing, rather than claiming a second official count feed.

One batting review with missing geometry is excluded (it was overturned). All 3,103 defensive regulation reviews are included. A missing-location exclusion is applied to all three outcomes together. Game-level ABS status and the conservative fielding-roster proxy for position-player pitching remain imperfect legal-eligibility measurements. Full flow: `raw_denominator_flow.csv`.

## 2. Why corrections disappear

There are 3,707 populated defensive fine cells. The identical opportunity-derived rule is applied to pitches, requests and corrections; successful reviews are not separately filtered. Of the excluded 1,601 corrections, 662 are in cells with no opposite-availability opportunity and 939 are in cells with fewer than five in one group. No additional correction is lost solely to the three-game requirement once five opportunities are required.

Only 5,657/129,786 defensive calls (4.36%) favor an overturn geometrically. They are fragmented across 1,416 nonempty cells and only 40 cells survive. Their retention is 847/5,657 = 14.97%. By contrast, 114,061/124,129 = 91.89% of original-call-favoring pitches survive. Every one of the 1,799 observed official corrections lies in the first region. This is an observed agreement, not permission to call every unreviewed geometric disagreement an official umpire error.

The 0–0 count supplies 35,713/129,786 = 27.52% of all defensive opportunities, 1,980/5,657 = 35.00% of overturn-favoring opportunities and 482/1,799 = 26.79% of corrections before restriction. It is not initially 91.4% of corrections. Later counts have fewer rare opportunities to distribute over inning × stance × score × margin cells. Early-game one-challenge opportunities are especially scarce (634 in inning 1 versus 15,870 with two), which adds joint sparsity. Nine counts retain NONE of their overturn-favoring opportunities, explaining their zero retained corrections. At 0–1 and 1–0, 40 such pitches survive in each count; at 0–0, 767 survive. Availability differences, rare locations and contextual partitioning jointly matter; a uniquely behavioral explanation is not supported.

## 3. Targeted restriction relaxations

Estimand: observed correction retention and the original fitted-weight one-minus-two correction contrast after changing exactly one support requirement. The original coefficient vector, feature definitions, outcome and fitting population are unchanged. Every specified relaxation is reported. These diagnostics do not identify unique causal contributions.

{table(r[['rule','opportunities','corrections','opportunity_pct','correction_pct']])}

The “min 1 opportunity” rule still requires at least three distinct games, so it effectively needs at least three observations in each group. The “min 1 game” rule still requires five opportunities, and adds no corrections here. Pooling geometry SIDE only keeps 39.9%; pooling all geometry bands keeps 98.1%, showing that both sign segregation and finer subdivisions contribute.

{table(e[['rule','n','corrections','estimate','ci_low','ci_high','max_abs_smd']])}

Intervals are fit-aware, clustered, conditional working intervals, in corrections per 1,000 opportunities. The larger recovery under pooled geometry is not a recommendation to ignore location: the same fitted weighting model continues to include it. These comparisons show that stringent local sample support is a design choice beyond the model's smooth location adjustment.

All 32 subsets of inning/count/stance/score/geometry were evaluated for retention only. No contrast or significance search was conducted over these 32 subsets. Averaging incremental loss over every ordering allocates 34.3% of the 1,601 lost defensive corrections to geometry partitioning, 26.6% to count, 25.1% to inning, 7.5% to score and 6.5% to stance. This allocation sums exactly and is an order-averaging convention, not a uniquely identified mechanism or independent causal effect. One-at-a-time recovered percentages cannot be added; restrictions interact. Full tables: `factorial_retention.csv`, `order_averaged_loss_allocation.csv`.

## 4. Count-specific coverage

{table(pd.read_csv(OUT/'results/count_retention.csv').query('role=="Defense" and bank=="all" and side=="all"'),['balls','strikes','n','retained_n','corrections','retained_corrections','opportunity_pct','correction_pct'])}

The kept/original denominators refer to their OWN outcome at that count. The 0–0 correction retention is 181/482 = 37.6%, versus 17/1,317 = 1.3% across the other counts. The retained correction COMPOSITION is 181/198 = 91.4%. These are different denominators. No claim of population-zero correction probability follows from a sample zero.

## 5. Existing nine-rule sensitivity

For the nine existing defensive rules, the descriptive correlation between correction retention and the signed contrast is −0.996 (rank correlation −1). The rules are dependent, partially nested, and all preserve exact count/stance and minimum three games. No correlation significance test is appropriate or reported. More permissive rules retain more corrections and give larger negative absolute gaps. This is useful within this design family; it does not imply retaining an event causes an association or that the observed full estimate is truth.

The analogous batting relationship is weak (Pearson −0.400, rank −0.300), so the strong retention–gap relationship must not be generalized automatically to both roles. All nine original points and intervals remain in the figure and source table, including the restrictive near-zero specification with only 33 retained defensive corrections.

## 6. Balance, effective information and weights

The maximum absolute standardized feature difference falls from 0.664 to 0.0156 for defense and from 0.659 to 0.0255 for batting. The same unweighted pooled within-group SD is used before and after. Ridge penalization prevents a claim of guaranteed exact balance. Many controls and identities are present (1,829 defensive model columns); measured feature balance is not exchangeability.

{table(sizes,['role','rule','bank','n','requests','corrections','ess','request_ess','correction_ess'])}

Opportunity ESS is a precision diagnostic for the weighted denominator, not a substitute for event counts. Under the reference rule, defensive opportunity ESS remains about 29,247 and 47,193, while correction-weight ESS is only 50.2 and 99.6. ESS for outcome-event weights is not an independent effective number of games or a formal degrees-of-freedom calculation. Full weight/propensity quantiles and every model feature's balance are saved. No inverse-probability explosion occurs because overlap weights are bounded, but small propensity and target changes remain relevant.

## 7. Uncertainty and support resampling

The existing analytic intervals include the derivative of the originally fitted ridge propensity and empirical weighted means. Covariance candidates cluster by game, eligible actor, pitcher, batter, team, game×actor, game×team and game×actor×pitcher, with crossed corrections as in the saved implementation. The largest marginal candidate variance is used with t(29). Defense's full-gap maximum comes from team clustering; the reference-gap maximum comes from batter clustering. Taking a maximum is a sensitivity convention, NOT proof of conservative coverage for every possible crossed dependence.

500 paired game resamples hold the coefficient vector and preprocessing fixed. One variant holds support fixed; the other rebuilds it using bootstrap opportunity counts and distinct source games actually sampled. Copies of one game do not count as new distinct games.

{table(bb[['variant','quantity','mean','sd','percentile_low','percentile_high']])}

Rebuilding support increases event-retention variability: the 2.5–97.5 percentile range is 8.28%–13.65%. The fixed-fit population shift remains positive, 3.57–6.49 per 1,000. This addresses one discontinuous preprocessing step. It does not refit the propensity, include model/rule/idea selection, or handle player/team dependence across games. The original clustered intervals remain primary. Neither resampling variant is labeled a full-pipeline bootstrap.

Existing leave-one-game/team/pitcher/catcher diagnostics were also inspected: no single cluster reverses the full defensive point sign or positive population shift with weights and support fixed. This is useful sensitivity evidence, not an exact refitting deletion analysis. The broad multiway uncertainty and conditional support remain limitations.

## 8. Compatible frequency–accuracy accounting

Within each availability group and one common set of opportunity weights, let R be weighted review frequency, C weighted official corrections per opportunity, and Q=C/R weighted success among requested reviews. Then C=R×Q EXACTLY. It would generally fail after separately standardizing Q to another covariate target or multiplying averages from different populations.

The symmetric decomposition is ΔC = (R₁−R₂)(Q₁+Q₂)/2 + (Q₁−Q₂)(R₁+R₂)/2. In the full defensive overlap target, the frequency component is −7.84 [−9.00, −6.68] and the selected-success component is +2.43 [1.35, 3.50], totaling −5.41 [−6.78, −4.04] corrections per 1,000. For batting, components are −7.25 [−9.32, −5.17] and +1.14 [−1.05, 3.33], totaling −6.10 [−8.85, −3.36]. Intervals use the joint estimator's clustered influences; component intervals must not be added to obtain a total interval. These are accounting allocations, not causal pathways.

Raw versus adjusted rates differ substantially:

{table(raw,['role','inventory','opportunities','requests','overturns','request_per1000','success_per100','yield_per1000'])}

In defense, the raw selected-success difference is only +0.44 percentage points, versus adjusted +9.41. Prior decomposition shows that almost all this adjustment shift is associated with the change in weighted requested-review geometry composition. Opportunity balance is not review-conditional geometry balance; better judgment at identical geometry is not established. Do not present the adjusted success gap as a simple raw fact or a player-skill estimate.

## 9. Absolute versus relative gap

The original full fitted-weight correction rates are 10.910 with one and 16.320 with two challenges, ratio 0.669 [0.595, 0.752]. In the reference-restricted population they are 1.719 and 2.159, ratio 0.796 [0.568, 1.116]. The absolute difference shrinks 91.9% in point magnitude, from −5.410 to −0.440. Rarity alone makes absolute differences smaller for a fixed relative effect. The ratio also changes here, but much less precisely. Therefore the 91.9% does not measure removed confounding or causal bias. A natural practical reading is “we now study many fewer correction-relevant situations.”

## Diagnostic figure decisions

Retain count coverage, event-retention bars, targeted geometry/context pooling and the nine-rule retention–gap plot as explanatory evidence. Keep inning frequency and observed pitch locations as supporting figures. The location scatter has broad overlap and very unequal group sizes; it is less informative about why cells fail than the direct cell audit. Margin success is near-deterministic in observed reviews and adds little beyond the geometry support table. None is used to claim a psychological mechanism.
''')
 write('methods.md',r'''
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
''')
 dump('results/environment.json',{p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','scikit-learn','patsy','reportlab','PyMuPDF','matplotlib','Pillow']})
 print('Wrote academic review, complete additional results and transparent statistical methods.')
if __name__=='__main__':main()
