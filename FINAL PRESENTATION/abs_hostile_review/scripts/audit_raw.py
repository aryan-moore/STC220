"""Independent reconstruction from whitelisted read-only database queries.

Does not import any previous reconstruction, matching or geometry function.
"""
from common import *
import sqlite3

def main():
 _,yes,no,explore=split();ids=sorted(explore)
 db=ROOT/'Data/MLB.sqlite';before=(db.stat().st_size,db.stat().st_mtime_ns)
 fields=KEY+['game_date','home_team','away_team','inning','inning_topbot','batter','pitcher','fielder_2','description','pitch_type','balls','strikes','stand','p_throws','plate_x','plate_z','sz_top','sz_bot','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b','events']+[f'fielder_{i}' for i in range(3,10)]
 ledger=[]
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
  con.execute('PRAGMA query_only=ON')
  def query(table,cols):
   sql='SELECT '+','.join(cols)+' FROM '+table+" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
   a=pd.read_sql_query(sql,con,params=ids);auth(a)
   ledger.append(dict(sql=sql,game_ids=ids,rows=len(a)));return a
  raw=query('pitches',fields).sort_values(KEY).reset_index(drop=True)
  ch=query('abs_challenges',['*']);games=query('abs_games',['*'])
 dump('logs/query_ledger.json',ledger)
 assert not raw.duplicated(KEY).any() and not ch.duplicated(KEY).any()
 assert not raw[KEY].isna().any().any() and not ch[KEY].isna().any().any()
 assert ch.is_overturned.isin([0,1]).all() and ch.is_in_progress.eq(0).all()
 assert (ch.original_call.ne(ch.final_call)==ch.is_overturned.eq(1)).all()
 g=ch.groupby('game_pk').agg(n=('is_overturned','size'),wins=('is_overturned','sum')).reindex(ids,fill_value=0)
 gg=games.set_index('game_pk').reindex(ids)
 assert gg.has_abs.eq(1).all() and np.array_equal(g.n,gg.n_challenges) and np.array_equal(g.wins,gg.n_overturned)
 a=raw.merge(ch[KEY+['challenge_team','challenging_player_type','original_call','final_call','is_overturned']],on=KEY,how='outer',validate='one_to_one',indicator=True)
 assert not a._merge.eq('right_only').any();a=a.sort_values(KEY).reset_index(drop=True)
 a['batting_team']=np.where(a.inning_topbot.eq('Top'),a.away_team,a.home_team)
 a['fielding_team']=np.where(a.inning_topbot.eq('Top'),a.home_team,a.away_team)
 reviewed=a.is_overturned.notna()
 assert a.loc[reviewed,'challenge_team'].eq(np.where(a.loc[reviewed,'challenging_player_type'].eq('batter'),a.loc[reviewed,'batting_team'],a.loc[reviewed,'fielding_team'])).all()
 a['human_call']=a.original_call.fillna(a.description.map({'called_strike':'S','ball':'B','blocked_ball':'B'}))
 # Vector replay: current failure affects the following pitch, not its own exposure.
 for side in ['home','away']:
  failure=(a.is_overturned.eq(0)&a.inning.le(9)&a.challenge_team.eq(a[side+'_team'])).astype(int)
  a[side+'_left']=2-failure.groupby(a.game_pk).cumsum()+failure
 a['bat_left']=np.where(a.inning_topbot.eq('Top'),a.away_left,a.home_left)
 a['def_left']=np.where(a.inning_topbot.eq('Top'),a.home_left,a.away_left)
 assert a.loc[a.inning.le(9),['bat_left','def_left']].ge(0).all().all()
 assert (a.loc[reviewed&a.inning.le(9),'bat_left'].where(a.loc[reviewed&a.inning.le(9),'challenging_player_type'].eq('batter'),a.loc[reviewed&a.inning.le(9),'def_left'])>0).all()
 # Pitcher on a game's fielding roster: deliberately reproduce the earlier proxy.
 roster=pd.concat([raw[['game_pk',f'fielder_{i}']].rename(columns={f'fielder_{i}':'player'}) for i in range(2,10)]).dropna().drop_duplicates()
 a['position_proxy']=pd.MultiIndex.from_frame(a[['game_pk','pitcher']]).isin(pd.MultiIndex.from_frame(roster[['game_pk','player']]))
 a['ordinary']=a.description.isin(['ball','blocked_ball','called_strike'])&a.human_call.isin(['B','S'])&a.inning.between(1,9)&a.pitch_type.ne('PO')&~a.position_proxy
 a['geometry_valid']=np.isfinite(a[['plate_x','plate_z','sz_top','sz_bot']]).all(axis=1)&a.sz_top.gt(a.sz_bot)
 # Independent rounded-rectangle signed distance, in inches.
 xx=a.plate_x.to_numpy(float)*12;zz=a.plate_z.to_numpy(float)*12
 bb=a.sz_bot.to_numpy(float)*12;tt=a.sz_top.to_numpy(float)*12
 outside=np.hypot(np.maximum(abs(xx)-8.5,0),np.maximum(np.maximum(bb-zz,zz-tt),0))
 inside=np.minimum.reduce([xx+8.5,8.5-xx,zz-bb,tt-zz])
 a['distance_independent']=np.where(outside>1e-11,outside,-inside)-1.45
 a['count_ok']=a.balls.between(0,3)&a.strikes.between(0,2)&(a.balls%1==0)&(a.strikes%1==0)
 assert a.count_ok.all()
 flow=[];cohort_checks=[];source_differences=[]
 for role,call,bank in [('Batter','S','bat_left'),('Defense','B','def_left')]:
  s=load(role);s=s.sort_values(KEY).reset_index(drop=True)
  p=a[a.ordinary&a.geometry_valid&a.human_call.eq(call)&a[bank].isin([1,2])].copy().sort_values(KEY).reset_index(drop=True)
  assert p[KEY].equals(s[KEY]);assert np.array_equal(p[bank],s.own_inventory)
  attempt=p.challenging_player_type.eq('batter') if role=='Batter' else p.challenging_player_type.isin(['catcher','pitcher'])
  correction=attempt&p.is_overturned.eq(1)
  assert np.array_equal(attempt.astype(int),s.attempt) and np.array_equal(correction.astype(int),s.won_request)
  for col in ['balls','strikes','inning','stand','plate_x','plate_z','sz_top','sz_bot']:
   assert p[col].equals(s[col]) or np.array_equal(p[col].to_numpy(),s[col].to_numpy(),equal_nan=True),col
  err=np.nanmax(abs((p.distance_independent if role=='Batter' else -p.distance_independent)-s.margin))
  assert err<1e-10
  assert np.array_equal(s.count_stand,s.balls.astype(int).astype(str)+'-'+s.strikes.astype(int).astype(str)+':'+s.stand.fillna('Missing'))
  assert np.array_equal(s.score,(p.bat_score-p.fld_score).clip(-5,5))
  mask,codes,cells=support(s);assert np.array_equal(mask,s.retained)
  cells.insert(0,'role',role);save(f'cells_{role}.csv',cells)
  cohort_checks.append(dict(role=role,n=len(s),requests=int(attempt.sum()),corrections=int(correction.sum()),retained_n=int(mask.sum()),retained_corrections=int(correction[mask].sum()),cells=len(cells),retained_cells=int(cells.keep.sum()),max_geometry_error=err,keys_match=True,availability_matches=True,labels_match=True,mask_matches=True))
  review_role=reviewed&a.inning.le(9)&(a.challenging_player_type.eq('batter') if role=='Batter' else a.challenging_player_type.isin(['catcher','pitcher']))
  included=pd.MultiIndex.from_frame(a[KEY]).isin(pd.MultiIndex.from_frame(p[KEY]))
  for label,m in [('all_source',np.ones(len(a),bool)),('adverse_original',a.human_call.eq(call)),('ordinary_regulation',a.ordinary&a.human_call.eq(call)),('valid_geometry',a.ordinary&a.human_call.eq(call)&a.geometry_valid),('positive_availability',included)]:
   flow.append(dict(role=role,stage=label,n=int(np.asarray(m).sum()),games=a.loc[m,'game_pk'].nunique(),reviews=int((review_role&m).sum()),corrections=int((review_role&m&a.is_overturned.eq(1)).sum())))
  miss=a[review_role&~included][KEY+['description','balls','strikes','geometry_valid','ordinary','is_overturned']].copy();miss['role']=role;source_differences.append(miss)
 # Independently check the next pre-pitch count within each plate appearance.
 nxt=a.groupby(['game_pk','at_bat_number'],sort=False)[['balls','strikes','pitch_number']].shift(-1)
 call=a.final_call.fillna(a.human_call)
 eb=a.balls+(call.eq('B')|a.description.eq('automatic_ball')).astype(int)
 incs=call.eq('S')|a.description.isin(['swinging_strike','swinging_strike_blocked','missed_bunt','bunt_foul_tip','foul_tip','automatic_strike'])|(a.description.isin(['foul','foul_bunt'])&a.strikes.lt(2))
 es=a.strikes+incs.astype(int)
 known=call.notna()|a.description.isin(['automatic_ball','automatic_strike','swinging_strike','swinging_strike_blocked','missed_bunt','bunt_foul_tip','foul_tip','foul','foul_bunt'])
 pairs=known&nxt.pitch_number.eq(a.pitch_number+1)
 bad=pairs&(nxt.balls.ne(eb)|nxt.strikes.ne(es))
 anomalies=a.loc[bad,KEY+['description','balls','strikes','original_call','final_call','is_overturned']].copy()
 anomalies['next_balls']=nxt.loc[bad,'balls'];anomalies['next_strikes']=nxt.loc[bad,'strikes'];anomalies['expected_balls']=eb[bad];anomalies['expected_strikes']=es[bad]
 save('count_transition_anomalies.csv',anomalies);save('raw_denominator_flow.csv',pd.DataFrame(flow));save('excluded_source_reviews.csv',pd.concat(source_differences,ignore_index=True))
 # Count joins are checked against source data, not a separate authoritative live-feed count.
 assert (db.stat().st_size,db.stat().st_mtime_ns)==before
 dump('results/raw_audit.json',dict(source_rows=len(raw),source_games=raw.game_pk.nunique(),source_challenges=len(ch),source_duplicate_keys=0,challenge_duplicate_keys=0,unmatched_challenges=0,game_totals_match=True,role_checks=cohort_checks,count_transition_pairs=int(pairs.sum()),count_transition_anomalies=int(bad.sum()),first_pitch_nonzero_count=int((a.pitch_number.eq(1)&(a.balls.ne(0)|a.strikes.ne(0))).sum()),count_source_limit='Counts verified against Statcast and within-PA transitions; separate live-feed count fields absent from challenge table.',eligibility_limit='Game ABS flag and fielding-roster position-pitcher proxy; no per-pitch technical-outage record.',protected_outcomes_opened=False,database_unchanged=True))
 print(json.dumps(cohort_checks,indent=2));print('Count transition anomalies:',len(anomalies),flush=True)
if __name__=='__main__':main()
