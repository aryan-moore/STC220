"""Essential construction/accounting diagnostics only. No fits or SQL access."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[1]
PRIOR=ROOT/'results/abs_equity_feasibility'
BOUND=ROOT/'results/abs_boundary_exploratory'
meta=json.loads((PRIOR/'data_manifest.json').read_text())
source=PRIOR/'called_sample.pkl.gz'
digest=hashlib.sha256(source.read_bytes()).hexdigest()
assert digest==meta['called_sample_sha256']
splits=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
permit=set(splits.loc[splits.split.isin(['training','exploration']),'game_pk'])
assert len(permit)==1942
f=pd.read_pickle(source)
assert set(f.game_pk)<=permit and set(f.split)=={'training','exploration'}
assert not f.duplicated(['game_pk','at_bat_number','pitch_number']).any()
assert len(f)==294063

profiles=[]
for label,q in [('training',f[f.split.eq('training')]),('exploration',f[f.split.eq('exploration')]),('combined',f)]:
 g=q.groupby('batter').agg(calls=('batter','size'),games=('game_pk','nunique'),
 top_min_ft=('sz_top','min'),top_max_ft=('sz_top','max'),top_values=('sz_top','nunique'),
 bot_min_ft=('sz_bot','min'),bot_max_ft=('sz_bot','max'),bot_values=('sz_bot','nunique'),
 zone_min_in=('zone_inches','min'),zone_max_in=('zone_inches','max'),
 zone_median_in=('zone_inches','median'),groups=('height_group','nunique')).reset_index()
 g['top_range_in']=12*(g.top_max_ft-g.top_min_ft)
 g['bot_range_in']=12*(g.bot_max_ft-g.bot_min_ft)
 g['zone_range_in']=g.zone_max_in-g.zone_min_in
 g.insert(0,'population',label);profiles.append(g)
p=pd.concat(profiles,ignore_index=True)
p.to_csv(OUT/'audit/batter_profile_stability.csv',index=False)
summ=[]
for label,g in p.groupby('population',sort=False):
 summ.append(dict(population=label,batters=len(g),calls=int(g.calls.sum()),
 varying_top=int(g.top_values.gt(1).sum()),varying_bot=int(g.bot_values.gt(1).sum()),
 varying_zone=int(g.zone_range_in.gt(1e-12).sum()),crossing_groups=int(g.groups.gt(1).sum()),
 max_top_range_in=float(g.top_range_in.max()),max_bot_range_in=float(g.bot_range_in.max()),
 max_zone_range_in=float(g.zone_range_in.max())))
pd.DataFrame(summ).to_csv(OUT/'audit/profile_summary.csv',index=False)

e=f[f.split.eq('exploration')].copy()
a=e[e.adverse.eq(1)].copy()
cuts=json.loads((PRIOR/'training_group_cutoffs.json').read_text())
training=f[f.split.eq('training')].groupby('batter').zone_inches.median()
np.testing.assert_allclose(training.quantile([1/3,2/3]),[cuts['lower_inches'],cuts['upper_inches']],rtol=0,atol=1e-12)
expected=np.select([f.zone_inches.le(cuts['lower_inches']),f.zone_inches.le(cuts['upper_inches'])],['Small','Middle'],default='Large')
assert (expected==f.height_group).all()
np.testing.assert_allclose(f.zone_inches,12*(f.sz_top-f.sz_bot),rtol=0,atol=1e-12)
identity_residual=float((12*(f.sz_top/.535-f.sz_bot/.27).abs()).max())

unstable=p.loc[(p.population=='exploration')&(p.top_values.gt(1)|p.bot_values.gt(1)),'batter'].tolist()
exceptions=e[e.batter.isin(unstable)].copy()
z=exceptions.groupby(['batter','sz_top','sz_bot','zone_inches','height_group'],dropna=False).agg(
 calls=('batter','size'),games=('game_pk','nunique'),first_date=('game_date','min'),last_date=('game_date','max'),
 errors=('adverse','sum'),corrections_in_all_called=('corrected','sum')).reset_index()
z['corrections_in_error_sample']=[int(a.loc[a.batter.eq(r.batter)&a.sz_top.eq(r.sz_top)&a.sz_bot.eq(r.sz_bot),'corrected'].sum()) for r in z.itertuples()]
z.to_csv(OUT/'audit/varying_profile_records.csv',index=False)
joined=profiles[0].merge(profiles[1],on='batter',suffixes=('_train','_explore'))
crosssplit=dict(shared_batters=len(joined),median_changes=int((joined.zone_median_in_train-joined.zone_median_in_explore).abs().gt(1e-12).sum()),
 max_abs_median_change_in=float((joined.zone_median_in_train-joined.zone_median_in_explore).abs().max()))

# Reconstruct only fixed measurement definitions, not an alternative analysis.
x=12*e.plate_x.to_numpy();zcoord=12*e.plate_z.to_numpy()
dx=np.maximum(np.abs(x)-8.5,0)
dz=np.maximum(np.maximum(12*e.sz_bot.to_numpy()-zcoord,zcoord-12*e.sz_top.to_numpy()),0)
outside_distance=np.hypot(dx,dz)-1.45
adverse=(e.human_call.eq('S').to_numpy()&(outside_distance>.5))
assert np.array_equal(adverse,e.adverse.to_numpy().astype(bool))
assert len(e)==202937 and e.certain.sum()==192370 and len(a)==4818
assert int(a.corrected.sum())==986 and int(a.attempt.sum())==986 and int(a.available.sum())==4461
assert a.human_call.eq('S').all() and a.distance.gt(.5).all()
assert not (a.corrected.eq(1)&a.available.eq(0)).any()
assert np.array_equal(a.corrected.to_numpy(),(a.challenging_player_type.eq('batter')&a.is_overturned.eq(1)).astype(int).to_numpy())
assert a.bat_inventory.isin([0,1,2]).all()
group=a.groupby('height_group').agg(errors=('adverse','size'),inventory_supported=('available','sum'),
 corrections=('corrected','sum'),batters=('batter','nunique'),games=('game_pk','nunique'))
old=pd.read_csv(PRIOR/'group_support.csv').set_index('height_group')
for col in group:assert group[col].eq(old[col]).all()
group['correction_share']=group.corrections/group.errors
group['inventory_supported_share']=group.corrections/group.inventory_supported
group.to_csv(OUT/'audit/group_reconciliation.csv')

by=a.groupby(['height_group','boundary']).agg(errors=('adverse','size'),corrections=('corrected','sum')).reset_index()
by.to_csv(OUT/'audit/boundary_group_counts.csv',index=False)
components=[]
for name,keys in [('boundary_decomposition.csv',['boundary']),('comparable_location_decomposition.csv',['boundary','distance_bin','two_strike','available'])]:
 s=a[a.height_group.isin(['Small','Large'])].copy()
 if len(keys)>1:
  s['distance_bin']=pd.cut(s.distance,[.5,1,2,3,6,np.inf]).astype(str)
  s['two_strike']=s.strikes.eq(2).astype(int)
  cell=pd.MultiIndex.from_frame(s[keys])
  count=s.groupby(keys+['height_group'],observed=True).agg(n=('game_pk','size'),games=('game_pk','nunique'))
  nn=count.n.unstack('height_group').reindex(columns=['Small','Large']).fillna(0)
  gg=count.games.unstack('height_group').reindex(columns=['Small','Large']).fillna(0)
  keep=nn.ge(10).all(axis=1)&gg.ge(3).all(axis=1)
  assert keep.sum()==23
  s=s[cell.isin(nn.index[keep])]
  assert len(s[s.height_group.eq('Small')])==1392 and len(s[s.height_group.eq('Large')])==1451
 tab=s.groupby(keys+['height_group'],observed=True).corrected.agg(['size','mean'])
 ns=s.height_group.value_counts();small=tab.xs('Small',level='height_group');large=tab.xs('Large',level='height_group')
 ps=small['size']/ns['Small'];pl=large['size']/ns['Large'];rs=small['mean'];rl=large['mean']
 comp=float(((pl-ps)*(rl+rs)/2).sum());within=float(((pl+ps)*(rl-rs)/2).sum())
 raw=float(s.loc[s.height_group.eq('Large'),'corrected'].mean()-s.loc[s.height_group.eq('Small'),'corrected'].mean())
 saved=pd.read_csv(BOUND/name);tot=saved[saved.cell.eq('TOTAL')].set_index('component')
 for label,val in [('Location composition',comp),('Within location',within),('Raw gap',raw)]:
  assert abs(float(tot.loc[label,'estimate'])-val)<1e-12
  components.append(dict(target='five_boundary' if len(keys)==1 else '23_shared_cells',component=label,estimate=val,
      small_errors=int(ns['Small']),large_errors=int(ns['Large']),identity_error=abs(comp+within-raw)))
pd.DataFrame(components).to_csv(OUT/'audit/decomposition_reconciliation.csv',index=False)

impact=dict(unstable_batters=unstable,called_rows=int(len(exceptions)),
 errors=int(a.batter.isin(unstable).sum()),corrections=int(a.loc[a.batter.isin(unstable),'corrected'].sum()))
result=dict(status='passed',purpose='essential profile/measurement/accounting diagnostics; no model fits',
 source=str(source.relative_to(ROOT)),source_sha256=digest,source_games=len(set(f.game_pk)),
 profile_summary=summ,cross_split=crosssplit,anomaly_impact=impact,height_fraction_residual_in=identity_residual,
 counts=dict(exploration_tracked_calls=len(e),classifiable_calls=int(e.certain.sum()),errors=len(a),corrections=int(a.corrected.sum()),
 inventory_supported=int(a.available.sum()),error_batters=a.batter.nunique(),error_games=a.game_pk.nunique()),
 new_fits=0,new_specification_searches=0,reserved_records_accessed=False,database_opened=False)
(OUT/'audit/essential_diagnostics.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2));print(z.to_string(index=False))
