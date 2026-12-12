from common import *
from scipy import sparse
from scipy.special import expit,logit
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
checks=[]
def ck(name,ok,detail=''):
 checks.append(dict(check=name,passed=bool(ok),detail=str(detail)))
 if not ok:raise AssertionError((name,detail))
mf=json.loads((OUT/'logs/input_manifest.json').read_text())
ck('Frozen protocol hash',sha(OUT/'logs/protocol.json')==mf['protocol_sha256'])
for p,h in mf['inputs'].items():ck('Input hash '+p,sha(ROOT/p)==h)
prior=ROOT/'idea29_final_validation';prior_verification=json.loads((prior/'logs/final_verification.json').read_text())
ck('Previous 144-check audit recorded PASS',prior_verification['status']=='PASS' and prior_verification['checks']==144 and prior_verification['all_checks_passed'])
for p,h in prior_verification['deliverable_sha256'].items():ck('Prior artifact unchanged '+p,sha(prior/p)==h)
pm=json.loads((prior/'logs/input_manifest.json').read_text())
for p,h in pm['inputs'].items():ck('Prior audited source unchanged '+p,sha(ROOT/p)==h)
cm=json.loads((OUT/'logs/comparison_source_hashes.json').read_text())
for p,h in cm['hashes'].items():ck('Inventory comparison source hash '+p,sha(ROOT/p)==h)
q=pd.read_pickle(prior/'logs/analysis_rows.pkl.gz');_,yes,no=auth(q)
ck('483 protected games excluded',len(no)==483 and not set(q.game_pk)&no)
ck('Study pitch keys unique',not q.duplicated(KEY).any())
ck('Immediate player/order linkage',q.pitcher.eq(q.prev_pitcher).all() and q.batter.eq(q.prev_batter).all() and q.order.gt(q.prev_order).all() and q.pitch_number.gt(q.prev_pitch_number).all())
ck('Known families and switch labels',q.family.isin(['Fastball','Breaking','Offspeed']).all() and q.prev_family.isin(['Fastball','Breaking','Offspeed']).all() and q.family.ne(q.prev_family).astype(float).eq(q.family_switch).all())
ck('Pre-pitch bank/count ranges',q.own_inventory.isin([1,2]).all() and q.balls.between(0,3).all() and q.strikes.between(0,2).all() and q.inning.le(9).all())
ex=q[q.split.eq('exploration')];tr=q[q.forecast_sample.eq('fit')];te=q[q.forecast_sample.eq('evaluate')]
ck('Exploration sizes unchanged',ex.groupby('role').size().to_dict()=={'Batter':31246,'Defense':93900})
ck('Strict chronology and distinct games',pd.to_datetime(tr.game_date).max()<pd.to_datetime(te.game_date).min() and not set(tr.game_pk)&set(te.game_pk))
ck('Later evaluation exploration only',te.split.eq('exploration').all())
ck('Fit/eval sizes',tr.groupby('role').size().to_dict()=={'Batter':24156,'Defense':72173} and te.groupby('role').size().to_dict()=={'Batter':14574,'Defense':44062})
pred=pd.read_pickle(prior/'logs/evaluation_predictions.pkl.gz');auth(pred)
ck('Prediction pairs unique',not pred.duplicated(['variant']+KEY).any())
gains=pd.read_csv(OUT/'tables/prediction_gains_reused.csv');metrics=pd.read_csv(OUT/'tables/prediction_metrics_reused.csv')
for (role,variant),a in pred.groupby(['role','variant']):
 y=a.attempt.to_numpy();p=a.baseline_prediction.to_numpy();p2=a.extended_prediction.to_numpy()
 ll=lambda v:-y*np.log(v)-(1-y)*np.log1p(-v)
 for name,v1,v2 in [('log_loss',ll(p),ll(p2)),('brier',(y-p)**2,(y-p2)**2)]:
  z=gains[gains.role.eq(role)&gains.variant.eq(variant)&gains.metric.eq(name)].iloc[0]
  ck('Recomputed paired scores '+role+variant+name,abs(np.mean(v1-v2)-z.gain_baseline_minus_extended)<1e-12)
  for model,v in [('baseline',v1),('extended',v2)]:
   m=metrics[metrics.role.eq(role)&metrics.variant.eq(variant)&metrics.model.eq(model)].iloc[0]
   ck('Recomputed score mean '+role+variant+name+model,abs(v.mean()-m[name])<1e-12)

