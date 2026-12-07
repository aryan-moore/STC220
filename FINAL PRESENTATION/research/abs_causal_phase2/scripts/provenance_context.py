from common import *
import sqlite3,re
con=sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True);con.execute('PRAGMA query_only=ON')
tables=[r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
schema={t:con.execute('PRAGMA table_info('+t+')').fetchall() for t in tables};con.close()
dump('results/database_schema.json',dict(tables=tables,schema=schema,ingestion_provenance_table_present=False,
 provenance_limit='Only the four data tables are present. Ingestion code and signed-distance derivation were not found in this repository; unknown outside it.'))
q=pd.read_csv(PRE/'tables/rd_first_reviews.csv');auth(q);r=q[q.game_pk.eq(825000)&q.at_bat_number.eq(31)&q.pitch_number.eq(3)].iloc[0]
d=json.loads((OUT/'sources/permitted_outlier_825000.json').read_text());pl=next(p for p in d['liveData']['plays']['allPlays'] if p['atBatIndex']==30);e=next(e for e in pl['playEvents'] if e.get('pitchNumber')==3)
pdta=e['pitchData'];coord=pdta['coordinates'];rev=e['reviewDetails']
def margin(x,z,bot,top):
 dx=max(abs(x)*12-8.5,0);dz=max((bot-z)*12,(z-top)*12,0)
 if dx>0 or dz>0:return float(np.hypot(dx,dz)-1.45)
 return -min(x*12+8.5,8.5-x*12,(z-bot)*12,(top-z)*12)-1.45
outlier=dict(game_pk=825000,at_bat_number=31,pitch_number=3,official_feed_overturned=rev['isOverturned'],
 local_overturned=bool(r.is_overturned),challenger_id=rev.get('player',{}).get('id'),challenge_team_id=rev['challengeTeamId'],
 local_middle_plate_x=float(r.plate_x),local_middle_plate_z=float(r.plate_z),feed_pX=coord['pX'],feed_pZ=coord['pZ'],
 local_independent_margin=float(r.margin_proxy),source_unsigned_inches=float(r.source_edge_inches),
 feed_coordinate_margin=margin(coord['pX'],coord['pZ'],pdta['strikeZoneBottom'],pdta['strikeZoneTop']),
 conclusion='Frozen review label agrees with newly fetched official feed. Different public coordinate inputs give different classifications. No corrected assignment distance was established.')
dump('results/rd_outlier_trace.json',outlier)
js=(OUT/'sources/official_abs_static.js').read_text();extract={}
for term in ['edge_dist_calc','Math.abs(Number(e))','plate_X','strikeZoneTop','re=2.9','/leaderboard/services/abs/']:
 m=re.search(re.escape(term),js);extract[term]=js[max(0,m.start()-60):m.start()+240] if m else None
dump('results/rd_source_trace.json',dict(static_js_sha256=sha(OUT/'sources/official_abs_static.js'),excerpts=extract,
 directly_verified='UI calls the field edge_dist_calc, displays absolute magnitude, uses plate_X/plate_Z and zone bounds, and draws a 2.9-inch diameter ball.',
 not_verified='Server-side edge-distance derivation, whether raw field is signed, its identity to the operational assignment variable, and uncertainty/precision guarantees.',
 protected_safe_scope='Static script was discovered from an existing 2025 AAA HTML cache. No all-season 2026 ABS leaderboard data requested.',
 signed_by_review_outcome=False,independent_official_margin_verified=False,new_outcome_RD_models=0))
for file in ['rd_bandwidth_support.csv','rd_covariate_diagnostics.csv','rd_precision.csv']:
 df=pd.read_csv(PRE/'tables'/file);save('results/'+file,df)
p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');auth(p)
extra_ids=set(pd.read_csv(OUT/'results/extra_entry_team_games.csv').game_pk)
first=p[p.game_pk.isin(extra_ids)&p.delivered&p.inning.isin([8,9,10])].sort_values(KEY).drop_duplicates(['game_pk','inning','inning_topbot'],keep='first').copy()
first['runner_on_second']=first.on_2b.notna();first['abs_score']=abs(first.bat_score-first.fld_score)
save('results/extra_first_pitch_context.csv',first.groupby('inning').agg(half_innings=('game_pk','size'),runner_second=('runner_on_second','sum'),runner_second_fraction=('runner_on_second','mean'),mean_outs=('outs_when_up','mean'),mean_abs_score=('abs_score','mean')).reset_index())
print(json.dumps(outlier,indent=1));print(pd.read_csv(OUT/'results/extra_first_pitch_context.csv').to_string(index=False));print('Source trace and original RD diagnostics saved')
