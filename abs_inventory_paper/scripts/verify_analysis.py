from common import *
from methods import functions,jacobian,NAMES
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
checks=[]
def ck(name,b,detail=''):
 checks.append(dict(check=name,passed=bool(b),detail=str(detail)))
 if not b:raise AssertionError((name,detail))
manifest=json.loads((OUT/'logs/input_manifest.json').read_text())
ck('Frozen protocol matches',sha(OUT/'logs/protocol.json')==manifest['protocol_sha256'])
for p,h in manifest['inputs'].items():ck('Frozen input '+p,sha(ROOT/p)==h)
source=json.loads((SOURCE/'source_manifest.json').read_text())
for p,h in source['inputs'].items():ck('Original provenance input '+p,sha(ROOT/p)==h)
for p,h in source['cache_sha256'].items():ck('Original cache '+p,sha(SOURCE/p)==h)
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');_,yes,no=auth(q)
ck('No protected outcomes in analysis',len(no)==483 and not set(q.game_pk)&no)
ck('Unique study pitches',not q.duplicated(KEY).any())
ck('Exact original cohort sizes',q.groupby('role').size().to_dict()=={'Batter':58503,'Defense':129786})
ck('Exact exploration population',q.split.eq('exploration').all() and q.game_pk.nunique()==1339)
ck('Outcome accounting labels',np.array_equal(q.attempt,q.won_request+q.lost_request) and q.won_request.le(q.attempt).all())
ck('Role/adverse-call linkage',q.loc[q.role.eq('Batter'),'human_call'].eq('S').all() and q.loc[q.role.eq('Defense'),'human_call'].eq('B').all())
ck('Lagged failures exactly encode bank',np.array_equal(2-q.prior_failures,q.own_inventory) and q.loc[q.own_inventory.eq(1),'prior_failures'].eq(1).all())
ck('History subset rule unchanged',q.history_restricted.eq(q.prior_successes.ge(1)&q.since_review_opportunities.ge(11)).all())
aud=json.loads((OUT/'logs/audit.json').read_text());ck('Independent regulation replay complete',aud['replayed_regulation_rows']==566002 and aud['replayed_regulation_reviews']==8246 and aud['inventory_discrepancies']==0)
original=pd.read_pickle(SOURCE/'opportunities.pkl.gz');auth(original);original=original[original.split.eq('exploration')&original.own_inventory.isin([1,2])]
ck('Original pitch keys unchanged',set(map(tuple,q[KEY].to_numpy()))==set(map(tuple,original[KEY].to_numpy())))
diff=pd.read_csv(OUT/'tables/reproduction_differences.csv');ck('All eight source coefficient/SE comparisons reproduced',len(diff)==8 and diff.max_difference.max()<1e-7 and diff.se_difference.max()<1e-7)
screen=pd.read_csv(OUT/'tables/original_148_screen_reused.csv');ck('148-screen corrections independently recalculated',len(screen)==148 and np.allclose(screen.q_bh,multipletests(screen.p_value,method='fdr_bh')[1]) and np.allclose(screen.p_holm,multipletests(screen.p_value,method='holm')[1]))
rep=pd.read_csv(OUT/'tables/repeat10_reproduced.csv').set_index('own_inventory');ck('Next10 outcome exact counts',rep.loc[1,'n']==972 and rep.loc[1,'repeats']==181 and rep.loc[2,'n']==1310 and rep.loc[2,'repeats']==346)
results=pd.read_csv(OUT/'tables/unified_outcomes.csv');base_values=pd.read_csv(OUT/'tables/base_probabilities.csv');table=pd.read_csv(OUT/'tables/unified_three_outcomes.csv')
ck('Five coherent comparisons per role',len(base_values)==10 and len(results)==160 and len(table)==30)
def meat(score,f,cols):
 key=f[cols[0]] if len(cols)==1 else pd.MultiIndex.from_frame(f[cols]);code=pd.factorize(key,sort=False)[0];ng=int(code.max()+1);s=np.bincount(code,weights=score);return float(s@s)*ng/(ng-1)
