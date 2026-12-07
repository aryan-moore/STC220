"""Audit permitted sources and construct one shared portfolio cache."""
import sqlite3
from common import *
def main():
 preserve();s,yes,no=auth(pd.DataFrame({'game_pk':[]}));ids=sorted(yes)
 source=ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz';m=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text())
 assert sha(source)==m['model_data_sha256']
 old=pd.read_pickle(source);auth(old)
 p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
 o=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/opportunities.pkl.gz');auth(o)
 save('results/screening/canonical_sample_counts.csv',old.groupby(['split','role','own_inventory']).agg(n=('attempt','size'),requests=('attempt','sum'),overturns=('success','sum'),games=('game_pk','nunique'),actors=('actor_id','nunique')).reset_index())
 assert len(old)==273270 and old.attempt.sum()==8246 and old.success.sum()==4462
 db=ROOT/'Data/MLB.sqlite';st=db.stat();assert (st.st_size,st.st_mtime_ns)==(m['source_size'],m['source_mtime_ns'])
 fields=KEY+['age_bat','age_pit','n_priorpa_thisgame_player_at_bat','pitcher_days_since_prev_game','umpire','sv_id']
 ledger=[]
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
  con.execute('PRAGMA query_only=ON')
  schema={t:con.execute('PRAGMA table_info('+t+')').fetchall() for t in ['pitches','games','abs_games','abs_challenges']};dump('logs/actual_schema.json',schema)
  cols={v[1] for v in schema['pitches']};fields=[c for c in fields if c in cols]
  sql='SELECT '+','.join(fields)+" FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
  extra=pd.read_sql_query(sql,con,params=ids);auth(extra);ledger.append(dict(sql=sql,ids=ids,rows=len(extra)))
  gc={v[1] for v in schema['games']};gcols=[c for c in ['game_pk','game_date','game_type','venue_id','venue_name','temperature','condition','wind_speed','day_night','is_dome_closed'] if c in gc]
  sql='SELECT '+','.join(gcols)+' FROM games WHERE game_pk IN ('+','.join('?' for _ in ids)+')'
  games=pd.read_sql_query(sql,con,params=ids);auth(games);ledger.append(dict(sql=sql,ids=ids,rows=len(games)))
  # A non-regular-season audit never reads a protected regular-season row.
  sql="SELECT game_pk,game_type,COUNT(*) n,SUM(CASE WHEN is_overturned IS NOT NULL THEN 1 ELSE 0 END) reviews FROM abs_challenges WHERE year=2026 AND game_type!='R' AND game_pk NOT IN ("+','.join('?' for _ in no)+') GROUP BY game_pk,game_type'
  postseason=pd.read_sql_query(sql,con,params=sorted(no));assert not set(postseason.game_pk)&no
  ledger.append(dict(sql=sql,excluded_reserved_ids=sorted(no),rows=len(postseason)))
 save('logs/nonregular_abs_support.csv',postseason);save('logs/game_metadata.csv',games)
 save('logs/extra_field_missingness.csv',extra.isna().sum().rename('missing').reset_index().rename(columns={'index':'field'}).assign(n=len(extra)))
 save('logs/game_field_missingness.csv',games.isna().sum().rename('missing').reset_index().rename(columns={'index':'field'}).assign(n=len(games)))
 extra.to_pickle(OUT/'logs/authorized_extra_fields.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
 add=[c for c in extra if c not in KEY and c not in o]
 o=o.merge(extra[KEY+add],on=KEY,how='left',validate='one_to_one').merge(games.drop(columns=['game_date','game_type'],errors='ignore'),on='game_pk',how='left',validate='many_to_one')
 # Independent historical stakes, already fitted using permitted training records only.
 rv=pd.read_csv(ROOT/'results/longitudinal_abs/run_value_table.csv').set_index('state')
 o['state']=((o.bases*3+o.outs_when_up)*4+o.balls)*3+o.strikes
 o['run_stake']=o.state.map(rv.stake);o['untruncated_stake']=o.state.map(rv.untruncated_stake)
 o['success_official']=o.is_overturned.where(o.attempt.eq(1))
 o['own_score']=(o.bat_score-o.fld_score)*np.where(o.role.eq('Batter'),1,-1)
 o['home_role']=np.where(o.role.eq('Batter'),o.inning_topbot.eq('Bot'),o.inning_topbot.eq('Top')).astype(float)
 o['actor_id']=o.actor
 o['age']=o.age_bat if 'age_bat' in o else np.nan
 o['upper']=o.sector.eq('top').astype(float);o['vertical']=o.sector.isin(['top','bottom']).astype(float)
 # Use the validated boundary normals for correct side/corner classification.
 from trajectory_features import abs_geometry
 valid=o.geometry_valid
 g=abs_geometry(o.loc[valid,'plate_x'],o.loc[valid,'plate_z'],o.loc[valid,'sz_bot'],o.loc[valid,'sz_top'])
 o.loc[valid,'sector']=g.sector.to_numpy()
 o['batter_sector']=o.sector.replace({'top':'Upper','bottom':'Lower'})
 o.loc[o.sector.eq('left'),'batter_sector']=np.where(o.loc[o.sector.eq('left'),'stand'].eq('R'),'Outside','Inside')
 o.loc[o.sector.eq('right'),'batter_sector']=np.where(o.loc[o.sector.eq('right'),'stand'].eq('R'),'Inside','Outside')
 o['corner']=o.sector.eq('corner').astype(float);o['vertical']=o.sector.isin(['top','bottom']).astype(float);o['upper']=o.sector.eq('top').astype(float)
 o['last']=o.own_inventory.eq(1).astype(float);o['two_strikes']=o.strikes.eq(2).astype(float);o['three_balls']=o.balls.eq(3).astype(float)
 o['risp']=(o.on_2b.notna()|o.on_3b.notna()).astype(float);o['two_outs']=o.outs_when_up.eq(2).astype(float)
 o['blowout']=o.own_score.abs().ge(5).astype(float);o['lead']=o.own_score.gt(0).astype(float);o['late']=o.inning.ge(7).astype(float)
 o['zone_height_inches']=(o.sz_top-o.sz_bot)*12;o['workload50']=o.workload/50
 o['month_index']=pd.to_datetime(o.game_date).dt.month-3
 o['night']=o.day_night.eq('night').astype(float).where(o.day_night.notna()) if 'day_night' in o else np.nan
 if 'temperature' not in o:o['temperature']=np.nan
 # Sequence variables are built on the complete permitted pitch stream, not on selected requests.
 p=p.sort_values(KEY).reset_index(drop=True)
 p['prev_pitch_type']=p.groupby(['game_pk','pitcher']).pitch_type.shift()
 p['type_changed']=p.pitch_type.ne(p.prev_pitch_type).astype(float).where(p.prev_pitch_type.notna())
 requests=p[p.review_anchor&p.inning.le(9)].copy();requests['review_order']=requests.groupby(['game_pk','challenge_team']).cumcount()+1
 req=requests[KEY+['review_order']]
 o=o.merge(p[KEY+['type_changed']],on=KEY,validate='one_to_one').merge(req,on=KEY,how='left',validate='one_to_one')
 # Team-specific past review outcome, strictly shifted so current result cannot leak.
 seq=[]
 for game,q in p[p.inning.le(9)].groupby('game_pk',sort=False):
  for team in [q.home_team.iloc[0],q.away_team.iloc[0]]:
   t=q[KEY+['order','is_overturned','challenge_team','challenging_player_id']].copy() if 'challenging_player_id' in q else q[KEY+['order','is_overturned','challenge_team']].copy()
   isown=t.challenge_team.eq(team)&t.is_overturned.notna()
   v=t.is_overturned.where(isown).ffill().shift()
   lastorder=t.order.where(isown).ffill().shift()
   rec=t[KEY].copy();rec['team']=team;rec['last_review_success']=v;rec['pitches_since_review']=t.order-lastorder
   seq.append(rec)
 seq=pd.concat(seq,ignore_index=True);o=o.merge(seq,on=KEY+['team'],how='left',validate='one_to_one')
 o['prior_win']=o.last_review_success.eq(1).astype(float).where(o.last_review_success.notna())
 o['prior_loss']=o.last_review_success.eq(0).astype(float).where(o.last_review_success.notna())
 # Available same-game offensive form avoids reading outcomes from protected intervening games.
 pas=p.drop_duplicates(['game_pk','at_bat_number'],keep='last').copy();pas['reached']=pas.events.isin(['single','double','triple','home_run','walk','hit_by_pitch']).astype(float)
 pas['prior_samegame_reach']=pas.groupby(['game_pk','batter']).reached.cumsum()-pas.reached
 pas['prior_samegame_pa']=pas.groupby(['game_pk','batter']).cumcount()
 o=o.merge(pas[['game_pk','at_bat_number','prior_samegame_reach','prior_samegame_pa']],on=['game_pk','at_bat_number'],how='left',validate='many_to_one')
 o.to_pickle(OUT/'logs/opportunities.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
 save('results/screening/analysis_sample_counts.csv',o.groupby(['split','role','own_inventory']).agg(n=('attempt','size'),requests=('attempt','sum'),overturns=('won_request','sum'),games=('game_pk','nunique'),actors=('actor','nunique')).reset_index())
 # Useful source inventory includes only metadata, never unknown/full-season pitch cache contents.
 inv=[]
 for rel,entry in snapshot().items():
  if any(k in rel.lower() for k in ['abs','trajectory','umpire','research/','mlb.sqlite']):inv.append(dict(path=rel,**entry))
 save('logs/repository_inventory.csv',pd.DataFrame(inv))
 dump('logs/query_ledger.json',ledger)
 dump('logs/data_manifest.json',dict(canonical_counts=dict(opportunities=len(old),challenges=int(old.attempt.sum()),overturns=int(old.success.sum()),games=old.game_pk.nunique()),analysis_opportunities=len(o),source_cache_sha256=sha(source),analysis_cache_sha256=sha(OUT/'logs/opportunities.pkl.gz'),database_size=st.st_size,database_mtime_ns=st.st_mtime_ns,split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),protected_games_excluded=483,protected_outcomes_accessed=False,prior_files_preserved=preserve(),metadata_rows=len(games),postseason_review_rows=int(postseason.reviews.sum()) if len(postseason) else 0))
 assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
 print(o.groupby(['split','role']).size().to_string(),flush=True)
 print(games.isna().mean().to_string(),flush=True)
if __name__=='__main__':main()
