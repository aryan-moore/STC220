from common import *
gate=json.loads((OUT/'logs/paper_gate.json').read_text());verification=json.loads((OUT/'logs/analysis_verification.json').read_text())
assert gate['decision']=='GO' and gate['recorded_before_full_draft'] and verification['status']=='PASS'
a=pd.read_csv(OUT/'tables/unified_three_outcomes.csv');raw=pd.read_csv(OUT/'tables/raw_counts_rates.csv');ret=pd.read_csv(OUT/'tables/common_support_retention.csv');diag=pd.read_csv(OUT/'tables/weight_model_diagnostics.csv');season=pd.read_csv(OUT/'tables/season_scale.csv');q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q)
start=str(pd.to_datetime(q.game_date).min().date());end=str(pd.to_datetime(q.game_date).max().date())
def ci(r,c='difference',lo='ci_low',hi='ci_high'):return f'{r[c]:.2f} [{r[lo]:.2f}, {r[hi]:.2f}]'
def primary_table():
 out=[]
 for role in ['Batter','Defense']:
  for outcome,label in [('request','Requests/1,000'),('success','Overturns/100 reviews'),('yield','Corrections/1,000')]:
   r=a[a.method.eq('overlap_geometry')&a.role.eq(role)&a.outcome.eq(outcome)].iloc[0]
   out.append(dict(Role=role,Outcome=label,One=ci(r,'one','one_low','one_high'),Two=ci(r,'two','two_low','two_high'),Difference=ci(r),Rate_ratio=ci(r,'rate_ratio','ratio_low','ratio_high')))
 return pd.DataFrame(out).to_markdown(index=False)
raw_display=raw[['role','inventory','opportunities','requests','overturns','request_per1000','success_per100','yield_per1000']].copy()
for col in ['inventory','opportunities','requests','overturns']:raw_display[col]=raw_display[col].map(lambda v:f'{int(v):,}')
for col in ['request_per1000','success_per100','yield_per1000']:raw_display[col]=raw_display[col].map(lambda v:f'{v:.2f}')
raw_display.columns=['Role','Remaining','Opportunities','Reviews','Overturns','Requests/1,000','Success/100 reviews','Corrections/1,000']
rawtable=raw_display.to_markdown(index=False,disable_numparse=True)
sens=[]
for method,label in [('overlap_context','Context overlap'),('overlap_history','History subset'),('exact_common_cells','Strict common cells')]:
 for role in ['Batter','Defense']:
  s=a[a.method.eq(method)&a.role.eq(role)].set_index('outcome');sens.append(dict(Target=label,Role=role,Request_difference=ci(s.loc['request']),Success_difference=ci(s.loc['success']),Yield_difference=ci(s.loc['yield']),N=int(s.iloc[0].n)))
