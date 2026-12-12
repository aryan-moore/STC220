from common import *
from scipy.stats import t
from sklearn.metrics import log_loss,brier_score_loss
from statsmodels.stats.multitest import multipletests
import importlib.metadata as metadata
checks=[]
def ck(name,ok,detail=''):
 checks.append(dict(check=name,passed=bool(ok),detail=str(detail)))
 if not ok:raise AssertionError((name,detail))
mf=json.loads((OUT/'logs/input_manifest.json').read_text())
ck('Protocol unchanged',sha(OUT/'logs/protocol.json')==mf['protocol_sha256'])
for p,h in mf['inputs'].items():ck('Input hash '+p,sha(ROOT/p)==h)
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');_,yes,no=auth(q)
ck('All483 protected IDs excluded',len(no)==483 and not set(q.game_pk)&no)
ck('No duplicated study pitches',not q.duplicated(KEY).any())
ck('Same PA immediate sequence same players',q.pitcher.eq(q.prev_pitcher).all() and q.batter.eq(q.prev_batter).all() and q.order.gt(q.prev_order).all() and q.pitch_number.gt(q.prev_pitch_number).all())
ck('Known families and correct switch flag',q.family.isin(['Fastball','Breaking','Offspeed']).all() and q.prev_family.isin(['Fastball','Breaking','Offspeed']).all() and q.family.ne(q.prev_family).astype(float).eq(q.family_switch).all())
ck('Pre-pitch input ranges',q.balls.between(0,3).all() and q.strikes.between(0,2).all() and q.own_inventory.isin([1,2]).all() and q.inning.le(9).all())
audit=json.loads((OUT/'logs/audit.json').read_text());ck('Inventory and family audits pass',audit['inventory_discrepancies']==0 and audit['family_mismatches']==0)
ck('Count audit anomaly explicitly retained',audit['count_checks']==425819 and audit['count_discrepancies']==1)
cb=pd.read_csv(OUT/'results/count_replay_discrepancies.csv');ck('Anomalous current row not a modeled call',not set(map(tuple,cb[KEY].to_numpy()))&set(map(tuple,q[KEY].to_numpy())))
dirty=pd.read_csv(OUT/'results/anomalous_PA_model_rows.csv');ck('Three later PA rows disclosed',len(dirty)==3 and dirty.role.eq('Defense').all() and dirty.forecast_sample.eq('fit').all() and dirty.attempt.eq(0).all())
old=pd.read_pickle(ROOT/'finalist_validation/logs/project29_analysis_rows.pkl.gz');auth(old);ex=q[q.split.eq('exploration')]
ck('Original exploration population exactly unchanged',set(map(tuple,ex[KEY].to_numpy()))==set(map(tuple,old[KEY].to_numpy())))
ck('Exploration role sizes',ex.groupby('role').size().to_dict()=={'Batter':31246,'Defense':93900})
tr=q[q.forecast_sample.eq('fit')];te=q[q.forecast_sample.eq('evaluate')]
ck('Chronology strict',pd.to_datetime(tr.game_date).max()<pd.to_datetime(te.game_date).min())
ck('Fit and evaluate game sets disjoint',not set(tr.game_pk)&set(te.game_pk))
ck('Evaluation is exploration only',te.split.eq('exploration').all())
ck('No late training outcomes fit or evaluated',q.loc[q.split.eq('training')&pd.to_datetime(q.game_date).ge('2026-07-01'),'forecast_sample'].eq('exclude_late_training').all())
ck('Chronological sample sizes',tr.groupby('role').size().to_dict()=={'Batter':24156,'Defense':72173} and te.groupby('role').size().to_dict()=={'Batter':14574,'Defense':44062})
pred=pd.read_pickle(OUT/'logs/evaluation_predictions.pkl.gz');auth(pred)
ck('Predictions are strictly probabilistic',pred[['baseline_prediction','extended_prediction']].gt(0).all().all() and pred[['baseline_prediction','extended_prediction']].lt(1).all().all())
ck('No duplicated paired evaluation rows',not pred.duplicated(['variant']+KEY).any())
metrics=pd.read_csv(OUT/'results/prediction_metrics.csv');gains=pd.read_csv(OUT/'results/prediction_gains.csv')
ck('Exactly two variants,two roles,two models',len(metrics)==8 and set(metrics.variant)=={'current_pitch_baseline','prior_context_sensitivity'} and set(metrics.model)=={'baseline','extended'})
def meat(score,a,cols):
 keys=a[cols[0]] if len(cols)==1 else pd.MultiIndex.from_frame(a[cols]);c=pd.factorize(keys,sort=False)[0];ng=c.max()+1;ss=np.bincount(c,weights=score)
 return float(ss@ss)*ng/(ng-1)
