from common import *
import urllib.request,ssl,zlib,io
CTX=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
def fetch(url,path,limit=4000000):
 p=OUT/'sources'/path
 if p.exists():return p.read_bytes()
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'STC220-target-execution-pilot/1.0'}),context=CTX,timeout=60) as r:
  b=r.read(limit+1);assert len(b)<=limit,(url,'over cap');p.write_bytes(b);return b

def prefix(name):
 p=OLD/'sources'/name;raw=zlib.decompressobj(16+zlib.MAX_WBITS).decompress(p.read_bytes());return pd.read_csv(io.BytesIO(raw[:raw.rfind(b'\n')+1]))
def main():
 # Metadata and source code only; no season-sized download and no 2026 pitch records.
 for year in [2024,2025,2026]:
  tree=json.loads(fetch(f'https://huggingface.co/api/datasets/tomdoyo/open-command/tree/main/{year}',f'tree_{year}.json',2000000))
  save(f'availability_{year}.csv',pd.DataFrame([dict(path=x['path'],bytes=x.get('size'),type=x['type']) for x in tree]))
 fetch('https://raw.githubusercontent.com/tomdoyo/open-command/main/src/target_inference.py','target_inference.py.txt',200000)
 fetch('https://raw.githubusercontent.com/tomdoyo/open-command/main/README.md','README_source.md',100000)
 a=prefix('command_targets_prefix.gz');b=prefix('command_pbp_prefix.gz');auth(a);auth(b);assert not a.duplicated(['game_pk','play_id']).any() and not b.duplicated(['game_pk','play_id']).any()
 j=a.merge(b,on=['game_pk','play_id'],validate='one_to_one');j['date']=pd.to_datetime(j.date)
 ids=sorted(b.game_pk.unique().tolist());c=db()
 cols=['game_pk','game_date','at_bat_number','pitch_number','pitcher','batter','pitch_type','description','plate_x','plate_z','sz_top','sz_bot','release_speed','pfx_x','pfx_z','balls','strikes','stand','p_throws','inning','outs_when_up','bat_score','fld_score','on_1b','on_2b','on_3b','launch_speed','launch_angle','vx0','vy0','vz0','ax','ay','az']
 local=pd.read_sql_query(f'SELECT {",".join(cols)} FROM pitches WHERE game_year=2025 AND game_type="R" AND game_pk IN ({",".join("?" for _ in ids)})',c,params=ids);c.close();auth(local)
 j=j.rename(columns={'pitcher':'pitcher_name','pitcher_id':'pitcher','batter_id':'batter'})
 keys=['game_pk','pitcher','batter','pitch_type','x_key','z_key']
 for f in [j,local]:f['x_key']=f.plate_x.round(2);f['z_key']=f.plate_z.round(2)
 duplocal=local.duplicated(keys,keep=False);dupsource=j.duplicated(keys,keep=False)
 m=j[~dupsource].merge(local[~duplocal],on=keys,validate='one_to_one',suffixes=('_oc',''))
 # Validate identifier correctness independently on 8 games spread over the prefix dates.
 meta=m.groupby('game_pk').agg(date=('date','first'),park=('park','first')).reset_index().sort_values(['date','game_pk'])
 selected=meta.iloc[np.unique(np.linspace(0,len(meta)-1,8).astype(int))].game_pk.tolist();valid=[]
 for gid in selected:
  feed=json.loads(fetch(f'https://statsapi.mlb.com/api/v1.1/game/{gid}/feed/live',f'feed_{gid}.json',6000000))
  for pa in feed['liveData']['plays']['allPlays']:
   for ev in pa['playEvents']:
    if ev.get('isPitch') and ev.get('playId'):
     valid.append(dict(game_pk=gid,play_id=ev['playId'],at_bat_number_id=pa['about']['atBatIndex']+1,pitch_number_id=ev['pitchNumber'],api_x=ev.get('pitchData',{}).get('coordinates',{}).get('pX'),api_z=ev.get('pitchData',{}).get('coordinates',{}).get('pZ'),pa_has_timer_violation=any('Timer Violation' in x.get('details',{}).get('description','') for x in pa['playEvents'])))
 v=m[m.game_pk.isin(selected)].merge(pd.DataFrame(valid),on=['game_pk','play_id'],how='left',validate='one_to_one')
 v['id_found']=v.at_bat_number_id.notna();v['key_agrees']=(v.at_bat_number==v.at_bat_number_id)&(v.pitch_number==v.pitch_number_id)
 v['atbat_agrees']=v.at_bat_number.eq(v.at_bat_number_id);v['uuid_coordinates_agree']=(abs(v.plate_x-v.api_x)<.011)&(abs(v.plate_z-v.api_z)<.011)
 save('identifier_validation.csv',v[['game_pk','play_id','at_bat_number','pitch_number','at_bat_number_id','pitch_number_id','id_found','key_agrees','atbat_agrees','uuid_coordinates_agree','pa_has_timer_violation']])
 assert v.id_found.all() and v.atbat_agrees.all() and v.uuid_coordinates_agree.all() and v.loc[~v.key_agrees,'pa_has_timer_violation'].all(),v[~v.key_agrees].head()
 err={col:float(np.nanmax(abs(m[col]-m[col+'_oc']))) for col in ['plate_x','plate_z','vx0','vy0','vz0','ax','ay','az']}
 save('coordinate_validation.csv',pd.DataFrame([dict(field=k,max_abs_difference=v) for k,v in err.items()]))
 # Source plausibility uses raw glove target, not the season-calibrated inferred target.
 m['usable']=m.status.eq('ok')&m.plausible.eq(True)&m[['naive_x_in','naive_z_in']].notna().all(axis=1)
 m['miss_x']=12*m.plate_x-m.naive_x_in;m['miss_z']=12*m.plate_z-m.naive_z_in;m['miss']=np.hypot(m.miss_x,m.miss_z)
 m['inferred_miss']=np.hypot(12*m.plate_x-m.inferred_x_in,12*m.plate_z-m.inferred_z_in)
 m.to_pickle(OUT/'results/joined.pkl.gz');local.to_pickle(OUT/'results/local_games.pkl.gz')
 flow=[]
 for label,f in [('PBP prefix',b),('Target prefix',a),('Shared UUID',j),('Unique coordinate join',m),('Usable raw glove target',m[m.usable])]:
  flow.append(dict(stage=label,n=len(f),games=f.game_pk.nunique()))
 save('coverage_flow.csv',pd.DataFrame(flow))
 for dim in ['date','park','pitch_type','description']:
  z=m.groupby(dim,dropna=False).agg(n=('game_pk','size'),usable=('usable','sum'),median_raw_miss=('miss','median'),median_exported_inferred_miss=('inferred_miss','median')).reset_index();save(f'coverage_{dim}.csv',z)
 full=local.merge(m[KEY+['usable']],on=KEY,how='left',validate='one_to_one');full['usable']=full.usable.fillna(False)
 full['swung']=full.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play','foul_bunt','missed_bunt','bunt_foul_tip'])
 save('missingness_outcome.csv',full.groupby(['usable','swung']).agg(n=('game_pk','size'),whiffs=('description',lambda x:int(x.isin(['swinging_strike','swinging_strike_blocked','missed_bunt']).sum()))).reset_index())
 z=m[m.usable];summary=dict(target_rows=len(a),pbp_rows=len(b),shared_uuid_rows=len(j),unique_matches=len(m),usable=len(z),games=m.game_pk.nunique(),dates=[str(m.date.min().date()),str(m.date.max().date())],join_per_shared_uuid=len(m)/len(j),duplicate_source_rows=int(dupsource.sum()),duplicate_local_rows=int(duplocal.sum()),id_validation_games=selected,id_validation_rows=len(v),id_found=int(v.id_found.sum()),id_agreement=int(v.key_agrees.sum()),uuid_coordinate_agreement=int(v.uuid_coordinates_agree.sum()),pitch_number_offsets_due_to_timer=int((~v.key_agrees).sum()),coordinate_max_ft=err,median_raw_miss=float(z.miss.median()),median_exported_inferred_miss=float(z.inferred_miss.median()),raw_target_missing_fraction=1-len(z)/len(m),sample_scope='Bounded sorted September 2025 prefix, not representative of a season. Eight-game UUID validation stratified across its date range.',new_pitch_dataset_download_bytes=0,exported_inference_uses_future_and_current_locations=True,primary_target='Pre-release naive glove location proxy',protected_outcomes_read=False)
 dump('logs/audit.json',summary)
 dump('logs/input_manifest.json',{str(p.relative_to(ROOT)):sha(p) for p in [OLD/'sources/command_targets_prefix.gz',OLD/'sources/command_pbp_prefix.gz',ROOT/'results/exploratory_directions/game_split.csv']})
 dump('logs/source_manifest.json',{str(p.relative_to(OUT)):dict(bytes=p.stat().st_size,sha256=sha(p)) for p in (OUT/'sources').glob('*') if p.is_file()})
 print(json.dumps(summary,indent=2));print(preserve())
if __name__=='__main__':main()
