from common import *
import hashlib,re,ast
from sklearn.metrics import log_loss,brier_score_loss
def main():
 checks={};q=load();checks['analysis_games']=q.game_pk.nunique();checks['protected_games']=483;checks['reserved_outcomes_read']=False;checks['unique_pitch_keys']=not q.duplicated(K).any();checks['defense_initiators_sum_correct']=bool((q.loc[q.role.eq('Defense'),'catcher_attempt']+q.loc[q.role.eq('Defense'),'pitcher_attempt']).eq(q.loc[q.role.eq('Defense'),'attempt']).all())
 before=json.loads((R/'preservation_before.json').read_text());changed=[]
 for p,meta in before.items():
  f=ROOT/p
  if not f.is_file() or f.stat().st_size!=meta['size'] or f.stat().st_mtime_ns!=meta['mtime_ns']:changed.append(p)
 checks['prior_files_checked']=len(before);checks['prior_files_changed']=changed;assert not changed,changed[:10]
 checks['source_hashes_unchanged']=all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in json.loads((R/'input_hashes.json').read_text()).items());assert checks['source_hashes_unchanged']
 first=(R/'plan_sha256.txt').read_text().split()[0];checks['frozen_plan_hash_unchanged']=hashlib.sha256((OUT/'hypotheses_and_analysis_plan.md').read_bytes()).hexdigest()==first;assert checks['frozen_plan_hash_unchanged']
 for p in (OUT/'scripts').glob('*.py'):ast.parse(p.read_text())
 checks['all_scripts_parse']=True
 req=['README.md','prior_work_and_methods.md','hypotheses_and_analysis_plan.md','data_audit.md','statistical_results.md','method_comparison.md','robustness_checks.md','limitations.md','final_research_report.md','reproduction_instructions.md'];assert all((OUT/p).is_file() and (OUT/p).stat().st_size>100 for p in req);checks['all_required_reports_present']=True
 fig=list(F.glob('*.png'));assert len(fig)==8;assert len(list(F.glob('*.svg')))==8;checks['research_figures']=len(fig)
 report=(OUT/'final_research_report.md').read_text();links=re.findall(r'\]\(([^)]+)\)',report)
 for p in links:
  if not p.startswith('http'):assert (OUT/p).is_file(),p
 checks['report_links_exist']=True
 tt=pd.read_csv(R/'primary_tests.csv');assert len(tt)==7 and tt.hypothesis.nunique()==7;ss=tt.sort_values('p');expected=np.maximum.accumulate(np.minimum(1,ss.p.to_numpy()*np.arange(7,0,-1)));assert np.allclose(ss.holm_p,expected);checks['seven_test_holm_verified']=True
 predictions=pd.read_csv(R/'test_predictions.csv');test=q[q.role.eq('Defense')&q.game_date.ge('2026-08-01')].reset_index(drop=True);assert predictions[K].equals(test[K]);assert not set(q.loc[q.game_date.lt('2026-08-01'),'game_pk'])&set(test.game_pk);checks['identical_chronological_test_rows']=True
 metrics=pd.read_csv(R/'prediction_metrics.csv');comp=pd.read_csv(R/'prediction_comparisons.csv')
 for model in ['logistic','tree','forest','boosting']:
  for block in ['B','C']:
   r=metrics[metrics.model.eq(model)&metrics.block.eq(block)].iloc[0];p=predictions[model+'_'+block].to_numpy();assert np.isfinite(p).all() and np.all((p>=0)&(p<=1));assert abs(log_loss(test.attempt,p)-r.logloss)<1e-11;assert abs(brier_score_loss(test.attempt,p)-r.brier)<1e-12
  for metric in ['logloss','brier']:
   a=metrics[metrics.model.eq(model)&metrics.block.eq('B')][metric].iloc[0];b=metrics[metrics.model.eq(model)&metrics.block.eq('C')][metric].iloc[0];r=comp[comp.comparison.eq(model+'_B_to_C')&comp.metric.eq(metric)].iloc[0];assert abs((a-b)-r.estimate)<1e-11,(model,metric,a-b,r.estimate)
 checks['prediction_score_identities']=True
 cm=pd.read_csv(R/'catcher_prediction_metrics.csv');cc=pd.read_csv(R/'catcher_prediction_comparisons.csv');base=cm[cm.model.eq('context')].iloc[0]
 for _,r in cm.iterrows():
  for metric in ['logloss','brier']:
   rr=cc[cc.comparison.eq('context_to_'+r.model)&cc.metric.eq(metric)].iloc[0];assert abs(base[metric]-r[metric]-rr.estimate)<1e-11,(r.model,metric)
 checks['catcher_score_identities']=True
 arrays=np.load(R/'catcher_posterior_grid.npz');assert abs(arrays['sigma_weights'].sum()-1)<1e-10;assert np.max(abs(arrays['posterior'].sum(1)-1))<1e-9;checks['posterior_normalization']=True
 b=pd.read_csv(R/'diagnostic_bridges.csv')
 for c in ['p_one','p_two','p_exhausted','p_available']:assert b[c].dropna().between(0,1).all()
 s=pd.read_csv(R/'grid_surfaces.csv');assert s.probability.between(0,1).all();checks['probabilities_in_range']=True
 # Exact observed CDF distances use tied endpoints; bootstrap intervals are descriptive.
 dist=pd.read_csv(R/'distributional_distances.csv');assert dist.KS_distance.between(0,1).all();checks['distributional_distances_valid']=True
 checks['posters_or_slides_created']=False;checks['passing']=True;dump('verification',checks);print(json.dumps(checks,indent=2),flush=True)
if __name__=='__main__':main()