sens_table=pd.DataFrame(sens).to_markdown(index=False)
paper=f'''# Inventory, Selection, and Correction Yield in MLB’s ABS Challenge System

Aryan Moore · STC220 · Research draft · December 2, 2026

## Abstract

An ABS challenge can be successful without a team correcting many calls overall. This exploratory study compares review frequency, conditional overturn success and realized successful corrections between one and two remaining challenges. The analysis uses188,289 eligible-opportunity proxies from1,339 previously explored2026 MLB regular-season games, separating batting and defensive decisions. Common opportunity weights preserve the identity linking the three outcomes. In the primary covariate-overlap comparison, one remaining challenge is associated with15.87 fewer batting requests and14.48 fewer defensive requests per1,000 opportunities. Defensive conditional success is9.41 percentage points higher(95% CI5.37 to13.46),yet defensive correction yield is5.41 lower per1,000(4.04 to6.78 fewer). Batting success remains uncertain,and batting yield is6.10 lower per1,000. Strict common-cell estimates are much smaller,but that target retains only13.8% of batting and11.0% of defensive observed corrections. The analysis therefore qualifies both a success-rate interpretation and a simple reading of matched robustness. This is a conceptual replication of existing inventory research with a narrow empirical extension in compatible standardization and target-population accounting. It does not identify a causal scarcity effect,optimal conservation or the fraction of all incorrect calls corrected. All findings remain exploratory after extensive prior screening;483 reserved games are excluded.

## 1. Introduction

MLB’s Automated Ball-Strike (ABS) challenge system makes review use part of the game. A player can dispute an adverse ball-strike call, but an unsuccessful review reduces a resource shared by the team’s offensive and defensive decisions. A team holding one challenge may choose different opportunities from a team holding two. Evaluating that behavior requires distinguishing how often it acts from how often its chosen actions succeed.

A high success percentage can describe highly selective reviewing while revealing little about the overall frequency of corrections. Conversely, fewer successful corrections need not imply poor strategy:the future option value of a challenge,confidence in the current call and the value of reversing it all matter. This paper addresses a narrower measured question:how do request frequency,selected success and realized correction yield differ across inventory states,using internally compatible denominators?

The topic and outcomes were selected after a 148-association ABS screen and broader evaluation of100 candidate research questions. All estimates and intervals are consequently exploratory. The integration protocol fixed its additional comparisons after the existing inventory findings were known and before running the added analyses. The protected483 games are not used for confirmation.

The contribution is an empirical accounting comparison and its interpretation. The primary estimates show a defensive success advantage alongside lower correction yield. However,raw and standardized comparisons differ,and stricter support restrictions exclude most observed corrections. These distinctions matter when an analyst interprets a success leaderboard or treats an attenuated matched estimate as the same effect estimated more carefully.

## 2. Related work and contribution

Lee,Han,Lee and Ko’s 2026 preprint already examines final-challenge conservation. Section6.3.3 reports modest inventory separation,most apparent at high observable predicted overturn probability. Our common-target accounting differs from that conditional prediction comparison;the numerical estimates are not direct replications of an identical estimand.[1]

Savant already presents challenge frequency and conditional success,and its advanced leaderboard supplies inventory splits and opportunity/value measures.[2,3] Our realized corrections per adverse-call opportunity is a different denominator from the share of incorrect calls corrected. Official legal-opportunity definitions also expose restrictions that our proxy cannot fully authenticate.[4]

Pascal’s public hitter analysis likewise uses geometry,context and inventory controls with calendar-forward prediction.[5] This paper does not introduce those predictors or compete on prediction accuracy. Its weights use established overlap-weighting ideas rather than a new statistical method.[6]

Accordingly,the study is primarily a conceptual replication with a narrow extension:jointly compatible standardized outcomes,clustered uncertainty and an event-retention audit across role-specific targets. The inspected sources did not contain this exact combined analysis,but that is provisional novelty rather than a verified priority claim. The product identity itself is elementary accounting. The scientific value comes from the measured distinctions it makes visible.

## 3. Data and outcome definitions

### 3.1 Population and reconstruction

The permitted source includes1,942 games:603 previously designated training games and1,339 exploration games. Primary estimates use only exploration observations dated{start} through{end}. The sample includes ordinary tracked regulation called pitches,an adverse original call for the eligible side,and one or two challenges remaining. Batting-side opportunities are original called strikes;defensive opportunities are original called balls. A defensive request may be initiated by a pitcher or catcher;receiver identity is not assumed to identify the initiator.

The resulting sample has58,503 batting opportunities and129,786 defensive opportunities,with2,604 and3,103 reviews,respectively. Of those reviews,1,294 batting and1,799 defensive calls were officially overturned. One additional exploration batting review was officially overturned but lacked valid geometry;it is consistently excluded from all three primary outcomes. All defensive regulation reviews are retained. No opportunity is counted for both sides. Game,plate-appearance and pitch keys are unique. The sample excludes zero-bank calls,which cannot generate a legal request,and extra innings,which have different inventory considerations.

Inventory is recorded before the current decision. Independent replay of566,002 regulation source rows and8,246 reviews finds no discrepancies:a failed review reduces the shared team bank after the current pitch;an overturn preserves it. Original calls are distinguished from final reviewed calls. Strictly lagged review histories are built from the same team-game chronology.

Eligibility remains a proxy. The source excludes possible position-player pitching using a conservative roster rule,and the source games were audited as ABS games. Pitch-specific technical outages and all exceptional restrictions cannot be completely verified. The full denominator flow and source hashes accompany the paper. A known count-sequence anomaly contributes three later defensive nonrequests;its fixed-weight omission changes the primary correction contrast by0.0012 per1,000,without changing selected success.

### 3.2 Compatible outcomes

Let A indicate an actual challenge and Y indicate an official successful correction,with Y≤A. For state s,define request frequency R_s=P(A=1|opportunity,s),conditional success Q_s=P(Y=1|A=1,s),and correction yield C_s=P(Y=1|opportunity,s). Then

$$C_s=R_sQ_s.$$

Request frequency and yield are reported per1,000 eligible-opportunity proxies. Conditional success is reported per100 actual challenges. Correction yield measures realized official changes across all measured opportunities. It does not measure the fraction of all incorrect calls corrected,and does not require declaring unreviewed calls correct or incorrect.

**Table1. Raw counts and rates.** Inventory is measured before the decision.

{rawtable}

## 4. Statistical methods

### 4.1 Standardization and working questions

The working questions are whether one remaining challenge is associated with fewer requests,higher selected success and a net change in correction yield. These are descriptive questions selected after substantial exploration,not prospectively registered confirmatory hypotheses. Yield has no automatic direction because its frequency and success components can move oppositely.

The primary comparison weights observations toward a covariate-overlap population. Estimate e(X)=P(one remaining|X);give one-bank observations weight1−e(X) and two-bank observations weight e(X). Covariates reproduce the existing context/geometry design:inning,count×stance,score,outs,bases,month,opposite bank,hands,workload,PA order,zone height,current type/speed,flexible location and oriented-margin terms. Penalized batter,pitcher,receiver,team and home-club park-proxy effects are included. Current review outcomes and future game states are excluded.

Bank propensity uses fixed C=1 ridge logistic loss,without hyperparameter search. Balance and effective sample sizes are checked. The target emphasizes covariates represented in both states;it is not the whole league under a hypothetical change in inventory. Maximum absolute standardized feature differences fall from0.659 to0.025 for batting and0.664 to0.016 for defense. Residual imbalance and limited support remain.

For each bank,the same opportunity weights calculate R_s=ΣwA/Σw and C_s=ΣwY/Σw. Conditional success is then Q_s=C_s/R_s=ΣwY/ΣwA. This gives exact internal compatibility. Multiplying a separately standardized selected-success regression by an independently standardized request estimate would generally fail to describe the same weighted population.

### 4.2 Dependence,multiplicity and sensitivity

Joint influence calculations incorporate fitted-weight uncertainty and empirical target variation,and propagate their covariance to ratios and contrasts. Standard errors use game,actor,pitcher,batter,team and selected crossed-cluster covariance candidates,retaining the largest marginal variance and t(29). These are working clustered intervals;ridge bias,preprocessing uncertainty,unmeasured confounding and exploratory selection are not eliminated. The same convention is used for raw and standardized outcomes. Rate-ratio intervals use a log scale.

Six primary role-by-outcome differences receive Holm adjustment;simultaneous intervals are supplied separately. This local correction does not cover every historical search in the repository. Pointwise95% intervals remain useful descriptive uncertainty summaries rather than guarantees after all model and topic selection.

Three prespecified accounting sensitivities compare context-only overlap,a history-restricted overlap population,and strict common cells. The history target requires at least one earlier successful team review and more than10 own-team adverse opportunities since the last review;it additionally adjusts successful-review count,opportunity order and elapsed gap. Strict cells use inning,count/stance,margin and score bands,requiring at least5 opportunities and3 games in each state. Harmonic cell weights define its common target. These restrictions change the population.

Separate selected-success regressions compare context-only and geometry-conditioned specifications while holding three participant effects fixed. Existing boundary,within-actor-game,participant and calendar-half sensitivities are retained in the supplement. No new broad search was performed.

## 5. Results

### 5.1 Raw and standardized comparisons

Raw batting requests are45.57 per1,000 with one remaining and44.09 with two. Raw batting success is46.62% versus50.95%,and correction yield is21.25 versus22.46 per1,000. Thus an unadjusted request comparison alone would not reproduce the earlier adjusted request finding.

Defensive raw requests are19.99 versus25.49 per1,000. Selected success is58.31% versus57.87%,while correction yield is11.66 versus14.75. The raw success difference is small. Different inventory states occur in different innings,counts and game histories,so these rates answer a composition-sensitive descriptive question.

**Table2. Primary overlap-standardized outcomes.** Entries show estimates with95% clustered intervals. Differences are one minus two;ratios are one divided by two.

{primary_table()}

The standardized request contrast is−15.87 per1,000 batting and−14.48 defensive. Defensive success is9.41 percentage points higher,but correction yield is5.41 per1,000 lower. Batting success is2.27 points higher with an interval spanning zero,and batting correction yield is6.10 per1,000 lower. Both role-specific request/yield contrasts and the defensive success contrast survive the local six-test Holm adjustment. Separate significance patterns do not establish a formal interaction between roles.

Relative to the two-bank overlap means,requests are27.3% lower for batting and43.8% lower for defense. Yield is23.5% and33.1% lower,respectively. Defensive conditional success is19.1% higher in relative terms. These are descriptive rate ratios under the chosen weighting,not estimates of how a team would respond if its bank were externally changed.

![Figure1. The three outcome denominators.](figures/01_three_outcomes.png)

Figure2 summarizes the alternative targets discussed in Section5.3.

![Figure2. Target-population sensitivity.](figures/02_target_sensitivity.png)

### 5.2 Does selected success compensate for frequency?

The accounting answer in the primary target is no. A symmetric decomposition writes

$$C_1-C_2=(R_1-R_2)(Q_1+Q_2)/2+(Q_1-Q_2)(R_1+R_2)/2.$$

For defense,the frequency component is−7.84 corrections per1,000 and the success component is+2.43,leaving−5.41. The positive component offsets about31% of the negative component at the point estimates;that fraction is descriptive and is not given a precise policy interpretation. Keeping the one-bank request rate while reaching the two-bank yield would require about88.0% selected success,compared with the measured58.8%. This is an arithmetic comparison at fixed rates,not a decision-confidence recommendation.

The corresponding batting components are−7.25 and+1.14,with an uncertain success component. The net yield interval is more directly informative than separately interpreting two component p-values. Neither decomposition identifies causal pathways.

![Figure3. Symmetric correction-yield accounting.](figures/03_yield_accounting.png)

### 5.3 Geometry,selection and shared support

The original geometry-adjusted request coefficients reproduce exactly:−1.55 batting and−1.30 defensive percentage points. The context-only selected-success coefficients also reproduce,including the9.49-point defensive result. With three participant controls,the context-only defensive coefficient is+11.39 points(95% CI4.20 to18.58). Adding geometry with those same controls gives−0.19(−0.69 to+0.30).

This does not conflict with the standardized defensive success advantage. Opportunity balancing makes the available weighted call distribution more comparable;selected reviews can still come from different parts of that distribution. Conditioning on geometry within the selected reviews instead asks about residual overturn performance for similar measured pitches. Geometry agrees with official success on99.96% of reviewed batting calls and99.97% of reviewed defensive calls,so little residual outcome variation remains. The result qualifies a superior-judgment interpretation;it does not disprove selection toward favorable calls or validate correctness on every unreviewed pitch.

**Table3. Prespecified sensitivity contrasts.** Request/yield units are per1,000 opportunities;success units are percentage points. These are different target populations.

{sens_table}

The strict target retains71.1% of batting and88.5% of defensive opportunities,but only24.5%/25.7% of actual reviews and13.8%/11.0% of successful corrections. Its correction contrast is−1.11 per1,000 batting(−2.64 to+0.43) and−0.69 defense(−1.24 to−0.13). The smaller absolute contrast partly reflects a population in which actual correction events are uncommon. It cannot be read automatically as the original effect estimated with stronger adjustment.

History-restricted defensive yield remains lower by7.06 per1,000,while its success difference is less precise. The batting history-restricted yield interval crosses zero. Balance is weaker and effective review counts are smaller in these targets. A uniform quantitative effect across specifications is not established.

![Figure4. Conditioning and event retention.](figures/04_selection_and_support.png)

### 5.4 Follow-up behavior and baseball scale

The earlier next10-opportunity result reproduces:181/972 eligible first-review exploration anchors challenge again after a failure leaves one,versus346/1,310 after an overturn retains two(18.62% versus26.41%). This mixes subsequent batting and defensive opportunities for the same team. It is a team-game follow-up outcome,not another estimate of the primary request rate. First-review result and resulting bank are inseparable,and requiring enough later opportunities selects the cohort.

For a magnitude benchmark,the observed positive-bank opportunities average approximately3,539 batting and7,851 defensive opportunities per162 team-games,including1,002 and2,258 at bank1. Scaling the primary correction contrasts over the observed bank1 exposure gives about−6.1 batting corrections(−8.9 to−3.4) and−12.2 defensive corrections(−15.3 to−9.1). Scaling across the entire measured exposure gives−21.6 and−42.5. These are arithmetic illustrations with exposure held fixed,not forecasts of the corrections caused by conservation. A policy would change bank depletion,future decisions and opportunity distributions;the present study does not model that process or translate corrections into runs/wins.

## 6. Discussion

The central lesson is that selected success and realized correction yield answer different baseball questions. In the main overlap population,defensive reviews with one remaining succeed more often but occur sufficiently less often that correction yield is lower. This measured pattern is compatible with selectivity. It does not establish whether the resulting decisions are strategically good or bad.

The analysis also changes how robustness should be interpreted. The raw batting request direction reverses under adjustment,and strict support restrictions retain a small share of realized corrections despite retaining most defensive opportunities. An analyst should therefore inspect which events remain,not only how many rows remain. A matched estimate may be well defined for its retained target while having limited relevance to the review opportunities that motivated the original question.

There are two distinct uncertainties:uncertainty about the contrasts within a working target,and uncertainty about which target is relevant to baseball decisions. Small standard errors cannot settle the latter. Reporting compatible denominators,rate levels and event retention is a practical way to make the distinction visible.

This paper offers a manageable course contribution by making those distinctions explicit in reproducible data. Its originality is modest. It extends the empirical interpretation of established inventory analysis rather than discovering conservation or introducing a new metric. The added information is the magnitude and target dependence of the joint outcome pattern,with an audit showing why the initial success headline requires qualification.

## 7. Limitations

**Endogeneity and selection.** In regulation,one remaining follows a previous failed review. That failure can affect confidence,feedback,umpire interaction and subsequent willingness to challenge. Inventory and cumulative failure history are mechanically linked. Measured context and lagged-history controls cannot separate those mechanisms or recover private confidence. Conditional success further selects which pitches were reviewed. Unmeasured umpire/game factors may remain.

**Measurement and support.** Opportunity eligibility is a proxy;pitch-specific outages and every exceptional legal restriction are not authenticated. Position-player and park measures are proxies. Geometry has rounding/measurement limitations,and reviewed-pitch agreement does not validate all unreviewed calls. Overlap weights deliberately emphasize supported regions;roughly17% of batting and16% of defensive rows have fitted bank propensities outside[.05,.95]. Matching and history restrictions change the population and remove many realized events.

**Statistical scope.** Model selection followed extensive exploration. Local Holm correction does not undo earlier searches. Ridge fitting,finite clusters and fixed preprocessing create uncertainty beyond the reported first-order intervals. The largest-candidate cluster rule is a working safeguard,not an exact guarantee. Calendar subsets are already inspected observations,not independent replication. The protected483 games remain excluded.

**Decision value.** Realized corrections per opportunity does not count missed corrections,measure all umpire errors,weight calls by run expectancy or establish optimal review allocation. Higher precision can coexist with rational conservation. The team-season conversions illustrate magnitude and require no causal interpretation;they do not simulate an implementable inventory policy.

## 8. Conclusion

The primary common-opportunity comparison associates one remaining challenge with lower request frequency and correction yield for both roles,and higher selected success for defense. The success gain does not fully offset the frequency difference in that target. Strict matching gives much smaller absolute yield differences while discarding most observed corrections. A useful ABS analysis should therefore report request frequency,conditional success and correction yield together,and state which opportunities and actual events its standardization represents. This exploratory replication/extension supports that reporting lesson;it leaves the causal and strategic value of conserving a challenge unresolved.

## References

1. Lee, K., Han, G., Lee, S., and Ko, J. (2026). *When the Strike Zone Becomes Algorithmic: Umpire Judgment and Player Challenge Decisions under AI Review*. arXiv:2609.25525v1. Preprint. [Primary text](https://arxiv.org/html/2609.25525v1).
2. MLB Baseball Savant. *ABS Challenge Dashboard*. [Official page](https://baseballsavant.mlb.com/abs). Accessed December 2, 2026.
3. MLB Baseball Savant. *ABS Challenges: Advanced Leaderboard*. [Official definitions/interface](https://baseballsavant.mlb.com/leaderboard/abs-challenges). Accessed December 2, 2026.
4. MLB Baseball Savant. *ABS Metrics Documentation*. [Official definitions](https://baseballsavant.mlb.com/abs-metrics-documentation). Accessed December 2, 2026.
5. Pascal Institute. (2026). *ABS Challenge-Decision Methodology*. [Methods](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/). Public analysis; accessed December 2, 2026.
6. Li, F., Morgan, K. L., and Zaslavsky, A. M. (2018). Balancing Covariates via Propensity Score Weighting. *Journal of the American Statistical Association*, 113(521), 390–400. [DOI](https://doi.org/10.1080/01621459.2016.1260466).

## Reproducibility and supplementary material

The accompanying package contains the frozen integration protocol,source hashes,denominator audit,complete148-test record,exact source-model reproduction,raw/weighted rates,all target sensitivities,feature balance,effective sample sizes,accounting components,season-scale conversions and independent verification. See `reproduction.md`,`data_denominator_audit.md`,`methods.md` and `tables/`. Results were generated from whitelisted preserved caches;no reserved outcomes or full-season leaderboard records entered the analysis.
'''
write('paper_draft.md',paper)
write('README.md','''# ABS inventory/selectivity paper

**GO for an exploratory STC220 replication-and-extension paper.** Read [decision_report.md](decision_report.md) for the gate and [paper_draft.md](paper_draft.md) for the complete manuscript.

The primary common-weight comparison finds higher selected defensive success with one remaining,but fewer actual corrections per opportunity. Strict common support greatly changes the population and retains few observed corrections. These findings support a reporting/interpretation contribution with modest originality. Inventory conservation and frequency/success metrics are established prior art.

- [Unified three-outcome table](tables/unified_three_outcomes.md):raw and standardized levels,contrasts,relative differences and95% intervals.
- [Data and denominator audit](data_denominator_audit.md):replay,eligibility,history,source reproduction and retained events.
- [Methods](methods.md) and [robustness table](tables/robustness.md).
- [Literature comparison](literature_comparison.md) and [contribution statement](research_contribution.md).
- [Reproduction](reproduction.md),scripts,source manifest and verification in `logs/`.
- Four publication figures in `figures/`,each PNG and SVG;captions in `figure_captions.md`.

All findings remain exploratory after earlier searches. The483 reserved games remain untouched. Source datasets and earlier outputs are preserved. The manuscript is a research draft requiring author review and course-format checks before submission.
''')
write('figure_captions.md','''# Figure captions

**Figure1. Inventory and three outcome denominators.** Raw and overlap-weighted levels for one/two remaining challenges,separately by role. Requests and actual corrections use the opportunity denominator;success uses actual weighted requests. Pointwise95% clustered intervals. Raw and weighted targets differ;separate state-interval overlap is not a test of the paired contrast.

**Figure2. Target sensitivity.** One-minus-two contrasts under raw,geometry/context overlap,context-only overlap,history-restricted overlap and strict-cell weighting. Intervals are pointwise95%. Restrictions change the target,not merely estimator precision. Local six-test Holm results concern the primary overlap comparison and do not cover all historical exploration.

**Figure3. Correction-yield accounting.** Symmetric frequency and success components for the primary overlap target,sum exactly to the net yield difference. Only the net has a plotted95% interval;component intervals are tabulated. The success component only partly offsets frequency at the defensive point estimates. Accounting terms do not identify causal pathways.

**Figure4. Geometry conditioning and event retention.** Left:context-only and geometry-conditioned selected-success contrasts with the same three participant effects. Geometry nearly determines the observed ruling,so conditional residual differences address a different question from opportunity-standardized selected success. Right:strict-cell retention of opportunities,reviews and successful corrections. Retained row counts substantially exceed retained review/correction fractions.
''')
write('reproduction.md','''# Reproduction

Run from the repository root with the existing `analysis/.venv`. Every script writes only inside `abs_inventory_paper/`;source packages are imported/read without modification. The frozen whitelist is checked before analysis caches are used. No database query,new MLB download,leaderboard data extraction or reserved-outcome access is required.

```sh
# Fresh package only;refuses to overwrite an existing frozen protocol.
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/freeze.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/audit_prepare.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/coverage_audit.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/reproduce.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/reproduce_three_participants.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/unified.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/support_tables.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/verify_analysis.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/audit_report.py
MPLCONFIGDIR=/private/tmp/stc220_inventory_paper_mpl OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/figures.py
# Review/retain the recorded paper gate before constructing a manuscript.
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/build_paper.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/format_markdown.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_inventory_paper/scripts/final_verify.py
```

For the current frozen package,skip `freeze.py`. The manuscript builder requires a recorded GO gate and passed analysis verification;it cannot silently create a draft under NO-GO. The gate,contribution and literature documents are authored assessments rather than outcome-generated decisions. Their content is preserved with artifact hashes.

Inputs are the original whitelisted inventory-discovery caches and result tables,the original context/geometry/fixed-effect infrastructure,the existing covariance implementation and the unchanged game split. Full paths and SHA256 values are in `logs/input_manifest.json`. The data audit independently replays regulation inventory,checks original outcome denominators/review keys,rebuilds next10 outcomes,and verifies all148 original multiplicity results without refitting148 models.

Six existing fits were reproduced:two role-specific opportunity models,two context-only selected-success models and two existing three-participant selected-success checks. Two prespecified geometry-conditioned selected sensitivities and six fixed bank-propensity fits complete the added models. No predictive search or further hypothesis expansion follows the paper gate. Known-PA omission is a fixed-weight point check only. An initial incomplete weighting run required a stable endpoint calculation and Newton convergence check for the same objective;see `logs/execution_notes.json`. Its interim artifacts were superseded.

Joint four-probability influence records and opportunity weights are saved per method/role in `logs/weights_*.pkl.gz`. They support independent recalculation of rates,identities,paired contrasts and clustered intervals. Propensity models store feature names,coefficients,balance and optimization/gradient diagnostics. Exact-cell support and harmonic-weight influences are reproduced independently. The verification logs distinguish analysis checks from final artifact/figure checks.

The package preserves all3,063 earlier files covered by the size/mtime snapshot;critical inputs additionally have SHA256 checks. This is a declared-workflow audit,not an operating-system proof of all possible file accesses. The483 reserved IDs are used solely to check exclusion. All study outcomes remain exploratory;the saved manuscript does not claim independent confirmation.

Before submission,the author should review the paper's assumptions and wording,verify citations and course formatting,and confirm that the course accepts an exploratory replication/extension. Independent confirmation and policy valuation are future projects,not missing models to keep running now.
''')
dump('logs/manuscript_build.json',dict(gate='GO',analysis_status='PASS',paper_sha256=sha(OUT/'paper_draft.md'),draft_words=len(paper.split()),source_dates=[start,end],paper_written_after_gate=True,prior_files_preserved=preserve()))
print('Wrote complete manuscript after GO gate;',len(paper.split()),'words;earlier files preserved')
