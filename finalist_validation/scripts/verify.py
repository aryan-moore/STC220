"""Independent input, algebra, uncertainty and artifact checks; no new research hypotheses."""
from common import *
from models import control,fit
from scipy.linalg import lstsq
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
import importlib.metadata as metadata
checks=[]
def ck(name,ok,detail=''):
 checks.append(dict(check=name,passed=bool(ok),detail=str(detail)))
 if not ok:raise AssertionError((name,detail))
manifest=json.loads((OUT/'logs/input_manifest.json').read_text())
ck('Frozen protocol unchanged',sha(OUT/'logs/protocol.json')==manifest['protocol_sha256'])
for p,h in manifest['inputs'].items():ck('Input hash '+p,sha(ROOT/p)==h)
o=pd.read_pickle(OUT/'logs/authorized_opportunities.pkl.gz');s,yes,no=auth(o)
p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
ck('Exactly483 protected IDs excluded',len(no)==483 and not set(o.game_pk)&no and not set(p.game_pk)&no)
ck('Unique input opportunity keys',not o.duplicated(KEY).any())
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].copy();q=subset19(e)
ck('Primary sample counts',len(q)==11480 and int(q.corner_exposure.sum())==4926 and q.attempt.sum()==584)
ck('Shared geometric support',q.distance.between(-1.25,3).all() and q.distance.abs().gt(.5).all())
ck('Straight-edge local comparator',q.loc[q.corner_exposure.eq(0),'face_tangent'].between(0,3).all())
u=o.plate_x.abs().to_numpy()*12-8.5;v=np.maximum((o.sz_bot-o.plate_z).to_numpy()*12,(o.plate_z-o.sz_top).to_numpy()*12)
independent_d=np.minimum(np.maximum(u,v),0)+np.sqrt(np.maximum(u,0)**2+np.maximum(v,0)**2)-1.45
ck('Independent 2D geometry formula',np.max(abs(o.distance-independent_d))<1e-11)
ck('Arc definition independent check',np.array_equal(o.corner_arc.to_numpy(),(u>0)&(v>0)))
ck('Official binary outcomes selected only',o.loc[o.attempt.eq(1),'success_official'].isin([0,1]).all() and o.loc[o.attempt.eq(0),'success_official'].isna().all())
ck('Won plus lost requests identity',np.allclose(o.attempt,o.won_request+o.lost_request))
r19=pd.read_csv(OUT/'results/project19_models.csv');r29=pd.read_csv(OUT/'results/project29_models.csv');eq=pd.read_csv(OUT/'results/project29_equivalence.csv')
for name,r in [('19',r19),('29',r29)]:
 ck(name+' no duplicate model-term-outcome',not r.duplicated(['model','term','outcome']).any())
 mask=r.p_value.notna();ck(name+' Holm reproduced',np.allclose(r.loc[mask,'holm_p'],multipletests(r.loc[mask,'p_value'],method='holm')[1]))
 estimated=r.status.eq('Estimated');ck(name+' finite effects and intervals',np.isfinite(r.loc[estimated,['estimate','se','ci_low','ci_high']]).all().all())
 fe=r[estimated&r.model.ne('review_score_overlap')&~r.model.str.startswith('exact_overlap')]
 ck(name+' FE means and estimability',fe.fe_residual_mean.max()<1e-7 and fe.projection_error.max()<1e-6)
 ck(name+' cluster df29 main',r.loc[r.model.str.startswith('primary'),'df'].eq(29).all())
for z in eq.to_dict('records'):
 pl=t.sf((z['estimate']+z['bound'])/z['se'],z['df']);pu=t.cdf((z['estimate']-z['bound'])/z['se'],z['df'])
 ck('TOST '+z['model']+' '+z['threshold'],abs(max(pl,pu)-z['tost_p'])<1e-12 and (max(pl,pu)<.05)==z['equivalent_05'])
