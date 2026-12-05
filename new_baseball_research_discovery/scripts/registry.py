from common import *
import re
brief=Path('/Users/aryanmoore/.codex/attachments/3adff459-22cf-407f-b3eb-fd493bccf8a6/Pasted text.txt').read_text()
block=brief.split('### A. Hitter perception')[1].split('## 4.')[0]
names={int(i):s.rstrip('.') for i,s in re.findall(r'^(\d+)\. (.+)$',block,re.M)};assert set(names)==set(range(1,101))
# One operational question per exact user ID; defined before screening fits.
questions='''Previous pitch normalized height predicts next out-of-zone swing, within same PA.
Previous original called strike predicts next swing after current count/location adjustment.
Mean height of last three same-PA pitches predicts current chase beyond previous pitch alone.
Prior arm-side pitch predicts swing at next opposite-side out-of-zone pitch.
Prior minus current velocity predicts next-pitch chase conditional on current stuff and location.
Previous whiff versus foul predicts next swing at comparable current pitches/counts.
Taking a training-model high-swing-probability pitch predicts next swing residual.
Prior original ball call on an in-zone take predicts next chase at comparable counts.
PA pitch number predicts chase conditional on two-strike survival and pitch selection.
Decompose two-strike chase into pitch-mix changes and conditional swing response.
Two-strike versus earlier-count swings differ in within-hitter swing length.
Within-hitter bat speed is associated with contact and exit velocity, separately.
Two-strike shortening varies with current fastball velocity.
Prior breaking pitch unusual for pitcher/count predicts next swing length residual.
Absolute attack-angle plus downward approach-angle mismatch predicts contact quality conditional on contact.
Pitch-adjusted swing-path-tilt variability predicts contact against breaking pitches.
Recent context-adjusted swing-length variability predicts next block contact quality beyond recent contact quality.
Prior whiff predicts next tracked swing length within hitter and PA.
Prior location predicts current swing-length adjustment at the same current location.
Switch hitters differ in context-adjusted swing metrics by batting side.
Within-pitcher arm-angle variation predicts whiff after current pitch shape controls.
Training-only pitch-type surprise predicts whiff beyond current pitch quality and count.
A third preceding pitch adds chronological predictive value beyond two-pitch history.
Changing location versus changing type has distinct conditional associations with whiff.
Independent trajectory separation at a fixed decision point predicts whiff beyond current pitch properties.
Movement deviation from a past pitcher-type baseline predicts exit velocity conditional on contact.
Fastball-changeup velocity/movement separation predicts changeup whiff within pitcher.
Repeated same-type pitches in a PA predict whiff after count/location/quality adjustment.
Training-only pitch surprise adds predictive value after realized-location dispersion controls.
Previously seen secondary types within a game predict later whiff beyond workload and lineup exposure.
Earlier velocity decline predicts later location dispersion beyond prior location dispersion.
Prior release-centroid drift predicts future location dispersion beyond recent velocity and dispersion; validate target-miss separately.
Prior measured arm-angle drift predicts next-block outcomes beyond recent velocity.
Prior movement loss predicts later fastball velocity loss beyond recent velocity trajectory.
Days since previous appearance predict within-outing release consistency using complete schedules.
Temperature modifies within-outing velocity decline, with park/calendar/player controls.
Length of preceding PA predicts next-batter performance beyond total pitcher workload.
A high pitcher-relative velocity pitch predicts next-pitch performance without equating speed with effort.
Recent four-seam vertical-break loss predicts next-block whiff or location dispersion.
Pitcher-type adjusted release variability differs between starter and reliever roles.
Recent measured location deterioration predicts starter removal conditional on workload and situation.
First delivered pitch after a half-inning boundary differs in velocity/zone probability.
First batter of a reliever appearance differs in strikeout/walk performance after context adjustment.
Consecutive-day appearances predict reliever velocity after individual baselines and prior workload.
Pinch-hit choices differ from a defined available-bench matchup alternative in expected value.
Sacrifice-bunt frequency and outcomes differ by pre-game offensive strength and base-out state.
Intentional-walk targets differ from context-specific run-expectancy break-even choices.
Team offensive run variance predicts wins beyond mean runs scored and allowed.
Second doubleheader game predicts player performance after lineup and opponent adjustment.
Opener use predicts later pitcher performance after opponent/selection controls.
Pitch family predicts stolen-base attempt hazard among runner-on-first second-empty opportunities.
Two-out steal attempts have different expected run/win payoff after runner/battery adjustment.
Primary lead distance optimizes expected advancement accounting for pickoff exposure.
Verified prior pickoff attempts predict subsequent steal attempts within the same runner spell.
Exact fielder starting positions change after shift restrictions within hitter/spray tendencies.
Extra-base attempt/success beyond sprint speed depends on batted-ball and fielder context.
Pitch shape predicts original called-strike receiving residual after location and batter adjustment.
Catcher blocking success varies after pitch-specific difficulty and catcher setup adjustment.
Prior catcher throwing ability predicts attempt hazard including all nonattempt opportunities.
Outfielder prior arm strength predicts advancement attempt hazard at comparable eligible plays.
Roof status predicts pitch movement after park/pitcher/type/weather adjustment.
Verified interruption duration predicts returning pitcher location dispersion within outing.
Venue altitude predicts velocity-adjusted pitch movement within pitcher/type.
Humidity predicts batted-ball carry after launch conditions, wind, pressure and park adjustment.
Day/night predicts chase after pitch location, player, park and calendar adjustment.
East/west travel and recovery days predict team/player performance with schedule controls.
Temperature predicts within-pitcher release dispersion after pitch mix and workload adjustment.
Bullpen travel exposure predicts relief velocity beyond rest and prior workload.
Temperature predicts exit velocity after player, pitch and park adjustment.
Field-relative wind predicts carry residual after exit speed, launch angle and park adjustment.
Previous hitting streak predicts next-block exit velocity beyond past contact quality and exposure.
An unintentional walk predicts swing probability in the next same-game PA within batter.
A runners-on strikeout predicts tracked swing changes in the next same-game PA.
Prior bunt success predicts later bunt attempt conditional on eligible situations and player.
Number of immediately preceding fouls predicts next-pitch aggression at fixed count/location.
Two consecutive arm-side pitches predict next swing at comparable current pitches.
Original umpire call feedback predicts subsequent swing response at matched pitch locations.
Teammate recent contact quality predicts hitter aggression beyond shared opponent/game state.
A long-PA strikeout predicts next-PA aggression within hitter and game.
Home run allowed predicts next-batter pitch location/type/velocity after context adjustment.
Bat-tracking levels and changes predict next-block offensive deterioration beyond recent batting outcomes.
Prior-outing release variability predicts next-outing location dispersion beyond prior outcome/velocity.
Early-season swing variability predicts later strikeout rate after early strikeout and discipline baselines.
Return-from-injury tracked mechanics converge to a pre-injury individual baseline.
A verified newly introduced pitch changes performance of established pitches beyond new-pitch direct value.
Chronological swing-metric change points forecast later performance beyond smooth trends.
Individual swing models improve chronological prediction beyond count/location and pooled player baselines.
Feasible hitter-specific swing policies improve expected value under justified counterfactual assumptions.
Verified noncompetitive swing frequency predicts later strikeouts beyond current whiff rate.
Opponent exposure to a verified new pitch predicts attenuation of its conditional effectiveness.
Shift restriction effects vary by pre-policy hitter spray and shift exposure.
Hitter spray/contact changes evolve gradually after shift restrictions, beyond composition changes.
Pitch-clock-era performance trajectories distinguish adaptation from simultaneous rule changes.
Verified timer violation predicts subsequent pitch outcomes after count/situation adjustment.
Pickoff-limit policy differences in steal attempts vary by pre-policy runner sprint speed.
Base-size reform changes steal aggression among slower runners independently of other reforms.
Player approach changes with league run environment beyond age/cohort and equipment changes.
Same-player postseason chase differs after pitch/opponent/count adjustment.
Verified coaching change predicts within-player mechanical development beyond roster/selection changes.
Preceding-season context-adjusted swing changes predict next-season breakout beyond prior performance.'''.splitlines()
assert len(questions)==100
sources=[
('S01','Powers and Yurko (2025), Swinging, Fast and Slow','https://arxiv.org/html/2507.01238v1','Full text inspected','Count-conditioned swing metrics, timing/measurement confounding and power/contact tradeoffs have direct prior art.'),
('S02','Kelly (2021), Release point standard deviation','https://community.fangraphs.com/studying-release-point-standard-deviation-from-center/','Article inspected','Cross-sectional fastball release consistency and control correlations were investigated; a temporally lagged incremental forecast is a narrower extension.'),
('S03','Josh Kalk (2008), How fatigue affects a pitcher’s fastball','https://tht.fangraphs.com/how-fatigue-affects-a-pitchers-fastball/','Article inspected','Movement-versus-velocity fatigue deterioration is explicit prior art. Forecast evaluation beyond velocity remains a possible extension.'),
('S04','Clay (2023), Strategic Pitch Location','https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/','Article inspected','Location sequences and pitching outcomes are studied; a generic sequence coefficient is insufficient novelty.'),
('S05','Baseball Prospectus (2025), New Arsenal Metrics','https://www.baseballprospectus.com/news/article/96026/introducing-new-arsenal-metrics/','Primary publisher indexed text; full page unavailable','Arsenal depth, pitch-type probabilities and prior exposure overlap new-pitch spillovers and deception.'),
('S06','Leonard (2024), Behavioral Baseball','https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814','Primary repository abstract inspected','Swing decisions following repeated pitch outcomes and count-dependent risk have direct prior art.'),
('S07','Yee and Deshpande (2023), Bayesian plate discipline','https://arxiv.org/abs/2305.05752','Primary author/arXiv abstract','Individual contextual swing value is already modeled; identifying actual intervention value remains difficult.'),
('S08','Dodson, Sissman and Whitney-Epstein (2025), Lead distance','https://wsb.wharton.upenn.edu/a-run-expectancy-approach-to-lead-distance-optimization-in-major-league-baseball/','Primary publication abstract inspected','Lead-distance expected-run optimization with runner/battery skills is directly studied.'),
('S09','Powers et al. (2026), Strategies under a pickoff limit','https://arxiv.org/abs/2601.15608','Primary abstract inspected, current v2 title verified','Sequential lead/pickoff choices and a two-foot adjustment rule have direct prior art; high-resolution tracking is required.'),
('S10','Baseball Prospectus (2015), DRA in depth','https://www.baseballprospectus.com/news/article/28121/best-of-bp-2015-dra-an-in-depth-discussion/','Primary publisher indexed methods text','Multilevel runner/pitcher/catcher attempt and success models already address deterrence.'),
('S11','Savant catcher throwing definitions','https://baseballsavant.mlb.com/leaderboard/catcher-throwing?year=2025','Official definitions indexed','Opportunity-specific catcher throwing evaluation is established.'),
('S12','Callahan et al. (2023), climate and home runs','https://ccallahan45.github.io/pdfs/Callahan-et-al-BAMS-2023.pdf','Primary author PDF indexed','Temperature effects conditional on batted-ball launch conditions are established.'),
('S13','Song et al. (2017), Jet lag and MLB','https://pmc.ncbi.nlm.nih.gov/articles/PMC5307448/','Primary article indexed','Directional travel and recovery have established performance associations.'),
('S14','Hitting Is Contagious (2012)','https://pmc.ncbi.nlm.nih.gov/articles/PMC3520861/','Primary article indexed','Hot-hitter teammate associations are prior art, with causal limitations acknowledged.'),
('S15','Kennedy-Shaffer, Shift ban quasi-experiment','https://arxiv.org/abs/2411.15075','Primary arXiv abstract indexed','League and player-specific shift-ban effects are directly studied.'),
('S16','Task switching and pitchers (2025)','https://academic.oup.com/oep/article/77/3/849/8029835','Primary journal indexed text','Between-inning activity/rest and pitching outcomes already have empirical study.'),
('S17','DiGiovanni and Kurland (2026), Visual deception','https://arxiv.org/abs/2610.35714','Primary abstract directly inspected','Decision-point trajectory separation and adjusted sequence whiff prediction directly overlap tunneling.'),
('S18','Pascal, Starter Removal Methodology','https://www.pascalinitiative.com/insights/when-to-pull-the-starter/methodology/','Primary methods indexed text','Removal, TTO, reliever first-batter and contextual policy evaluation overlap generic strategy projects.'),
('S19','Ben Clemens (2024), Hitting is Reacting','https://blogs.fangraphs.com/bat-tracking-shows-that-hitting-is-reacting/','Primary article inspected','Bat speed predicts later exit velocity; generic bat-tracking predictive claims are already studied.'),
('S20','Tom Kim, OpenCommand README','https://github.com/tomdoyo/open-command/blob/main/README.md','Direct documentation plus bounded 2025 data pilot','Public video-derived glove targets create a usable measurement opportunity, but pitch-level target error remains substantial and researcher-reported validation is not independently certified.'),
('S21','Tom Kim, target_inference.py','https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py','Exact source downloaded and inspected, SHA logged','Exported inferred targets fit and score the same data; train/test inference exists as a function. Forecasting should use raw glove targets or refit inference chronologically.'),
('S22','SABR, Hitter and Catcher Adaptation (2025)','https://sabr.org/journal/article/hitter-and-catcher-adaptation-in-major-league-baseball/','Primary article indexed','Within-game learning and fatigue are studied and sensitive to surviving deep outings.'),
('S23','Timing tolerance and bat path (2025)','https://pmc.ncbi.nlm.nih.gov/articles/PMC11985794/','Primary indexed article; direct page recaptcha','Bat-path alignment and timing tolerance have a biomechanical foundation; no assertion of full-text access.'),
('S24','Savant swing-path documentation','https://baseballsavant.mlb.com/leaderboard/bat-tracking/swing-path-attack-angle','Official indexed definitions','Swing-path tilt and attack angle measure different objects; timing affects impact angles. Public coverage begins in part of2023, not uniformly every swing.'),
('S25','Savant CSV field definitions','https://baseballsavant.mlb.com/csv-docs','Official page directly inspected','Pitch geometry, movement, tracking and context fields are documented. Plate coordinates change reference plane in2026; field existence does not establish complete coverage.'),
('S26','Baseball Prospectus, Modeling the Bases (2024)','https://www.baseballprospectus.com/news/article/88556/modeling-the-bases/','Primary publisher indexed text','Batted-ball advancement and fielder arm deterrence are established contextual modeling topics.'),
('S27','Statcast swing metrics and injury burden (2026 abstract)','https://journals.sagepub.com/doi/pdf/10.1177/2325967126S00477','Primary conference abstract indexed','Swing metrics and injury burden are adjacent prior art; injury recovery trajectories still require verified dates and censoring.'),
('S28','Fatigue and sensorimotor acuity (2007)','https://pmc.ncbi.nlm.nih.gov/articles/PMC1896072/','Primary experiment indexed','Experimental fatigue affects endpoint reproduction; public release drift is not a validated injury diagnosis.'),
('S29','Talley (2014), Doubleheaders and scoring','https://fantasy.fangraphs.com/do-doubleheaders-impact-run-scoring/','Primary analysis indexed','Aggregate doubleheader scoring has direct prior art and lineup/opponent selection remains a concern.'),
('S30','Postseason swing rates (2013)','https://blogs.fangraphs.com/the-rays-chances-and-postseason-swing-rates/','Primary analysis indexed','Postseason discipline comparisons are already published.'),
('S31','Reliever first-batter walks (2021)','https://blogs.fangraphs.com/are-relievers-wilder-upon-entry/','Primary analysis indexed','Entry walk/first-batter effects have direct prior art.'),
('S32','Bunting for hits (2015)','https://community.fangraphs.com/should-players-try-to-bunt-for-a-hit-more/','Primary analysis indexed','Contextual bunt expected value is an established topic; sacrifice and hit attempts must be distinguished.'),
('S33','Pitch clock, performance and surgery (2025)','https://journals.sagepub.com/doi/full/10.1177/23259671251374312','Primary journal indexed','Pitch-clock performance comparisons exist; simultaneous reforms obstruct isolated attribution.'),
('S34','Wharton, Streakiness and Consistency (2024)','https://wsb.wharton.upenn.edu/a-holistic-examination-of-streakiness-and-consistency-in-major-league-baseball/','Primary research description indexed','Individual streakiness is studied; a lagged contact-quality forecast must beat recent performance.'),
('S35','Martin (2026), New Pitches and Their Impact','https://fantasy.fangraphs.com/new-pitches-and-their-impact-in-2026/','Primary analysis indexed','New offerings and repertoire relabeling already receive scrutiny; a label debut is not a verified innovation.'),
('S36','Arm-angle typicality and fastballs (2025)','https://doi.org/10.1177/17479541251378897','Primary journal indexed abstract','Arm-angle-adjusted shape and whiff association is prior art.'),
('S37','Kirby Index (2024)','https://blogs.fangraphs.com/introducing-the-kirby-index-a-new-way-to-quantify-command/','Primary article inspected','Release-trajectory consistency is already used as a command proxy. Realized dispersion and target accuracy must be separated.'),
('S38','Rowan, UCSAS2020 repetition poster','https://statds.org/events/ucsas2020/posters/ucsas-14-uconn_poster_presentation_final.pdf','Primary conference poster indexed','Pitch repetition after prior whiffs is directly studied.'),
('S39','Retrosheet data specifications','https://www.retrosheet.org/eventfile.htm','Official documentation to verify before acquisition','Pitch/event and runner advancement records can extend Statcast; provider/version parsing must be audited.'),
('S40','BP, Understanding Swing Processes (2025)','https://www.baseballprospectus.com/news/article/103703/best-of-bp-2025-understanding-swing-processes-through-bat-and-pitch-tracking/','Primary indexed extended text','Pitch interpretation and swing-shape adjustment are explicitly modeled; public swing lengths are not pure intended mechanics.')]
source_df=pd.DataFrame(sources,columns=['source_id','title','url','verification','established_scope']);save('results/literature_sources.csv',source_df)
family_refs={0:'S06;S04;S07',1:'S01;S19;S24;S40',2:'S04;S05;S17;S38',3:'S02;S03;S28;S37',4:'S18;S16;S31',5:'S10;S11;S26;S09',6:'S12;S13;S25',7:'S06;S14;S34',8:'S01;S19;S35;S27',9:'S15;S33;S09'}
ref_over={3:'S06;S04',5:'S04;S05',11:'S01',15:'S23;S24;S40',17:'S01;S19;S40',22:'S05;S04',25:'S17',28:'S04;S05;S38',32:'S02;S37;S20;S21',34:'S03',53:'S08;S09',59:'S10;S11',72:'S06;S07',81:'S19;S01',85:'S05;S35',91:'S15',98:'S30',99:'S18;S28',100:'S01;S19'}
green={1,2,3,4,5,6,8,9,10,11,12,13,14,15,16,17,18,19,20,24,26,27,28,31,32,34,37,38,39,40,42,43,57,61,63,65,67,69,71,72,73,75,76,77,79,80,81,82,83,86,87}
red={45,53,55,62,64,88,94,96,99,100}
well={2,10,11,12,15,20,21,22,23,24,25,27,28,30,34,39,40,41,42,43,44,46,47,48,49,50,51,52,53,54,56,57,58,59,60,63,64,66,68,69,70,71,74,77,78,80,81,87,88,91,93,95,96,98}
potential={3,7,16,17,19,29,32,33,73,79,82,83,84,85,86,90,99,100}
originality={i:(3 if i in well else 6 if i in potential else 5) for i in names}
for i,v in {3:6,5:5,17:6,32:7,34:4,59:3,81:4,85:6,82:6,83:6,73:6,79:6,15:3,25:3,53:2}.items():originality[i]=v
extra_need={7:'Training-only swing-expectation model needed',21:'2026 arm_angle is about95% missing; historical arm tracking available',22:'Past-only sequence probability and calibration model needed',23:'Third-order sparse transition counts and out-of-time validation needed',25:'Decision-point reconstruction and perceptual convention not yet validated in new sample',29:'Separate target error from realized location, plus trained surprise model',30:'Full within-game pitch exposure with lineup/workload separation',35:'Complete appearance schedule; protected gaps invalidate naive rest calculation',36:'Exposure-by-workload model and park-temperature overlap audit',41:'At-risk removal windows and informative manager selection',44:'Full appearance schedule; protected gaps hide previous-day work',45:'Counterfactual available bench and substitution decision set unobserved',46:'Bunt intent and pre-game team offensive strength require derivation',47:'No-pitch intentional walks and complete PA event universe need validation',48:'Full team schedules and run outcomes beyond pitch cache',49:'Verified doubleheader game order and complete lineups required',50:'Opener classification and selection comparison require complete appearances',51:'Pitch cache events do not capture every mid-PA steal request/outcome',52:'Runner events and success/failure attribution require play-by-play',53:'No verified public lead distance for every nonattempt/pickoff opportunity',54:'Pickoff attempts are not in pitch CSV; runner-spell PBP needed',55:'Exact fielding starting coordinates absent; coarse alignment is not exact positioning',56:'Eligible advancement plays/runner paths and speed join required',58:'Blocked-ball label is not all WP/PB; complete runner events/setup needed',59:'Complete runner spells and prior throwing estimates needed; generic question already studied',60:'Advancement opportunity universe and fielder arm join required',62:'No verified delay start/end timestamps; rainy-game flag is not a delay',64:'In-stadium humidity/pressure and carried-ball trajectories absent',66:'Complete travel sequence and time-zone venue join required',68:'Full bullpen travel/rest workload history required',70:'Field-relative wind and carry endpoint need audited joins',74:'Sparse bunt events and eligible decision set need PBP',78:'Teammate preceding rolling performance and shared-opponent control needed',84:'Public injury dates, diagnosis/type, rehab and return censoring unjoined',85:'Prior-season arsenal audit and type/shape relabel checks needed; permitted-game first sighting is not debut',88:'Unchosen action outcomes and private information prevent credible policy identification',89:'Official swords/miss-distance not in current pitch database; whiff is not sword',90:'Verified new-pitch date plus opponent exposures and survivor selection',91:'Multi-year exposure, reform timing and spray data needed',92:'Multi-year player composition/spray and simultaneous reform control needed',93:'Pitch-clock adoption co-occurs with shift/pickoff/base changes',94:'Verified timer violations/countdown absent; automatic call is not sufficient',95:'Simultaneous rule package and full pickoff/runner data',96:'No variation separating larger bases from simultaneous clock/pickoff reforms',97:'Multiple seasons, cohort ageing and equipment changes require panel construction',98:'Postseason opportunity sample not constructed; earlier review-only sample insufficient',99:'Coach assignment/roles and individual training exposure not verified',100:'2027 outcomes not available by current date; historical2024→2025 design must be built'}
required_groups={0:['description','plate_x','plate_z','sz_top','sz_bot','balls','strikes','release_speed','batter','pitcher'],1:['bat_speed','swing_length','attack_angle','swing_path_tilt','description','batter','plate_x','plate_z'],2:['pitch_type','release_speed','pfx_x','pfx_z','plate_x','plate_z','pitcher','description'],3:['release_pos_x','release_pos_z','release_speed','pfx_x','pfx_z','pitcher','pitch_type','workload'],4:['game_pk','pitcher','batter','events','workload','inning'],5:['on_1b','on_2b','on_3b','fielder_2','events'],6:['game_pk','release_speed','plate_x','plate_z'],7:['batter','pitcher','description','events','balls','strikes'],8:['bat_speed','swing_length','batter','pitcher','events'],9:['game_pk','game_date','events']}
p=pd.read_pickle(OUT/'results/permitted_features.pkl.gz');auth(p);p=p[p.game_date.lt('2026-09-01')]
sw=p.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play'])
rows=[]
for i in range(1,101):
 fam=(i-1)//10;cols=required_groups[fam];f=p.loc[sw] if fam in [1,8] else p
 complete=f[cols].notna().all(axis=1);sizes=f.groupby('game_pk').size();kish=float(sizes.sum()**2/(sizes@sizes))
 typ='GREEN' if i in green else 'RED' if i in red else 'YELLOW'
 novelty='Already well studied' if i in well else 'Partially studied with a useful unanswered extension' if i in potential else 'Not yet verified'
 obs='A delivered pitch' if fam in [0,2,7] else 'A tracked swing' if fam in [1,8] else 'Pitcher-game or nonoverlapping pitch block' if fam==3 else 'A team-game / decision opportunity' if fam in [4,9] else 'A runner decision opportunity' if fam==5 else 'Pitch within a game'
 obstacle=extra_need.get(i,'Current location, count, pitch selection and repeated-player dependence; observational target only')
 required=';'.join(cols)+(' + '+extra_need[i] if i in extra_need else '')
 rows.append(dict(id=i,name=names[i],category='ABCDEFGHIJ'[fam],question=questions[i-1],estimand_type='Predictive/observational; not causal',unit=obs,feasibility=typ,novelty_status=novelty,novelty_verified=False,closest_source_ids=ref_over.get(i,family_refs[fam]),originality=originality[i],contribution=8 if i in [17,32,34,81,82,83,85] else 7 if i in potential else 6,data=8 if typ=='GREEN' else 5 if typ=='YELLOW' else 2,credibility=7 if typ=='GREEN' else 5 if typ=='YELLOW' else 2,scope=8 if typ=='GREEN' else 5 if typ=='YELLOW' else 2,required_data=required,available_columns=';'.join(c for c in cols if c in p),earliest_relevant_coverage='Bat/swing tracking partial2023; verified local2024+' if fam in [1,8] else 'Statcast2015+; local2021+; era-specific fields differ',seasons='2026 through August for screening;2024/2025 small coverage pilots',sample_upper_bound=len(f),complete_core_rows=int(complete.sum()),core_missing_fraction=float(1-complete.mean()),games_upper_bound=f.game_pk.nunique(),players_upper_bound=f.batter.nunique() if fam in [0,1,7,8] else f.pitcher.nunique(),effective_units=f'{f.game_pk.nunique()} games; Kish size-equivalent {kish:.1f}, not a model ESS; player dependence remains',additional_joins=extra_need.get(i,'None for narrow descriptive screen'),derived_features=questions[i-1],power='Working clustered CI and MDE after an executed test; row count alone is not power' if typ=='GREEN' else 'Not established until missing join/measurement/identification resolved',confounding=obstacle,compute_cost='Low/moderate with existing permitted cache' if typ=='GREEN' else 'Moderate/high bespoke PBP/panel/measurement work',plausible_contribution='Narrow temporal/incremental validation extension' if i in potential else 'Replication or descriptive extension unless a distinct gap is substantiated',main_obstacle=obstacle,empirical_test_executed=False,main_result='Not tested; feasibility assessment only',uncertainty='Not estimated',recommendation='Screen' if typ=='GREEN' else 'Conditional data/novelty gate' if typ=='YELLOW' else 'NO-GO: '+obstacle))
df=pd.DataFrame(rows);assert len(df)==100
save('ideas_100.csv',df);dump('logs/registry_before_models.json',dict(sha256=sha(OUT/'ideas_100.csv'),rows=100,primary_questions_frozen=True,green=len(green),red=len(red),novelty_priority_unverified=True))
print(df.feasibility.value_counts().to_dict(),'; all100 operationalized before fit')
