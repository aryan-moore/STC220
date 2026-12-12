"""Build the final scientific assessment, explicit evidence ledger and readable report."""
from baseline import *
import html, shutil, re
def read(name):return pd.read_csv(R/(name+'.csv'))
def write(name,text):(OUT/name).write_text(text.strip()+'\n')
def ci(r,scale=1):return f'{scale*r.estimate:.2f} [{scale*r.game_low:.2f}, {scale*r.game_high:.2f}]'
def table_html(q):return '<div class="table">'+q.to_html(index=False,escape=True,border=0,float_format=lambda v:f'{v:.4g}')+'</div>'
def main():
 est=read('model_estimates');cv=read('cv_metrics');raw=read('raw_request_estimates');rep=read('primary_reproduction');interaction=read('interaction_assessment');support=read('support_ladder');composition=read('support_composition');value=read('potential_value');vci=read('potential_value_intervals');bridge=read('target_bridge')
 modelnames={0:'M0: inventory only',1:'M1: essential context',2:'M2: context + continuous geometry',3:'M3: M2 + inventory/location'}
 comparison=[]
 for role in ['Batter','Defense']:
  for model in range(4):
   r=raw.query('role==@role and quantity=="difference"').iloc[0] if model==0 else est.query('role==@role and model==@model and region=="all" and target=="pooled" and quantity=="difference"').iloc[0]
   v=cv.query('role==@role and model==@model').iloc[0];comparison.append({'Role':role,'Model':modelnames[model],'Request difference / 1000 [95% CI]':ci(r,1000),'Target':'observed group-specific distributions' if model==0 else 'same pooled role opportunities','OOF log loss':v.logloss,'OOF Brier':v.brier,'OOF AUC':v.auc})
  r=rep.query('role==@role and method=="overlap_geometry" and outcome=="request_difference"').iloc[0]
  comparison.append({'Role':role,'Model':'Original overlap weighting','Request difference / 1000 [95% CI]':f'{r.estimate:.2f} [{r.source_ci_low:.2f}, {r.source_ci_high:.2f}]','Target':'original modeled overlap; original CI convention','OOF log loss':np.nan,'OOF Brier':np.nan,'OOF AUC':np.nan})
 save('five_model_comparison',comparison)
 # Concise and complete sensitivity ledgers retain units, estimands and provenance.
 sensitivity=[]
 def add(family,role,method,outcome,target,v,lo,hi,units,source):sensitivity.append({'family':family,'role':role,'method':method,'outcome':outcome,'target':target,'estimate':v,'ci_low':lo,'ci_high':hi,'units':units,'source':source})
 for r in est.query('region=="all" and quantity=="difference"').itertuples():add('request regression',r.role,modelnames[r.model],'request difference',r.target,1000*r.estimate,1000*r.game_low,1000*r.game_high,'requests /1000','model_estimates.csv; game CI; h uncertainty fixed')
 old=pd.read_csv(ROOT/'abs_methods_extension/results/weighting_estimates.csv')
 for r in old[old.outcome.isin(['request_difference','yield_difference','success_difference'])].itertuples():add('previous weighting',r.role,r.method,r.outcome,'full opportunities' if r.method in ['full_standardization','doubly_robust_full'] else ('strict rows, method-dependent weights' if 'selected' in r.method or 'strict' in r.method or 'fixed_fit' in r.method else 'original overlap'),r.estimate,r.ci_low,r.ci_high,r.units,'abs_methods_extension/results/weighting_estimates.csv; reused')
 for r in interaction.itertuples():add('spatial specificity',r.role,'M3 versus M2',r.contrast,'pooled role opportunities',r.estimate,r.game_low,r.game_high,'log odds difference' if 'log_odds' in r.contrast else 'OOF log loss difference','interaction_assessment.csv')
 for r in vci.itertuples():add('potential value',r.role,str(r.bank),r.quantity,'pooled exact cohort; descriptive',r.estimate,r.game_low,r.game_high,'modeled run equivalents /1000','potential_value_intervals.csv; fixed probability/value inputs')
 for r in support.itertuples():
  for outcome in ['pitch_coverage','request_coverage','correction_coverage']:add('support coverage',r.role,r.rule,outcome,'rule-specific',getattr(r,outcome),np.nan,np.nan,'fraction of observed cohort', 'support_ladder.csv; finite cohort count')
 policy=pd.read_csv(ROOT/'ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/results/calibrated_policy_comparison.csv')
 for r in policy.query('policy=="Expected-value rule" and contrast=="Minus fixed 0.50"').itertuples():add('policy sensitivity','Both',r.scenario,'EV minus fixed .50','1338 completion-proxy games; fixed recorded sequence',r.estimate,r.ci_low,r.ci_high,'modeled run equivalents /team-game','prior calibrated_policy_comparison.csv; conditional bootstrap CI')
 save('sensitivity_consolidated',sensitivity)
 shutil.copy2(ROOT/'ABS_METHODS_AUDIT_2026_12_08/results/sensitivity_consolidated.csv',R/'historical_sensitivity_ledger.csv')
 # Reuse full prior edge comparisons; no new independent subgroup testing.
 edges=[]
 for role in ['Batter','Defense']:
  q=pd.read_csv(ROOT/f'abs_spatial_challenge_extension/results/adjusted_differences_{role}.csv');q=q.query('kind=="edge"');q['status']='reused exploratory; different richer request model';edges.append(q)
 save('spatial_edge_sensitivity',pd.concat(edges))
 literature=[
 {'Reference':'MLB Baseball Savant ABS metrics (official, 2026)','Prior methods/findings':'Opportunity denominators; expected challenges include location, inventory and context; run-based metrics.','We reproduce':'Opportunity-based accounting and geometry/context/inventory associations.','We extend':'Local event-coverage audit and matched estimator comparisons.','Potential contradiction':'None established; no official-metric head-to-head validation.','Cannot claim novel':'Expected challenge modeling, missed-value concept or run valuation.','Source':'https://baseballsavant.mlb.com/changelog/2026-02-26-abs-challenge-dashboard-leaderboard'},
 {'Reference':'Lee, Han, Lee & Ko (2026), arXiv:2609.25525, preprint','Prior methods/findings':'Section 6: geometric/observable-information overturn predictions, monthly walk-forward evaluation, inventory-specific usage curves; modest inventory separation.','We reproduce':'Request use rises with overturn-favorable geometry; many opportunities passed.','We extend':'Formal common-odds versus location-interaction comparison and coverage diagnostic.','Potential contradiction':'Larger adjusted gaps here are not a contradiction: populations, covariates and information axes differ.','Cannot claim novel':'Inventory-conditioned geometry/selectivity question or unchallenged favorable calls.','Source':'https://arxiv.org/html/2609.25525v1#S6'},
 {'Reference':'Pipping-Gamon, Sissman, Dodson & Wyner (2026), arXiv:2610.39452, preprint','Prior methods/findings':'Pooled count/role margin priors, perceived-location uncertainty, run expectancy, dynamic future costs; 983 later games. Reported modeled gain 0.084 runs/game [0.065,0.103].','We reproduce':'Same immediate benefit versus future-inventory cost logic.','We extend':'Calibration and information-assumption audit of our own implementation.','Potential contradiction':'Our tracking/calibration scenarios are different; no valid policy superiority comparison.','Cannot claim novel':'Dynamic optimal challenge boundary or success/value tradeoff.','Source':'https://arxiv.org/html/2610.39452v1'},
 {'Reference':'Li, Morgan & Zaslavsky (2018), JASA 113:390-400','Prior methods/findings':'Balancing weights and bounded overlap weights target a covariate-overlap population.','We reproduce':'One group weighted by 1-e, the other by e.','We extend':'An ABS-specific event-coverage application, not a weighting method.','Potential contradiction':'No; ridge does not inherit every exact-balance property of unpenalized logistic weighting.','Cannot claim novel':'Overlap weighting or target-population dependence.','Source':'https://doi.org/10.1080/01621459.2016.1260466'},
 {'Reference':'Crump, Hotz, Imbens & Mitnik (2009), Biometrika 96:187-199','Prior methods/findings':'Limited-overlap restrictions optimize precision for a changed population under stated assumptions.','We reproduce':'Restrictions change the estimand.','We extend':'Quantify actual correction events lost in this ABS cohort.','Potential contradiction':'None; their propensity rule does not justify our five-pitch/three-game exact-cell heuristic.','Cannot claim novel':'Common-support problems or population restriction.','Source':'https://doi.org/10.1093/biomet/asn055'}]
 save('literature_comparison',literature)
 evidence=[
 ['One remaining is associated with fewer adjusted requests in both roles.','M1/M2/M3 on identical pooled opportunities; original OW; new game folds.','M2 batting -11.82; defense -11.56 requests/1000.','Game: [-15.14,-8.49]; [-13.10,-10.01].','Raw batting +1.48; conditioning is material. Team CIs retain direction; magnitude changes with target.','Replication of existing inventory research.','Quantifies request frequency, not optimal behavior.','Robust adjusted association within examined models; exploratory.','Yes: central result, explicitly associative.'],
 ['Higher selected defensive success can coexist with fewer official corrections.','Original compatible opportunity weights; broad full-standardization/AIPW sensitivities.','Success +9.41 percentage points; yield -5.41/1000.','Original working CIs [5.37,13.46] pp; [-6.78,-4.04]/1000.','Raw success +0.44 pp uncertain; selected geometry and target matter. Fine cells change population.','Known accuracy/value distinction; this is a compatible empirical accounting.','Success rate alone cannot grade challenge performance.','Preliminary adjusted empirical contrast; accounting identity robust.','Yes: attach target, denominators and limits.'],
 ['Strict cells suppress event coverage and change the comparison population.','Independent exact mask, support ladder, retained/excluded rates and fixed-fit bridge.','88.54% pitches, 25.68% requests, 11.01% corrections retained; target shift +4.97/1000.','Coverage exact; paired original shift CI [3.66,6.28]/1000.','Drop distance cells: 98.05% corrections retained; coarse: 95.89%.','Application of known population-restriction issue.','Audit event coverage as well as pitch coverage.','Robust methodological diagnostic; not a behavioral discovery.','Sensitivity box/appendix only.'],
 ['Scarcity changes location preferences beyond a common odds shift.','Direct interaction contrast and five-fold M3-M2 comparison; older richer model sensitivity.','Clear-minus-borderline odds-shift contrast -0.094 batting; -0.164 defense.','Game log-odds CIs [-0.410,0.223]; [-0.410,0.081].','Larger absolute risk gaps also appear in M2; new and prior interactions worsen mean CV scores.','Broad question already in Lee et al.','No stable change in private decision threshold established.','Inconclusive; not evidence of no spatial variation.','No positive claim; optional honest null/uncertainty note.'],
 ['Players with one remaining pass up disproportionately more valuable calls.','M>1 unchallenged value accounting on same cohort, with fixed historical values/probabilities.','One-minus-two potential pB burden: +0.423 batting; +0.087 defense run equivalents/1000.','Game [-0.110,0.956]; [-0.103,0.278]; fixed-input uncertainty only.','Composition-sensitive; transport to unreviewed calls and player information unverified.','Potential missed-value analysis already exists in Savant and policy literature.','Useful case-review candidates; cannot grade decisions.','Inconclusive.','No strong claim; appendix description only.'],
 ['Strict restriction proves the original association was spurious.','Fixed fitted weights on changed target; refit/cell bridge.','-5.41 becomes -0.44 corrections/1000 on a different population.','Restricted CI [-1.07,0.19], not evidence of equivalence.','Population shift explains most movement; bias ranking unidentified.','Consistent with estimand literature, not proof of deconfounding.','Avoid choosing an estimate because it becomes small.','Methodological artifact of population restriction; bias conclusion unsupported.','Remove.'],
 ['Our EV policy establishes excessive conservation or actual wins gained.','Prior calibration revision, selection/information scenarios and fixed-pitch replay.','Calibrated advantage over fixed .50: 0.00118 run equivalents/team-game.','Working joint interval [0.000446,0.001713]; model assumptions excluded.','Raw version 0.0272; assumed information widths move results far more than sampling uncertainty.','Dynamic policy already studied; no novelty or deployability established.','No valid strategic grading or wins estimate.','Unsupported; retain only a model-based illustration.','Remove policy superiority and irrationality claims.']]
 columns=['Research claim','Supporting evidence','Effect size','Confidence interval','Sensitivity to methodology','Relationship to prior literature','Baseball relevance','Strength of evidence','Whether the claim belongs on the poster']
 save('final_evidence_table',pd.DataFrame(evidence,columns=columns))
 assessment='''The project is credible as an exploratory replication and measurement audit. It does not currently support a novel causal or strategic discovery. The requested course correction should simplify the central question, demote the fine-support result, and remove claims about excessive conservatism, changed private confidence thresholds and wins gained.

The strongest presentation question is: How does challenge availability relate to request frequency and realized correction yield, and why is success among selected reviews an incomplete performance measure? This chooses the availability/behavior direction. The value and spatial extensions remain checks, not additional headline projects.

Three defensible findings survive. First, the simple context-plus-geometry model associates one remaining challenge with 11.82 fewer batting requests and 11.56 fewer defensive requests per 1,000 opportunities. Game-clustered 95% intervals are [-15.14,-8.49] and [-13.10,-10.01]. The raw batting difference is +1.48, so context adjustment matters and the result cannot be described as universally visible in raw behavior. Second, the original overlap comparison has 9.41 percentage points higher selected defensive success but 5.41 fewer official corrections per 1,000 opportunities; this is a target-specific association, not evidence that conservation is a mistake. Third, the strict support rule keeps 88.54% of defensive calls but only 11.01% of corrections. That is a reproducible consequence of the comparison design, not a discovered baseball mechanism, and belongs in sensitivity material.

There is no demonstrated benefit from adding inventory-location interactions to the simpler geometry model. Their larger absolute gaps on favorable pitches do not by themselves establish different spatial preferences. Potential unrequested value is measurable only under modeling assumptions; the inventory difference is inconclusive. A more elaborate policy does not become a better contribution merely because it is sophisticated.

The original high-dimensional availability model also shows substantial fit optimism: grouped calibration slopes are about 0.46 batting and 0.41 defense. Its fold-fitted weights still preserve the main outcome directions and reasonable measured balance. This supports simplifying the baseline and qualifying the original validation, rather than declaring all weighted results invalid.

Novelty is limited. Public work already studies expected challenges, inventory-conditioned geometry, missed potential value and dynamic challenge allocation. The narrow contribution is a transparent same-cohort comparison, compatible request/success/correction accounting, and an event-coverage audit. No publication-priority claim is warranted.

All 483 reserved games remain closed. This entire research line follows substantial exploration, including a 148-test inventory analysis and multiple project screens. A protocol written now prevents further drift; it cannot turn these observations into independent confirmation. This audit writes only its new folder; the existing poster, scientific data, code and result tables retain their initial metadata.'''
 write('01_scientific_assessment.txt',assessment)
 remove='''CLAIMS TO REMOVE

1. Scarcity causes players to become conservative. Inventory is determined by earlier failed reviews; failure, feedback and inventory cannot be separated in these regulation data.
2. Players with one remaining are better at recognizing the same pitches. Higher success among selected reviews is not same-pitch discrimination, and its raw contrast is small and uncertain.
3. Strict matching removes bias or reveals the true effect. It deletes most correction events and estimates a different target.
4. The 0-0 concentration is a newly discovered player strategy. It is mostly the retained sample's event composition under fine cells.
5. Larger probability differences on favorable pitches prove altered location selectivity or a higher private confidence threshold. A common odds shift already produces much of that pattern.
6. Spatial interactions have been proved absent. No predictive improvement is demonstrated; broad shape uncertainty remains, including prior nonzero working Wald diagnostics.
7. Reconstructed unchallenged calls are verified missed ABS corrections. Their rulings are unobserved.
8. Passing up an apparently valuable correction is necessarily a bad decision. Private information, future inventory value and perception are missing.
9. One remaining causes a disproportionate valuable-miss burden. The present modeled burden contrast is imprecise and composition-sensitive.
10. Our policy gains actual runs/wins or proves excessive conservatism. Replay is fixed-sequence and information-dependent; run-equivalent and win values are different.
11. We introduce expected challenge models, optimal ABS policy, overlap weighting or inventory-conditioned geometry. Relevant prior work already exists.
12. Frozen local plans, Holm correction of six results or grouped CV provide independent confirmation after the earlier search. They do not.
13. Individual catcher rankings or coaching judgments from the Feduccia illustration. His favorable one-remaining stratum has only four opportunities.
14. A restricted CI crossing zero demonstrates no effect or equivalence. It does not exclude meaningful associations for that smaller target.'''
 write('claims_to_remove.txt',remove)
 poster='''RECOMMENDED POSTER NARRATIVE - CONTENT ONLY; NO POSTER REDESIGNED

Suggested title: The Last Challenge: Review Success Is Only Part of the Story

Single research question: How do one and two remaining challenges relate to request frequency and realized corrections per eligible adverse call?

Motivation: A high overturn percentage describes only the reviews players choose. It cannot show how often opportunities lead to corrections, and it cannot establish whether saving a challenge is strategically worthwhile.

Data: 1,339 previously explored 2026 regulation games; 58,503 batting called strikes and 129,786 defensive called balls with usable tracking and one/two challenges available. Call this a tracked eligible-opportunity proxy, not complete official legal eligibility. There are 5,707 requests and 3,093 official overturns. Keep roles separate.

Method: Show raw rates, then the fixed simple context-plus-continuous-geometry logistic model standardized to the same pooled opportunities. Describe original overlap results as a separate target. Game-grouped folds assess prediction on previously explored observations; they are not an untouched test set. Display uncertainty and give the full specifications in a handout.

Core result 1: After measured context and geometry adjustment, one remaining is associated with about 12 fewer requests per 1,000 opportunities for both roles. Raw batting behavior does not show the same direction. Use Figure 01.

Core result 2: In the original overlap comparison, defensive requests with one remaining succeed more often (+9.41 percentage points), while official corrections per offered call are lower (-5.41 per 1,000). Present all three denominators together. Higher selected accuracy is not automatically better strategy. These outcomes share weights, so yield = request rate x success among reviews.

One sensitivity box: Fine shared cells exclude most correction events. Retention is 88.5% of opportunities but 11.0% of defensive corrections. Restricting the same fitted weights changes the target and moves the estimate toward zero. This is not evidence that the strict estimate is more credible. Use Figure 03 only as a small diagnostic, not the main discovery.

Limits in visible text: Prior failed reviews determine inventory; causal scarcity and private confidence are unidentified. Unreviewed ABS rulings are missing. All findings exploratory. Prior work already studies inventory and expected challenge value.

Do not give equal space to spatial selectivity and policy optimization. If asked: the location-interaction model did not improve average grouped prediction; modeled valuable-pass differences are inconclusive; strategy needs a defensible information model. Keep Figures 02, 04-06 in backup material.

What this adds: A transparent replication and audit showing why review success, actual correction yield and event coverage must be reported together. The empirical application is useful, but conceptual novelty is modest.

Suggested oral close: We can describe how review behavior and realized corrections differ with remaining inventory. We cannot conclude that conserving the last challenge is irrational. The interpretation depends on which calls and correction events our comparison represents.'''
 write('recommended_poster_narrative.txt',poster)
 operations='''WHAT A BASEBALL OPERATIONS DEPARTMENT CAN LEARN

The useful output is an evaluation discipline: report requests per opportunity, official successes per request, and corrections per opportunity together, with the same target and weights. Monitor how much correction-event coverage an adjustment or support rule retains. A clean-looking analysis of mostly irrelevant called balls can miss the decisions a coach cares about.

The present data support an adjusted inventory/request association and a target-dependent accuracy/correction tradeoff. They can identify geometry-favorable, high-value calls for contextual video review, but do not establish that players saw those calls accurately or should have challenged them. No player grade, policy deployment recommendation, extra wins estimate or claim of a new club metric is justified.

For actionable strategy, obtain complete legal eligibility, official ABS margins for unreviewed pitches, a defensible model of player information, and state-coherent future call/run values. Evaluate a frozen policy on newly authorized independent data. Current grouped folds cannot provide that confirmation.'''
 write('baseball_operations_takeaway.txt',operations)
 # Audit sections are also rendered as a paginated PDF by build_pdf.py.
 sections=[]
 def section(title,paragraphs,table=None,figure=None):
  if table is not None:
   table=table.copy()
   for c in table:table[c]=table[c].map(lambda v:'' if pd.isna(v) else (f'{v:.4g}' if isinstance(v,(float,np.floating)) else str(v)))
  sections.append({'title':title,'paragraphs':paragraphs,'table':None if table is None else table.to_dict('records'),'figure':figure})
 section('1. Scientific decision',[assessment],pd.DataFrame(comparison)[['Role','Model','Request difference / 1000 [95% CI]']])
 section('2. Simplified methodology and validation',[
 'Use M2 as the descriptive request baseline. M0 gives observed inventory-specific proportions; M1 adjusts essential game context; M2 adds continuous geometry; M3 tests whether a common inventory odds shift is insufficient. M1 has 70 parameters, M2 95 and M3 107. The original availability models have 1,813/1,829 coefficients and model P(one remaining), not P(request). Their loss is not comparable with request-model loss.',
 'M1 includes count, inning, outs, runners, team, month, batting/pitching hands, home indicator, opposite inventory and clipped score. M2 adds fixed cubic bases in oriented physical margin and normalized coordinates, a coordinate product and nearest-edge sector. M3 adds 12 inventory interactions with the margin basis and edge indicators. Fit separate roles, fixed C=1 ridge, unpenalized intercept; all scaling/dummy levels learned inside folds. No variable is retained because it is significant.',
 'Every M1-M3 pooled estimate averages both inventory predictions over the same observed covariates. Positive margin favors overturn in reconstructed geometry, with rounded corners and a 1.45-inch ball radius. This is an imperfect physical proxy, not an unobserved ABS ruling. Standardizing current pitch geometry describes a conditional association; geometry can itself respond to inventory.',
 'The same five game folds are used across models/roles. Report out-of-fold log loss, Brier, AUC, calibration intercept/slope, fixed bins and region-by-inventory calibration. Context alone improves prediction; geometry improves it much more. M3 worsens mean loss/Brier. An unstable M0 batting calibration slope reflects near-constant weakly ordered predictions; do not interpret it as a meaningful negative response curve.',
 'New intervals use game-clustered fitted-score plus empirical-target variation. Separate two-way game/team intervals remain in every estimate table. For M2 the team-sensitive request differences are batting [-15.66,-7.97] and defense [-13.20,-9.91] per 1,000. M2 probability ratios are 0.756 [0.694,0.818] batting and 0.584 [0.538,0.629] defense (game CIs). Neither ratio identifies a causal effect.',
 'Original overlap contrasts use normalized weights 1-e for one-remaining rows and e for two-remaining rows. New pooled h=e(1-e) standardization is a target bridge, not an identical finite-sample estimator: M2 gives -13.09/-12.53 requests per 1,000 on this target. Its intervals condition on the saved propensity function; they exclude propensity re-estimation uncertainty. Original intervals and new game intervals use different conventions, which are labeled in the tables.',
 'M1 justifies context adjustment because the raw batting association reverses after accounting for game context. M2 earns its modest added complexity through a substantial predictive improvement and plausible continuous geometry. M3 does not earn a primary role: it adds parameters without demonstrated validation benefit. Original overlap weighting remains useful for compatible request/success/correction accounting and target sensitivity; its complexity is unnecessary for the main descriptive request baseline.'
 ],cv[['role','model','logloss','brier','auc','calibration_intercept','calibration_slope']], '04_grouped_validation.png')
 section('3. Does scarcity change spatial selectivity?',[
 'The evidence is inconclusive for a stable, interpretable change beyond an overall odds shift. Absolute probability gaps grow where requests are common even in M2. That mathematical property cannot be called a change in preferences. The direct clear-minus-borderline inventory log-odds contrasts are -0.094 [-0.410,0.223] batting and -0.164 [-0.410,0.081] defense. These intervals are not narrow practical-equivalence bounds.',
 'The new M3-M2 game-fold log-loss differences are +0.0000589 [-0.000088,0.000217] batting and +0.000283 [-0.000016,0.000830] defense, with positive values favoring M2. Prior richer models also show no average improvement. Existing joint location-block Wald diagnostics can be nonzero (including defense p=0.000082); therefore do not claim every spatial interaction is absent. Statistical association in a large coefficient block and useful stable prediction are different criteria.',
 'The accompanying tables show probabilities, probability ratios and differences for call-favoring far/near, borderline and M>1 regions. The old edge analysis is retained in spatial_edge_sensitivity.csv for above/below and inside/outside boundaries and corners. These edge-specific risk differences have different opportunity compositions and pointwise intervals, and are not proof of different conditional location slopes.',
 'Sparse maps are descriptive: old support-qualified maps retained about half of defensive opportunities but 74.9% of corrections. Unsupported cells were not fitted independently. The earlier selected catcher remains an illustration: four favorable opportunities with one remaining are insufficient for an individual scarcity-response claim.'
 ],interaction[['role','contrast','estimate','game_low','game_high']], '02_spatial_selectivity.png')
 section('4. Common-support course correction',[
 'The original cells use exact inning, count and batting stance, THREE score bands (<-2, -2 through +2, >+2), and EIGHT margin bands. Thus score differential was not matched exactly. There are 5,184 possible cells per role. Five pitches from three games at each inventory is a local representation heuristic, not a precision or exchangeability theorem. It is especially unhelpful for a rare-event target: five calls need not contain any request or correction.',
 'Defense retains 114,908 calls, 797 requests and 198 official corrections. Excluded calls have 107.61 corrections per 1,000 versus 1.72 retained, with 49.52% versus 2.08% borderline and 11.70% versus 0.31% M>1. Retained calls occur later on average (inning 4.79 versus 3.87) and more often at one remaining (29.57% versus 22.50%). Count, inning, geometry and inventory therefore all shift.',
 'Of the 198 retained defensive corrections, 181 (91.4%) occur at 0-0; before restriction it is 482/1,799 (26.8%). This is a selected-event distribution, not evidence that players discovered a first-pitch strategy. Dropping just the distance-cell requirement retains 98.05% of corrections; a coarse context grouping retains 95.89%. Less granular support changes are diagnostic alternatives, not proof that any one mask solves confounding.',
 'Holding the original full weighting fit fixed, defensive yield changes from -5.410 to -0.440 corrections per 1,000; the paired target shift is +4.970 [3.662,6.278]. Refitting on strict rows gives -0.632, and cell weights give -0.688. Most movement precedes refitting. This sequential decomposition is order-dependent and describes a target change, not a causal mediation analysis or a bias estimate. A near-zero restricted contrast is not automatically more credible.',
 'Use continuous regression as the baseline, with explicit model assumptions and local calibration checks. Penalized participant effects in the old rich models borrow information across groups, but are not an empirically validated hierarchical model of different inventory responses. No new hierarchical model is needed within the deadline.',
 'The retained event cells remain sparse: 95.96% of the 916 qualified defensive cells have no correction at either inventory, and 65.28% have no request. For batting, 90.47% of 661 cells have no correction. Their median smaller-inventory group contains 16 defensive or 9 batting pitches, but zero corrections. A pitch-count support rule should not be presented as event-level information adequacy. These summaries reuse the independently reconciled historical cell-event audit.'
 ],support.query('role=="Defense"')[['rule','pitch_coverage','request_coverage','correction_coverage']], '03_support_sensitivity.png')
 section('5. Potential value and the decision boundary',[
 'For M>1 reconstructed inches and no request, there are 2,001 batting and 1,136 defensive potential passes. This is a physically defined review-candidate group, not 3,137 verified missed corrections. Existing training-fitted reviewed-success calibration supplies p; a fixed historical run-expectancy table supplies B. Both the selective-label transport to unreviewed calls and tracking-centered information assumptions remain unverified.',
 'One-minus-two modeled pB burden is +0.423 [-0.110,0.956] batting and +0.087 [-0.103,0.278] defense run equivalents per 1,000 opportunities. Team-sensitive intervals are wider. These are descriptive, composition-dependent differences with fixed probability/value inputs. They do not establish disproportionate valuable misses with one remaining.',
 'New distributions by inning thirds, all 12 counts, location region, edge and inventory are in potential_value.csv. Batting potential-pass burden is about 3.47 per 1,000 in early innings at either inventory and 4.17/3.69 late for one/two. Defense is 1.71/1.27 early and 0.87/0.74 late. Different offered pitches and counts can explain these patterns; no phase-specific causal test is claimed.',
 'In compatible run-equivalent units, review if pB-(1-p)C>0, or p>C/(B+C). Here C is the marginal future value lost on failure, V(k)-V(k-1); success preserves the challenge. At B=0.10, C=0.05/.20/.40 implies thresholds .333/.667/.800. Fixed costs are sensitivity assumptions, not fitted player beliefs. Value_scenarios.csv crosses four costs with raw/calibrated and 1-/2-inch information scenarios without tuning.',
 'The previous replay advantage over a fixed 50% rule fell from about 0.0272 to 0.00118 run equivalents per team-game after calibration. Its working joint interval is [0.000446,0.001713]. Assumed 1-/2-inch uncertainty changes the advantage to about 0.063/0.098. These replay quantities are not actual runs or wins gained: future pitches are held fixed, player information is assumed, and calibration was chosen after diagnostics in already explored data.',
 'The prior win-probability valuation fails local transition sanity checks and is excluded. A generic historical run ruler does not resolve walkoff/game-ending utility. The transparent threshold can illustrate the problem, but cannot establish that saving a challenge was optimal or irrational.'
 ],value.query('dimension=="overall"')[['role','bank','n','potential_unchallenged','mean_B_potential','pB_per1000_opportunities']], '06_decision_assumptions.png')
 section('6. Literature and originality',[
 'The two requested arXiv references were verified at their primary abstract and full-text HTML pages on December 8, 2026. Both are preprints; peer review is not asserted. Official Savant definitions and the expected-challenge model inputs were checked on MLB pages. The comparison below distinguishes a replication from an extension.',
 'The feasible research gap is an evaluation audit on a common tracked cohort: does the request association survive a simple model, and how does strict support alter the actual correction events and target? This is narrower than a new behavioral theory. No exact duplicate of the local event-loss diagnostic was identified in this focused review; absence of a found duplicate is not verified originality.',
 'Our results do not contradict earlier work merely because adjusted associations appear larger. Opportunity populations, geometry, information axes and estimands differ. We did not run a common-data benchmark against Savant or either paper. A more elaborate implementation does not establish a new contribution.'
 ],pd.DataFrame(literature)[['Reference','Prior methods/findings','We extend','Cannot claim novel','Source']])
 section('7. History, identification and uncertainty',[
 'Research history includes an earlier approach-direction proposal, repeated project-selection/causal-feasibility audits, 148 inventory tests, physical-behavior screens (116 main/76 conditional tests), a 100-idea feasibility registry, corner/sequence/paired-role validation, and later spatial and EV follow-ups. The registry did not mean 100 independent tested hypotheses. Multiple questions and narrative choices were developed after related outcomes were known. Protocols now freeze further work; they do not undo this selection history.',
 'Every cohort row with one remaining has exactly one recorded prior failure; every row with two has zero. Adding prior failure as a separate covariate cannot identify an independent inventory effect because these states have structural dependence. Player/team confidence, umpire effects, technical eligibility and game history remain possible confounders. No identified instrument or assignment-valid regression discontinuity emerged from prior feasibility work.',
 'The current cohort excludes zero inventory, extra innings, invalid geometry and nonordinary calls. It answers a positive-inventory regulation question, not total-season access, general ABS accuracy or all MLB decisions. One official batting overturn lacking geometry is excluded consistently. Catcher and pitcher defensive requests must not be conflated with individual catcher behavior.',
 'Review success conditions on choosing to review. Private confidence affects that selection and is not measured; reweighting opportunities does not make all reviewed pitches interchangeable. Current geometry may be downstream of inventory and may differ from the official ABS zone/measurement plane. Official verdicts are known for reviews only. Fit diagnostics cannot repair those identification problems.',
 'All intervals are working approximations conditional on chosen specifications, masks and preprocessing. New ridge intervals exclude shrinkage bias and exploratory-selection uncertainty. New h-target intervals fix the saved propensity. Potential-value intervals fix calibration and run values. Original dependence intervals used a maximum of several covariance candidates and t(29); this is not a guarantee of conservative coverage. The two-way estimates are sensitivities, not a cure for all cross-game player dependence.',
 'No reserved outcomes were opened. The repository authorization is 603 training plus 1,339 exploration games; reserved IDs are read only to assert exclusion. An old proposal mentioning reserved evaluation is not current course authorization. If later explicitly authorized, freeze one primary claim, exact model/penalty/features, metrics, calibration assessment, CI method and one pass/fail criterion before reading them; evaluate once without tuning. Grouped folds here are internal validation only.',
 'Scope of this audit: all pre-existing repository files were indexed by metadata; current opportunity, weighting, spatial, support and EV code/results were traced, and central historical decisions were reviewed. This is not a claim that all 7,878 files or every historical analysis was independently rerun. Earlier reports are sources with their own limitations. The new scripts provide a reproducible bounded check instead of launching every legacy pipeline.',
 'Shared-workspace preservation limitation: prior preview renders, a separate review log and Finder metadata changed during this run. This audit did not write those paths. The changes are recorded in preservation_scope.json; no prior scientific input, code, result table, document or poster metadata changed. Full-workspace immutability is not asserted, and concurrent new research folders are outside this frozen audit.'
 ])
 section('8. Presentation and baseball operations',[poster,remove,operations])
 # Add the new original propensity diagnostics when their bounded job has completed.
 if (R/'overlap_cv_metrics.csv').exists():
  ocv=read('overlap_cv_metrics');oc=read('overlap_cv_contrasts');bal=read('overlap_oof_balance');bf=[]
  for role,g in bal.groupby('role'):bf.append({'role':role,'max_abs_SMD_after_oof':g.smd_after_oof.abs().max(),'features_above_0.10':g.smd_after_oof.abs().gt(.1).sum()})
  save('overlap_balance_summary',bf)
  section('9. Original weighting-model grouped diagnostics',[
 'The original full availability coefficient vector was exactly recovered before fold fitting. This is a propensity model for one remaining, not a request model. The frozen original design/penalty was then fitted in the same five game folds, learning encoders and scales within each training fold.',
 'The grouped check exposes substantial apparent-fit optimism: AUC falls from 0.825/0.817 in sample to 0.691/0.681 out of fold (batting/defense). Calibration slopes are only 0.458/0.411, consistent with overconfident fitted propensities. This is evidence against presenting the original fit as well validated; it does not by itself prove biased outcome contrasts. OOF weights still balance the measured design reasonably (maximum absolute SMD 0.069/0.083; no feature above 0.10).',
 'OOF-weighted request differences are -13.38/-12.77 per 1,000 and correction-yield differences -6.59/-5.72, respectively. These preserve the main directions while changing the fitted target. They are diagnostic point comparisons without newly estimated intervals, not independent replications or a formally superior estimator.',
   'OOF-weighted observed outcomes are a diagnostic sensitivity with fold-specific fits and a changed finite-sample target; no new confidence interval is claimed. Compare their signs and balance with the original overlap estimates, not their propensity loss with request-model loss. Report full-feature balance, not only AUC. Better propensity prediction is not necessarily better causal adjustment.'
  ],ocv)
  sections[-1]['extra_tables']=[oc.to_dict('records'),bf]
 (R/'report_sections.json').write_text(json.dumps(sections,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v)))
 methodstext='\n\n'.join(s['title']+'\n\n'+'\n\n'.join(s['paragraphs'])+('\n\n'+pd.DataFrame(s['table']).to_string(index=False) if s['table'] else '') for s in sections)
 write('02_methods_results_and_course_correction.txt',methodstext)
 css='body{font:16px/1.6 system-ui,sans-serif;color:#203047;max-width:1200px;margin:40px auto;padding:0 24px}h1,h2{line-height:1.2}h2{margin-top:48px;border-top:2px solid #dbe3ea;padding-top:22px}p{white-space:pre-line}a{color:#215f91}.table{overflow:auto}table{border-collapse:collapse;font-size:13px;line-height:1.4;width:100%}td,th{padding:10px;vertical-align:top;text-align:left;border-bottom:1px solid #dbe3ea}th{background:#edf3f7}img{width:100%;margin:20px 0}.note{background:#edf3f7;padding:16px}nav a{margin-right:20px}'
 body='<h1>ABS: final scientific audit and course correction</h1><p class="note">December 8, 2026 | Exploratory throughout | 483 reserved games closed | Existing poster preserved</p><nav><a href="01_scientific_assessment.txt">Concise assessment</a><a href="evidence_table.html">Evidence table</a><a href="results/sensitivity_consolidated.csv">Sensitivity ledger</a><a href="recommended_poster_narrative.txt">Poster narrative</a></nav>'
 for s in sections:
  body+='<h2>'+html.escape(s['title'])+'</h2>'+''.join('<p>'+html.escape(p)+'</p>' for p in s['paragraphs'])
  if s['table']:body+=table_html(pd.DataFrame(s['table']))
  for x in s.get('extra_tables',[]):body+=table_html(pd.DataFrame(x))
  if s['figure']:body+='<img src="figures/'+s['figure']+'" alt="'+html.escape(s['title'])+'">'
 body+='<h2>Final evidence table</h2>'+table_html(pd.DataFrame(evidence,columns=columns))
 body+='<h2>Verified references</h2>'+''.join('<p>'+html.escape(r['Reference'])+'<br><a href="'+r['Source']+'">'+r['Source']+'</a></p>' for r in literature)
 write('audit_report.html','<!doctype html><html><head><meta charset="utf-8"><title>ABS scientific audit</title><style>'+css+'</style></head><body>'+body+'</body></html>')
 write('evidence_table.html','<!doctype html><html><head><meta charset="utf-8"><title>ABS evidence table</title><style>'+css+'</style></head><body><h1>What we can honestly claim</h1>'+table_html(pd.DataFrame(evidence,columns=columns))+'</body></html>')
 readme='''ABS FINAL SCIENTIFIC AUDIT - December 8, 2026

START: audit_report.html for the complete readable audit; 01_scientific_assessment.txt
for the concise decision; final_scientific_audit.pdf for the paginated report.

Requested deliverables:
1. Honest assessment: 01_scientific_assessment.txt.
2. Simple methodology: protocol.txt; 02_methods_results_and_course_correction.txt.
3. Reproducible results: scripts/; results/five_model_comparison.csv,
   model_estimates.csv, cv_metrics.csv, cv_calibration.csv, cv_region_inventory.csv,
   overlap_cv_*.csv and verification.json.
4. Sensitivities: results/sensitivity_consolidated.csv; historical_sensitivity_ledger.csv
   preserves the earlier 653-row provenance ledger; value_scenarios.csv is separate.
5. Literature/originality: results/literature_comparison.csv and report section 6.
6. Findings/claim strength: evidence_table.html and results/final_evidence_table.csv.
7. Six scientific figure families in figures/, each vector PDF/SVG and 300 dpi PNG.
8. Poster narrative: recommended_poster_narrative.txt. No existing poster changed.
9. Remove claims: claims_to_remove.txt.
10. Baseball operations: baseball_operations_takeaway.txt.

All data are existing permitted caches. No raw database or reserved outcomes are read.
Python environment: analysis/.venv/bin/python. From the STC220 repository root:

PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/baseline.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/support_value.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/overlap_cv.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/figures.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/build_pdf.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/verify.py

Do not rerun/freeze the protocol. Its original hash and timestamp are in sources/.
All new outputs stay in this folder. Source caches are not redistributed or standalone.
No uncertainty calculation addresses the whole historical project-selection process.
Grouped validation is internal, not independent confirmation. Sources/ contains the
prior-file inventory, freeze record and explicit extra original-model validation plan.
'''
 write('README.txt',readme)
 print('Reports and explicit claim/literature/sensitivity tables written.',flush=True)
if __name__=='__main__':main()