for (role,variant),a in pred.groupby(['role','variant']):
 source=te[te.role.eq(role)];ck('Same paired evaluation population '+role+variant,set(map(tuple,a[KEY].to_numpy()))==set(map(tuple,source[KEY].to_numpy())))
 yy=a.attempt.to_numpy();prob=[a.baseline_prediction.to_numpy(),a.extended_prediction.to_numpy()]
 ll=[-yy*np.log(v)-(1-yy)*np.log1p(-v) for v in prob];bs=[(yy-v)**2 for v in prob]
 for j,model in enumerate(['baseline','extended']):
  r=metrics[metrics.role.eq(role)&metrics.variant.eq(variant)&metrics.model.eq(model)].iloc[0]
  ck('Log loss independently recomputed '+role+variant+model,abs(log_loss(yy,prob[j])-r.log_loss)<1e-12)
  ck('Brier independently recomputed '+role+variant+model,abs(brier_score_loss(yy,prob[j])-r.brier)<1e-12)
  ck('Calibration means independently recomputed '+role+variant+model,abs(prob[j].mean()-r.mean_prediction)<1e-12 and abs(yy.mean()-r.observed_rate)<1e-12)
 for name,values in [('log_loss',ll),('brier',bs)]:
  delta=values[0]-values[1];mean=float(delta.mean());r=gains[gains.role.eq(role)&gains.variant.eq(variant)&gains.metric.eq(name)].iloc[0]
  ck('Paired gain '+role+variant+name,abs(mean-r.gain_baseline_minus_extended)<1e-12)
  score=(delta-mean)/len(a);m={g:meat(score,a,[g]) for g in ['game_pk','actor','pitcher','batter','team']}
  m['ga']=m['game_pk']+m['actor']-meat(score,a,['game_pk','actor']);m['gt']=m['game_pk']+m['team']-meat(score,a,['game_pk','team'])
  m['gap']=m['game_pk']+m['actor']+m['pitcher']-meat(score,a,['game_pk','actor'])-meat(score,a,['game_pk','pitcher'])-meat(score,a,['actor','pitcher'])+meat(score,a,['game_pk','actor','pitcher'])
  se=np.sqrt(max(m.values()));ck('Independent paired clusterSE '+role+variant+name,abs(se-r.se)<1e-12)
  ck('Gain CI formula '+role+variant+name,abs(mean-t.ppf(.975,29)*se-r.ci_low)<1e-12 and abs(mean+t.ppf(.975,29)*se-r.ci_high)<1e-12)

# Check train-only transformations and the exact one-column extension without any outcome refitting.
from forecast_methods import design,frames
meta=json.loads((OUT/'logs/prediction_models.json').read_text())
for role in ['Batter','Defense']:
 aa=tr[tr.role.eq(role)].reset_index(drop=True);bb=te[te.role.eq(role)].reset_index(drop=True)
 x,xt,xx,xxt,mm=design(aa,bb,False)
 ck('Extension changes only one flag column '+role,xx.shape[1]==x.shape[1]+1 and xxt.shape[1]==xt.shape[1]+1 and (xx[:,:x.shape[1]]-x).nnz==0 and (xxt[:,:xt.shape[1]]-xt).nnz==0)
 stored=[z for z in meta if z['role']==role and z['variant']=='current_pitch_baseline'][0]
 ck('Train-only switch normalization '+role,abs(stored['switch_mean']-aa.family_switch.mean())<1e-14 and abs(stored['switch_sd']-aa.family_switch.std(ddof=0))<1e-14)
 ck('Train-only numerical medians '+role,stored['numeric_medians']==mm['numeric_medians'])
 cat,num=frames(aa,False);ck('No direct future/outcome predictors '+role,not ({'attempt','success','success_official','is_overturned','final_call','post_bat_score','future_inventory'}&set(cat.columns)|{'attempt','success','success_official','is_overturned'}&set(num.columns)))
 ck('Convergence iterations below cap '+role,all(z['baseline_iterations']<1500 and z['extended_iterations']<1500 for z in meta if z['role']==role))

