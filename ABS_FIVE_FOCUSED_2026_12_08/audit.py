from pathlib import Path
import os,json,hashlib
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np,pandas as pd
ROOT=Path(__file__).resolve().parent.parent; OUT=Path(__file__).resolve().parent
K=['game_pk','at_bat_number','pitch_number']
def save(name,x): pd.DataFrame(x).to_csv(OUT/'results'/f'{name}.csv',index=False)
def load():
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv'); allow=set(s.loc[s.split.eq('exploration'),'game_pk']); reserve=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert len(reserve)==483
 q=pd.concat([pd.read_pickle(ROOT/f'abs_spatial_challenge_extension/data/{r}.pkl.gz') for r in ['Batter','Defense']],ignore_index=True)
 assert set(q.game_pk)<=allow and not set(q.game_pk)&reserve and not q.duplicated(K).any()
 p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz'); assert not set(p.game_pk)&reserve
 p=p[p.game_pk.isin(allow)].sort_values(K).reset_index(drop=True)
 p['seq']=p.groupby('game_pk').cumcount();p['half_index']=2*(p.inning-1)+p.inning_topbot.eq('Bot').astype(int)
 reviews=p[p.is_overturned.notna()&p.is_in_progress.eq(0)].copy()
 # Strictly lagged team/opponent review histories, including opportunities outside the eligible bank.
 for side,teamcol in [('own','team'),('opp','opponent')]:
  q['opponent']=np.where(q.team.eq(q.home_team),q.away_team,q.home_team)
  for typ,mask in [('reviews',np.ones(len(reviews),bool)),('successes',reviews.is_overturned.eq(1).to_numpy())]:
   values=np.zeros(len(q),int)
   for (game,team),ix in q.groupby(['game_pk',teamcol]).groups.items():
    rr=reviews[reviews.game_pk.eq(game)&reviews.challenge_team.eq(team)&mask]
    keys=rr.at_bat_number.to_numpy()*100+rr.pitch_number.to_numpy();cur=q.loc[ix,'at_bat_number'].to_numpy()*100+q.loc[ix,'pitch_number'].to_numpy()
    values[ix]=np.searchsorted(keys,cur,side='left')
   q[f'{side}_{typ}']=values
 q['exhausted']=q.other_inventory.eq(0).astype(int);q['count']=q.balls.astype(str)+'-'+q.strikes.astype(str);q['home']=q.team.eq(q.home_team).astype(int);q['stage']=pd.cut(q.inning,[0,3,6,9],labels=['1–3','4–6','7–9'])
 cols=['release_spin_rate','pfx_x','pfx_z','release_pos_x','release_pos_z','release_extension','haa_deg','vaa_deg','arm_angle','seq','half_index']
 q=q.merge(p[K+cols],on=K,how='left',validate='one_to_one');assert q.seq.notna().all()
 first=p[p.is_overturned.eq(0)&p.is_in_progress.eq(0)].groupby(['game_pk','challenge_team'],sort=False).head(1)
 f=first[['game_pk','challenge_team','seq','half_index','challenging_player_type']].rename(columns={'challenge_team':'team','seq':'failure_seq','half_index':'failure_half','challenging_player_type':'failure_role'})
 q=q.merge(f,on=['game_pk','team'],how='left',validate='many_to_one')
 # Follow-up: first 20 eligible defensive opportunities after the failure's half-inning;
 # do not restart after inventory transitions. Restrict bank=1 and stop at game end.
 d=q[q.role.eq('Defense')&q.own_inventory.eq(1)&q.half_index.gt(q.failure_half)].sort_values(K).copy()
 d['elapsed_eligible']=d.groupby(['game_pk','team']).cumcount()+1;d=d[d.elapsed_eligible.le(20)].copy();d['offense_origin']=d.failure_role.eq('batter').astype(int)
 return q,d
if __name__=='__main__':
 q,d=load();q['period']=np.where(q.game_date.lt('2026-07-01'),'early',np.where(q.game_date.lt('2026-08-01'),'middle','late'))
 save('cohort_support',q.groupby(['role','period'],observed=True).agg(n=('attempt','size'),events=('attempt','sum'),catcher_events=('catcher_attempt','sum'),games=('game_pk','nunique')).reset_index())
 save('opponent_support',q[q.role.eq('Defense')].groupby(['own_inventory','stage','exhausted'],observed=True).agg(n=('attempt','size'),events=('attempt','sum'),games=('game_pk','nunique')).reset_index())
 save('catcher_support',q[q.role.eq('Defense')].groupby(['catcher','period'],observed=True).agg(n=('attempt','size'),events=('catcher_attempt','sum'),games=('game_pk','nunique')).reset_index())
 save('inventory_support',q.groupby(['role','stage','own_inventory'],observed=True).agg(n=('attempt','size'),events=('attempt','sum'),games=('game_pk','nunique')).reset_index())
 save('origin_support',d.groupby(['offense_origin','stage'],observed=True).agg(n=('attempt','size'),events=('attempt','sum'),games=('game_pk','nunique'),team_games=('failure_seq','size')).reset_index())
 save('characteristic_missingness',[{'column':c,'missing_fraction':q.loc[q.role.eq('Defense'),c].isna().mean()} for c in ['release_speed','release_spin_rate','pfx_x','pfx_z','release_pos_x','release_pos_z','release_extension','haa_deg','vaa_deg','arm_angle']])
 q.to_pickle(OUT/'results/analysis_cache.pkl.gz');d.to_pickle(OUT/'results/origin_cache.pkl.gz')
 paths=[ROOT/'abs_spatial_challenge_extension/data/Batter.pkl.gz',ROOT/'abs_spatial_challenge_extension/data/Defense.pkl.gz',ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz',ROOT/'results/exploratory_directions/game_split.csv']
 (OUT/'results/input_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2))
 for n in ['cohort_support','opponent_support','origin_support','characteristic_missingness']:print(n,pd.read_csv(OUT/'results'/f'{n}.csv').to_string(index=False),flush=True)
