"""Phase I: freeze all 100 questions and initial triage before new tests."""
import re
from common import *
SOURCE=Path('/Users/aryanmoore/.codex/attachments/ecb91e5e-ecc9-49ab-bda9-94e01c60642f/Pasted text.txt')
# ID | initial traffic light | measurable outcome | exposure | scope/identification caveat.
SPECS='''
1|G|Official overturn among actual requests|One versus two remaining|Conditional accuracy and selected opportunity mix, not innate perception
2|Y|Request rate and estimated error capture|One versus two remaining|Too conservative requires private confidence and a valid opportunity-cost benchmark
3|Y|Next adverse-call request probability|Prior successful versus failed review at fixed current bank|Review result and inventory are endogenous; observational feedback only
4|Y|Correction stake and unused inventory|Early versus later requests|Waste is a counterfactual-policy claim; describe observed early allocation
5|Y|Estimated incorrect-call capture and correct-call request rate|Players or teams at common contexts|Unchallenged official truth and internal recognition are unobserved
6|G|Context-adjusted final-challenge request gap|Team by last-challenge interaction|Small number of teams; assess stability across time rather than rank noisy extremes
7|G|Role-specific request probability|Own-team leading versus trailing by phase|Score sign must reverse for defense; cannot identify psychological loss aversion
8|G|Official request success|First versus later team-game request order|Later requests are selected and clustered within games and actors
9|R|Attainable counterfactual net game value|Saving rather than using current challenge|Private confidence and future opportunity responses are unidentified
10|Y|Unused final bank with earlier estimated valuable adverse calls|Completed team-game inventory and prior candidates|Requires verified endpoints and model-dependent stakes; not proven missed wins
11|Y|Official success and estimated error capture|Vertical versus horizontal boundary|Observed challenge selection is not pure boundary perception
12|Y|Official batter success and capture|Four batter-relative corners|Corner request counts may be small; distinguish location from perception
13|Y|Official batter success and capture|Batter-relative inside versus outside boundary|Pitcher handedness, selection and distance confounding
14|Y|Official success and error capture|High versus low boundary|Boundary difficulty and selected pitch mix differ
15|G|Distribution and tail share of challenge distance|Batter request status and signed distance|Coordinates approximate decision geometry; use official review outcomes where available
16|Y|Request success and estimated error capture|Training-defined ABS zone-height groups|Zone height is a geometry proxy, not independently measured stature or pure perception
17|Y|Request and correction probability near boundary|Barely outside versus barely inside|Original call and challenge eligibility differ; symmetry alone cannot identify sensitivity
18|Y|Boundary-specific request contrasts|Batter versus defense role|Different adverse-call populations and perspectives
19|Y|Disagreement or request probability|Corner indicator controlling distance|Corner location support and geometry definition matter
20|Y|Out-of-period spatial prediction|Player by boundary residual map|Most players have too few reviews for reliable individual maps
21|G|Official challenge success|Breaking versus fastball family|Success differences describe selected calls, not isolated perceptual difficulty
22|G|Official challenge success|Sweeper versus conventional slider|Request support and pitcher/pitcher-mix dependence
23|G|Official challenge success|Changeup versus fastball|Opportunity and distance selection must be shown
24|G|Official challenge success|Velocity per training SD|Velocity and pitch type/selection confounding
25|G|Request probability|Pitcher extension per training SD|Control location, count and pitch type; no causal release-point mechanism
26|Y|Upper-boundary success and capture|Vertical movement by upper-boundary interaction|Vertical movement strongly predicts final location and type
27|G|Official success and request rate|Arm-side versus glove-side movement|Orient by throwing hand; type and location are not interchangeable
28|Y|Observed correction-stake fraction|Offspeed versus fastball requests|Value is a pre-estimated run-stake proxy, not attainable policy gains
29|G|Request on next called pitch|Change in prior delivered pitch type|Sequence, count changes and batter turnover; keep lag strictly pre-pitch
30|Y|Catcher request probability|Training-only within-pitcher/type movement dispersion|Dispersion is an execution proxy, not private unpredictability
31|G|Official batter request success|Two strikes versus fewer|Count changes request selection; avoid causal pressure/perception interpretation
32|Y|Request rate, success and correction stake|Full count versus other counts|Excessive aggression needs counterfactual utility and private confidence
33|G|Defensive request probability|Three balls versus other counts|Failed review does not cause a walk; it leaves the original called ball standing
34|Y|Role-specific request allocation|Independent historical run stake at common support|Same run stake may hide different count/inventory/support and win stakes
35|G|Official challenge success|Runners in scoring position|Different pitch/location selection and game stakes
36|G|Official success and request probability|Two outs versus fewer|Count and base-state selection
37|Y|Request rate, success and correction stake|Blowout versus close score|Unnecessary risk is unobserved; retain descriptive score-context comparison
38|Y|Request rate versus declared stakes|Late-close or high historical stake|Strategic justification cannot be identified from observed requests alone
39|G|Request probability|Challenging team at home versus away|Venue, crowd and opponent confounding; not a causal home advantage
40|G|Official success versus request frequency|Count/base/out historical stake or late-close flag|Conditional success and opportunity frequency require separate denominators
41|G|Chronological predictive gain and latent variation|Earlier player accuracy|Selection and binomial noise; raw split-half correlation is inadequate
42|G|Reliability and interval-width curves|Number of observed challenges|Required N depends on effect size, prior and uncertainty in between-player variance
43|G|Request/success forecast increment|Prior-year plate-discipline profile|Between-player association; current-season future discipline must not leak
44|G|Request/success forecast increment|Prior-year strikeout rate|Age, pitch context and opportunity selection
45|Y|Defensive request/success association|Prior-year catcher framing proxy|Framing metric/roster join needed; catcher receiving and initiating roles differ
46|G|Within-person official challenge success|Catcher versus batter role|Only true dual-role initiators; different called-pitch populations
47|Y|Official success and request rate|Age or MLB-experience proxy|Age fields require audit; age is not MLB service time
48|G|Request probability|Prior-year offensive production|Between-player quality, discipline and selection confounding
49|Y|Dyad residual success and predictive increment|Pitcher-catcher identity pair|Many dyads have too few requests; coordination is not identified
50|R|Subjective confidence calibration|Expressed belief versus actual success|Private stated probabilities and confidence measurements are absent
51|G|Calendar request and official-success trends|Season month or date|Calendar change is not necessarily learning; use continuing players and composition controls
52|Y|Future decision behavior|Prior request count versus prior permitted-game exposure|Experience is endogenous and protected-game gaps make full exposure incomplete
53|Y|Subsequent request/success|Prior win versus loss at fixed current inventory|Outcome selection, inventory and regression to mean prevent causal learning claims
54|Y|Subsequent request/success|Stake-weighted prior failed review|Stake is modeled; failures and later opportunities are not randomized
55|Y|Subsequent request probability|Earlier opposing-team review feedback|Game exposure does not establish watching or learning
56|Y|Estimated error capture, false requests and chosen-call composition|Month or early versus late calendar|Can separate observed policy/selection components, not true perceptual learning
57|G|Chronological team-specific request profiles|Team by season month|Assess out-of-period persistence rather than descriptive extreme rankings
58|G|Subsequent role-specific request probability|Prior failed review by teammate versus self or role|Shared inventory and teammate attribution confound causal social influence
59|G|Chronological success forecast increment|Prior win/loss streak|Short selected sequences, finite support and gambler-fallacy interpretation
60|Y|Catcher request/success|Prior pitcher-catcher shared-game count|Permitted-only familiarity is incomplete; exact overlap is sparse
61|Y|Initial-call geometric discrepancy rate|Nearest boundary sector|Unchallenged classifications are reconstructed estimates, not official ABS rulings
62|G|Success-rate decomposition over inning progression|Early versus late inning composition|Basic decline already published; distinguish selection from perception
63|Y|Estimated initial-error distribution and correction fraction|Originally called strike versus ball|Human-call direction and geometry alter denominators; no certain truth on unreviewed calls
64|Y|Initial disagreement and request probability|Corner or multiple-boundary proximity|Geometry and location support can create apparent corner effects
65|Y|Umpire-specific boundary variation|Verified plate-umpire identity by sector|Local umpire field is missing; source pilot and substantial identity coverage required
66|Y|Initial human strike probability surface|Hitter/pitcher handedness by boundary|Apparent zones require location standardization; perception/bias not directly measured
67|Y|Estimated adverse-error and correction shares|Small versus large ABS zone height|No observed counterfactual traditional zone; only geometry-conditioned disadvantage can be described
68|Y|Within-player request/success|Switch-hitter batting side|Side is often perfectly coupled to pitcher hand; isolated side effect may not be identified
69|G|Official overturns per available opportunity|Pitch type by hand matchup|Multiplicity and sparse interactions; do not confuse count share with overturn probability
70|Y|Initial versus final home-away call gap|Home status at common measured geometry|Fairness/bias is not a causal home effect; final-call changes partly mechanical
71|G|MLB success forecast gain|2025 AAA success with shrinkage|Direct prior art; matched player sample and receiver attribution limit power
72|G|MLB request forecast gain|2025 AAA opportunity-based request rate|Different rules/contexts and cohort selection; use numeric player IDs
73|G|Difference in transfer forecast gains by role|AAA-to-MLB receiver versus batter profile|Receiving-catcher aggregate is not initiator-specific skill
74|Y|Cross-year AAA correlation and prediction|2025 versus2026 AAA player aggregates|2026 AAA source must be piloted and role/rule comparability established
75|Y|Regular-season request/success prediction|Prior spring-training ABS aggregate|Spring data coverage and small selected samples; regular MLB public aggregates forbidden
76|G|Early MLB decision trend by prior exposure|Verified2025 AAA experience versus no matched record|No match is not no experience; selection into promotion limits causal adjustment
77|Y|Within-player cross-league request change|Promotion from AAA to MLB|Need dated paired opportunity histories; season aggregates cannot identify promotion adaptation
78|Y|Chronological MLB prediction beyond simple baselines|AAA profile plus pre-period traits|Sparse matched cohort and direct prior work; more complex model is not itself a contribution
79|Y|Cross-league request allocation|Documented differences in review rules/incentives|League, ability and rules are confounded; incentive effect needs genuine rule variation
80|R|Boundary-specific cross-league persistence|Dated AAA and MLB perception/decision maps|Available AAA aggregates contain no spatial components; feed initiator/truth unverified
81|Y|Stable out-of-period policy classes|Shrunken request/accuracy/location profiles|Few requests and unstable clusters; descriptive labels need reliability checks
82|Y|Simple request predictor or declared threshold chart|Observable count/inning/inventory evidence|Predicting observed requests is possible; optimal advice needs private information and validation
83|R|Causal benefit from training|Training treatment by player|No intervention, private-confidence measure or counterfactual training outcome
84|R|Counterfactual policy improvement|Alternative rule versus actual decisions|Unreviewed official truth, private information and changed future decisions unavailable
85|Y|Inventory-conditioned observed request rule|One versus two left|Descriptive policy differences are estimable; optimal policy change is not identified
86|Y|Count/stake of estimated missed corrections|Unchallenged model-classified adverse calls|Not official mistakes or attainable lost wins; show boundary/ruler sensitivity
87|R|Outcome under a third challenge|Hypothetical three-challenge rule|Unobserved decisions after exhaustion and changed game paths prevent empirical identification
88|Y|On-path requests and overturns removed|Actual0-0-count challenges|Mechanical accounting is possible; full policy consequences are not identified
89|Y|Shrunken spatial diagnostics for training targets|Player-specific boundary profile|Few player/corner observations; profile is not a measured training benefit
90|Y|Interpretable, calibrated request chart|Count, role, inning and inventory|Chart can summarize observed policy, not certify optimal action
91|Y|Request success versus elapsed pitch time|Pre-decision pitch-event timestamps|Absent locally; limited official-feed pilot must verify timing and review joins
92|G|Catcher request/success|Current pitcher's accumulated delivered count|Workload and inning/context confounded; does not isolate catcher fatigue
93|Y|Request probability|Attendance or crowd-environment proxy|Attendance is not crowd noise; venue/context confounding and source coverage
94|Y|Catcher request/success|Elapsed game time or game pitch count|Clock duration missing locally; inning/pitch-count proxy must be labeled
95|Y|Postseason versus regular request/success|Game type with team/context support|Postseason records and event counts need audit; few clustered games and team selection
96|Y|Request/success|Day versus night game metadata|Requires verified game-metadata coverage; not a causal circadian effect
97|Y|Request/success|Temperature, weather or roof state|Missingness and park/month confounding; no causal visual-clarity effect
98|Y|Subsequent batter requests|Earlier same-game offensive results|Multi-game recent form incomplete across protected games; same-game lag is answerable
99|R|Challenge quality under clock pressure|Pitch-clock seconds remaining at decision|No countdown reading; inter-pitch interval is not clock pressure
100|R|Relative causal value of improving perception versus policy|Counterfactual interventions|Private beliefs, treatment effects and future policy outcomes are not observed
'''
GROUPS={
'A':('Challenge strategy','opportunity or selected review','game + decision actor; team sensitivity','context-adjusted probability contrasts; policy accounting only when identified','L01;L02;L03'),
'B':('Spatial judgment','called-pitch opportunity or selected review','game + actor','boundary-standardized rates and distance/hand-adjusted models','L01;L02;L07'),
'C':('Pitch characteristics','called-pitch opportunity or selected review','game + actor/pitcher','type-conditioned physical-feature contrasts and held-game prediction','L01;L05;L08'),
'D':('Counts and stakes','called-pitch opportunity or selected review','game + actor','count/base/out contextual contrasts; independently fitted stake sensitivity','L02;L03;L06'),
'E':('Player characteristics','player-period or selected review','player + shared game','chronological forecasting, shrinkage, reliability and prior-year trait associations','L04;L09'),
'F':('Learning and adaptation','ordered player/team opportunities','game + actor; player trajectories','pre-pitch lag models, chronological comparisons and continuing-player sensitivities','L01;L11'),
'G':('Umpires and fairness','ordinary called pitch','game + batter/pitcher; umpire if verified','geometry-standardized human-call and correction comparisons','L01;L07'),
'H':('Cross-league transfer','matched player-period','player and shared MLB games','prior-league shrinkage, simple baseline forecasts and held-period paired loss','L04;L06'),
'I':('Decision tools','player/opportunity/team-game','game + actor','calibrated descriptive prediction; partial accounting rather than unidentified optimization','L02;L03;L11'),
'J':('Context and environment','opportunity/game','game + actor; park/team','within-context models and metadata feasibility pilots','L01;L07')}
def main():
 if not (OUT/'logs/preservation_before.json').exists():dump('logs/preservation_before.json',snapshot())
 text=SOURCE.read_text();questions={int(i):q.strip() for i,q in re.findall(r'^\s*(\d+)\.\s+(.+\?)\s*$',text,re.M) if 1<=int(i)<=100}
 assert len(questions)==100,questions.keys()
 rows=[]
 for line in SPECS.strip().splitlines():
  ident,traffic,outcome,exposure,risk=line.split('|');i=int(ident);cat=chr(65+(i-1)//10);label,unit,cluster,method,lit=GROUPS[cat]
  triage={'G':'GREEN','Y':'YELLOW','R':'RED'}[traffic]
  source='Authorized MLB2026 called pitches, review logs and measured geometry'
  if 71<=i<=80:source='Official2025 AAA role aggregates + authorized MLB2026; extra-source pilot where specified'
  if i in [43,44,45,48]:source='Local historical2025 player/catcher summaries + authorized MLB2026'
  if i in [65,91,93,94,95,96,97,99]:source+='; whitelisted game metadata/feed pilot'
  rows.append(dict(idea_id=i,category=cat,category_name=label,question=questions[i],precise_research_question=questions[i],operational_hypothesis=f'{outcome} differs with {exposure}; direction unrestricted for discovery',outcome=outcome,explanatory_variables=exposure,necessary_controls='pre-pitch count/inning, score, outs/bases, own/opposing inventory, hand, type/speed, boundary geometry and actor context as appropriate; never future outcomes',available_datasets=source,data_available='Core MLB available' if triage=='GREEN' else 'Pilot or narrowed estimand required' if triage=='YELLOW' else 'Necessary identifying measurement unavailable',approximate_sample='~188k exploration positive-inventory opportunities / ~5.7k exploration reviews; idea-specific audit pending' if cat not in ['E','H','J'] else 'Participant/metadata support to be audited before effect estimation',unit=unit,dependence=cluster,official_truth_requirement='Official outcome for challenged pitches; any unreviewed correctness is explicitly a validated geometric estimate',major_confounding=risk,baseline_statistical_method=method,related_literature=lit,potential_contribution='Focused, precision-aware replication/extension; candidate-specific novelty to be verified',implementation_difficulty='low' if triage=='GREEN' else 'moderate' if triage=='YELLOW' else 'high/identification blocker',triage_initial=triage,triage=triage,blocker=risk if triage=='RED' else '',answerable_alternative=f'Describe {outcome.lower()} by {exposure.lower()}, without the unavailable causal/perceptual/optimality interpretation' if triage!='GREEN' else 'Same observational or predictive estimand, explicitly noncausal',original_question_fully_identified=False if triage!='GREEN' else 'Observable relationship only',empirical_status='pending' if triage!='RED' else 'blocked',evidence_quality='pending',screen_plan=f'Family {cat}; reused validated evidence plus new shared screen where absent',evidence_file='',source_script='',model_specification='',deeper_work='pending'))
 r=pd.DataFrame(rows).sort_values('idea_id');assert r.idea_id.tolist()==list(range(1,101))
 save('idea_registry.csv',r);save('logs/registry_before_tests.csv',r)
 (OUT/'idea_registry.md').write_text('# Registry of all 100 ideas\n\nInitial traffic lights were frozen before new statistical tests. Yellow means a pilot or narrower estimand; red is a specific identification/data blocker, not evidence of a null.\n\n'+r[['idea_id','question','triage','outcome','major_confounding']].to_markdown(index=False)+'\n')
 dump('logs/phase_I_checkpoint.json',dict(phase='I',registry_rows=100,unique_ids=True,triage_counts=r.triage.value_counts().to_dict(),registry_sha256=sha(OUT/'logs/registry_before_tests.csv'),protected_games_accessed=False,prior_files=preserve(),status='Initial registry frozen before new tests; numerical audit and source pilots next'))
 print(r.triage.value_counts().to_string(),flush=True)
if __name__=='__main__':main()