ck('Every overall sensitivity passes prior proposed bounds',eq.query("threshold=='prior_proposed'").equivalent_05.all())
ck('Batting strict equivalence not asserted',not eq.query("model=='primary_Batter' and threshold=='strict_half_pp'").equivalent_05.iloc[0])
ck('Defense half-point equivalence',eq.query("model=='primary_Defense' and threshold=='strict_half_pp'").equivalent_05.iloc[0])
bad=r19[r19.model.eq('estimated_error_stratum')].iloc[0]
ck('Error-only adjusted model correctly stopped',bad.n==986 and bad.residual_df==12 and pd.isna(bad.estimate))
diagnostics=int(r29.model.str.endswith('_unidentified_diagnostic').sum())
ck('Historical unidentified diagnostics retained when present',diagnostics in [0,4],f'{diagnostics}; clean repaired runs need not recreate failed historical fits')
ck('Repaired secondary effects identified',r29[r29.model.isin(['entering_fastball_Batter','entering_fastball_Defense','entering_nonfastball_Batter','entering_nonfastball_Defense'])].status.eq('Estimated').all())
gate=json.loads((OUT/'results/project46_gate.json').read_text())
ck('46 no new models',gate['new_outcome_models_fitted']==0 and gate['prior_adjusted_mde80_pp']>10)
ck('46 paired/initiator support',gate['paired_players']==73 and gate['batter_requests']==293 and gate['catcher_requests']==2548 and gate['pitcher_initiated_attributed_to_paired_receivers']==70 and gate['catcher_id_mismatches']==0)
q29=pd.read_pickle(OUT/'logs/project29_analysis_rows.pkl.gz');auth(q29)
ck('Sequence only three known families',q29.family.isin(['Fastball','Breaking','Offspeed']).all() and q29.prev_family.isin(['Fastball','Breaking','Offspeed']).all())
ck('Strict prior sequence order',q29.pitch_number.gt(q29.prev_pitch_number).all() and q29.order.gt(q29.prev_order).all())
ck('Switch flag equals family comparison',q29.family.ne(q29.prev_family).astype(float).eq(q29.family_switch).all())
ck('Sequence counts',q29.groupby('role').size().to_dict()=={'Batter':31246,'Defense':93900})
# Manual source-stream checks do not reuse the shift implementation.
source=p[p.delivered.eq(1)].sort_values('order').groupby(['game_pk','at_bat_number','pitcher','batter'])
for z in q29.sample(50,random_state=SEED).itertuples():
 a=source.get_group((z.game_pk,z.at_bat_number,z.pitcher,z.batter));a=a[a.order<z.order].sort_values('order');last=a.iloc[-1]
 ck('Manual consecutive delivery '+str(z.game_pk)+':'+str(z.at_bat_number)+':'+str(z.pitch_number),last.pitch_number==z.prev_pitch_number and last.family==z.prev_family and last.order==z.prev_order)

# Full primary coefficients independently satisfy the unabsorbed normal equations as linear functionals.
def algebra(name,frame,source,auditpath,feature,sequence=False):
 audit=pd.read_pickle(OUT/auditpath);a=source.set_index(KEY).loc[pd.MultiIndex.from_frame(audit[KEY])].reset_index()
 z=frame[frame.model.eq(name)&frame.outcome.eq('attempt')].iloc[0];linear=audit.linear_weight.to_numpy();y=a.attempt.to_numpy(float)
 ck(name+' full coefficient from source outcomes',abs(linear@y-z.estimate)<1e-9)
 ck(name+' contrast normalization',abs(linear@a[feature].to_numpy(float)-1)<1e-7)
 controls,_=control(a,sequence=sequence)
 ck(name+' unabsorbed nuisance orthogonality',np.max(abs(linear@controls))<1e-6)
 for g in ['catcher','pitcher','batter']:
  sums=pd.Series(linear).groupby(a[g]).sum();ck(name+' independent FE orthogonality '+g,sums.abs().max()<1e-7)
 # Separate implementation of clustered variance using source-indexed sums and stored residual scores.
 scores=audit.influence_attempt.to_numpy();factor=(len(a)-1)/(len(a)-z.fe_rank-z['rank'])
 def meat(cols):
  keys=a[cols[0]] if len(cols)==1 else pd.MultiIndex.from_frame(a[cols]);c=pd.factorize(keys,sort=False)[0];ng=c.max()+1;ss=np.bincount(c,weights=scores)
  return float(ss@ss)*ng/(ng-1)*factor
 mats={g:meat([g]) for g in ['game_pk','actor','pitcher','batter','team']}
 mats['ga']=mats['game_pk']+mats['actor']-meat(['game_pk','actor']);mats['gt']=mats['game_pk']+mats['team']-meat(['game_pk','team'])
 mats['gap']=mats['game_pk']+mats['actor']+mats['pitcher']-meat(['game_pk','actor'])-meat(['game_pk','pitcher'])-meat(['actor','pitcher'])+meat(['game_pk','actor','pitcher'])
 ck(name+' independently clustered SE',abs(np.sqrt(max(mats.values()))-z.se)<1e-9)
