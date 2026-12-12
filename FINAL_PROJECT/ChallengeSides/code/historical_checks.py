"""Recheck saved results, source preservation and figure deliverables without refitting."""
from core import *
from analysis import targets
from grids import smooth
from reconciliation import effects
import hashlib,re,ast,zipfile,xml.etree.ElementTree as ET
from PIL import Image
checks={}
def check(name,condition,detail=None):
 if not bool(condition):raise AssertionError((name,detail))
 checks[name]=True if detail is None else detail

def read(n):return pd.read_csv(T/f'{n}.csv')
def js(n):return json.loads((V/f'{n}.json').read_text())
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def equal(a,b):return np.allclose(a,b,atol=1e-10,rtol=1e-9,equal_nan=True)
def holm(p):
 p=np.asarray(p);order=np.argsort(p);out=np.empty(len(p));out[order]=np.minimum(1,np.maximum.accumulate(p[order]*np.arange(len(p),0,-1)));return out

def main():
 before=js('preservation_before');correction_start=js('correction_preservation_before');known_drift={n:dict(original=v,correction_start=correction_start.get(n)) for n,v in before.items() if Path(n).name=='.DS_Store' and n in correction_start and v!=correction_start[n]};before.update({n:correction_start[n] for n in known_drift});checks['preexisting_Finder_metadata_drift']=known_drift;changed=[p for p,v in before.items() if not (ROOT/p).is_file() or [(ROOT/p).stat().st_size,(ROOT/p).stat().st_mtime_ns]!=v]
 check('prior_files_preserved',not changed,dict(files_checked=len(before),changed=changed,method='size and nanosecond mtime; selected source contents hashed separately'))
 hashes=json.loads((OUT/'sources/input_hashes.json').read_text());bad=[p for p,h in hashes.items() if sha(ROOT/p)!=h];check('input_content_hashes',not bad,dict(files_checked=len(hashes),mismatches=bad))
 frozen=(V/'frozen_specification_sha256.txt').read_text().split()[0];
 with zipfile.ZipFile(OUT/'releases/pre_audit_corrections_2026-12-08.zip') as backup:check('original_frozen_specification_preserved',hashlib.sha256(backup.read('METHODS_AND_ASSUMPTIONS.md')).hexdigest()==frozen)
 q=load();split=pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv');reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 check('protected_game_gate',len(reserved)==483 and not set(q.game_pk)&reserved,dict(protected_games=483,protected_outcomes_opened=False,analysis_games=int(q.game_pk.nunique())))
 check('cohort_denominators',len(q)==188289 and q.attempt.sum()==5707 and q.game_pk.nunique()==1339 and q.team.nunique()==30 and not q.duplicated(K).any())
 check('regulation_banks_calendar',q.inning.between(1,9).all() and q.own_inventory.isin([1,2]).all() and equal(q.day,(pd.to_datetime(q.game_date)-pd.Timestamp('2026-03-25')).dt.days/100))
 s=read('support_retention')
 for r in s.itertuples():
  z=q[q.role.eq(r.role)&q.own_inventory.eq(r.bank)];check(f'counts_{r.role}_{r.bank}',len(z)==r.n and z.attempt.sum()==r.requests and equal(r.opportunity_retention,r.retained_n/r.n) and equal(r.event_retention,r.retained_requests/r.requests))
 audit=js('data_audit');check('independent_ledger_and_geometry_audit',audit['passed'] and not audit['inventory_errors'] and not audit['success_history_errors'] and audit['geometry_max_abs_error']<1e-10 and not audit['reserved_outcomes_read'] and not audit['raw_database_opened'])
 hist=read('historical_test_families')
 for fam,z in hist.groupby('family'):check('holm_'+fam,equal(holm(z.p),z.holm_p))
 ex=read('extension_tests');check('holm_current_two_extensions',len(ex)==2 and equal(holm(ex.p),ex.holm_p))
 wild=js('wild_score_independent');check('wild_score_replication',abs(wild['statistic']-wild['old_statistic'])<1e-10 and wild['MC_p']==wild['old_p']==.00025 and equal(7*wild['MC_p'],.00175) and wild['no_label_permutation'])
 independent=js('primary_independent_checks');check('independent_optimizer_gradient_covariance',independent['all_checks_passed'] and independent['finite_difference_gradient_max_error']<1e-7 and independent['BFGS_probability_max_difference']<1e-7)
 check('original_month_result',equal(js('original_headline_reproduction')['p'],hist.loc[hist.test.eq('role by inventory interaction'),'p'].iloc[0]))
 rs=read('robustness_conditional');deletion=read('cluster_deletion_refits');done=js('robustness_completed')
 check('all_fixed_specifications',len(rs)==10 and rs.specification.nunique()==10 and (rs.gradient<2e-4).all() and (rs.high<1).all() and done['all_converged'])
 counts=deletion.groupby('cluster_type').size().to_dict();check('complete_cluster_refits',counts=={'catcher':2,'game_pk':3,'team':30} and done['primary_exclusions']==0,counts)
 check('participant_block_solver',js('participant_solver_check')['hessian_solve_max_error']<1e-7 and js('participant_solver_check')['same_logistic_objective'])
 reg=read('regression_probability_effects');emp=read('empirical_probability_effects');bay=read('bayesian_probability_effects');names=['bat_two','bat_one','def_two','def_one','bat_RD','def_RD','bat_RR','def_RR','RD_difference','RR_ratio']
 for data,label in [(reg,'regression'),(emp,'empirical')]:
  for method,z in data.groupby('method'):
   z=z.set_index('quantity').loc[names];check('probability_identities_'+method,equal(z.estimate.to_numpy(),effects(z.estimate.iloc[:4].to_numpy())) and (z.low<=z.estimate).all() and (z.high>=z.estimate).all())
 for filename in ['robustness_probability_effects','extension_probability_effects']:
  data=read(filename)
  grouping=['extension','method'] if 'extension' in data else ['method']
  for label,z in data.groupby(grouping):
   z=z.set_index('quantity').loc[names];check('additional_probability_identities_'+str(label),equal(z.estimate.to_numpy(),effects(z.estimate.iloc[:4].to_numpy())))
 distance=js('distance_extension_fit');check('distance_all_lower_order_terms',distance['gradient']<2e-4 and set(distance['lower_order_region_terms'])=={'region_border','role_region_border','region_favorable','role_region_favorable'})
 dj=read('distance_extension_joint');check('distance_joint_test',equal(dj.p,fdist.sf(dj.F,2,29)) and equal(ex.loc[ex.extension.eq('B distance regions'),'p'].iloc[0],dj.p.max()) and (dj.min_covariance_eigenvalue>0).all())
 check('probabilities_without_zero_null_tests',reg.loc[reg.quantity.isin(names[:4]),'p_null'].isna().all())
 for target in ['full_role','shared_grid']:
  d=np.load(V/f'bayesian_probability_{target}.npz')['draws'];check('bayesian_draw_identities_'+target,d.shape==(1200,10) and ((d[:,:4]>0)&(d[:,:4]<1)).all() and equal(d,effects(d[:,:4])))
  z=bay[bay.method.eq('Bayesian_completion_'+target)].set_index('quantity').loc[names];check('bayesian_table_'+target,equal(z.estimate,np.median(d,axis=0)) and equal(z.low,np.quantile(d,.025,axis=0)) and equal(z.high,np.quantile(d,.975,axis=0)))
 completion=js('bayesian_probability_completion');check('bayesian_contrast_preservation',completion['contrast_lift_max_error']<1e-10 and completion['stage1_logcontrast_max_reproduction_error']<1e-10 and completion['not_exact_pitch_level_posterior'])
 draws=np.load(V/'empirical_probability_draws.npz');d=draws['draws'];typ=draws['types'];check('empirical_draw_identities',d.shape==(2000,10) and (typ=='game').sum()==1000 and equal(d,effects(d[:,:4])) and ((d[:,:4]>0)&(d[:,:4]<1)).all())
 ws,g,keep,target=targets(q);point=effects(((smooth(g.rawY)/np.maximum(smooth(g.rawN),1e-20))*target[None,:,:,:]).sum((1,2,3)))
 ez=emp.set_index('quantity').loc[names];check('independent_empirical_point',equal(ez.estimate,point));check('shared_target_retention',int(keep.sum())==117671 and q.loc[keep,'attempt'].sum()==3755 and equal(target.sum(),1) and equal([w.sum() for w in ws['shared_grid'].values()],[1,1]))
 for j,n in enumerate(names):
  v=point[j];se=max(d[typ==x,j].std(ddof=1) for x in ['game','game_team']);lo=v-t.ppf(.975,29)*se;hi=v+t.ppf(.975,29)*se
  if n in ['bat_RR','def_RR','RR_ratio']:
   se=max(np.log(d[typ==x,j]).std(ddof=1) for x in ['game','game_team']);lo=np.exp(np.log(v)-t.ppf(.975,29)*se);hi=np.exp(np.log(v)+t.ppf(.975,29)*se)
  check('empirical_interval_'+n,equal([ez.loc[n,'low'],ez.loc[n,'high']],[min(lo,np.quantile(d[:,j],.025)),max(hi,np.quantile(d[:,j],.975))]))
 # Exact reconciliation table agrees with every contributing table, including credible-interval medians.
 merged=read('method_reconciliation').set_index('method')
 for data in [reg,emp,bay]:
  for r in data.itertuples():
   for c in ['estimate','low','high']:check('reconciliation_'+r.method+'_'+r.quantity+'_'+c,equal(merged.loc[r.method,r.quantity+'_'+c],getattr(r,c)))
 fig6=read('figure6_uncertainty_intervals');se=np.log(d[typ=='game',-1]).std(ddof=1);gci=np.exp(np.log(point[-1])+np.array([-1,1])*t.ppf(.975,29)*se)
 check('historical_fixed_target_and_game_only_intervals',equal(fig6.estimate,[point[-1]]*2) and equal(fig6.iloc[0][['low','high']].to_numpy(float),gci) and equal(fig6.iloc[1][['low','high']].to_numpy(float),ez.loc['RR_ratio',['low','high']].to_numpy(float)))
 # Re-evaluate primary predictions from the saved coefficients, without invoking its optimizer.
 design=Design(q);coef=read('primary_coefficients');check('primary_saved_feature_order',design.names==coef.name.tolist());X=design.transform(q);eta=X@coef.beta.to_numpy();idx=design.names.index('last');j=design.names.index('role_last');shift=coef.beta.iloc[idx]+q.role.eq('Defense').to_numpy()*coef.beta.iloc[j];base=eta-q['last'].to_numpy()*shift
 probs=[expit(base),expit(base+shift)]
 for target_name,w in ws.items():
  p=np.array([w[r]@probs[state] for r in ['Batter','Defense'] for state in [0,1]]);z=reg[reg.method.eq('Regression_'+target_name)].set_index('quantity').loc[names];check('saved_coefficient_standardization_'+target_name,equal(z.estimate,effects(p)))
 check('conditional_or_is_separate',equal(np.exp(coef.beta.iloc[j]),read('conditional_effect').OR_ratio.iloc[0]))
 pred=read('calendar_prediction_audit');check('calendar_saved_prediction_audit',len(pred)==2 and pred.n.eq(41145).all() and equal(pred.observed,[.026613197229310975]*2) and pred.iloc[0].logloss>pred.iloc[1].logloss)
 required=['START_HERE','TA_REVIEW','RESEARCH_REPORT','LITERATURE_REVIEW','METHODS_AND_ASSUMPTIONS','RESULTS_SUMMARY','ROBUSTNESS_AUDIT','FIGURE_GUIDE','FINAL_ASSESSMENT'];check('required_documents',all((OUT/(n+'.md')).is_file() and (OUT/(n+'.md')).stat().st_size>100 for n in required))
 manifest=pd.read_csv(OUT/'sources/figure_manifest.csv');check('six_main_two_supplements',len(manifest)==8 and (manifest.use=='main').sum()==6 and (manifest.use=='supplementary').sum()==2)
 for r in manifest.itertuples():
  for filename in [r.filename,r.vector]:check('figure_exists_'+filename,(OUT/filename).is_file())
  im=Image.open(OUT/r.filename);check('figure_resolution_'+r.filename,min(im.info['dpi'])>=299 and im.width>2000 and im.height>1000)
  ET.parse(OUT/r.vector)
  for src in r.source_dataset.split('; '):check('figure_source_'+r.filename+'_'+src,(OUT/src).is_file())
 # Inspect figure code's data dependencies; all plotted points come from these audited tables/draws.
 figcode=(OUT/'code/corrected_figures.py').read_text();ast.parse(figcode);check('figure_script_table_dependencies',all("read('"+n+"')" in figcode for n in ['regression_probability_effects','bayesian_probability_effects','empirical_probability_effects','empirical_distance_curves','robustness_conditional','cluster_deletion_refits','support_retention','extension_probability_effects','extension_tests']))
 broken=[]
 for p in OUT.glob('*.md'):
  for dest in re.findall(r'\]\(([^)]+)\)',p.read_text()):
   if '://' not in dest and not dest.startswith('#') and not (p.parent/dest.split('#')[0]).exists():broken.append([p.name,dest])
 check('document_relative_links',not broken,dict(broken=broken))
 for p in (OUT/'code').glob('*.py'):ast.parse(p.read_text())
 check('no_posters_or_slide_files',not any(p.suffix.lower() in ['.ppt','.pptx','.pdf','.key'] for p in OUT.rglob('*') if p.is_file()))
 result=dict(passed=True,checks_count=len(checks),checks=checks,limitations=['Numerical consistency does not resolve proxy legal eligibility, observational confounding, model assumptions, or historical exploration.','Preservation uses metadata on all prior files and content hashes on selected source inputs.','Visual inspections are recorded separately; code cannot certify all rendering judgments.'])
 dump('historical_checks_corrected_release',result);print(f'PASS: {len(checks)} checks; {len(before)} prior files preserved; 483 protected games excluded.',flush=True)
if __name__=='__main__':main()
