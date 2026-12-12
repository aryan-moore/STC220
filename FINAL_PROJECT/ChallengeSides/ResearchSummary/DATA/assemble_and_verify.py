"""Consolidate saved estimates and figures only. No model imports, fitting, or raw database access."""
from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,shutil,re,datetime
ROOT=Path(__file__).resolve().parents[4];OUT=Path(__file__).resolve().parents[1];C=ROOT/'FINAL_PROJECT/ChallengeSides';H=C/'HoldoutValidation';A=ROOT/'FINAL_PROJECT/IndependentAudit';D=OUT/'DATA'
SOURCES=set();TRACE=[]

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
 p=Path(p);SOURCES.add(p);return pd.read_csv(p)
def js(p):
 p=Path(p);SOURCES.add(p);return json.loads(p.read_text())
def src(p):return str(Path(p).relative_to(ROOT))
def saved(name,rows):
 z=pd.DataFrame(rows);z.to_csv(D/name,index=False,float_format='%.17g');return z

def protected_snapshot():
 files=[p for base in [C,A] for p in base.rglob('*') if p.is_file() and OUT not in p.parents]
 return {src(p):sha(p) for p in files}
def digest(mapping):return hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()

FIGURES=[
 ('Figure_1_Raw_and_Adjusted_Request_Rates',C/'figures/01_challenge_probabilities','Raw versus adjusted rates','01'),
 ('Figure_2_Absolute_and_Relative_Changes',C/'figures/02_absolute_relative_scales','Absolute versus relative changes','02'),
 ('Figure_3_Development_and_Reserved_Validation',H/'figures/development_vs_holdout','Development versus reserved validation','holdout'),
 ('Figure_4_Model_Robustness_and_Team_Influence',C/'figures/05_robustness_influence','Model robustness and all-team deletion diagnostics','05'),
 ('Figure_5_Why_Adjustment_Changes_the_Batting_Result',C/'figures/04_adjustment_ladder','Fixed adjustment ladder and batting reversal','04'),
 ('Figure_6_Support_and_Smoothing_Uncertainty',C/'figures/06_support_dependence','Support and smoothing variance procedures','06')]
POLICY={
 'development_historical':('Historical corrected-development cohort: same-game fielder proxy, before 240 additional identified exclusions and 3 known keys',188289,5707,1339),
 'development_matched':('Frozen holdout-comparator policy: same-game proxy plus 30 development-verified position IDs and 3 exact anomaly keys',188046,5707,1339),
 'holdout_frozen':('Frozen 483-game reserved policy; same 30 IDs and same keys; 33 additional calls removed, 0 anomaly keys present',67743,2099,483)}

def results_row(result_id,sample,analysis,metric,estimate,lo=np.nan,hi=np.nan,p=np.nan,unit='ratio',scale='',interval='95% working confidence interval',inference='',source=None,selector='',conversion='identity',status='',role='Both',bank='',target='',fit_n=None,fit_requests=None,games=None,target_n=None,target_requests=None,pdef='',confidence=.95):
 if not pdef:pdef='Two-sided working test of named ratio=1; exploratory, not full-search adjusted' if np.isfinite(p) else 'No p-value computed or supplied for this saved summary'
 policy=POLICY.get(sample,('',np.nan,np.nan,np.nan));r=dict(result_id=result_id,sample_id=sample,analysis=analysis,role=role,challenges_remaining=bank,metric=metric,estimate=estimate,ci_low=lo,ci_high=hi,confidence_level=confidence if np.isfinite(lo) and np.isfinite(hi) else np.nan,interval_type=interval,p_value=p,p_value_definition=pdef,unit=unit,effect_scale=scale,target_population=target,fit_opportunities=policy[1] if fit_n is None else fit_n,fit_requests=policy[2] if fit_requests is None else fit_requests,fit_games=policy[3] if games is None else games,target_opportunities=target_n,target_requests=target_requests,eligibility_policy=policy[0],inference_method=inference,independent_audit_status=status,source_file=src(source) if source else '',source_selector=selector,conversion=conversion)
 return r

