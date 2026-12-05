from common import *
import sqlite3
c=sqlite3.connect(f'file:{ROOT}/Data/MLB.sqlite?mode=ro',uri=True);c.execute('PRAGMA query_only=ON')
g=pd.read_sql_query("SELECT game_pk,game_year,game_date,home_team FROM games WHERE game_year IN (2024,2025) AND game_type='R'",c)
g['month']=pd.to_datetime(g.game_date).dt.month;g['hash']=g.game_pk.map(lambda x:hashlib.sha256(f'220-discovery-audit-{x}'.encode()).hexdigest())
g=g[g.month.between(4,9)].sort_values('hash').groupby(['game_year','month']).head(2);ids=g.game_pk.tolist();assert not set(ids)&auth()[1]
cols=['game_pk','game_year','game_date','description','bat_speed','swing_length','attack_angle','swing_path_tilt','arm_angle','release_pos_x','release_pos_z','release_speed','events','pitch_type','pitcher','batter']
p=pd.read_sql_query(f'SELECT {",".join(cols)} FROM pitches WHERE game_pk IN ({",".join("?" for _ in ids)})',c,params=ids);c.close()
save('results/historical_pilot_games.csv',g.drop(columns='hash'))
sw=p.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play'])
rows=[]
for year,f in p.groupby('game_year'):
 for col in cols[4:13]:
  rows.append(dict(year=year,column=col,rows=len(f),nonmissing=int(f[col].notna().sum()),swing_rows=int(sw.loc[f.index].sum()),nonmissing_on_swings=int(f.loc[sw.loc[f.index],col].notna().sum())))
save('results/historical_pilot_coverage.csv',pd.DataFrame(rows));dump('logs/historical_audit.json',dict(selection='Two outcome-independent hash-selected regular games per month April–September in2024 and2025',games=ids,rows=len(p),protected_accessed=False,model_fits=0))
print('Historical schema/coverage pilot:',len(ids),'games,',len(p),'pitches');print(pd.DataFrame(rows).to_string(index=False))
