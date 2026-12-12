from common import *
import sqlite3
a=pd.read_csv(OUT/'results/targets_2025_pilot.csv');b=pd.read_csv(OUT/'results/pbp_2025_pilot.csv');j=a.merge(b,on=['game_pk','play_id'],validate='one_to_one')
ids=sorted(b.game_pk.unique().tolist());assert not set(ids)&auth()[1]
c=sqlite3.connect(f'file:{ROOT}/Data/MLB.sqlite?mode=ro',uri=True);c.execute('PRAGMA query_only=ON')
f=pd.read_sql_query(f'SELECT game_pk,at_bat_number,pitch_number,pitcher,batter,pitch_type,plate_x,plate_z,release_speed,release_pos_x,release_pos_z,description FROM pitches WHERE game_year=2025 AND game_pk IN ({",".join("?" for _ in ids)})',c,params=ids);c.close()
keys=['game_pk','pitcher','batter','pitch_type','x_key','z_key'];b=b.rename(columns={'pitcher':'pitcher_name','pitcher_id':'pitcher','batter_id':'batter'})
for q in [b,f]:q['x_key']=q.plate_x.round(2);q['z_key']=q.plate_z.round(2)
dups=[int(q.duplicated(keys,keep=False).sum()) for q in [b,f]]
joined=b[~b.duplicated(keys,keep=False)].merge(f[~f.duplicated(keys,keep=False)],on=keys,validate='one_to_one',suffixes=('_oc','_local'))
save('results/command_join_pilot.csv',joined[['game_pk','play_id','at_bat_number','pitch_number','pitcher','plate_x_oc','plate_x_local','plate_z_oc','plate_z_local']])
v=j[j.plausible.eq(True)].copy();v['naive_miss']=np.hypot(v.plate_x_in-v.naive_x_in,v.plate_z_in-v.naive_z_in);v['inferred_miss']=np.hypot(v.plate_x_in-v.inferred_x_in,v.plate_z_in-v.inferred_z_in)
dump('results/command_pilot_audit.json',dict(pbp_prefix_rows=len(b),targets_prefix_rows=len(a),shared_play_ids=len(j),shared_games=j.game_pk.nunique(),dates=[str(j.date.min()),str(j.date.max())],complete_naive_targets=len(v),median_naive_miss_inches=float(v.naive_miss.median()),median_inferred_miss_inches=float(v.inferred_miss.median()),source_coordinate_match_max=float(np.nanmax(np.abs(j.plate_x_in-12*j.plate_x))),unique_local_coordinate_matches=len(joined),join_fraction=float(len(joined)/len(b)),duplicate_key_rows=dups,join_max_coordinate_discrepancy_ft=float(max((joined.plate_x_oc-joined.plate_x_local).abs().max(),(joined.plate_z_oc-joined.plate_z_local).abs().max())),same_data_inference_export=True,warning='Target prefix is a sorted nonrepresentative2025 sample. Exported inferred targets use all-season same-data fitting. Use raw pre-pitch glove target for bounded forecast pilot; not gold-standard intent. Coordinate join is independent of outcome and ambiguous keys are dropped.'))
print((OUT/'results/command_pilot_audit.json').read_text())