sub=pd.read_csv(OUT/'tables/new_subgroup_estimates.csv');it=pd.read_csv(OUT/'tables/interaction_family.csv')
ck('Four joint models, twelve contrasts',len(sub)==12 and sub.model.nunique()==4 and sub.status.eq('Estimated').all())
ck('Joint contrasts identified and FE projection accurate',sub.projection_error.max()<1e-6 and sub.fe_residual_mean.max()<1e-7)
ck('Full nine-test Holm family retained',len(it)==9 and np.allclose(it.holm_p9,multipletests(it.p_value,method='holm')[1]))
ck('No corrected interaction discovery',not it.holm_p9.lt(.05).any())
for r in sub.itertuples():
 ck('Subgroup CI '+r.model+r.term,abs(r.ci_low-(r.estimate-t.ppf(.975,r.df)*r.se))<1e-12 and abs(r.ci_high-(r.estimate+t.ppf(.975,r.df)*r.se))<1e-12)
for role in ['Batter','Defense']:
 a=sub[sub.role.eq(role)]
 for prefix,terms in [('inventory_',['bank2_switch','bank1_switch','bank1_minus_bank2']),('phase_',['early_switch','late_switch','late_minus_early'])]:
  ss=a[a.model.eq(prefix+role)].set_index('term');ck('Contrast algebra '+prefix+role,abs(ss.loc[terms[1],'estimate']-ss.loc[terms[0],'estimate']-ss.loc[terms[2],'estimate'])<1e-12)
support=pd.read_csv(OUT/'tables/interaction_support.csv')
for r in support.itertuples():
 s=ex[ex.role.eq(r.role)]
 if r.test=='inventory':s=s[s.own_inventory.eq(float(r.group))]
 else:s=s[s.inning.le(3) if r.group=='early1-3' else s.inning.ge(7)]
 ck('Independent subgroup support '+r.test+r.role+r.group,len(s)==r.n and s.attempt.sum()==r.requests and s.family_switch.sum()==r.switches and s.game_pk.nunique()==r.games)

rd=pd.read_csv(OUT/'tables/standardized_risk_differences.csv');diag=json.loads((OUT/'logs/standardization_diagnostics.json').read_text());gd=[]
def meat(score,a,cols):
 k=a[cols[0]] if len(cols)==1 else pd.MultiIndex.from_frame(a[cols]);c=pd.factorize(k,sort=False)[0];ng=c.max()+1;ss=np.bincount(c,weights=score);return float(ss@ss)*ng/(ng-1)
