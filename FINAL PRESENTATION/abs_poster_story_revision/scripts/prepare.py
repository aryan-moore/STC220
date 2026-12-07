"""Prepare a storytelling revision from saved ABS results and authorized rows.

No models, tests, new matching rules, database reads or protected outcomes.
"""
from pathlib import Path
import hashlib,json,shutil
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1]
R=OUT/'results';S=OUT/'sources'
for p in [R,S]:p.mkdir(exist_ok=True)
FILES={
 'unified_outcomes.csv':'abs_inventory_paper/tables/unified_outcomes.csv',
 'bridge_results.csv':'abs_poster_final/tables/bridge_results.csv',
 'retention_totals.csv':'abs_poster_final/tables/retention_totals.csv',
 'profile_summary.csv':'abs_poster_final/tables/profile_summary.csv',
 'selection_bridge_changes.csv':'abs_methods_extension/results/selection_bridge_changes.csv',
 'matching_sensitivity.csv':'FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv',
 'support_protocol.md':'FINAL PRESENTATION/final_robustness_audit/protocol.md',
 'schedule.json':'FINAL PRESENTATION/roster_analytics_poster/sources/schedule.json'}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
originals=[ROOT/v for v in FILES.values()]
originals += [ROOT/'abs_poster_final/logs/audited_rows_Defense.pkl.gz',ROOT/'results/exploratory_directions/game_split.csv']
for directory in ['poster','abs_poster_redesign','final_robustness_audit']:
 originals += [p for p in (ROOT/'FINAL PRESENTATION'/directory).glob('*') if p.is_file() and p.suffix in ['.pdf','.svg','.png','.pptx']]
hashes={str(p.relative_to(ROOT)):sha(p) for p in originals}
manifest=R/'original_hashes.json'
if manifest.exists():assert json.loads(manifest.read_text())==hashes,'An original source changed.'
else:manifest.write_text(json.dumps(hashes,indent=2)+'\n')
for dst,src in FILES.items():
 if (S/dst).exists():assert sha(S/dst)==sha(ROOT/src)
 else:shutil.copy2(ROOT/src,S/dst)

q=pd.read_pickle(ROOT/'abs_poster_final/logs/audited_rows_Defense.pkl.gz')
split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
protected=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
explored=set(split.loc[split.split.eq('exploration'),'game_pk'])
assert len(protected)==483 and len(explored)==1339
assert set(q.game_pk)<=explored and not set(q.game_pk)&protected
assert len(q)==129786 and int(q.won_request.sum())==1799
assert q.retained.sum()==114908 and int(q.loc[q.retained,'won_request'].sum())==198
cor=q[q.won_request.eq(1)].copy()
assert cor[['game_pk','at_bat_number','pitch_number']].duplicated().sum()==0
cor[['game_pk','at_bat_number','pitch_number','plate_x','plate_z','sz_bot','sz_top','z_norm','margin','balls','strikes','retained']].to_csv(R/'correction_locations.csv',index=False)
assert np.max(abs((cor.plate_z-cor.sz_bot)/(cor.sz_top-cor.sz_bot)-cor.z_norm))<1e-10

counts=cor.groupby(['balls','strikes']).agg(total=('retained','size'),retained=('retained','sum')).reset_index()
counts['retention_pct']=100*counts.retained/counts.total
assert len(counts)==12 and counts.total.sum()==1799 and counts.retained.sum()==198
profiles=pd.read_csv(S/'profile_summary.csv')
profiles=profiles[(profiles.role=='Defense')&(profiles.dimension=='count_label')].set_index('group')
for r in counts.itertuples():
 old=profiles.loc[f'{r.balls}-{r.strikes}']
 assert old.corrections==r.total and old.corrections_retained==r.retained
first=counts[(counts.balls==0)&(counts.strikes==0)].iloc[0]
assert (int(first.retained),int(first.total))==(181,482)
other={'retained':198-181,'total':1799-482};other['retention_pct']=100*other['retained']/other['total']
assert (other['retained'],other['total'])==(17,1317)
counts.to_csv(R/'correction_retention_by_count.csv',index=False)

u=pd.read_csv(S/'unified_outcomes.csv')
outcomes=u[u.method.eq('overlap_geometry') & u.outcome.str.match('(request|success|yield)_(one|two|difference)$')]
assert len(outcomes)==18
bridge=pd.read_csv(S/'bridge_results.csv');bridge=bridge[bridge.role.eq('Defense')&bridge.outcome.eq('yield_difference')]
assert len(bridge)==4
by=bridge.set_index('method')
before=float(by.loc['full_overlap','estimate']);after=float(by.loc['full_fit_matched_target','estimate'])
shrink=100*(1-abs(after)/abs(before))
assert round(shrink,1)==91.9
pair=pd.read_csv(S/'selection_bridge_changes.csv')
pair=pair[pair.role.eq('Defense')&pair.before.eq('overlap_full')].iloc[0]
assert abs(pair['change']-(after-before))<1e-10
sens=pd.read_csv(S/'matching_sensitivity.csv');sens=sens[sens.role.eq('Defense')]
assert len(sens)==9 and (abs(sens.contrast)<abs(before)).all()
assert sens.majority_opportunities.all() and sens.majority_corrections_excluded.all()
geo=[]
for retained,g in cor.groupby('retained'):
 row={'retained':bool(retained),'n':len(g),'margin_min':g.margin.min(),'margin_q25':g.margin.quantile(.25),
      'margin_median':g.margin.median(),'margin_q75':g.margin.quantile(.75),'margin_max':g.margin.max(),
      'first_pitch':int((g.balls.eq(0)&g.strikes.eq(0)).sum())}
 row.update({f'sector_{k}':int(v) for k,v in g.sector.value_counts().items()});geo.append(row)
pd.DataFrame(geo).to_csv(R/'geometry_diagnostic_summary.csv',index=False)
bands=pd.cut(cor.margin,[-np.inf,0,.5,1,3,np.inf])
cor.groupby(['retained',bands],observed=True).size().rename('successful_challenges').reset_index().to_csv(R/'predefined_margin_band_counts.csv',index=False)

records=lambda d:json.loads(d.to_json(orient='records',double_precision=15))
data={'outcomes':records(outcomes),'bridge':records(bridge),'sensitivity':records(sens),'counts':records(counts),
 'first_count':{'retained':181,'total':482,'retention_pct':100*181/482},'other_counts':other,
 'composition':{'before':100*482/1799,'after':100*181/198},
 'retention':[{'label':'Opportunities','retained':114908,'total':129786,'pct':100*114908/129786},
              {'label':'Review requests','retained':797,'total':3103,'pct':100*797/3103},
              {'label':'Successful challenges','retained':198,'total':1799,'pct':100*198/1799}],
 'shrink_pct':shrink,'paired_change':{'estimate':float(pair['change']),'ci_low':float(pair.ci_low),'ci_high':float(pair.ci_high)},
 'rules':['F5','F3','F10','M3','M5','M10','I5','S5','IM5'],'geometry_summary':geo}
(R/'chart_data.json').write_text(json.dumps(data,indent=2,default=lambda x:x.item(),allow_nan=False)+'\n')
outcomes.to_csv(R/'absolute_rates_and_changes.csv',index=False)
bridge.to_csv(R/'weighting_comparisons.csv',index=False)
sens.to_csv(R/'nine_comparison_rules.csv',index=False)
print(json.dumps({'zero_zero_retention':100*181/482,'other_count_retention':100*17/1317,
                  'point_magnitude_reduction':shrink,'correction_locations':len(cor),'new_models':0,'protected_games_accessed':False},indent=2))