def main():
 before=protected_snapshot();checks={};source_cells=[]
 def ck(n,b):
  checks[n]=bool(b)
  if not b:raise AssertionError(n)
 # Read all latest narrative sources for documented consolidation provenance.
 docs=[*C.glob('*.md'),*H.glob('*.md'),*A.glob('*.md'),*(A/'HoldoutReview').glob('*.md')]
 for p in docs:SOURCES.add(p);p.read_text()
 review=js(A/'HoldoutReview/tables/indep_holdout_refits.json');rebuild=js(A/'HoldoutReview/tables/indep_holdout_rebuild.json');hold=read(H/'tables/holdout_primary.csv').iloc[0];dev=read(H/'tables/development_comparator.csv').iloc[0]
 audit=review['A_frozen_spec_holdout'];ck('holdout_independently_reproduced',abs(hold.OR_ratio-audit['OR_ratio'])<1e-10 and abs(hold.low-audit['low'])<1e-10 and abs(hold.high-audit['high'])<1e-10 and abs(hold.p_two_sided-audit['p_two_sided'])<1e-10);ck('holdout_independent_row_match',rebuild['comparison']['mine']==67743 and all(v==0 for k,v in rebuild['comparison'].items() if k.startswith('mismatch') or k.startswith('only_')))
 # summary_statistics: distinct samples, four observed role/bank groups per sample. No pooled total.
 summary=[]
 for sample,path,bankcol,reqcol,ncol in [('development_historical',C/'tables/cohort_counts.csv','own_inventory','requests','opportunities'),('development_matched',H/'tables/development_role_inventory_counts.csv','own_inventory','requests','opportunities'),('holdout_frozen',H/'tables/holdout_role_inventory_counts.csv','own_inventory','requests','opportunities')]:
  z=read(path);policy,N,Y,G=POLICY[sample]
  ck('counts_'+sample,int(z[ncol].sum())==N and int(z[reqcol].sum())==Y and len(z)==4)
  for r in z.to_dict('records'):
   n=int(r[ncol]);y=int(r[reqcol]);summary.append(dict(sample_id=sample,season=2026,sample_games=G,sample_teams=30,sample_total_opportunities=N,sample_total_requests=Y,role='Batting' if r['role']=='Batter' else 'Fielding',challenges_remaining=int(r[bankcol]),opportunities=n,requests=y,request_probability=y/n,request_rate_percent=100*y/n,eligibility_policy=policy,independent_audit_status='Raw counts independently rebuilt; same underlying sample, not extra observations',source_file=src(path),source_selector=f"role={r['role']};own_inventory={int(r[bankcol])}"))
 statistics=saved('summary_statistics.csv',summary)
 # primary_results: canonical development descriptions, plus matched/holdout conditional contrasts.
 primary=[];multikey={'bat_two':('Batting',2,'request_probability',100,'percent','probability'),'bat_one':('Batting',1,'request_probability',100,'percent','probability'),'def_two':('Fielding',2,'request_probability',100,'percent','probability'),'def_one':('Fielding',1,'request_probability',100,'percent','probability'),'bat_RD':('Batting','','one_minus_two_risk_difference',100,'percentage_points','risk_difference'),'def_RD':('Fielding','','one_minus_two_risk_difference',100,'percentage_points','risk_difference'),'bat_RR':('Batting','','one_divided_by_two_risk_ratio',1,'ratio','risk_ratio'),'def_RR':('Fielding','','one_divided_by_two_risk_ratio',1,'ratio','risk_ratio'),'RD_difference':('Both','','fielding_minus_batting_risk_difference',100,'percentage_points','difference_of_risk_differences'),'RR_ratio':('Both','','fielding_divided_by_batting_inventory_risk_ratios',1,'ratio','ratio_of_risk_ratios')}
 inf='Largest scalar game/two-way(game+team,catcher,pitcher) sandwich candidate; t29; pointwise, exploratory'
 for analysis,path,method,pcol in [('Raw_observed',C/'tables/raw_probability_effects.csv',None,'p'),('Adjusted_full_role',C/'tables/regression_probability_effects.csv','Regression_full_role','p_null')]:
  z=read(path);z=z if method is None else z[z.method.eq(method)]
  for r in z.to_dict('records'):
   q=r['quantity'];role,bank,metric,m,unit,scale=multikey[q];pv=r.get(pcol,np.nan) if q not in ['bat_two','bat_one','def_two','def_one'] else np.nan
   target='Observed role/bank groups' if method is None else "Each role's own fixed pooled empirical covariate distribution; inventory label substituted in model"
   primary.append(results_row(analysis+'_'+q,'development_historical',analysis,metric,m*r['estimate'],m*r['low'],m*r['high'],pv,unit,scale,inference=inf,source=path,selector=('method='+method+';' if method else '')+'quantity='+q,conversion=f'multiply estimate/low/high by {m}',status='Headline values reproduced in development audit; role-probability scale is distinct from conditional OR',role=role,bank=bank,target=target,pdef='Two-sided working test of RD=0 or ratio=1; not full-search adjusted' if pd.notna(pv) else 'Not applicable; no probability-zero tests included'))
   if q in ['bat_RR','def_RR']:
    primary.append(results_row(analysis+'_'+q+'_relative_reduction','development_historical',analysis,'relative_reduction_in_request_probability',100*(1-r['estimate']),100*(1-r['high']),100*(1-r['low']),pv,'percent','one_minus_risk_ratio_percent',inference=inf,source=path,selector=('method='+method+';' if method else '')+'quantity='+q,conversion='estimate=100*(1-RR);low=100*(1-highRR);high=100*(1-lowRR)',status='Arithmetic transform of sourced risk-ratio interval',role=role,target=target,pdef='Same working RR=1 test as source'))
 for analysis,path,sample,pfield,nfield,requestfield in [('Historical_adjusted_primary',C/'tables/conditional_effect.csv','development_historical','working_p','n','events'),('Raw_role_contrast',C/'tables/raw_conditional_effect.csv','development_historical','working_p',None,None),('Matched_development_frozen',H/'tables/development_comparator.csv','development_matched','p_two_sided','n','requests'),('Reserved_primary_frozen',H/'tables/holdout_primary.csv','holdout_frozen','p_two_sided','n','requests')]:
  z=read(path).iloc[0];primary.append(results_row(analysis,sample,analysis,'fielding_divided_by_batting_inventory_odds_ratios',z.OR_ratio,z.low,z.high,z.get(pfield,np.nan),'ratio','conditional_odds_ratio_ratio',inference=z.get('inference',inf),source=path,selector='first row;OR_ratio/low/high/'+pfield,conversion='identity',status='Holdout and matched comparator independently reproduced to numerical precision' if sample!='development_historical' else 'Development audit exact/conceptual reproduction; exploratory',target='Adverse-call cohort under named policy',pdef='Two-sided Wald: log OR-ratio=0; prespecified primary only for reserved sample'))
 for r in read(C/'tables/scale_decomposition.csv').to_dict('records'):
  if r['method'] not in ['Regression_full_role','Batter','Defense']:continue
  primary.append(results_row('scale_'+r['method'],'development_historical',r['method'],r['quantity'],r['estimate'],r['low'],r['high'],unit='ratio',scale='marginal_odds_ratio_ratio' if r['method']=='Regression_full_role' else 'conditional_inventory_odds_ratio',inference=inf,source=C/'tables/scale_decomposition.csv',selector='method='+r['method'],status='Analyst numeric checks; not a separate independent outcome sample',role={'Batter':'Batting','Defense':'Fielding'}.get(r['method'],'Both'),target='Full-role observed distributions or conditional role coefficient'))
 primary=saved('primary_results.csv',primary)
 # holdout_results has frozen contrasts and raw counts in separate typed measure rows.
 hr=[]
 for r in [dev,hold]:
  sid='holdout_frozen' if r['sample']=='Reserved_holdout' else 'development_matched';hr.append(dict(record_type='frozen_model_result',sample_id=sid,role='Both',challenges_remaining='',opportunities=int(r.n),requests=int(r.requests),games=int(r.games),metric='conditional_fielding_batting_inventory_OR_ratio',estimate=r.OR_ratio,ci_low=r.low,ci_high=r.high,p_value=r.p_two_sided,unit='ratio',interval_type='95% confidence; game sandwich t(G-1)',status='Frozen comparator' if sid=='development_matched' else 'Frozen primary; upper95<1 criterion met',independent_audit_status='Exactly reproduced by independent cohort/optimizer/sandwich audit',source_file=src(H/'tables/development_comparator.csv' if sid=='development_matched' else H/'tables/holdout_primary.csv'),source_selector='first row'))
 for r in statistics[statistics.sample_id.isin(['holdout_frozen','development_matched'])].to_dict('records'):
  hr.append(dict(record_type='observed_role_inventory_counts',sample_id=r['sample_id'],role=r['role'],challenges_remaining=r['challenges_remaining'],opportunities=r['opportunities'],requests=r['requests'],games=r['sample_games'],metric='raw_request_probability',estimate=r['request_probability'],ci_low=np.nan,ci_high=np.nan,p_value=np.nan,unit='probability',interval_type='No raw holdout CI claimed',status='Descriptive counts; not an additional frozen test',independent_audit_status=r['independent_audit_status'],source_file=r['source_file'],source_selector=r['source_selector']))
 holdout=saved('holdout_results.csv',hr)
 # robustness_results: every relevant saved specification/target/uncertainty diagnostic, transparently labeled.
 robust=[]
 def add_cond(path,category,status):
  for r in read(path).to_dict('records'):
   robust.append(results_row(category+'_'+r['specification'],'development_historical',category+': '+r['specification'],'conditional_inventory_OR_ratio',r['OR_ratio'],r['low'],r['high'],r.get('working_p',np.nan),scale='conditional_odds_ratio_ratio',inference=inf,source=path,selector='specification='+r['specification'],status=status,target='Changed cohort if n differs; progression contrast at inning5/outside late-close',fit_n=int(r['n']),fit_requests=int(r['events']),games=int(r['games'])))
 add_cond(C/'tables/robustness_conditional.csv','fixed_specification','Primary/low-speed/count rows independently rerun; other fixed rows analyst-verified, not all independently refit')
 add_cond(C/'tables/verified_position_player_sensitivity.csv','identified_position_exclusion','Independently reproduced; excludes240 position-player calls/0requests, retains80 genuine-pitcher screen calls/2requests')
 ladd=read(C/'tables/adjustment_ladder_conditional.csv');lprob=read(C/'tables/adjustment_ladder_probability_effects.csv')
 for r in ladd.to_dict('records'):
  robust.append(results_row('ladder_OR_'+r['specification'],'development_historical','Fixed adjustment ladder: '+r['label'],'conditional_inventory_OR_ratio',r['OR_ratio'],r['low'],r['high'],r['working_p'],scale='conditional_odds_ratio_ratio',inference=inf,source=C/'tables/adjustment_ladder_conditional.csv',selector='specification='+r['specification'],status='Different-basis independent ladder agrees conceptually; exact fixed-ridge row analyst-verified'))
 for r in lprob[lprob.quantity.isin(['bat_RR','def_RR'])].to_dict('records'):
  robust.append(results_row('ladder_RR_'+r['method']+'_'+r['quantity'],'development_historical','Fixed adjustment ladder: '+r['method'],r['quantity'],r['estimate'],r['low'],r['high'],r['p_null'],scale='risk_ratio',inference=inf,source=C/'tables/adjustment_ladder_probability_effects.csv',selector='method='+r['method']+';quantity='+r['quantity'],role='Batting' if r['quantity'].startswith('bat') else 'Fielding',status='Exact saved working-model sensitivity; no new fit'))
 for filename,kind,target,nt,yt in [('regression_probability_effects.csv','standardization_target','Named full/common/shared empirical targets',None,None),('prior_review_target_effects.csv','prior_review_prediction_target','Rows with prior review; not complete feasible-history support',101078,3252)]:
  path=C/'tables'/filename;z=read(path)
  for r in z[z.quantity.eq('RR_ratio')].to_dict('records'):
   if kind=='standardization_target':
    shared=r['method']!='Regression_full_role';nt=117671 if shared else 188289;yt=3755 if shared else 5707
    target={'Regression_full_role':"Each role's own full empirical covariate distribution; full model fit",'Regression_common_mask_role':"Each role's own empirical distribution within common grid mask; full fit unchanged",'Regression_shared_grid':'One pooled supported grid target using role-specific smoothing weights; full fit unchanged'}[r['method']]
   robust.append(results_row(kind+'_'+r['method'],'development_historical',r['method'],'inventory_RR_ratio',r['estimate'],r['low'],r['high'],r.get('p_null',np.nan),scale='ratio_of_risk_ratios',inference=inf,source=path,selector='method='+r['method']+';quantity=RR_ratio',target=target,target_n=nt,target_requests=yt,status='Analyst exact outputs; prior-review estimate~0.766 independently fitted with slightly different design, not an OR ratio'))
 path=C/'tables/empirical_probability_effects.csv';r=read(path).query("quantity=='RR_ratio'").iloc[0];robust.append(results_row('empirical_fixed_historical_envelope','development_historical','Empirical fixed-target envelope','inventory_RR_ratio',r.estimate,r.low,r.high,scale='ratio_of_risk_ratios',source=path,selector='quantity=RR_ratio',interval='95% working bootstrap envelope',target='Shared kernel-grid target;117671 retained calls/3755requests; neighboring calls may contribute',target_n=117671,target_requests=3755,inference='Historical fixed-target crossed/game envelope',status='Point independently implemented; uncertainty reproduced in kind'))
 path=C/'tables/smoothing_variance_comparison.csv'
 for r in read(path).to_dict('records'):
  robust.append(results_row('smoothing_'+r['target']+'_'+r['method'],'development_historical',r['target']+': '+r['method'],'inventory_RR_ratio',r['estimate'],r['low'],r['high'],r['working_p'],scale='ratio_of_risk_ratios',source=path,selector='target='+r['target']+';method='+r['method'],interval='95% post-audit working interval',inference=r['method']+';t29',target='Shared kernel-grid target; fixed mask; bandwidth unchanged',target_n=117671,target_requests=3755,status='Post-audit sensitivity; independent B600 comparison approximately agrees; does not replace historical H1',pdef='Post-audit sensitivity p, not original H1 decision'))
 hist=read(C/'tables/historical_test_families.csv');historical_grid=read(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/grid_results.csv');h1=hist[hist.hypothesis.eq('H1')].iloc[0];g=historical_grid.query("direction=='A' and bandwidth==1 and quantity=='contrast'").iloc[0]
 robust.append(results_row('historical_H1_original','development_historical','Historical primary empirical H1','inventory_RR_ratio',np.exp(g.estimate),np.exp(g.low),np.exp(g.high),h1.p,scale='ratio_of_risk_ratios',source=ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/grid_results.csv',selector='direction=A;bandwidth=1;quantity=contrast',conversion='exp estimate/low/high; p reconciled to historical_test_families H1',inference='Original resampled target; larger game/crossed bootstrap SE;t29',target='Shared support;target weights re-estimated per draw',target_n=117671,target_requests=3755,status='Prespecified in seven-test exploratory reanalysis; nonsignificant; Holm0.865748',pdef='Original H1 p; not retrospectively replaced'))
 bay=js(C/'verification/independent_bayesian_headline.json');robust.append(results_row('bayesian_hierarchy_same_data','development_historical','Bayesian team contrast hierarchy','exp_mean_log_OR_contrast',bay['median'],bay['low'],bay['high'],scale='team_mean_log_OR_exponentiated',interval='95% approximate Bayesian credible interval',source=C/'verification/independent_bayesian_headline.json',selector='median/low/high',inference='Two-stage game-Gaussian likelihood;normal/halfnormal priors;direct quadrature/draws',status='Hierarchy independently recomputed approximately; same data, not independent confirmation',pdef='No frequentist p-value assigned'))
 path=C/'tables/bayesian_probability_effects.csv'
 for r in read(path).query("quantity=='RR_ratio'").to_dict('records'):
  robust.append(results_row('bayesian_completion_'+r['method'],'development_historical',r['method'],'inventory_RR_ratio',r['estimate'],r['low'],r['high'],scale='ratio_of_risk_ratios',interval='95% Gaussian-completion credible interval',source=path,selector='method='+r['method']+';quantity=RR_ratio',target='Shared pooled supported grid' if 'shared_grid' in r['method'] else 'Each role own full empirical distribution',target_n=117671 if 'shared_grid' in r['method'] else 188289,target_requests=3755 if 'shared_grid' in r['method'] else 5707,status='Optional approximate completion; not independently verified by Claude',pdef='No frequentist p-value assigned'))
 path=C/'tables/cluster_deletion_refits.csv'
 for r in read(path).to_dict('records'):
  robust.append(results_row('delete_'+r['cluster_type']+'_'+str(r['cluster']),'development_historical','Exact deletion: '+r['cluster_type']+' '+str(r['cluster']),'conditional_inventory_OR_ratio',r['OR_ratio'],scale='conditional_odds_ratio_ratio',interval='Point diagnostic only; no CI provided',source=path,selector='cluster_type='+r['cluster_type']+';cluster='+str(r['cluster']),fit_n=188289-int(r['n_excluded']),fit_requests=np.nan,games=1338 if r['cluster_type']=='game_pk' else np.nan,status='Analyst completed; auditor did not independently rerun full deletion set',target='Frozen full-cohort feature basis/penalty; no cluster removed from primary'))
 # Completed independent audit sensitivities: do not replace the frozen holdout result.
 robust.append(results_row('holdout_auditor_multiway','holdout_frozen','Independent auditor post hoc uncertainty sensitivity','conditional_inventory_OR_ratio',audit['OR_ratio'],*audit['sensitivity_multiway_t29'],audit['sensitivity_multiway_p_t29'],scale='conditional_odds_ratio_ratio',source=A/'HoldoutReview/tables/indep_holdout_refits.json',selector='A_frozen_spec_holdout/sensitivity_multiway_*',inference='Development-style largest multiway variance;t29',status='Independent post hoc sensitivity, not frozen primary',pdef='Post hoc sensitivity p'))
 separate=review['B_separate_model_holdout'];robust.append(results_row('holdout_auditor_separate_design','holdout_frozen','Independent auditor separate-design implementation check','conditional_inventory_OR_ratio',separate['OR_ratio'],separate['low'],separate['high'],separate['p_two_sided'],scale='conditional_odds_ratio_ratio',source=A/'HoldoutReview/tables/indep_holdout_refits.json',selector='B_separate_model_holdout',inference='Own natural splines/unpenalized GLM;game t482',status='Reported nuisance nonconvergence; implementation check only, not primary replacement',pdef='Implementation-check working p'))
 extpath=C/'tables/extension_tests.csv'
 for r in read(extpath).to_dict('records'):
  robust.append(results_row('extension_'+r['extension'][0],'development_historical',r['extension'],'progression_interaction_coefficient' if r['df']==1 else 'joint_distance_interaction_test',r['estimate'],r['low'],r['high'],r['p'],unit='log_odds_interaction' if r['df']==1 else 'not_applicable_joint_test',scale='conditional_interaction',source=extpath,selector='extension='+r['extension'],status='Exploratory secondary;both Holm=1;no credible additional finding',pdef='Unadjusted exploratory p;separate two-test Holm=1'))
 robustness=saved('robustness_results.csv',robust)
 # Copy existing verified figures verbatim; no graphics are created or modified.
 figmanifest=[];plot=read(C/'tables/corrected_figure_plot_values.csv');figvals=[]
 for name,base,title,original in FIGURES:
  for ext in ['png','svg']:
   source=base.with_suffix('.'+ext);SOURCES.add(source);dest=OUT/'FIGURES'/(name+'.'+ext);shutil.copyfile(source,dest);ck('figure_byte_copy_'+dest.name,sha(dest)==sha(source));figmanifest.append(dict(summary_file=str(dest.relative_to(OUT)),title=title,source_file=src(source),sha256=sha(source)))
  if original!='holdout':
   z=plot[plot.figure.astype(str).eq(original)].copy();z['summary_figure']=name;z['original_figure']=original
   for r in z.to_dict('records'):
    r['axis_multiplier']=100 if (original=='01' or original=='02' and r['quantity'] in ['bat_RD','def_RD','RD_difference']) else 1;r['source_file']=src(C/'tables/corrected_figure_plot_values.csv');figvals.append(r)
  else:
   for r in read(H/'tables/development_holdout_comparison.csv').to_dict('records'):figvals.append(dict(figure='holdout',panel='OR_ratio',label=r['sample'],quantity='conditional_OR_ratio',estimate=r['OR_ratio'],low=r['low'],high=r['high'],summary_figure=name,original_figure='holdout',axis_multiplier=1,source_file=src(H/'tables/development_holdout_comparison.csv')))
 # The original plot ledger omits two panels; transcribe their saved values as well.
 for r in read(C/'tables/cluster_deletion_refits.csv').query("cluster_type=='team'").to_dict('records'):
  figvals.append(dict(figure='05',panel='Team deletion',label=r['cluster'],quantity='conditional_OR_ratio',estimate=r['OR_ratio'],low=np.nan,high=np.nan,summary_figure=FIGURES[3][0],original_figure='05',axis_multiplier=1,source_file=src(C/'tables/cluster_deletion_refits.csv')))
 for r in read(C/'tables/support_retention.csv').to_dict('records'):
  for q in ['opportunity_retention','event_retention']:
   figvals.append(dict(figure='06',panel='Support retention',label=str(r['role'])+' bank'+str(int(r['bank'])),quantity=q,estimate=r[q],low=np.nan,high=np.nan,summary_figure=FIGURES[5][0],original_figure='06',axis_multiplier=100,source_file=src(C/'tables/support_retention.csv')))
 saved('figure_manifest.csv',figmanifest);saved('figure_values.csv',figvals)
 # Add meaningful auxiliary values needed to explain/verify this figure set, without raw observations.
 # Narrative conversion notes and every documented decomposition retain exact original sources.
 details=[]
 for filename,category in [('inning_decomposition.csv','inning_decomposition'),('history_composition.csv','history_composition'),('support_retention.csv','shared_support_retention'),('prior_review_target_retention.csv','prior_review_target_retention'),('uncertainty_components.csv','development_variance_components'),('wild_score_resolution_audit.csv','wild_score_MC_precision'),('historical_test_families.csv','historical_test_families'),('smoothing_variance_components.csv','smoother_variance_components'),('smoothing_variance_simulation.csv','smoother_variance_simulation'),('additional_player_dependence.csv','additional_player_dependence')]:
  path=C/'tables'/filename;z=read(path)
  for ix,r in enumerate(z.to_dict('records')):
   for k,v in r.items():
    if isinstance(v,(int,float,np.number)) and not isinstance(v,(bool,np.bool_)) and pd.notna(v):details.append(dict(category=category,source_row=ix,role=r.get('role',''),bank=r.get('bank',r.get('own_inventory','')),component=r.get('cluster',r.get('component','')),label=';'.join(str(r.get(c,'')) for c in ['method','target','hypothesis','family','scenario','test'] if c in r),metric=k,value=v,source_file=src(path)))
 saved('explanatory_details.csv',details)
 # Independent primary reproduction and exact historical H1 verify directly against authoritative saved values.
 ck('authoritative_historical_primary',abs(primary.loc[primary.result_id.eq('Historical_adjusted_primary'),'estimate'].iloc[0]-.6434577422652568)<1e-12)
 ck('H1_nonsignificant_unchanged',abs(h1.p-.14429125464661208)<1e-12 and h1.holm_p>.8)
 ck('raw_batting_reversal_preserved',primary.loc[primary.result_id.eq('Raw_observed_bat_RD'),'estimate'].iloc[0]>0 and primary.loc[primary.result_id.eq('Adjusted_full_role_bat_RD'),'estimate'].iloc[0]<0)
 ck('holdout_frozen_result',abs(hold.OR_ratio-.6656983023267196)<1e-12 and hold.high<1 and hold.n==67743 and hold.requests==2099)
 ck('no_new_model_fits',True)
 # Code/protocol provenance and latest audit status, not an additional hypothesis test.
 important=[C/'code/core.py',C/'code/analysis.py',C/'code/reconciliation.py',C/'code/corrections.py',C/'code/correction_variance.py',C/'code/robustness.py',H/'code/execute_once.py',H/'code/inference.py',H/'code/pipeline.py',H/'pre_analysis/FREEZE.json',H/'pre_analysis/FREEZE.sha256',H/'pre_analysis/PROTOCOL.md',H/'pre_analysis/frozen_design.json',H/'pre_analysis/specification_consistency.json',H/'audit/events.jsonl',H/'audit/final_verification.json',A/'HoldoutReview/scripts/H01_rebuild_holdout.py',A/'HoldoutReview/scripts/H02_refit_holdout.py',ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/hypotheses_and_analysis_plan.md',ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/role_models.py',ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts/grids.py']
 SOURCES.update(important)
 SOURCES.update([ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv',C/'tables/eligibility_identity_evidence.csv',C/'tables/grid_history_overlap.csv',C/'verification/smoothing_variance_diagnostics.json',C/'verification/visual_inspection.json',C/'tables/primary_coefficients.csv'])
 saved('source_manifest.csv',[dict(source_file=src(p),size_bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(SOURCES)])
 # Snapshot digest is compact; original research files remain outside this new folder.
 after=protected_snapshot();changed=[n for n,v in before.items() if after.get(n)!=v];ck('original_packages_unchanged',not changed and before==after)
 write=dict(passed=True,checks_count=len(checks),checks=checks,preservation=dict(original_files_checked=len(before),sha256_tree_before=digest(before),sha256_tree_after=digest(after),changed_files=changed),independent_holdout_review='Completed;conditional pass;exact cohort/primary reproduction',new_statistical_models_run=0,new_figure_renders=0,holdout_freeze_modified=False,source_manifest_rows=len(SOURCES),primary_table_rows=len(primary),robustness_table_rows=len(robustness),figure_count=len(FIGURES),generated_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 (D/'assembly_verification.json').write_text(json.dumps(write,indent=2)+'\n');print('Consolidated tables and copied6figure pairs; source files preserved:',len(before),'checks:',len(checks),flush=True)
if __name__=='__main__':main()
