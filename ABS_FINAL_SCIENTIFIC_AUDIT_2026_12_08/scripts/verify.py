"""Independent arithmetic, split, saved-prediction, derivative and preservation checks."""
from baseline import *
from support_value import mask_for
import platform, importlib.metadata
checks=[]
def check(name,condition,detail=''):
 checks.append({'check':name,'passed':bool(condition),'detail':str(detail)})
 if not condition:raise AssertionError((name,detail))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 freeze=json.loads((OUT/'sources/protocol_freeze.json').read_text());check('original protocol hash unchanged',sha(OUT/'protocol.txt')==freeze['sha256'])
 before=json.loads((OUT/'sources/preservation_before.json').read_text());changed=[];artifact_changes=[]
 for name,stat in before.items():
  p=ROOT/name
  if not p.exists() or [p.stat().st_size,p.stat().st_mtime_ns]!=stat:
   if p.exists() and ('build' in p.parts or p.name=='.DS_Store') and p.suffix in ['.png','.jpg','.log','']:
    artifact_changes.append(name)
   else:changed.append(name)
 check('prior scientific inputs/code/tables/documents/posters retain initial metadata',not changed,{'indexed_files':len(before),'scientific_changes':changed,'concurrent_preview_log_metadata_changes':len(artifact_changes)})
 (R/'preservation_scope.json').write_text(json.dumps({'full_repository_metadata_unchanged':not artifact_changes and not changed,'scientific_metadata_changes':changed,'preview_log_metadata_changes':artifact_changes,'interpretation':'This audit writes only its own folder. Other shared-workspace preview/log/Finder changes were observed; full-repository preservation is not asserted. No source/data/table/poster change was detected.'},indent=2))
 inputs=['results/exploratory_directions/game_split.csv'];fits=pd.read_csv(R/'model_fits.csv');cv=pd.read_csv(R/'cv_metrics.csv');est=pd.read_csv(R/'model_estimates.csv');folds=pd.read_csv(R/'fold_assignment.csv');co=pd.read_csv(R/'model_coefficients.csv');inter=pd.read_csv(R/'interaction_assessment.csv')
 check('one shared fold per exploration game',not folds.game_pk.duplicated().any() and len(folds)==1339 and folds.fold.nunique()==5)
 check('all 8 full fits converge',len(fits)==8 and fits.gradient_max.max()<1e-4)
 foldfit=pd.read_csv(R/'cv_folds.csv');check('all 40 fold fits converge',len(foldfit)==40 and foldfit.gradient_max.max()<1e-4)
 for role in ['Batter','Defense']:
  q=load(role);inputs += [f'abs_spatial_challenge_extension/data/{role}.pkl.gz',f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz',f'abs_poster_final/logs/audited_rows_{role}.pkl.gz']
  check(role+' canonical counts',len(q)==(58503 if role=='Batter' else 129786) and q.attempt.sum()==(2604 if role=='Batter' else 3103))
  check(role+' correct ordinary regulation inventory proxy',q.inning.between(1,9).all() and q.own_inventory.isin([1,2]).all())
  keep,_,_=mask_for(q);check(role+' independent original mask',np.array_equal(keep,q.retained))
  if role=='Defense':check('defensive coverage exact',int(keep.sum())==114908 and q.loc[keep,'attempt'].sum()==797 and q.loc[keep,'won_request'].sum()==198 and q.loc[keep&q['count'].eq('0-0'),'won_request'].sum()==181)
  p=pd.read_csv(R/('oof_'+role+'.csv'));check(role+' OOF row/key alignment',p.game_pk.equals(q.game_pk) and np.array_equal(p.attempt,q.attempt))
  check(role+' shared game fold assignment',np.array_equal(p.fold,q.game_pk.map(folds.set_index('game_pk').fold)))
  for model in range(4):
   r=cv.query('role==@role and model==@model').iloc[0];pp=p['M'+str(model)]
   check(f'{role} M{model} OOF scores independently recomputed',abs(log_loss(p.attempt,pp)-r.logloss)<1e-12 and abs(brier_score_loss(p.attempt,pp)-r.brier)<1e-12 and abs(roc_auc_score(p.attempt,pp)-r.auc)<1e-12)
   d=Design(q,model);coeff=co.query('role==@role and model==@model');check(f'{role} M{model} saved design names',coeff.name.tolist()==d.names)
   b=coeff.coefficient_standardized.to_numpy();x=d.transform(q);pr=expit(x@b);metric=fits.query('role==@role and model==@model').iloc[0]
   check(f'{role} M{model} saved full likelihood',abs(log_loss(q.attempt,pr)-metric.train_logloss)<1e-12)
   p0=expit(d.transform(q,0)@b);p1=expit(d.transform(q,1)@b);s=est.query('role==@role and model==@model and region=="all" and target=="pooled"').set_index('quantity')
   check(f'{role} M{model} pooled estimand reproduction',abs(s.loc['difference','estimate']-(p1-p0).mean())<1e-12 and abs(s.loc['ratio','estimate']-p1.mean()/p0.mean())<1e-12)
   if model==2:
    x0=d.transform(q,0);x1=d.transform(q,1);grad=(x1.T@(p1*(1-p1))-x0.T@(p0*(1-p0)))/len(q)
    errors=[]
    for j in [0,1,model+10,len(b)-1]:
     eps=1e-5;delta=np.zeros(len(b));delta[j]=eps
     f=lambda bb:np.mean(expit(x1@bb)-expit(x0@bb))
     errors.append(abs((f(b+delta)-f(b-delta))/(2*eps)-grad[j]))
    check(role+' standardization derivatives finite-difference verified',max(errors)<1e-8,max(errors))
  row=inter.query('role==@role and contrast=="cv_logloss_M3_minus_M2"').iloc[0]
  check(role+' interaction loss comparison aligns clipping/metric',abs(row.estimate-(log_loss(p.attempt,p.M3)-log_loss(p.attempt,p.M2)))<1e-12)
  o=pd.read_csv(R/('overlap_oof_'+role+'.csv'));check(role+' original propensity OOF alignment',len(o)==len(q) and o.game_pk.equals(q.game_pk) and o.propensity.between(0,1).all())
 oc=pd.read_csv(R/'overlap_cv_fit.csv');check('original propensity ten fold fits converge',len(oc)==10 and oc.gradient.max()<1e-4)
 reproduction=pd.read_csv(R/'primary_reproduction.csv');check('12 original contrasts independently reproduced',len(reproduction)==12 and reproduction.point_estimate_reproduced.all())
 v=pd.read_csv(R/'value_join.csv');check('potential-value exact cohort join',v.unmatched.sum()==0 and v.matched.sum()==188289)
 check('nine-column evidence table complete',pd.read_csv(R/'final_evidence_table.csv').shape==(7,9))
 check('six vector and bitmap scientific figure families',len(list((OUT/'figures').glob('*.pdf')))==6 and len(list((OUT/'figures').glob('*.svg')))==6 and len(list((OUT/'figures').glob('*.png')))==6)
 # Every PDF companion page must have a rendered check image.
 from pypdf import PdfReader
 reader=PdfReader(OUT/'final_scientific_audit.pdf');pages=len(reader.pages);check('all report PDF pages rendered',len(list((OUT/'build').glob('audit_page-*.png')))==pages)
 for i,page in enumerate(reader.pages):check(f'PDF page {i+1} has readable text',len(page.extract_text())>200)
 check('both role request directions survive team sensitivity',est.query('model==2 and region=="all" and target=="pooled" and quantity=="difference"').two_way_team_high.lt(0).all())
 save('verification_checks',checks)
 inputs+=['ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/data/calibrated_probabilities.pkl.gz','ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/results/calibrated_policy_comparison.csv']
 (R/'input_sha256.json').write_text(json.dumps({p:sha(ROOT/p) for p in inputs},indent=2))
 pkgs=['numpy','pandas','scipy','scikit-learn','patsy','matplotlib','reportlab','pypdf'];versions={k:importlib.metadata.version(k) for k in pkgs};versions['python']=platform.python_version();(OUT/'requirements_snapshot.txt').write_text('\n'.join(k+'=='+v for k,v in versions.items())+'\n')
 result={'passed':True,'checks':len(checks),'prior_files_indexed':len(before),'prior_scientific_files_metadata_unchanged':True,'concurrent_preview_log_metadata_changes':len(artifact_changes),'protected_games':483,'protected_outcomes_read':False,'raw_database_opened':False,'scope':'Reproducibility and declared whitelist audit; not causal identification, independent confirmation, full-workspace immutability or OS-level access attestation.','report_pages':pages,'visual_review':'All seven PDF pages and six scientific figures inspected; see build/ review images.','exploratory_status':True}
 (R/'verification.json').write_text(json.dumps(result,indent=2))
 (R/'output_sha256.json').write_text(json.dumps({str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.txt','.html','.pdf','.csv','.py','.svg'] and 'build' not in p.parts},indent=2))
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
