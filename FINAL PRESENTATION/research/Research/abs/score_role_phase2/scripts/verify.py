"""Independent arithmetic, covariance, prediction, chronology and preservation checks."""
import json,itertools,re
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import expit
from historical import ROOT,OUT,T,sha,values
from analysis import enrich,Fit,RV,B,TIE

def main():
 checks=[]
 original=json.loads((T/'preservation_manifest.json').read_text())
 changed=[p for p,h in original.items() if sha(ROOT/p)!=h];assert not changed,changed
 meta=json.loads((T/'historical_manifest.json').read_text());db=(ROOT/'Data/MLB.sqlite').stat();assert (db.st_size,db.st_mtime_ns)==(meta['source_size'],meta['source_mtime_ns'])
 checks.append(f'All {len(original)} prior artifact hashes match; database size/mtime unchanged.')
 path=ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz';source=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text())
 assert sha(path)==source['model_data_sha256']
 f=enrich(pd.read_pickle(path));f['global_index']=np.arange(len(f));f['cluster_actor']=f.actor_id.astype(int)
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 assert len(reserved)==483 and not set(f.game_pk)&reserved and len(f)==273270 and not f.duplicated(['game_pk','at_bat_number','pitch_number']).any()
 for q in meta['queries']:assert 2021<=q['year']<=2025 and 'WHERE year=?' in q['sql'] and "game_type='R'" in q['sql']
 assert meta['training_years']==[2021,2022,2023,2024] and meta['validation_year']==2025
 checks.append('Only permitted 2026 cache keys are used; all new database SQL is historical 2021–2025 and disjoint from the 2026 split.')
 g=f[f.split.eq('exploration')&~f.catcher_mismatch].copy().reset_index(drop=True)
 saved=pd.read_csv(T/'matched_score_results.csv');assert len(g)==188720
 diagnostics=pd.read_csv(T/'model_diagnostics.csv');assert len(diagnostics)==8 and diagnostics.gradient_max.lt(1e-5).all()
 assert np.allclose(saved.ci_low,saved.estimate-1.96*saved.se) and np.allclose(saved.ci_high,saved.estimate+1.96*saved.se)
 assert saved.three_way_variance.gt(0).all()
 # Independent standardization loop and influence calculation, without using
 # Fit.endpoints, scenario, summarize_model, or the primary covariance routine.
 primary=saved[saved.model.eq('M1_context')];role_values={};role_if={}
 for role in ['Batter','Defense']:
  fit=Fit.restore(g[g.role.eq(role)],False,1,'M1_context')
  z=g[g.role.eq(role)&g.abs_margin.between(1,3)].copy().reset_index(drop=True)
  counts=z.abs_margin.value_counts();weights=np.array([1/(3*counts[x]) for x in z.abs_margin])
  assert np.isclose(weights.sum(),1) and set(counts.index)=={1,2,3}
  estimates=[];gradients=[];target_values=[]
  for phase in [0,1,2]:
   for sign in [-1,1]:
    avg=np.zeros(len(z));gradient=np.zeros(len(fit.beta))
    for inning in range(phase*3+1,phase*3+4):
     half_is_bottom=z.inning_topbot.eq('Bot').to_numpy();fraction=np.full(len(z),1/3)
     if phase==2:
      fraction[half_is_bottom]=0 if inning==9 else .5
     keep=fraction>0
     a=z.loc[keep].copy();a['status']='Leading' if sign==1 else 'Trailing';a['own_margin']=sign*a.abs_margin;a['inning']=inning;a['phase']=phase
     # M1 contains no win-value term. Explicitly audit that every nonzero-weight
     # bottom9 comparison is absent, and score magnitudes remain paired.
     assert not (inning==9 and a.inning_topbot.eq('Bot').any())
     xx,_,_=fit.builder.transform(a);pred=expit(xx@fit.beta)
     avg[keep]+=fraction[keep]*pred;gradient+=np.asarray(xx.T@(weights[keep]*fraction[keep]*pred*(1-pred))).ravel()
    estimates.append(weights@avg);gradients.append(gradient);target_values.append(avg)
  estimates=np.asarray(estimates);c=np.array([1,-1,0,0,-1,1]);estimate=float(c@estimates)
  names=['early_trailing','early_leading','middle_trailing','middle_leading','late_trailing','late_leading']
  for name,value in zip(names,estimates):
   match=primary[(primary.role==role)&primary.contrast.eq(name)].iloc[0];assert abs(value-match.estimate)<1e-10
  gradient=np.column_stack(gradients)@c;train_inf=(fit.x@fit.lu.solve(gradient))*(fit.f.attempt.to_numpy()-fit.p)
  change=np.column_stack(target_values)@c
  centered=change-pd.Series(change).groupby(z.abs_margin.to_numpy()).transform('mean').to_numpy()
  full=np.zeros(len(g));index=pd.Series(np.arange(len(g)),index=g.global_index)
  full[index.reindex(fit.f.global_index).to_numpy()]+=train_inf
  full[index.reindex(z.global_index).to_numpy()]+=weights*centered
  role_values[role]=estimate;role_if[role]=full
 psi=role_values['Defense']-role_values['Batter'];ii=role_if['Defense']-role_if['Batter']
 d=pd.DataFrame(dict(influence=ii,game=g.game_pk.to_numpy(),actor=g.cluster_actor.to_numpy(),pitcher=g.pitcher.to_numpy()))
 def variance(cols):
  v=d.groupby(cols).influence.sum().to_numpy();return len(v)/(len(v)-1)*np.square(v).sum()
 cov=variance('game')+variance('actor')-variance(['game','actor'])
 cov3=variance('game')+variance('actor')+variance('pitcher')-variance(['game','actor'])-variance(['game','pitcher'])-variance(['actor','pitcher'])+variance(['game','actor','pitcher'])
 target=primary[primary.role.eq('Defense_minus_Batter')&primary.contrast.eq('late_minus_early_score_gap')].iloc[0]
 assert abs(psi-target.estimate)<1e-10 and abs(np.sqrt(cov)-target.se)<1e-9 and abs(np.sqrt(cov3)-target.three_way_se)<1e-9
 checks.append('All six M1 probabilities per role and the primary triple risk estimate/SE reproduce from an independent standardization and two-/three-way covariance implementation; impossible bottom9 contrasts carry zero weight.')
 # The independently estimated historical stake uses only count transitions.
 rv=RV.set_index(['bases','outs','balls','strikes']);revalues=rv.RE.to_dict()
 for ix,row in rv.iterrows():
  bases,outs,balls,strikes=ix
  if balls<3:ball=revalues[(bases,outs,balls+1,strikes)]
  else:
   occupied=[bool(bases&1),bool(bases&2),bool(bases&4)];carry=True;new=[]
   for bit in occupied:new.append(bit or carry);carry=bit and carry
   nb=sum(int(v)*2**i for i,v in enumerate(new));ball=int(carry)+revalues[(nb,outs,0,0)]
  strike=revalues[(bases,outs,balls,strikes+1)] if strikes<2 else (0 if outs==2 else revalues[(bases,outs+1,0,0)])
  assert abs(ball-row.ball_value)<1e-11 and abs(strike-row.strike_value)<1e-11 and abs(max(ball-strike,0)-row.run_stake)<1e-11
 fixture=g.head(1).copy();fixture['role']='Batter';fixture['inning']=9;fixture['inning_topbot']='Bot';fixture['bases']=7;fixture['outs_when_up']=2;fixture['balls']=3;fixture['strikes']=2;fixture['bat_score']=0;fixture['fld_score']=0
 v=values(fixture,RV,B,TIE);assert abs(v.wp_stake.iloc[0]-(1-TIE))<1e-12
 assert f.pre_own_wp.between(0,1).all() and f.wp_stake.between(0,1).all() and (f.wp_stake==np.maximum(f.raw_wp_stake,0)).all()
 # Approximate historical optimization is assessed in normalized score units.
 agg=pd.read_csv(T/'historical_wp_aggregate.csv.gz');train=agg[agg.year.le(2024)]
 n=train.n.to_numpy();tm=train.time.to_numpy(int);signed=np.where(tm%2==1,1,-1)*RV.RE.to_numpy()[train.state.astype(int)];hd=train.home_margin.clip(-10,10).to_numpy();p=expit(B[tm]+B[18+tm]*hd+B[36+tm]*signed)
 residual=n*p-train.wins.to_numpy();score=np.r_[np.bincount(tm,weights=residual,minlength=18),np.bincount(tm,weights=residual*hd,minlength=18),np.bincount(tm,weights=residual*signed,minlength=18)]+np.r_[np.full(18,.1),np.ones(36)]*B
 assert np.max(np.abs(score))/n.sum()<1e-7
 validation=pd.read_csv(T/'historical_wp_validation.csv');assert validation.loc[validation.year.eq(2025),'pitches'].iloc[0]==702460
 checks.append('All 288 historical run transitions and a terminal full-count/walkoff-vs-extra-innings fixture pass; stakes are bounded/truncation-labeled; historical normalized score and independent2025 validation counts reconcile.')
 decomp=pd.read_csv(T/'success_decomposition.csv');orders=pd.read_csv(T/'decomposition_order_sensitivity.csv')
 for (role,pop),z in decomp.groupby(['role','population']):
  z=z.set_index('component');components=z.loc[['location','inventory','count','game_state'],'estimate'].sum();net=z.loc['All measured composition','estimate'];res=z.loc['Residual association / model error','estimate'];observed=z.loc['Observed late-minus-early success','estimate']
  assert abs(components-net)<1e-10 and abs(net+res-observed)<1e-10
  q=orders[(orders.role==role)&(orders.population==pop)]
  assert q.order.nunique()==24 and np.allclose(q.groupby('order').estimate.sum(),net)
  means=q.groupby('component').estimate.mean();assert np.allclose(means.reindex(['location','inventory','count','game_state']),z.loc[['location','inventory','count','game_state'],'estimate'])
  actual=f[f.role.eq(role)&f.split.eq('exploration')&f.date.ge('2026-05-01')&f.attempt.eq(1)]
  if pop!='All':actual=actual[actual.status.eq(pop)]
  e=actual[actual.phase.eq(0)];l=actual[actual.phase.eq(2)];assert abs(l.success.mean()-e.success.mean()-observed)<1e-12
 dd=pd.read_csv(T/'decomposition_model_diagnostics.csv');assert len(dd)==30 and dd.gradient_max.lt(1e-5).all() and pd.to_datetime(dd.training_end).lt('2026-05-01').all() and pd.to_datetime(dd.evaluation_start).ge('2026-05-01').all()
 checks.append('All decomposition populations reproduce actual official success differences; Shapley sums, all24 order allocations, chronological separation and30 nuisance convergence checks pass.')
 for name in ['matched_magnitude_sensitivity','common_actor_target','exact_cluster_deletions','value_target_sensitivity','fixed_inventory_targets','geometry_selection_targets','value_adjustment_change']:
  z=pd.read_csv(T/(name+'.csv'));assert np.allclose(z.ci_low,z.estimate-1.96*z.se) and np.allclose(z.ci_high,z.estimate+1.96*z.se)
 scan=pd.read_csv(T/'cluster_influence_scan.csv');assert scan.loc[scan.cluster_type.eq('own_team'),'cluster'].nunique()==30
 assert pd.read_csv(T/'exact_cluster_deletions.csv').deleted_cluster.nunique()==3
 checks.append('All designated sensitivity interval arithmetic, all30-team influence scan and three exact delete/refit outputs are retained.')
 for name in ['README.md','research_question.md','methods.md','results.md','literature_gap.md','recommendation.md']:
  path=OUT/name;assert path.exists()
  for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
   if not link.startswith(('https:','http:','#')):
    destination=path.parent/link.split('#')[0]
    # This verifier writes its own report after all substantive checks pass.
    if destination.resolve()!=(T/'verification_report.md').resolve():assert destination.exists(),(name,link)
 figures=list((OUT/'figures').glob('*.png'));assert len(figures)==6
 for path in figures:assert path.stat().st_size>10000 and path.with_suffix('.svg').exists() and path.with_suffix('.txt').exists()
 for name in ['analysis_manifest','decomposition_manifest','extras_manifest','value_explanation_manifest','selection_targets_manifest']:
  m=json.loads((T/(name+'.json')).read_text());assert m['status']=='completed' and not m['reserved_records_accessed']
 checks.append('Required reports/local links, six PNG/SVG figure sets and all stage-completion manifests exist.')
 result=dict(status='passed',checks=checks,reserved_records_accessed=False,final_confirmation_executed=False,limits='Checks establish arithmetic/provenance, not complete legal eligibility, causal identification, net strategy value, or independent confirmation. Historical-ruler uncertainty and shrinkage bias are not included in reported intervals.')
 (T/'verification_results.json').write_text(json.dumps(result,indent=2)+'\n');(T/'verification_report.md').write_text('# Verification\n\nAll checks passed.\n\n'+'\n'.join('- '+v for v in checks)+'\n\n'+result['limits']+'\n')
 import sys
 manifest=dict(status='completed',python=sys.version,versions={m:__import__(m).__version__ for m in ['numpy','pandas','scipy','matplotlib']},preserved_files=len(original),reserved_records_accessed=False,final_confirmation_executed=False,source_size=db.st_size,source_mtime_ns=db.st_mtime_ns,script_hashes={p.name:sha(p) for p in (OUT/'scripts').glob('*.py')})
 (T/'run_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 # Execution logs can still receive this final print under shell redirection;
 # hash stable research artifacts, excluding logs, bytecode and the manifest.
 output={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.log' and p.name!='output_manifest.json'}
 (T/'output_manifest.json').write_text(json.dumps(output,indent=2)+'\n')
 print(f'PASS: {len(checks)} verification groups, {len(original)} protected earlier files, {len(output)} output files.')
if __name__=='__main__':main()
