"""Explicitly whitelisted 2026 extraction and pre-2026 historical extraction."""
from pathlib import Path
import sys,os,json,hashlib,sqlite3
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'results/four_new_candidates_2026_11_29';NAME='four_new_candidates_2026_11_29'
sys.path.insert(0,str(ROOT/'analysis'))
import numpy as np
import pandas as pd
from abs_inventory import reconstruct,KEY,CALLED,AUTOMATIC
from trajectory_features import abs_geometry

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(n,o):(OUT/n).write_text(json.dumps(o,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')
def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)
def snapshot():
 ans={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig',NAME}]
  for name in fs:
   p=Path(base)/name;s=p.stat();v=dict(size=s.st_size,mtime_ns=s.st_mtime_ns)
   if p.suffix in ['.py','.md','.txt','.json','.csv'] and s.st_size<1000000:v['sha256']=sha(p)
   ans[str(p.relative_to(ROOT))]=v
 return ans
def protect():
 before=json.loads((OUT/'preservation_before.json').read_text())
 assert snapshot()==before,'Earlier artifacts changed'
 return len(before)
def auth(f):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and set(f.game_pk)<=yes and not set(f.game_pk)&no
 return s,yes,no

def base_features(f):
 f=f.copy();f['family']=np.select([f.pitch_type.isin(['FF','SI','FC','FA','FT']),f.pitch_type.isin(['SL','ST','CU','KC','CS','SV']),f.pitch_type.isin(['CH','FS','FO','SC'])],['Fastball','Breaking','Offspeed'],default='Other')
 f['fastball']=f.family.eq('Fastball').astype(int)
 f['count']=f.balls.astype(int).astype(str)+'-'+f.strikes.astype(int).astype(str)
 f['bases']=sum(f[f'on_{j}b'].notna().astype(int)*2**(j-1) for j in range(1,4))
 f['phase']=((f.inning-1)//3).clip(0,2).astype(int);f['month']=pd.to_datetime(f.game_date).dt.month.astype(int)
 f['score']=np.select([(f.bat_score-f.fld_score)<-2,(f.bat_score-f.fld_score)>2],[-1,1],default=0)
 f['home']=f.inning_topbot.eq('Bot').astype(int);f['two_strike']=f.strikes.eq(2).astype(int)
 return f

def main():
 OUT.mkdir(exist_ok=True);dump('preservation_before.json',snapshot())
 split,yes,no=auth(pd.DataFrame({'game_pk':[]}));ids=sorted(yes);reserved=sorted(no)
 db=ROOT/'Data/MLB.sqlite';st=db.stat();ledger=[]
 fields=KEY+['year','game_date','game_type','pitcher','batter','fielder_2','description','events','pitch_type','release_speed','balls','strikes','stand','p_throws','plate_x','plate_z','sz_top','sz_bot','inning','inning_topbot','outs_when_up','on_1b','on_2b','on_3b','home_team','away_team','bat_score','fld_score','post_bat_score','launch_speed','launch_angle','bb_type']
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
  c.execute('PRAGMA query_only=ON')
  schemas={t:c.execute('PRAGMA table_info('+t+')').fetchall() for t in ['pitches','abs_challenges','abs_games']};dump('actual_schema.json',schemas)
  assert set(fields)<={r[1] for r in schemas['pitches']}
  def query(table,cols,where,params):
   sql='SELECT '+cols+' FROM '+table+' WHERE '+where;f=pd.read_sql_query(sql,c,params=params)
   ledger.append(dict(sql=sql,params=params,rows=len(f)))
   if table=='pitches' and '2026' not in where:assert f.year.isin([2024,2025]).all() and not set(f.game_pk)&no
   else:auth(f)
   return f
  where="year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
  raw=query('pitches',','.join(fields+[f'fielder_{j}' for j in range(3,10)]),where,ids)
  challenges=query('abs_challenges','*',where,ids);games=query('abs_games','*',where,ids)
  for year in [2024,2025]:
   wh="year=? AND game_type='R' AND game_pk NOT IN ("+','.join('?' for _ in reserved)+')'
   h=query('pitches',','.join(fields),wh,[year]+reserved)
   assert not h.duplicated(KEY).any();h=base_features(h.sort_values(KEY).reset_index(drop=True))
   h.to_pickle(OUT/f'historical_{year}.pkl.gz',compression={'method':'gzip','mtime':0})
   print('Historical extraction',year,len(h),'records',flush=True)
 p,issues,_=reconstruct(raw,challenges);assert issues.empty
 totals=challenges.groupby('game_pk').agg(n=('is_overturned','size'),wins=('is_overturned','sum')).reindex(ids,fill_value=0)
 gm=games.set_index('game_pk').reindex(ids);assert gm.has_abs.eq(1).all() and totals.n.eq(gm.n_challenges).all() and totals.wins.eq(gm.n_overturned).all()
 p=base_features(p.merge(split[['game_pk','split']],on='game_pk',validate='many_to_one').sort_values(KEY).reset_index(drop=True))
 p['bat_inventory']=p.batting_challenges_before.astype('Float64').astype(float)
 p['def_inventory']=p.home_challenges_before.where(p.inning_topbot.eq('Top'),p.away_challenges_before).astype('Float64').astype(float)
 valid=np.isfinite(p[['plate_x','plate_z','sz_bot','sz_top']]).all(axis=1)&p.sz_top.gt(p.sz_bot)&p.sz_bot.gt(0)
 p['tracked']=valid;p['distance']=np.nan;p['boundary']='Missing'
 g=abs_geometry(p.loc[valid,'plate_x'],p.loc[valid,'plate_z'],p.loc[valid,'sz_bot'],p.loc[valid,'sz_top'])
 p.loc[valid,'distance']=g.distance_inches.to_numpy();p.loc[valid,'boundary']=g.sector.to_numpy()
 # For inside called-ball errors, the nearest boundary uses the same valid
 # geometry; horizontal labels must be batter-relative rather than catcher-left.
 left_inside=p.stand.eq('R');p['boundary']=p.boundary.replace({'top':'Upper','bottom':'Lower','corner':'Corner'})
 p.loc[p.boundary.eq('left'),'boundary']=np.where(left_inside[p.boundary.eq('left')],'Inside','Outside')
 p.loc[p.boundary.eq('right'),'boundary']=np.where(left_inside[p.boundary.eq('right')],'Outside','Inside')
 # Conservative position-player pitching proxy, same convention as prior work.
 pos=pd.concat([raw[['game_pk',f'fielder_{j}']].rename(columns={f'fielder_{j}':'person'}) for j in range(2,10)]).dropna().drop_duplicates()
 p['possible_position_pitcher']=pd.MultiIndex.from_frame(p[['game_pk','pitcher']]).isin(pd.MultiIndex.from_frame(pos[['game_pk','person']]))
 p['ordinary']=p.description.isin(CALLED)&p.human_call.isin(['B','S'])&p.inning.between(1,9)&p.pitch_type.ne('PO')&~p.possible_position_pitcher
 p['review']=p.is_overturned.notna().astype(int)
 p['batter_attempt']=(p.challenging_player_type.eq('batter')&p.is_overturned.notna()).astype(int)
 p['catcher_attempt']=(p.challenging_player_type.eq('catcher')&p.is_overturned.notna()).astype(int)
 p['final_human_call']=p.final_call.where(p.review.eq(1),p.human_call)
 p['z_norm']=(p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot)
 p['pitcher_game_pitch']=p.groupby(['game_pk','pitcher']).cumcount()+1
 p.to_pickle(OUT/'authorized_2026.pkl.gz',compression={'method':'gzip','mtime':0})
 challenges.to_csv(OUT/'authorized_challenges.csv',index=False)
 # Field completeness audited on actual queried rows, not selected complete cases.
 audit=[]
 for label,f in [('authorized_2026',raw)]+[(str(y),pd.read_pickle(OUT/f'historical_{y}.pkl.gz')) for y in [2024,2025]]:
  for col in fields:
   audit.append(dict(population=label,column=col,rows=len(f),missing=int(f[col].isna().sum()),games=f.game_pk.nunique()))
 save('field_audit',pd.DataFrame(audit));dump('query_ledger.json',ledger)
 dump('source_manifest.json',dict(database=str(db),size=st.st_size,mtime_ns=st.st_mtime_ns,split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),
   authorized_2026_games=1942,training=603,exploration=1339,protected_games_excluded=483,protected_records_accessed=False,
   raw_authorized_2026_rows=len(raw),authorized_challenges=len(challenges),ordinary_tracked_calls=int((p.ordinary&p.tracked).sum()),
   historical_years=[2024,2025],cache_sha256=sha(OUT/'authorized_2026.pkl.gz')))
 protect();assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
 print('Prepared authorized 2026 records',len(p),flush=True)

if __name__=='__main__':main()