boot=pd.read_csv(OUT/'results/prediction_refit_bootstrap.csv');summary=pd.read_csv(OUT/'results/prediction_refit_summary.csv')
ck('100 paired model refits per role',boot.groupby('role').size().to_dict()=={'Batter':100,'Defense':100} and not boot.duplicated(['role','replicate']).any())
for z in summary.itertuples():
 values=boot.loc[boot.role.eq(z.role),z.metric+'_gain'];ck('Refit quantiles '+z.role+z.metric,abs(values.quantile(.025)-z.ci_low)<1e-12 and abs(values.quantile(.975)-z.ci_high)<1e-12)
eq=pd.read_csv(OUT/'results/equivalence.csv')
for z in eq.itertuples():
 pv=max(t.sf((z.estimate+z.bound)/z.se,z.df),t.cdf((z.estimate-z.bound)/z.se,z.df));ck('TOST '+z.model+z.margin_name,abs(pv-z.tost_p)<1e-12 and (pv<.05)==z.equivalent_05 and abs(1000*z.bound-z.bound_per1000)<1e-12)
pe=eq[eq.model.isin(['primary_Batter','primary_Defense'])]
ck('Original equivalence margins retained',pe[pe.margin_name.eq('original')].equivalent_05.all())
ck('Primary quarter-point equivalence unresolved',not pe[pe.margin_name.eq('quarter_pp')].equivalent_05.any())
ck('Batting half-point equivalence unresolved',not pe[pe.model.eq('primary_Batter')&pe.margin_name.eq('half_pp')].equivalent_05.iloc[0])
it=pd.read_csv(OUT/'results/interaction_tests.csv');ck('Only5 formal interactions',len(it)==5)
ck('Holm5 recomputed',np.allclose(it.holm_p,multipletests(it.p_value,method='holm')[1]))
ck('No Holm interaction discovery',not it.holm_p.lt(.05).any())
asens=pd.read_csv(OUT/'results/audit_PA_prediction_sensitivity.csv');ck('Whole-PA audit sensitivity same eval',asens.fit_n.eq(72170).all() and asens.evaluation_n.eq(44062).all())
assoc=pd.read_csv(OUT/'results/audit_PA_association_sensitivity.csv');ck('Whole-PA association sensitivity size',assoc.n.eq(93897).all())
for r in asens.itertuples():
 primary=gains[gains.role.eq(r.role)&gains.variant.eq('current_pitch_baseline')&gains.metric.eq(r.metric)].iloc[0]
 ck('Whole-PA omission immaterial at score precision '+r.metric,abs(r.gain-primary.gain_baseline_minus_extended)<1e-6)
ck('Prior files untouched',preserve()==mf['prior_files'],mf['prior_files'])
required=['README.md','research_question.md','literature_review.md','methods.md','model_comparison.md','practical_significance.md','draft_abstract.md','final_decision.md']
ck('Requested text deliverables present',all((OUT/f).is_file() and (OUT/f).stat().st_size>0 for f in required))
for name in ['01_predictive_increment','02_calibration','03_equivalence_margins','04_interactions']:
 for ext in ['png','svg']:ck('Publication figure '+name+ext,(OUT/'figures'/(name+'.'+ext)).stat().st_size>1000)
decision=json.loads((OUT/'logs/decision.json').read_text());ck('Decisive recommendation recorded',decision['recommendation']=='RETURN_TO_INVENTORY')
save('logs/verification_checks.csv',pd.DataFrame(checks))
versions={k:metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','statsmodels','matplotlib']}
deliverables={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.suffix in ['.md','.csv','.png','.svg','.py'] and 'plot_cache' not in p.parts}
dump('logs/final_verification.json',dict(status='PASS',checks=len(checks),all_checks_passed=True,source_hashes_match=True,protocol_sha256=mf['protocol_sha256'],prior_files_preserved=mf['prior_files'],protected_games=483,protected_outcomes_accessed=False,chronological_evaluation_not_independent=True,recommendation='RETURN_TO_INVENTORY',versions=versions,deliverable_sha256=deliverables))
print('PASS',len(checks),'checks; prior files',mf['prior_files'])
