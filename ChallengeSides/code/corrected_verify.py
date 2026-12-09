"""Numerical audit of the corrected release; preserve and extend historical checks."""
from core import *
import historical_checks as old
from corrections import jacobian
from correction_variance import gradient
from analysis import targets
from reconciliation import effects
from scipy.special import logit
from scipy.stats import beta
import hashlib,zipfile,re,ast

def read(n):return pd.read_csv(T/f'{n}.csv')
def eq(a,b):return np.allclose(a,b,atol=1e-9,rtol=1e-8,equal_nan=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 old.main();prior=json.loads((V/'historical_checks_corrected_release.json').read_text());checks=prior['checks'].copy()
 def check(name,condition,detail=None):
  if not bool(condition):raise AssertionError((name,detail))
  checks[name]=True if detail is None else detail
 backup=json.loads((V/'pre_corrections_manifest.json').read_text());archive=OUT/backup['archive'];check('pre_audit_archive_hash',sha(archive)==backup['archive_sha256'])
 with zipfile.ZipFile(archive) as z:check('all_original_release_files_recoverable',all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in backup['files'].items()),dict(files=len(backup['files'])))
 before=json.loads((V/'correction_preservation_before.json').read_text());changed=[n for n,value in before.items() if not (ROOT/n).is_file() or [(ROOT/n).stat().st_size,(ROOT/n).stat().st_mtime_ns]!=value];check('external_files_untouched_during_corrections',not changed,dict(files=len(before),changed=changed))
 check('correction_plan_hash',sha(OUT/'sources/corrections_analysis_plan.md')==(V/'corrections_plan_sha256.txt').read_text().split()[0])
 q=load();raw=read('raw_probability_effects');p=[];influences=[]
 for role in ['Batter','Defense']:
  for bank in [2,1]:
   m=(q.role.eq(role)&q.own_inventory.eq(bank)).to_numpy();n=int(m.sum());y=int(q.loc[m,'attempt'].sum());p.append(y/n);influences.append(m*(q.attempt.to_numpy()-y/n)/n)
 check('raw_counts_and_effect_identities',eq(raw.estimate,effects(np.array(p))) and p[1]>p[0] and p[3]<p[2])
 # Independent finite-difference Jacobian over four raw probabilities, then independent grouped variance.
 p=np.array(p);J=np.column_stack([(effects(p+np.eye(4)[j]*1e-6)-effects(p-np.eye(4)[j]*1e-6))/(2e-6) for j in range(4)]);check('effect_jacobian_finite_difference',eq(J,jacobian(p)))
 u=np.column_stack(influences)@J.T
 for j,r in enumerate(raw.itertuples()):
  a=u[:,j];v=r.estimate;ratio=r.quantity in ['bat_RR','def_RR','RR_ratio'];a=a/v if ratio else a;center=np.log(v) if ratio else v
  def var(cols):
   x=q[cols].copy();x['u']=a-a.mean();s=x.groupby(cols).u.sum();return (s@s)*len(s)/(len(s)-1)
  vg=var(['game_pk']);vv=[vg]+[vg+var([c])-var(['game_pk',c]) for c in ['team','catcher','pitcher']];se=np.sqrt(max(vv));ci=center+t.ppf(.975,29)*se*np.array([-1,1]);ci=np.exp(ci) if ratio else ci;check('raw_interval_'+r.quantity,eq(ci,[r.low,r.high]))
 rawor=read('raw_conditional_effect').iloc[0];check('raw_odds_vs_risks',eq(rawor.OR_ratio,np.exp(logit(p)@np.array([1,-1,-1,1]))) and abs(rawor.OR_ratio-raw.iloc[-1].estimate)>1e-3)
 lad=read('adjustment_ladder_conditional');lp=read('adjustment_ladder_probability_effects');check('fixed_ladder_complete',len(lad)==7 and lad.stage.tolist()==list(range(7)) and (lad.gradient<2e-4).all() and (lad.high<1).all())
 check('ladder_raw_and_full_reproduce',eq(lad.iloc[0].OR_ratio,rawor.OR_ratio) and eq(lad.iloc[-1].OR_ratio,read('conditional_effect').iloc[0].OR_ratio))
 for m,z in lp.groupby('method'):check('ladder_effects_'+m,eq(z.estimate,effects(z.estimate.iloc[:4].to_numpy())))
 inn=read('raw_inning_distribution');dec=read('inning_decomposition')
 for r in dec.itertuples():
  z=inn[inn.role.eq(r.role)];a=z[z.own_inventory.eq(1)].set_index('inning');b=z[z.own_inventory.eq(2)].set_index('inning');w1=a.opportunities/a.opportunities.sum();w2=b.opportunities/b.opportunities.sum();check('inning_decomposition_'+r.role,eq(r.raw_RD,r.symmetric_within_inning_component+r.symmetric_composition_component) and eq(r.raw_RD,w1@a.rate-w2@b.rate))
 ret=read('prior_review_target_retention');m=q.since_review_opportunities.ge(0);check('prior_review_target_denominators',m.sum()==101078 and q.loc[m,'attempt'].sum()==3252 and ret.retained_n.sum()==101078 and ret.retained_requests.sum()==3252)
 check('no_review_structure',q.loc[q.own_inventory.eq(1),'since_review_opportunities'].ge(0).all() and q.loc[q.own_inventory.eq(2),'since_review_opportunities'].lt(0).mean()>.64)
 check('reviewed_screen_not_full_feasibility',((m&q.own_inventory.eq(1)&q.own_successes.eq(0)).sum()==28889) and not (m&q.own_inventory.eq(2)&q.own_successes.eq(0)).any())
 # Independently rebuild predictions/gradient/Hessian from saved full coefficients for prior-target interval.
 d=Design(q);X=d.transform(q);b=read('primary_coefficients').beta.to_numpy();eta=X@b;jL=d.names.index('last');jD=d.names.index('role_last');role=q.role.eq('Defense').to_numpy();last=q['last'].to_numpy();shift=b[jL]+role*b[jD];eta0=eta-last*shift;p0=expit(eta0);p1=expit(eta0+shift);pr=[];gr=[]
 for r in ['Batter','Defense']:
  w=(m&q.role.eq(r)).to_numpy(float);w/=w.sum()
  for state,pp in [(0,p0),(1,p1)]:
   pr.append(w@pp);s=w*pp*(1-pp);g=X.T@s;g[jL]+=((state-last)*s).sum();g[jD]+=((state-last)*role*s).sum();gr.append(g)
 pr=np.array(pr);z=read('prior_review_target_effects');check('prior_review_saved_predictions',eq(z.estimate,effects(pr)))
 gg=np.array(gr).T@jacobian(pr).T;pred=expit(eta);H=X.T@(X*(pred*(1-pred))[:,None])+np.diag(d.pen);a=X@np.linalg.solve(H,gg)*(q.attempt.to_numpy()-pred)[:,None];a-=a.mean(0)
 for k,r in enumerate(z.itertuples()):
  ratio=r.quantity in ['bat_RR','def_RR','RR_ratio'];v=r.estimate;aa=a[:,k]/v if ratio else a[:,k];ss=max(np.sqrt(max(c[0,0],0)) for c in prev.covariances(aa,q).values());ci=(np.log(v) if ratio else v)+t.ppf(.975,29)*ss*np.array([-1,1]);ci=np.exp(ci) if ratio else ci;check('prior_review_interval_'+r.quantity,eq(ci,[r.low,r.high]))
 del X,H,a
 identities=read('eligibility_identity_evidence');metadata=json.loads((OUT/'sources/mlb_player_identity_response.json').read_text());official={x['id']:x['primaryPosition']['abbreviation'] for x in metadata['people']};check('official_identity_agreement',len(identities)==33 and all(official[r.pitcher]==r.primary_position for r in identities.itertuples()) and identities.identified_position_player.sum()==30)
 dropped=read('position_player_excluded_records');kept=read('legitimate_pitcher_screen_records');check('position_player_screen_separation',len(dropped)==240 and dropped.attempt.sum()==0 and len(kept)==80 and kept.attempt.sum()==2 and set(dropped.pitcher)<=set(identities.loc[identities.identified_position_player,'pitcher']) and set(kept.pitcher)=={687223,676680,642232})
 check('exclusion_keys_match_analysis',len(q[K].merge(dropped[K],on=K,validate='one_to_one'))==240 and not dropped.duplicated(K).any());s=read('verified_position_player_sensitivity').iloc[0];check('identified_exclusion_fit',s.n==188049 and s.events==5707 and s.gradient<2e-4 and abs(s.OR_ratio-.6396257038838902)<1e-9)
 # Independently re-form scalar two-way and exact product-weight variances from row scores.
 ws,g,keep,target=targets(q);vc=read('smoothing_variance_comparison');com=read('smoothing_variance_components');sim=read('smoothing_variance_simulation');diag=json.loads((V/'smoothing_variance_diagnostics.json').read_text());draws=np.load(V/'correction_smoothing_draws.npz')
 for estimated in [False,True]:
  label='estimated_target' if estimated else 'fixed_target';rr,u,hn,hy=gradient(g,target,estimated);vals={}
  for kind,cols in [('game',['game_pk']),('team',['team']),('intersection',['game_pk','team'])]:
   f=q[cols].copy();f['u']=u-u.mean();sums=f.groupby(cols).u.sum();v=float(sums@sums*len(sums)/(len(sums)-1));vals[kind]=v;check('variance_component_'+label+'_'+kind,eq(v,com.loc[com.target.eq(label)&com.component.eq(kind),'variance'].iloc[0]))
  v=vals['game']+vals['team']-vals['intersection'];r=vc[vc.target.eq(label)&vc.method.eq('two_way_linearized')].iloc[0];check('two_way_variance_'+label,v>0 and eq(np.sqrt(v),r.se_log))
  for method in ['game','team','intersection','crossed']:
   a=draws[label+'_'+method];r=vc[vc.target.eq(label)&vc.method.eq(method+'_bootstrap')].iloc[0];check('bootstrap_sd_'+label+'_'+method,len(a)==1000 and eq(a.std(ddof=1),r.se_log))
  check('variance_derivative_'+label,diag['targets'][label]['finite_difference_max_error']<1e-8)
 check('simulation_fixed_scenarios',len(sim)==20 and sim.replicates.eq(6000).all() and set(sim.scenario)=={'independent_cells','game_effect','team_effect','both_effects'})
 check('simulation_diagnoses_conservatism',sim.loc[sim.scenario.eq('independent_cells')&sim.method.eq('crossed_product'),'ratio_to_truth'].iloc[0]>2.8 and sim.loc[sim.method.eq('two_way'),'ratio_to_truth'].between(.94,1.06).all())
 check('original_h1_not_replaced',abs(read('historical_test_families').loc[lambda x:x.hypothesis.eq('H1'),'p'].iloc[0]-.14429125464661208)<1e-12)
 wild=read('wild_score_resolution_audit')
 for r in wild.itertuples():check('wild_MC_'+r.cluster,r.B==3999 and r.exceedances==0 and eq(r.plus_one_MC_p,(r.exceedances+1)/(r.B+1)) and eq(r.binomial_tail_upper95,1-.05**(1/r.B)) and r.binomial_tail_upper95>r.plus_one_MC_p and eq(r.holm7_plus_one,7*r.plus_one_MC_p))
 # Every logged forest/probability point must match a numerical source, not a hand-entered estimate.
 plot=read('corrected_figure_plot_values');sources=[read(n) for n in ['raw_probability_effects','regression_probability_effects','bayesian_probability_effects','empirical_probability_effects','smoothing_variance_comparison','adjustment_ladder_probability_effects','extension_probability_effects']];possible=np.vstack([x[['estimate','low','high']].to_numpy() for x in sources]);conds=pd.concat([lad,read('robustness_conditional'),read('verified_position_player_sensitivity')]);possible=np.vstack([possible,conds[['OR_ratio','low','high']].to_numpy()])
 check('all_logged_figure_points_match_sources',all(np.any(np.all(np.isclose(possible,x,atol=1e-9,rtol=1e-8),axis=1)) for x in plot[['estimate','low','high']].to_numpy()),dict(points=len(plot)))
 full=read('regression_probability_effects');full=full[full.method.eq('Regression_full_role')]
 for r in plot.itertuples():
  fig=str(r.figure)
  if fig=='01':
   role,label,state=r.label.split(' ',1)[0],r.label.rsplit(' ',1)[0].split(' ',1)[1],r.label.rsplit(' ',1)[1];prefix='bat' if role=='Batter' else 'def';data=raw if label=='Raw observed' else full;expected=data[data.quantity.eq(prefix+('_two' if state=='0' else '_one'))].iloc[0]
  elif fig=='04':
   stage=lad[lad.label.eq(r.label)].iloc[0]
   expected=lp[lp.method.eq(stage.specification)&lp.quantity.eq('bat_RR')].iloc[0] if r.panel=='Batting RR' else pd.Series(dict(estimate=stage.OR_ratio,low=stage.low,high=stage.high))
  elif fig=='05':
   cr=conds[conds.specification.eq(r.label)].iloc[0];expected=pd.Series(dict(estimate=cr.OR_ratio,low=cr.low,high=cr.high))
  elif fig=='06':
   mapping={'Game':'game_linearized','Team':'team_linearized','Game + team − intersection':'two_way_linearized','Crossed product bootstrap':'crossed_bootstrap'};expected=vc[vc.target.eq('fixed_target')&vc.method.eq(mapping[r.label])].iloc[0]
  else:continue
  check('semantic_plot_'+fig+'_'+r.panel+'_'+r.label,eq([r.estimate,r.low,r.high],expected[['estimate','low','high']].to_numpy(float)))
 check('raw_reversal_in_main_figures',{'01','02','04'}<=set(plot.figure.astype(str)) and (OUT/'figures/04_adjustment_ladder.png').is_file() and not (OUT/'figures/04_geometry_curves.png').exists())
 required=['TA_REVIEW.md','RESEARCH_REPORT.md','RESULTS_SUMMARY.md','METHODS_AND_ASSUMPTIONS.md','ROBUSTNESS_AUDIT.md','FIGURE_GUIDE.md','LITERATURE_REVIEW.md','AUDIT_RESPONSE.md','CORRECTION_LOG.md','UNRESOLVED_ISSUES.md']
 check('corrected_required_documents',all((OUT/n).is_file() and (OUT/n).stat().st_size>300 for n in required));check('all_audit_findings_answered',len(read('audit_response_register'))==14)
 for name in ['TA_REVIEW.md','RESULTS_SUMMARY.md','RESEARCH_REPORT.md']:check('prominent_h1_and_raw_'+name,all(s in (OUT/name).read_text() for s in ['0.144291','raw','adjust']))
 check('corrected_figure6_explanation','Repeated teams widen uncertainty' not in (OUT/'code/corrected_figures.py').read_text() and 'Uncertainty depends on the variance estimator' in (OUT/'code/corrected_figures.py').read_text() and 'Product weights add rather than subtract' in (OUT/'FIGURE_GUIDE.md').read_text())
 for p in (OUT/'code').glob('*.py'):ast.parse(p.read_text())
 result=dict(passed=True,release='audit-corrected 2026-12-08',checks_count=len(checks),checks=checks,limitations=['Exploratory, selected, same-data inference; historical H1 remains nonsignificant.','History feasibility, legal eligibility, dependence, model/kernel bias and causal identification remain unresolved.','No finite-sample coverage or independent confirmation is implied.']);dump('final_checks',result);print('CORRECTED RELEASE PASS:',len(checks),'checks;',len(before),'external files unchanged; all100 original files recoverable.',flush=True)
if __name__=='__main__':main()