for r in rd.itertuples():
 role=r.role;target=pd.read_pickle(OUT/('logs/standardized_target_'+role+'.pkl.gz'));inf=pd.read_pickle(OUT/('logs/standardized_influence_'+role+'.pkl.gz'));auth(target);auth(inf)
 ck('Standardization target keys '+role,target[KEY].equals(te[te.role.eq(role)][KEY].reset_index(drop=True)))
 ck('RD average and probability identity '+role,np.max(abs(target.p_switch-target.p_repeat-target.rd))<1e-14 and abs(target.rd.mean()-r.standardized_RD)<1e-14)
 ck('Risk probabilities bounded '+role,target[['p_switch','p_repeat']].gt(0).all().all() and target[['p_switch','p_repeat']].lt(1).all().all())
 score=inf.influence.to_numpy();mm={x:meat(score,inf,[x]) for x in ['game_pk','actor','pitcher','batter','team']}
 mm['ga']=mm['game_pk']+mm['actor']-meat(score,inf,['game_pk','actor']);mm['gt']=mm['game_pk']+mm['team']-meat(score,inf,['game_pk','team'])
 mm['gap']=mm['game_pk']+mm['actor']+mm['pitcher']-meat(score,inf,['game_pk','actor'])-meat(score,inf,['game_pk','pitcher'])-meat(score,inf,['actor','pitcher'])+meat(score,inf,['game_pk','actor','pitcher'])
 ck('Independent joint clustered SE '+role,abs(np.sqrt(max(mm.values()))-r.se)<1e-12)
 ck('RD95 and90 intervals '+role,abs(r.ci_low-(r.standardized_RD-t.ppf(.975,29)*r.se))<1e-12 and abs(r.ci90_high-(r.standardized_RD+t.ppf(.95,29)*r.se))<1e-12)
 d=next(d for d in diag if d['role']==role)
 ck('Exact saved model recovery '+role,d['saved_prediction_max_difference']==0 and not d['warnings'])
 ck('Hessian solve and centered influence '+role,d['solve_max_error']<1e-10 and abs(score.sum())<1e-10)
 ck('Fitting uncertainty included '+role,r.se>d['se_target_only']*10)
 # Check standardization gradient by finite differences; no model fitting or new hypotheses.
 aa=tr[tr.role.eq(role)].reset_index(drop=True);bb=te[te.role.eq(role)].reset_index(drop=True)
 _,_,_,xt,meta=F.design(aa,bb,False);zt=sparse.hstack([xt,np.ones((len(bb),1))],format='csr');flag=xt.shape[1]-1
 p0=target.p_repeat.to_numpy();p1=target.p_switch.to_numpy();w0=p0*(1-p0);w1=p1*(1-p1)
 gradient=np.asarray(zt.T@(w1-w0)).ravel()/len(bb);gradient[flag]=((1-meta['switch_mean'])*sum(w1)+meta['switch_mean']*sum(w0))/(meta['switch_sd']*len(bb))
 eps=1e-5;errors=[]
 for idx in [0,zt.shape[1]//2,flag,zt.shape[1]-1]:
  v=zt[:,idx].toarray().ravel();v0=v.copy();v1=v.copy()
  if idx==flag:v0[:]=-meta['switch_mean']/meta['switch_sd'];v1[:]=(1-meta['switch_mean'])/meta['switch_sd']
  plus=np.mean(expit(logit(p1)+eps*v1)-expit(logit(p0)+eps*v0));minus=np.mean(expit(logit(p1)-eps*v1)-expit(logit(p0)-eps*v0));errors.append(abs((plus-minus)/(2*eps)-gradient[idx]))
 gd.append(dict(role=role,max_gradient_error=max(errors),columns_checked=4))
 ck('Numerical gradient check '+role,max(errors)<1e-8)
 # The toggled model reconstructs its actually observed flag probabilities.
 act=np.where(target.family_switch.eq(1),p1,p0);old=pred[pred.role.eq(role)&pred.variant.eq('current_pitch_baseline')].set_index(KEY).loc[pd.MultiIndex.from_frame(target[KEY])]
 ck('Observed-flag probabilities recover saved forecast '+role,np.max(abs(act-old.extended_prediction.to_numpy()))<1e-12)
dump('logs/gradient_verification.json',gd)
for path,bname,ename in [('association_equivalence_reused.csv','estimate','margin_name'),('standardized_equivalence_secondary.csv','rd','margin')]:
 a=pd.read_csv(OUT/'tables'/path)
 for i,z in a.iterrows():
  df=z.get('df',29);b=z[bname];pv=max(t.sf((b+z.bound)/z.se,df),t.cdf((b-z.bound)/z.se,df));ck('Recomputed TOST '+path+str(i),abs(pv-z.tost_p)<1e-12 and (pv<.05)==z.equivalent_05)
 ck('Original margin definitions '+path,a[a[ename].eq('original')].groupby('role').bound.first().to_dict()=={'Batter':.01,'Defense':.005})
eq=pd.read_csv(OUT/'tables/association_equivalence_reused.csv');ck('All reused robustness original bounds pass',eq[eq.margin_name.eq('original')].equivalent_05.all())
ck('Primary LPM quarter-point conclusion unchanged',not eq[eq.model.str.startswith('primary_')&eq.margin_name.eq('quarter_pp')].equivalent_05.any())
seq=pd.read_csv(OUT/'tables/standardized_equivalence_secondary.csv');ck('Secondary defensive quarter passes but batting half fails',seq[seq.role.eq('Defense')&seq.margin.eq('quarter_pp')].equivalent_05.iloc[0] and not seq[seq.role.eq('Batter')&seq.margin.eq('half_pp')].equivalent_05.iloc[0])
ck('Prior file metadata preserved',preserve()==mf['prior_files'])
for p in ['README.md','decision_report.md','results.md','methods_and_audit.md','literature_matrix.md','reproduction.md','figures/final_validation.png','figures/final_validation.svg']:
 ck('Deliverable present '+p,(OUT/p).is_file() and (OUT/p).stat().st_size>500)
decision=json.loads((OUT/'logs/decision.json').read_text());ck('Conditional NO-GO with no paper draft',decision['decision']=='NO-GO' and not decision['paper_drafted'] and not (ROOT/'abs_pitch_sequence_paper').exists())
save('logs/verification_checks.csv',pd.DataFrame(checks))
files={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.csv','.png','.svg'] and '__pycache__' not in p.parts}
dump('logs/final_verification.json',dict(status='PASS',checks=len(checks),prior_audit_checks_reused=144,prior_artifact_hashes_verified=len(prior_verification['deliverable_sha256']),prior_files_preserved=mf['prior_files'],source_hashes_match=True,protected_games=483,protected_outcomes_accessed=False,decision='NO-GO',recommendation='RETURN_TO_INVENTORY',deliverable_sha256=files))
print('PASS',len(checks),'checks; preserved',mf['prior_files'],'prior files; no protected outcomes')