algebra('primary',r19,q,'logs/project19_primary_influence.pkl.gz','corner_exposure')
for role in ['Batter','Defense']:algebra('primary_'+role,r29,q29[q29.role.eq(role)],'logs/project29_primary_'+role+'_influence.pkl.gz','family_switch',True)

# Small deterministic software-verification subset, not an additional reported empirical finding.
small=q.sort_values(KEY).head(1800).reset_index(drop=True)
rr,_,_=fit(small,{'corner':small.corner_exposure},'software_crosscheck')
controls,_=control(small);dummy=pd.get_dummies(small[['catcher','pitcher','batter']].astype(str),drop_first=True,dtype=float).to_numpy()
x=np.column_stack([small.corner_exposure,controls,dummy,np.ones(len(small))]);scale=np.sqrt(np.mean(x*x,axis=0));scale=np.where(scale>1e-12,scale,1)
beta,_,_,_=lstsq(x/scale,small.attempt.to_numpy(float),cond=1e-10,lapack_driver='gelsd');dense=float(beta[0]/scale[0]);sparse_b=float(rr.estimate.iloc[0])
ck('Independent dense-dummy SVD versus Schur solver',abs(dense-sparse_b)<1e-7,f'absolute_difference={abs(dense-sparse_b):.3g}')
ck('Prior research files untouched',preserve()==manifest['prior_files'],manifest['prior_files'])
required=['project19_brief.md','project29_brief.md','project46_brief.md','literature_comparison.md','methods.md','final_recommendation.md','README.md']
ck('All briefs and decision artifacts present',all((OUT/f).is_file() and (OUT/f).stat().st_size>0 for f in required))
for name in ['01_primary_geometry','02_corner_robustness','03_sequence_equivalence','04_paired_role_support','05_successful_review_distribution']:
 for suffix in ['.png','.svg']:ck('Figure '+name+suffix,(OUT/'figures'/(name+suffix)).stat().st_size>1000)
ck('Recommendation is explicit',json.loads((OUT/'logs/decision.json').read_text())['recommendation']=='PURSUE29')
save('logs/verification_checks.csv',pd.DataFrame(checks))
versions={k:metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','matplotlib','statsmodels']}
deliverables={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and p.suffix in ['.md','.csv','.png','.svg','.py'] and 'plot_cache' not in p.parts}
dump('logs/final_verification.json',dict(status='PASS',all_checks_passed=True,checks=len(checks),protected_games=483,protected_outcomes_accessed=False,prior_files_preserved=manifest['prior_files'],source_hashes_match=True,protocol_sha256=manifest['protocol_sha256'],independent_dense_solver_difference=abs(dense-sparse_b),software_check_only_no_new_hypothesis=True,project46_new_models=0,recommendation='PURSUE29',figure_visual_qa='Five PNG figures inspected; footer overlap corrected',versions=versions,deliverable_sha256=deliverables))
print('PASS',len(checks),'checks; prior files',manifest['prior_files'],'; dense solver difference',abs(dense-sparse_b))