for r in base_values.itertuples():
 f=pd.read_pickle(OUT/('logs/weights_'+r.method+'_'+r.role+'.pkl.gz'));auth(f);v=np.array([r.request_one,r.correction_one,r.request_two,r.correction_two]);actual=[]
 ck('Weights positive and keys unique '+r.method+r.role,f.weight.gt(0).all() and not f.duplicated(KEY).any())
 for bank in [1,2]:
  g=f[f.own_inventory.eq(bank)];rr=float(g.weight@g.attempt/g.weight.sum());cc=float(g.weight@g.won_request/g.weight.sum());qq=float(g.weight@g.won_request/(g.weight@g.attempt));actual.extend([rr,cc])
  ck('Exact common-weight identity '+r.method+r.role+str(bank),abs(cc-rr*qq)<1e-14 and 0<cc<rr<1 and 0<qq<1)
 ck('Primitive means independently recomputed '+r.method+r.role,np.allclose(v,actual,rtol=0,atol=1e-14))
 if r.method=='overlap_history':
  subset=q[q.role.eq(r.role)&q.history_restricted];ck('History target keys '+r.role,set(map(tuple,f[KEY].to_numpy()))==set(map(tuple,subset[KEY].to_numpy())))
 inf=f[['influence_'+str(j) for j in range(4)]].to_numpy();ck('Joint influence centered '+r.method+r.role,np.max(abs(inf.sum(axis=0)))<1e-8)
 j=jacobian(v);eps=1e-7;num=np.column_stack([(functions(v+np.eye(4)[i]*eps)-functions(v-np.eye(4)[i]*eps))/(2*eps) for i in range(4)])
 ck('Independent finite-difference Jacobian '+r.method+r.role,np.allclose(j,num,rtol=1e-6,atol=1e-5))
 score=inf@j.T;values=functions(v);ss=results[results.method.eq(r.method)&results.role.eq(r.role)].set_index('outcome')
 for k,name in enumerate(NAMES):
  sc=score[:,k];m={g:meat(sc,f,[g]) for g in ['game_pk','actor','pitcher','batter','team']}
  m['ga']=m['game_pk']+m['actor']-meat(sc,f,['game_pk','actor']);m['gt']=m['game_pk']+m['team']-meat(sc,f,['game_pk','team'])
  m['gap']=m['game_pk']+m['actor']+m['pitcher']-meat(sc,f,['game_pk','actor'])-meat(sc,f,['game_pk','pitcher'])-meat(sc,f,['actor','pitcher'])+meat(sc,f,['game_pk','actor','pitcher'])
  se=np.sqrt(max(m.values()));z=ss.loc[name];b=values[k]
  ck('Independent clustered estimate/SE '+r.method+r.role+name,abs(z.estimate-b)<1e-9 and abs(z.se-se)<1e-9)
  lo=b-t.ppf(.975,29)*se;hi=b+t.ppf(.975,29)*se
  if name.endswith('_ratio'):lo=np.exp(np.log(b)-t.ppf(.975,29)*se/b);hi=np.exp(np.log(b)+t.ppf(.975,29)*se/b)
  ck('CI formula '+r.method+r.role+name,abs(z.ci_low-lo)<1e-9 and abs(z.ci_high-hi)<1e-9)
 ck('Symmetric product identity '+r.method+r.role,abs(ss.loc['yield_difference','estimate']-ss.loc['frequency_component','estimate']-ss.loc['accuracy_component','estimate'])<1e-10)
 if r.method=='exact_common_cells':
  # The common-cell sample is selected by counts/games only,never outcome labels.
  from methods import matched
  sq=q[q.role.eq(r.role)].reset_index(drop=True);matched_q,mv,mi,mw,meta=matched(sq)
  ck('Exact-cell keys,weights,influence reproduced '+r.role,matched_q[KEY].equals(f[KEY]) and np.max(abs(mw-f.weight))<1e-14 and np.max(abs(mi-inf))<1e-12)
for role in ['Batter','Defense']:
 for method in ['overlap_geometry','overlap_context','overlap_history']:
  d=json.loads((OUT/('logs/model_'+method+'_'+role+'.json')).read_text());x=d['diagnostics'];ck('Propensity convergence/gradient '+method+role,x['objective_gradient_max']<1e-6 and x['hessian_solve_error']<1e-8 and x['gradient_check_error']<1e-8 and not x['warnings'])
  ck('No outcomes or exact failed-review count in features '+method+role,not any(any(bad in n for bad in ['attempt','won_request','success_official','is_overturned','prior_failures','post_bat']) for n in d['feature_names']))
  bal=pd.read_csv(OUT/('tables/balance_'+method+'_'+role+'.csv'));ck('Balance diagnostic arithmetic '+method+role,abs(bal.smd_after.abs().max()-x['max_abs_smd_after'])<1e-12)
p=pd.read_csv(OUT/'tables/primary_six_contrasts.csv');ck('Six primary contrasts Holm adjusted',len(p)==6 and np.allclose(p.holm_p6,multipletests(p.p_value,method='holm')[1]))
ck('Primary simultaneous intervals computed',np.allclose(p.simultaneous_ci_low,p.estimate-t.ppf(1-.05/12,29)*p.se))
raw=pd.read_csv(OUT/'tables/raw_counts_rates.csv');ck('Raw denominators/wins exactly reproduced',raw.opportunities.sum()==188289 and raw.requests.sum()==5707 and raw.overturns.sum()==3093 and raw.identity_error.abs().max()<1e-14)
ret=pd.read_csv(OUT/'tables/common_support_retention.csv').set_index('role');ck('Strict matching observed correction retention',ret.loc['Batter','corrections_retained']==178 and ret.loc['Defense','corrections_retained']==198)
ck('Known PA point sensitivity quantified',pd.read_csv(OUT/'tables/known_PA_point_sensitivity.csv').change.abs().max()<.003)
ck('Earlier files preserved',preserve()==manifest['prior_files'])
save('logs/analysis_verification_checks.csv',pd.DataFrame(checks));dump('logs/analysis_verification.json',dict(status='PASS',checks=len(checks),source_hashes_match=True,prior_files_preserved=manifest['prior_files'],protected_games=483,protected_outcomes_accessed=False,accounting_and_uncertainty_independently_checked=True))
print('PASS',len(checks),'analysis checks; protected483 excluded; prior files',manifest['prior_files'])
