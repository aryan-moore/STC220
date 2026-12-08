from common import *
from scipy.stats import norm
def table(q):
 q=q.copy().fillna('')
 for c in q:
  q[c]=q[c].map(lambda x:f'{x:.6g}' if isinstance(x,(float,np.floating)) else str(x))
 return '| '+' | '.join(q.columns)+' |\n|'+'|'.join(['---']*len(q.columns))+'|\n'+'\n'.join('| '+' | '.join(str(v).replace('|','/') for v in row)+' |' for row in q.to_numpy())
def read(n):return pd.read_csv(R/f'{n}.csv')
def js(n):return json.loads((R/f'{n}.json').read_text())
def write(n,s):(OUT/n).write_text(s.strip()+'\n')
def fmt(r,m=1,n=3,exp=False):
 v=np.array([r.estimate,r.low,r.high]);v=np.exp(v) if exp else v*m;return f'{v[0]:.{n}f} [{v[1]:.{n}f}, {v[2]:.{n}f}]'
def main():
 gr=read('grid_results');sup=read('grid_support');bayes=read('role_bayesian');wild=js('wild_role_test');context=read('context_joint_tests');catch=read('catcher_prediction_comparisons');origin=read('origin_overlap_results');pred=read('prediction_comparisons');pm=read('prediction_metrics');bridge=read('diagnostic_bridges');dist=read('distributional_distances');op=read('opponent_equivalence');hyp=read('catcher_hyperparameters');required=read('catcher_required_opportunities');met=read('catcher_prediction_metrics');rt=read('catcher_regression_to_mean');a=gr[(gr.direction=='A')&gr.bandwidth.eq(1)&gr.quantity.eq('contrast')].iloc[0];b=gr[(gr.direction=='B')&gr.bandwidth.eq(1)&gr.quantity.eq('contrast')].iloc[0];c=catch[catch.comparison.eq('context_to_Bayes_0.5')&catch.metric.eq('logloss')].iloc[0];d=origin[origin.quantity.eq('difference')].iloc[0];e=pred[pred.primary_model_class&pred.metric.eq('logloss')].iloc[0]
 tests=pd.DataFrame([dict(hypothesis='H1',direction='A empirical shared-target risk-ratio contrast',p=a.p),dict(hypothesis='H2',direction='A wild-score / repeated-unit role interaction',p=wild['primary_p']),dict(hypothesis='H3',direction='A joint progression and late-close modification',p=context.p.max()),dict(hypothesis='H4',direction='B empirical opponent exhaustion difference',p=b.p),dict(hypothesis='H5',direction='C Bayesian catcher predictive improvement',p=c.p),dict(hypothesis='H6',direction='D overlap-weighted failure-origin difference',p=d.p),dict(hypothesis='H7',direction='E training-selected class pitch-information gain',p=e.p)])
 order=tests.p.argsort();ordered=tests.iloc[order];hp=np.maximum.accumulate(np.minimum(1,ordered.p.to_numpy()*np.arange(7,0,-1)));tests.loc[ordered.index,'holm_p']=hp;tests['reject_at_05']=tests.holm_p.lt(.05);save('primary_tests',tests)
 secondary=pred[pred.metric.eq('logloss')].copy();order=secondary.p.argsort();zz=secondary.iloc[order];secondary.loc[zz.index,'secondary_four_class_holm_p']=np.maximum.accumulate(np.minimum(1,zz.p.to_numpy()*np.arange(4,0,-1)));save('secondary_model_tests',secondary)
 tost=max(t.sf((c.estimate+.0005)/c.se,29),t.cdf((c.estimate-.0005)/c.se,29));dump('catcher_logloss_equivalence',dict(margin=.0005,TOST_p=tost,low90=c.low90,high90=c.high90,secondary=True,broader_brier_equivalence=False))
 q=load();oldsplit=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');data=q.groupby('role').agg(opportunities=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique'),catchers=('catcher','nunique'),pitchers=('pitcher','nunique')).reset_index();cd=js('catcher_diagnostics');od=js('origin_diagnostics')
 write('data_audit.md',f'''# Data and feasibility audit

Only cached exploration observations were used. The split manifest contains **483 protected games**; only their identifiers were read to enforce exclusion. No protected outcomes, raw database or new outcome feed was opened. The source cache has unique game/plate-appearance/pitch keys, no missing challenger margin, and 1,339 explored regulation games from March 26–September 27, 2026. All nine selected methodological analyses were attempted.

{table(data)}

Defense includes 3,006 catcher and 97 pitcher requests; their sum equals all 3,103 defensive requests. Catcher-specific outcomes use the initiating role. Observation count is not independent sample size: there are 30 teams, 110 observed catchers, 812 pitchers and repeated opportunities within games/players. Team and game dependence can materially change uncertainty.

Chronological defense prediction uses **88,641 training calls in 912 games** before August 1 and **41,145 test calls in 427 games** afterward. Two training-only expanding validations predict June and July. A game's rows never cross chronological partitions. Training catches 104 catchers; 95.4% of test opportunities have a previously observed catcher. Test months are no longer encoded as unseen categories. Time still requires extrapolation, and model calibration remains imperfect.

Fixed-window origin analysis: **23,276 calls, 424 requests, 1,102 games, 1,573 team-games**. After defense-origin failure there are 11,493 calls/182 requests; after batting-origin failure, 11,783/242. Inventory remains one; follow-up begins after the failure half-inning and stops by opportunity 20, second failure or regulation game end. Failed-review origin has structural role-cycle timing differences. Distinct-reviewer support remains inadequate for a teammate interpretation.

Arm angle is excluded because 94.7% is missing. Other numeric tracking uses training medians and missing indicators; no complete-case target change is introduced. No validated pre-pitch win-probability leverage index exists in these caches. Late-and-close is explicitly a proxy, not leverage.

## Empirical support before interpretation

{table(sup[sup.bandwidth.eq(1)][['direction','group','n','events','target_n','target_events','target_coverage','event_coverage']])}

A groups 0/1 are batting two/one, 2/3 defense two/one. B groups 0/1 are opponent available/exhausted. The A common target contains 117,671 observed calls and 3,755 requests (62.5% of calls and 65.8% of requests). B contains 46,365 calls and 503 requests (35.7% of calls and 16.2% of requests). These are target memberships; neighboring excluded observations can still contribute to smooth local estimates. The opportunity-only support rule does not select cells based on their outcomes.

Margins range approximately −96 to +20.7 inches. Smoothing clips the tails at −12/+6 and uses a 0.5-inch display grid; full-range distributional distances do not clip. The empirical methods deliberately sacrifice coverage to reduce unsupported comparison. They cannot validate whole-cohort equivalence or replace the previous estimand silently.

## Preservation

`results/preservation_before.json` records 8,127 pre-existing files outside environment/cache internals. `results/input_hashes.json` authenticates the exact authorized caches, split manifest and reused geometry source. The final verification checks preservation, all deliverables and numerical identities. All writes are inside this directory. No poster, PowerPoint or submitted course paper was created or modified.
''')
 write('statistical_results.md',f'''# Numerical results

All analyses are exploratory reanalyses, not independent confirmation. Intervals are pointwise 95% unless specified. Prediction improvement means baseline minus extended-model loss; positive is better. pp means percentage points. Bayesian intervals are conditional on their stated approximate likelihoods/context fits.

## Seven primary frequentist tests: one Holm family

{table(tests)}

Only H2 survives Holm correction. The old five-test family is separate and retains its original labels. Posterior probabilities, descriptive KS distances and secondary practical-equivalence checks are not primary frequentist p-values.

## A: role/inventory association

Empirical shared-target defensive/batting **risk-ratio ratio = {fmt(a,exp=True)}**, compared with the earlier conditional **odds-ratio ratio** near 0.644. These are different scales and targets. The empirical game-only log-contrast interval is [{a.game_low:.3f}, {a.game_high:.3f}]; the wider game/team interval includes zero. Conditional wild-score statistic={wild['statistic']:.3f}; 3,999 sign draws give p={wild['wild_p']:.5f} (the Monte Carlo resolution floor). Repeated-unit working p={wild['working_p']:.6f}; conservative combined primary p={wild['primary_p']:.5f}.

{table(gr[(gr.direction=='A')&gr.bandwidth.eq(1)])}

Bayesian team hierarchy:

{table(bayes)}

Primary posterior median OR ratio=0.622 [0.512,0.754], Pr(ratio<0.8)=99.45%. Between-team log-contrast SD median=0.223 [0.013,0.488]; low dispersion remains plausible, so precise team ranking is unsupported. The normal-likelihood hierarchy incorporates the full game covariance of team contrasts and is conditional on the first-stage logistic context model. It is not a fully joint trial-level posterior.

Joint context-extension tests:

{table(context)}

Individual progression coefficient=+0.100 [−0.274,+0.475]; late-close coefficient=−0.264 [−0.704,+0.176]. No identified concentration by progression, late-close or edge is established. Corners have zero shared supported cells in the edge-specific audit.

## B: opponent inventory

New smoothed shared-support risks: available 0.995%, exhausted 1.213%; difference **{fmt(b,100)} pp**. This narrower target does not reproduce the previous precise whole-cohort equivalence. Secondary frequentist 90% interval is [−0.227,+0.663] pp, so TOST at ±0.5 pp fails. Approximate posterior Pr(|RD|<0.5 pp)=87.6% under prior SD 1 pp; sensitivity is 86.2–92.0%.

{table(op)}

Fixed descriptive subgroups (different targets; no additional primary tests):

{table(read('opponent_subgroups'))}

## C: catcher behavior

Learned offset SD: posterior median=0.251 [0.157,0.354], conditional on context and conditional trial independence. Pr(SD>0.2)=85.7%, not a near-certain practically large heterogeneity claim. A continuous half-normal prior gives zero probability to SD exactly zero a priori; excluding zero in its interval is not a point-null posterior test.

{table(hyp)}

{table(required)}

Prospective models, all 41,145 test calls:

{table(met)}

Primary catcher improvement **{fmt(c,n=6)}** log loss. Secondary TOST at ±0.0005 gives p={tost:.5g}; the 90% interval [{c.low90:.6f},{c.high90:.6f}] is inside the margin. This establishes a bounded predictive increment for the frozen shrunk model/test period, conditional on training; it does not establish absent catcher differences. Brier's 90% interval slightly exceeds its ±0.0001 margin, so a joint two-metric equivalence claim is not made.

Raw unpooled offsets worsen log loss by about 0.00113; prior-scale sensitivities retain the tiny shrunk-model increment. High early quartile excess requests decline from +0.759 pp to +0.173 pp later; low early quartile moves from −0.763 to −0.226 pp. These descriptive regression-to-mean summaries use early-only group selection and do not measure innate skill.

## D: first failure origin

Overlap weighting gives batting-origin risk 1.931%, defense-origin 1.490%; difference **{fmt(d,100)} pp**. The original regression's +0.386 pp remains directionally compatible but less uncertain. Weighted ESS=7,486/7,862 and effective games≈431/418; maximum absolute weighted feature SMD=0.00061. Good measured mean balance cannot establish exchangeability or remove timing/reviewer confounding.

{table(origin)}

## E: defensive prediction

Training-only validation selected **logistic regression**, not a nonlinear model. Test metrics:

{table(pm)}

Selected-class pitch increment **{fmt(e,n=6)}** log loss; equivalence at ±0.0005 is unresolved. Forest and boosting increments have narrower secondary intervals inside that log-loss margin, but their baseline models predict worse and do not establish general information absence. The tree's B/C predictions are identical because it selects no pitch-block split.

{table(pred)}

Group perturbation within held-out games increases selected-model loss by about 0.000641 [0.000148,0.001191]. This means the fitted extended model uses the features; it does not mean adding them improves prediction or isolates unique information under correlated geometry/type/movement. Importance did not drive any model selection.

## Distributional descriptions

{table(dist)}

No iid KS p-values are used. Wasserstein is in inches for margin and innings for progression. Role opportunity geometry differs greatly (about 4.58 inches Wasserstein), while opponent exhaustion groups differ strongly in inning (about 2.65 innings). These composition facts are not causal explanations.
''')
 write('method_comparison.md',f'''# What the alternative methods add

## Separate scale, population and adjustment

The earlier conditional inventory OR ratio (0.644) and new empirical marginal risk-ratio ratio (0.823) are not interchangeable estimates. A ratio below one favors a stronger relative association on defense in both cases. The empirical uncertainty is wider, particularly after repeated-team resampling. It neither reverses nor independently confirms the earlier result.

The post-result diagnostic bridge holds the fitted outcome model fixed while changing its target. These are diagnostic point predictions, not newly selected primary estimates:

{table(bridge)}

For A, the adjusted model's marginal ratio of risk ratios is 0.758 on original role distributions, 0.732 on the common-mask role distributions, and 0.727 when model predictions are averaged through the shared kernel grid. The empirical grid gives 0.823. Therefore target change alone does not account for the attenuation toward one; smoothing, omission of finer geometry/history/team adjustment, and empirical sampling variation also matter. This is not an algebraic decomposition identifying one cause. Conditional versus marginal scale already moves the number substantially from 0.644 to 0.758.

For B, the adjusted model predicts a difference near zero both on the full target and the empirical common-support target (about −0.003 and −0.004 pp). The empirical difference is +0.218 pp with much wider uncertainty. The earlier narrow equivalence therefore relies on functional-form/covariate borrowing as well as the broad target. A small parametric interval is not empirical proof of whole-population stability.

## Method-by-method contribution

|Method|Assumption or estimand changed|Actual additional information|Contribution limit|
|---|---|---|---|
|Neighborhood empirical grids|Local smoothness with explicit common support; shared marginal risk target|Shows target/event losses and sensitivity of precision to repeated teams|Omits finer covariates; smoothing bias is outside intervals; supports only its retained target|
|Bayesian team hierarchy|Estimated between-team variance and explicit prior uncertainty|Role contrast remains below practical threshold across priors; team dispersion imprecise|Normal first-stage approximation and same logistic context assumptions remain|
|Wild score bootstrap|Conditional score sign perturbations under a restricted null|Role interaction survives a model-based alternative to the old Wald test|No label exchangeability or causal randomization; game independence remains approximate|
|Limited context interactions|Two defined departures from a common role contrast|No established inning/late-close explanation or edge concentration|Imprecision is not homogeneity/equivalence|
|Catcher offset hierarchy|Learned shrinkage/variance, heterogeneous trial probabilities|Some conditional heterogeneity; useful forecast gain is bounded and tiny|Conditional likelihood omits game random effects/context-fit uncertainty|
|Failure-origin overlap weights|Empirical weighted outcomes in overlap target, no outcome regression|Measured balance good, but interval remains wide with repeated-team uncertainty|Same observations, endogenous origin/survival and persistent reviewers|
|Chronological tree/forest/boosting|Nonlinear response classes, internal temporal selection|No tested class establishes extra pitch-block information; best baseline is simpler|Small fixed tuning grid and same explored season, not a theorem about all learners|
|Distributional distances|Direct comparison of continuous opportunity distributions|Large role geometry and opponent-inning differences explain why common support matters|Unconditional differences cannot establish a behavioral mechanism|

The most informative methodological change is the empirical support/dependence comparison: it changes how broadly the prior claims can be stated. Bayesian agreement is meaningful for conditional association but shares a first-stage model, so it is not independent corroboration of all assumptions.
''')
 write('robustness_checks.md',f'''# Robustness, unsuccessful approaches and execution record

## Prespecified sensitivities

- **A smoothing bandwidth:** 0.75/1/1.25 inches; log risk-ratio contrasts −0.224/−0.194/−0.182. All conservative repeated-team intervals include zero. Targets differ with support and are not silently treated as identical. Primary mask retains about 66% of requests.
- **A team priors:** hierarchical median ratios about 0.630/0.622/0.620 under tighter/primary/wider priors. All corresponding posterior intervals remain below 0.8. Between-team SD remains imprecise. First-stage maximum team-contrast SE=0.546; covariance minimum eigenvalue=0.085, with no covariance repair needed for that hierarchy.
- **A dependence:** empirical game-only log-contrast interval excludes zero, while crossed game/team uncertainty includes it. The separate wild-game score test retains its repeated-unit sandwich sensitivity. Both dependence structures are shown rather than choosing the smaller interval.
- **A context and edge checks:** two extensions entered together with all lower-order terms. Joint maximum working p=0.480; no additional significant explanatory pattern. Four boundary sectors have wide intervals; corner support is absent. No further edge subdivision is justified.
- **B bandwidth:** differences +0.135/+0.218/+0.250 pp, with all conservative intervals spanning zero and extending beyond a practical-margin boundary. Positive signs are not established effects.
- **B priors:** posterior mass inside ±0.5 pp is 86–92%, not enough for a strong equivalence statement. Own-bank/late/late-close comparisons remain uncertain. Empirical target includes only 503 of 3,103 requests.
- **C priors:** offset SD changes little between half-normal scales .25/.5/1.0. All shrunk-model log-loss increments are tiny; unpooled offsets overfit. Reliability counts are conditional information projections at 2.19% risk, not universal sample-size rules.
- **D weighting:** ESS exceeds thresholds, effective games exceed 400 per origin, weighted feature mean balance is excellent. Full propensity refitting in 300 game and 300 game/team bootstraps still gives a wide interval. No subgroup search follows.
- **E architectures:** June/July only select the context baseline architecture and within-class pitch model. The selected class is logistic. All models use the same rows, fixed feature blocks and training-only encoding/imputation. Categorical month is replaced in advance, not chosen from the final test. All four secondary algorithm log-loss tests also receive a separate descriptive Holm adjustment in `secondary_model_tests.csv`.

## Rejected or unsuccessful alternatives

1. **Naive inventory/role permutation:** rejected before fitting. The sequential bank process and role-defined call population violate label exchangeability. The wild score test does not repair causal identification.
2. **Full trial-level Bayesian MCMC:** PyMC/NumPyro/JAX were unavailable in the existing Python environment. No prior environment was modified. A tractable, explicit two-stage normal hierarchy was used for A; quadrature handles C's conditional offset model. These limitations are named rather than calling approximate inference exact.
3. **Naive beta-binomial skill inference:** rejected. Context creates heterogeneous trial probabilities and the same raw method had already been used locally. A raw EB diagnostic is saved but cannot establish skill.
4. **Catcher repeated-game likelihood bootstrap:** retained only as an **adverse sensitivity diagnostic**, not an interval or confirmation. Resampling whole games and reusing duplicated Bernoulli likelihood contributions shifts median SD upward (median of medians about 0.381 versus primary posterior median 0.251). The conditional model has no explicit game effect; this procedure can fold game-level sampling noise and duplication into player dispersion. Its posterior-envelope numbers must not be quoted as credible/confidence bounds. A joint crossed game/catcher model or new independent games would be more defensible for persistent variance. Predictive uncertainty instead uses paired game and repeated-unit inference directly.
5. **Fine corner/teammate comparisons:** unsupported; no new ranking or causal teammate model was fit. Earlier distinct-reviewer event support remains inadequate.
6. **More algorithms/PCA/clustering:** not added. There was no substantive need, and the selected comparisons already address flexibility and reliability.

## Numerical corrections (models and test family unchanged)

- Initial grid execution encountered pandas' stricter `factorize` list interface; arrays replaced lists before estimates were produced.
- An auxiliary bridge used integer counts in convolution, causing truncation and invalid probabilities. Counts were cast to float and probability-range assertions added. Only diagnostic bridge outputs were recomputed.
- A verification found differing log-loss clipping conventions between per-row comparison code and sklearn metrics. They now both use floating-point epsilon; saved test predictions and the frozen model selection were unchanged. A targeted numerical recheck regenerated paired intervals and perturbation importance, and catcher prediction intervals were refreshed.
- Bootstrap KS calculations now evaluate empirical CDFs at the ends of tied values; this corrected an artificial within-tie maximum for integer innings. Wasserstein distances and every primary hypothesis were unaffected.

All failed/rejected approaches remain documented. No specification was changed to obtain a smaller p-value. The post-result target bridge is explicitly diagnostic and does not replace a primary test.
''')
 write('limitations.md','''# Scientific limitations

- **Exploratory reuse:** hundreds of ideas were examined before this task. Holm controls only the seven frozen tests here, not the historical search. Previously explored chronological test games are not fresh confirmation.
- **Endogenous bank/origin:** inventory follows prior failed reviews; origin and survival with one remaining depend on game history. Private confidence, umpire behavior, coaching, catcher/pitcher communication and selection remain unmeasured. No causal conservation, opponent-response, psychological spillover or optimal policy is identified.
- **Different estimands:** conditional odds ratios, standardized probability ratios, empirical shared-grid contrasts and overlap-weighted differences target different quantities. Their numerical disagreement cannot be attributed solely to model bias or a baseball mechanism.
- **Dependence:** pitch counts exaggerate independent information. Game, team and player structures matter. Crossed multiplier envelopes are cautious working sensitivities, not exact finite-sample guarantees; game-only wild resampling still assumes an adequate conditional mean and sufficiently independent game scores. Thirty teams are a limited population for asymptotic team inference.
- **Support:** empirical comparison excludes many informative calls, particularly opponent-exhaustion comparisons and favorable/corner opportunities. Smoothing borrows nearby observations; it cannot create missing support. Intervals condition on fixed support/bandwidth and omit smoothing bias.
- **Bayesian approximations:** A is a normal-likelihood hierarchy of adjusted team contrasts, conditional on a penalized first stage and estimated covariance. C integrates heterogeneous Bernoulli offset likelihoods but holds context fits fixed and assumes conditional trial independence. Its individual/variance credible intervals are not game-cluster robust. Priors that are continuous on positive SD do not test an exact zero-variance point null. B uses an approximate bootstrap-normal likelihood for a restricted-target contrast.
- **Catcher interpretation:** individual tendencies can absorb omitted context and team strategy. Finite-season heterogeneity and descriptive regression to the mean do not establish persistent skill. Reliability projections depend on opportunity difficulty, assumed stability and baseline risk. No player leaderboard or eyesight claim is justified.
- **Forecasting:** preprocessing/tuning is training-only, but performance intervals condition on trained/tuned models. They omit training/model-selection uncertainty. A small tuning grid does not exhaust machine learning. Linear season time fixes unseen-month encoding but requires extrapolation and does not ensure calibration.
- **Importance:** within-game feature perturbation can break correlations among geometry, type and movement. It measures dependence of the fitted model on a block, not unique incremental information, causal relevance or a valid inventory randomization test.
- **Measurement:** opportunity and geometry definitions inherit existing cached-data audits. Unreviewed pitches have no official ABS ruling. Exceptional technical/eligibility restrictions may be imperfectly captured. Only regulation is analyzed; results do not cover extra-inning replenishment.
- **Practical relevance:** 0.5 pp risk, 0.8–1.25 relative ratio, 0.0005 log loss and 0.0001 Brier are declared thresholds, not empirically validated coaching or win-value thresholds. Secondary equivalence is target/model/period specific, not proof of a universal null.
''')
 write('README.md','''# ABS behavior: new statistical approaches

Technical research for review, December 8, 2026. **No poster, slides, or submitted course paper was created or changed. All 483 protected games remain closed.**

Start with [final_research_report.md](final_research_report.md). The main result is a qualified methodological refinement: model-based relative role asymmetry survives Bayesian and wild-score checks, while empirical support and repeated-team uncertainty limit broader claims. Opponent equivalence is not established by the empirical method. Catcher shrinkage supplies almost no practical later log-loss gain. Failure origin and added pitch information remain unresolved.

- [Frozen hypotheses and plan](hypotheses_and_analysis_plan.md)
- [Prior work and exact method audit](prior_work_and_methods.md)
- [Data and support audit](data_audit.md)
- [Statistical results and test family](statistical_results.md)
- [Method comparison and target bridges](method_comparison.md)
- [Robustness, failures and rejected methods](robustness_checks.md)
- [Limitations](limitations.md)
- [Research figures and captions](figures/captions.md)
- [Reproduction instructions](reproduction_instructions.md)

`results/primary_tests.csv` is the seven-test Holm family. `results/` contains the numerical tables, forecasts, bootstrap/posterior draws, hashes, logs and verification. `scripts/` contains all new computation/figure/report code and reuses the validated geometry helper without editing it. These are analyses of previously explored observations, not independent replication.
''')
 write('reproduction_instructions.md','''# Reproduction

Run from `/Users/aryanmoore/Documents/Classes/STC220`. The existing `analysis/.venv/bin/python` supplies all dependencies; no package installation or network outcome download is needed. Exact package/Python versions are in `results/environment.json`. Set `PYTHONDONTWRITEBYTECODE=1` to preserve old source directories. The source paths/hashes are in `results/input_hashes.json`.

```sh
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/grids.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/role_models.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/catchers.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/origin.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/prediction.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/diagnostics.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/bridges.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/figures.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python abs_behavior_new_findings/scripts/verify.py
```

Fixed seed: 2201209. The forest uses two worker threads; low-order floating-point differences may occur across platforms. The scripts write only within this directory. They read the existing five-investigation caches and split identifiers; they assert that no analyzed game is reserved. The older geometry source is imported with bytecode writing disabled. `numerical_recheck.py` is the targeted execution used to refresh affected saved quantities after numerical corrections; a full run of the corrected pipeline does not require it.

The plan hash authenticates the pre-fit plan, not preregistration. `preservation_before.json` authenticates prior file size/mtime metadata; source hashes additionally authenticate analysis inputs. The final verifier distinguishes prior-file preservation from successful statistical assumptions: passing checks does not establish causal validity or generalization.
''')
 # Detailed technical review, intentionally not submitted-course prose.
 final=f'''# ABS behavior: methodological triangulation of five existing findings

Technical research report for review · December 8, 2026

## Assessment

The strongest surviving statistical result is the **conditional relative inventory association across roles**. The new wild-score test survives the seven-test Holm family (adjusted p=0.00175), and a Bayesian team hierarchy gives median defensive/batting inventory OR ratio **0.622 [0.512,0.754]**, with 99.45% posterior probability below the declared 0.8 threshold. These methods support a narrow adjusted association on previously explored games. They do not establish why the relationship occurs.

The most informative methodological finding is that **support and repeated-team uncertainty change what can be claimed**. Empirical smoothing agrees in direction but yields marginal risk-ratio ratio **{fmt(a,exp=True)}**, with an interval including one. Opponent exhaustion, earlier described as practically negligible under regression, is **not empirically equivalent** on the supported target: RD **{fmt(b,100)} pp**. That target retains only 16.2% of defensive requests. The report therefore qualifies the earlier broad summary rather than presenting every alternative method as confirmation.

Catcher offsets exhibit conditional cross-sectional variation, yet posterior shrinkage adds a practically tiny later log-loss increment: **{fmt(c,n=6)}**. A secondary log-loss equivalence check meets ±0.0005 for this frozen model/period, while the Brier criterion does not. Failure origin stays inconclusive (**{fmt(d,100)} pp**). No tested nonlinear model establishes useful pitch-block information beyond context; logistic regression wins training-only selection and held-out scoring.

Nine focused analyses were selected before fitting, with seven primary frequentist tests. The [frozen plan](hypotheses_and_analysis_plan.md) records outcomes, denominators, target populations, assumptions, practical margins and stopping rules. All 483 protected games and all prior research/poster files were preserved. No submitted paper, poster or slides were produced.

## Evidence status and prior research

This is methodological triangulation of the same explored season, not replication using new games or independent confirmation. The [prior-work audit](prior_work_and_methods.md) documents the exact previous local models, denominators, coefficients, uncertainty, covariates and five-test correction. It also reviews the closest public ABS literature and distinguishes its populations and assumptions. Existing work already studies geometry, inventory, behavioral tendencies and shared future challenge value. Hypothesis novelty is neither required nor claimed; the contribution must come from changed assumptions, estimands, precision or interpretation.

The population is 188,289 audited regulation opportunities in 1,339 exploration games: 58,503 batting calls/2,604 requests and 129,786 defense calls/3,103 requests. Geometry is reconstructed; the outcome is requesting. There are 30 teams and repeated players. Nominal pitch counts are not independent sample sizes. Chronological prediction trains on 912 games and evaluates 427 later games (41,145 defense calls). [Data audit and support accounting](data_audit.md) give the full details.

## A. Relative inventory sensitivity: qualified support, no identified mechanism

### Question and previous method

The question is whether the one-versus-two request association differs between batting and defense. Earlier pooled ridge logistic regression with role-specific geometry/context estimated conditional OR ratio 0.644 [0.523,0.793], five-test Holm p=0.000807. Standardized relative declines were about 40% defense and 21% batting, while both absolute declines were about one percentage point. A larger absolute drop is therefore not the evidence for relative sensitivity.

### Alternative methods and why they add information

**Empirical smoothing** estimates local request numerators/denominators using fixed neighborhoods in oriented margin and inning, holding count and broad score bands exact. Common support requires effective N≥30 and effective game N≥10 in all four role/bank groups. Both roles are averaged to a shared grid distribution. This removes the logistic shape assumption but introduces local smoothness, a narrower target and fewer adjustment variables. It does not hold every earlier covariate fixed.

**The Bayesian team hierarchy** first estimates separate team/role inventory slopes in the context model and their full game covariance, then integrates a normal-likelihood hierarchy over the population contrast and between-team dispersion. This adds explicit variance/prior uncertainty and partial pooling across teams. It retains the logistic first stage and is approximate Bayesian inference conditional on that stage.

**The wild score test** fits a restricted null, adjusts the interaction score for nuisance estimation, and perturbs game scores with Rademacher signs. Neither inventory nor role labels are exchangeable; no inventory permutation is performed. The method tests a conditional mean-model null, not random assignment. Its p-value is combined conservatively with repeated-unit working inference.

**Two contextual interactions** test progression and late-close jointly, with their lower-order terms. A validated leverage index is unavailable, so no operational leverage claim is made. Distributional distances and edge-specific checks are descriptive follow-ups, not dozens of searched subgroup tests.

### Findings, agreement and disagreement

The empirical shared target gives batting request probabilities 3.238% with two versus 2.624% with one, and defense 3.573% versus 2.384%. Its ratio of relative risks is 0.823 [0.632,1.073]. The game-only log-contrast interval excludes zero, but repeated-team uncertainty does not. Thus the direction agrees while precision does not support a method-general strong claim. Approximately 66% of requests enter this target; the full-role distributions differ substantially in oriented margin (Wasserstein 4.58 inches).

The Bayesian median OR ratio is 0.622 [0.512,0.754], essentially stable across the tighter/wider priors. Between-team log-contrast SD is 0.223 [0.013,0.488], so there is insufficient precision for strong team-specific conclusions. The wild score p=0.00025 is the 1/4,000 Monte Carlo resolution floor, not a claim of an exact population probability. It survives Holm at 0.00175. The joint context-extension p is 0.480 before Holm; neither early-game concentration nor a late-close explanation is established. Edge intervals are wide, and corner common support is absent.

The target bridge separates two numerical changes. Moving from conditional odds ratios to role-standardized relative risks moves the adjusted ratio from 0.644 to about 0.758. Holding that model fixed and changing to the empirical shared grid gives about 0.727, compared with empirical 0.823. Hence target change alone does not explain attenuation: adjustment, local smoothing and sampling uncertainty also differ. This is an informative refinement, not a reversal or a causal decomposition.

### Contribution, practical meaning and category

Relative role asymmetry is already scientifically motivated by existing inventory and shared-value work. These analyses add uncertainty-aware team pooling and a defensible resampling alternative, while exposing support/dependence limits. **Category 1: a strong but narrow methodological refinement of the conditional association.** The broader question of a uniform behavioral difference or its mechanism remains Category 2. It would be inappropriate to infer eyesight, conservation optimality, coaching thresholds or runs gained.

![Empirical shared-support probabilities](figures/01_empirical_probability_grids.png)

![Bayesian role posterior and context extensions](figures/02_bayesian_role_and_context.png)

![Opportunity composition and event coverage](figures/03_distributions_and_support.png)

## B. Opponent inventory: the earlier equivalence conclusion is model dependent

### Question and alternative approach

The earlier adjusted regression estimated a nearly zero exhaustion association with a 95% interval inside ±0.5 pp. The new method smooths empirical probabilities across geometry/progression, holds own bank/count/score bands exact, and uses only common support. An approximate Bayesian calculation combines this contrast's bootstrap-normal sampling likelihood with an explicit prior on the risk difference; its posterior mass within a margin is distinct from a TOST decision.

### Findings and robustness

The empirical target contains 46,365 calls and 503 requests. Available-opponent risk is 0.995%, exhausted risk 1.213%: RD **{fmt(b,100)} pp**, p=0.412 before Holm. The 90% frequentist interval [−0.227,+0.663] pp crosses the upper practical bound. The primary approximate posterior gives 87.6% probability within ±0.5 pp; tighter/wider prior choices give about 92.0%/86.2%. This does not establish a precise practical null.

Only 15.5% of requests in the available group and 25.4% in the exhausted group enter the empirical target. Exhausted opportunities occur about 2.65 innings later on average-distribution distance. Bandwidth and own-bank/late/late-close comparisons remain uncertain. The adjusted-model bridge predicts nearly zero on both the whole cohort and the supported target, indicating that functional-form/covariate borrowing contributes to its apparent precision.

### Interpretation and category

There is no established opponent-inventory effect, but the stronger statement that it is generally negligible is not robustly demonstrated. **Category 2: unresolved substantive association, with an important support/precision refinement.** The direction agrees with a small association; the empirical analysis qualifies confidence in equivalence. It neither disproves the old conditional model nor turns a nonsignificant result into a null. No causal competitive-response interpretation is justified.

![Opponent inventory and practical margin](figures/04_opponent_inventory.png)

## C. Catcher tendencies: shrinkage matters more than retrospective rankings

### Question, previous methods and alternative

Earlier work used fixed-penalty catcher effects and first-order adjusted residual correlations; raw beta-binomial shrinkage had also appeared in older local explorations. The present model uses each trial's context probability as an offset, integrates heterogeneous Bernoulli likelihoods over catcher offsets, and learns the between-catcher variance under three explicit hyperpriors. It therefore handles unequal opportunities and difficulty more directly than treating every trial as equal-risk. The context model remains fixed, and conditional trial independence is an important limitation.

Five prospective comparators include league rate, raw catcher rate, context, unpooled adjusted offsets and posterior-shrunk adjusted offsets. Early-only quartiles are followed later to describe regression to the mean. A raw beta-binomial fit is retained solely as a diagnostic, since contextual heterogeneity can masquerade as player variation.

### Numerical findings

Conditional posterior SD of catcher log-odds offsets has median 0.251 [0.157,0.354]; Pr(SD>0.2)=85.7%. This supports some variation under the model without near-certainty about a practically large dispersion. It is not a point-null test of zero variance: the continuous prior gives that exact point zero mass. At the 2.19% training reference risk, 50% conditional reliability requires a median 683 opportunities [351,1,677], and 80% requires about 2,733 [1,405,6,707]. Actual reliability also depends on difficulty/information, not count alone.

Context-only later log loss is 0.058688; posterior-shrunk catcher log loss is 0.058702, improvement **{fmt(c,n=6)}**, primary p=0.923 before Holm. The secondary log-loss equivalence check at ±0.0005 is satisfied (TOST p≈{tost:.4f}), conditional on trained models and this period. Brier's interval slightly breaches its stricter margin, so broad two-metric equivalence is not claimed. Unpooled offsets worsen log loss by about 0.00113. Raw catcher rates also perform poorly compared with context, showing why frequency is not an individual decision-quality measure.

Early high-quartile excess requests move from +0.759 pp to +0.173 pp later, while the low quartile moves from −0.763 to −0.226 pp. Selection of extremes and sampling noise contribute to that regression; no training intervention or innate trait is identified. A repeated-game likelihood bootstrap inflates dispersion and is retained only as an adverse diagnostic, not valid Bayesian/frequentist bounds. The posterior intervals do not include a joint game-effect/context-fit uncertainty model.

### Contribution and category

This refines the catcher extension of existing hitter-history work: conditional heterogeneity, stable rankings, reliability and future usefulness are different questions. **Category 1 for the narrow reliability/predictive refinement; Category 2 for persistent catcher skill.** The practically bounded log-loss increment is useful negative evidence for the frozen forecast, not proof that catchers behave identically. Neither eyesight, correctness nor optimal challenge strategy is measured.

![Catcher shrinkage and conditional reliability](figures/05_catcher_shrinkage_reliability.png)

![Regression to the mean and prospective prediction](figures/06_catcher_regression_prediction.png)

## D. First failed challenge origin: balance does not resolve identification

The original +0.386 pp outcome-regression association was inconclusive. This analysis keeps its consistent follow-up window and changes to overlap-weighted empirical outcomes, using a propensity model for failure origin rather than a model for requests. Covariates include current geometry/context and measured prior/follow-up history; no claim of causal pre-treatment adjustment is made.

The 23,276-call cohort meets event/support thresholds. Overlap-weighted ESS is 7,486 after batting-origin and 7,862 after defensive-origin failure; effective games are about 431 and 418. Maximum weighted feature-mean imbalance is 0.00061. Nevertheless, fully refitted game/team bootstrap uncertainty gives **+0.442 pp [−0.253,+1.150]**, p=0.204 before Holm. Weighted risks are 1.931% versus 1.490%.

The positive direction agrees with the original result, while precision remains inadequate. Origin predicts role-cycle timing, one-bank survival is endogenous, and a failed defensive reviewer often remains a later eligible reviewer. The earlier distinct-reviewer audit retains only 11 versus 77 comparable requests. **Category 2 for role-origin association; a teammate-spillover interpretation is not feasible.** Good measured balance does not identify a psychological mechanism. Stop this direction without additional subdivisions.

![Failure origin and measured balance](figures/07_origin_overlap.png)

## E. Pitch characteristics: tested nonlinear models do not establish extra information

The comparison uses the same calls, fixed B/C feature blocks, training medians/encoders and continuous season time. June and July expanding validations select the baseline class and its parameters; C is tuned only within that class. Candidate classes are ridge logistic, shallow tree, forest and histogram gradient boosting. No final-test metric chooses a class or feature. Trees use finite leaf smoothing, and boosting does not early-stop on the test set.

Logistic regression is selected internally and achieves the best held-out log loss: B=0.059833, C=0.060387. The selected-class increment is **{fmt(e,n=6)}**, p=0.314 before Holm. Test context log losses for tree/forest/boosting are approximately 0.067007/0.063511/0.060957. No class establishes a reliable improvement from adding the pitch block. Some weaker nonlinear models' increments are tightly bounded within the practical margins, but that cannot establish information absence for a better model or population. The tree simply selects identical B/C predictions.

Grouped pitch-block perturbation increases selected-model loss by about **0.000641 [0.000148,0.001191]**, despite the absence of an incremental B→C gain. The model uses the block, but shuffling can break correlations and make a fitted model worse without showing that adding the block helps. This distinction is a useful diagnostic lesson; importance is not a new hypothesis test or proof of unique information.

**Category 2 for the general incremental-information question.** The new classes test flexibility assumptions and agree with the previous lack of reliable gain; the best model still lacks symmetric practical equivalence. Mechanically duplicating a logistic fit, raw beta-binomial diagnostic, or identical tree prediction is Category 3 by itself. Agreement through meaningfully different classes is useful sensitivity evidence, not grounds to claim all pitch characteristics are irrelevant. The opportunity population also differs from prior hitter-only studies.

![Chronological predictive model comparison](figures/08_predictive_model_comparison.png)

## Multiplicity and numerical integrity

{table(tests)}

Only the conditional role-interaction alternative survives this family. Posterior probabilities are not converted into frequentist significance claims. Secondary log-loss equivalence, edge/subgroup estimates, distributions and importance remain labeled. The old five-test correction is not reused as independent corroboration. All intervals are pointwise and omit historical search uncertainty.

Convergence, held-out row alignment, exact log-loss identities, CDF tie handling, posterior normalization, primary-family arithmetic, input hashes and prior-file preservation receive explicit checks. The [robustness record](robustness_checks.md) discloses numerical corrections and discarded alternatives. Passing those checks does not validate all scientific assumptions. The [limitations](limitations.md) distinguish conditional posterior intervals, bootstrap envelopes, smoothing bias and missing retraining uncertainty.

## Explicit answers to the twelve final questions

1. **Statistically strongest finding:** the adjusted conditional role-by-inventory contrast. Wild-score/repeated-unit p=0.00025, Holm=0.00175; Bayesian OR-ratio posterior is similarly below one. This is an exploratory association, not a mechanism.
2. **Most informative alternative method:** empirical neighborhood estimation with explicit support/event accounting and repeated-team uncertainty. It changes the strength and scope of claims; the Bayesian hierarchy is the most useful additional model-based view of between-team uncertainty.
3. **Any disagreement with previous findings?** There is no established sign reversal. Empirical role evidence is less precise, and empirical opponent equivalence is not established. Catcher shrinkage yields a more precise practically small predictive increment than the prior fixed penalty, conditional on a repaired time specification.
4. **Why the differences?** Conditional versus marginal scale, changed support/target, fewer kernel adjustment covariates, local smoothness, repeated teams and learned versus fixed shrinkage. Diagnostic bridges show target change alone does not explain the role attenuation. Same-data reanalysis cannot uniquely attribute every difference.
5. **Bayesian/frequentist compatibility:** yes for a negative conditional role contrast. The opponent posterior and empirical confidence interval both leave meaningful differences unresolved. Bayesian conditional catcher heterogeneity can coexist with no useful later prediction; these are different estimands.
6. **Surviving multiple correction:** only H2, the model-based role interaction. No newly established progression/late-close, empirical opponent, catcher superiority, failure-origin or selected pitch-information test survives Holm.
7. **Practical null/equivalence:** secondary catcher log-loss increment is inside ±0.0005 for the frozen shrunk model/period. Brier does not jointly qualify. Opponent empirical equivalence fails. Forest/boosting class-specific increments can be bounded, but the selected best class and general information claim remain unresolved. None is a universal behavioral null.
8. **Catchers distinguishable from sampling noise?** There is conditional cross-sectional dispersion under the heterogeneous offset likelihood, with substantial shrinkage and practical-variance uncertainty. Its intervals omit game effects/context estimation, so persistent skill is not demonstrated. Forecasting and regression-to-mean checks argue against confident individual rankings.
9. **Does machine learning establish information beyond simpler models?** No tested nonlinear class establishes a reliable extra pitch-block gain or outperforms the selected logistic context model. Perturbation importance does not contradict that result.
10. **Most interesting baseball-analytics contribution:** a careful refinement of shared-inventory behavior: stronger conditional relative association on defense is supported, while support/dependence and scale determine how broadly it can be stated. The catcher distinction between observable variation and useful future information is the strongest secondary lesson.
11. **Baseball explanation:** both batters and the defense request fewer reviews when the team is down to its last challenge. The adjusted relative reduction is larger on defense, even though the absolute drop is similar. But the clearest comparable empirical situations supply less certainty than the full statistical model, and the data do not tell us whether the difference is smart strategy, confidence or something else.
12. **Further research:** freeze one precise target/contrast and evaluate a genuinely new season or independently obtained future population. Improve official eligibility/geometry verification and collect validated pre-pitch leverage and initiating identities. For catcher persistence, fit a joint game/team/catcher model and validate on new opportunities/seasons. For failure origin, a credible design and substantially more distinct-reviewer support would matter more than additional algorithms. Keep the 483 protected games closed unless a separately authorized, genuinely frozen confirmation design is established.

## Final categorization and research priority

|Finding or output|Category|Reason|
|---|---|---|
|Conditional role asymmetry with Bayesian/wild checks and empirical boundaries|1, narrowly interpreted|Adds team/prior/dependence information and a clear distinction between conditional support and empirical generality|
|Catcher shrinkage versus later information|1 for predictive/reliability refinement; 2 for persistent skill|Adaptive pooling prevents overfitting; meaningful later log-loss gain is bounded, while individual persistence remains unresolved|
|Opponent exhaustion association|2|Earlier model-conditioned equivalence is not established on empirical support; coverage is poor|
|First failure origin|2; teammate mechanism infeasible|Balanced descriptive comparison remains imprecise and confounded|
|General pitch-characteristic information|2|No useful gain established across tested classes; best-class equivalence unresolved|
|Raw beta-binomial diagnostic, simple reruns and identical tree B/C prediction alone|3|Useful checks, but no additional baseball evidence by themselves|

The strongest credible research direction remains A with explicit scope limits; C offers a defensible secondary methodological refinement. No additional unrestricted search is justified by these results. The existing poster was not touched.
'''
 write('final_research_report.md',final)
 print(tests.to_string(index=False),flush=True);print('All requested Markdown reports created.',flush=True)
if __name__=='__main__':main()
