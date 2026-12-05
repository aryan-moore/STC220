from common import *
from collections import defaultdict
FAMILIES=['Fastball','Breaking','Offspeed','Other']
MAP={**dict.fromkeys(['FF','SI','FC','FA'],'Fastball'),**dict.fromkeys(['SL','ST','CU','KC','CS','SV','SW'],'Breaking'),**dict.fromkeys(['CH','FS','FO','SC'],'Offspeed'),**dict.fromkeys(['KN','EP'],'Other')}

def main():
 joined=pd.read_pickle(OUT/'results/joined.pkl.gz');auth(joined)
 c=db();cols=['game_pk','game_date','at_bat_number','pitch_number','pitcher','batter','pitch_type','description','balls','strikes','stand','inning','bat_score','fld_score']
 p=pd.read_sql_query(f'SELECT {",".join(cols)} FROM pitches WHERE game_year=2025 AND game_type="R" AND game_date < "2025-09-29"',c);c.close();auth(p)
 p=p[~p.description.isin(['automatic_ball','automatic_strike'])].copy()
 p['date']=pd.to_datetime(p.game_date).dt.normalize();p=p.sort_values(['date']+KEY).reset_index(drop=True);p['family']=p.pitch_type.map(MAP).fillna('Missing')
 pa=p.groupby(['game_pk','at_bat_number','pitcher','batter'],sort=False);p['prev']=pa.family.shift().fillna('START');p['prev2']=pa.family.shift(2).fillna('START')
 desc=p.description
 p['outcome']=np.select([desc.isin(['swinging_strike','swinging_strike_blocked']),desc.str.contains('foul',na=False),desc.eq('hit_into_play'),desc.eq('called_strike'),desc.isin(['ball','blocked_ball'])],['whiff','foul','inplay','called_strike','ball'],default='other')
 p['prev_outcome']=pa.outcome.shift().fillna('START');p['count']=p.balls.astype(str)+':'+p.strikes.astype(str);p['phase']=np.minimum((p.inning-1)//3,2);p['score_sign']=np.sign(p.bat_score-p.fld_score)
 # Counts are frozen before each date: no current-day family label enters its forecast.
 glob=np.ones(4);repertoire=defaultdict(lambda:np.zeros(4));coarsepop=defaultdict(lambda:np.zeros(4));coarse=defaultdict(lambda:np.zeros(4));fine=defaultdict(lambda:np.zeros(4));records=[]
 first=joined.date.min().normalize();last=joined.date.max().normalize();wanted=set(map(tuple,joined[KEY].to_numpy()))
 for day,g in p.groupby('date',sort=True):
  for r in g.itertuples():
   if r.family=='Missing':continue
   ck=(r.count,r.stand,r.prev);pk=(r.pitcher,)+ck;fk=pk+(r.prev2,r.prev_outcome,r.phase,r.score_sign)
   if day>=first and (r.game_pk,r.at_bat_number,r.pitch_number) in wanted:
    prior=glob/glob.sum();rr=repertoire[r.pitcher];pr=(rr+30*prior)/(rr.sum()+30);pc=coarsepop[ck];pop=(pc+30*prior)/(pc.sum()+30);cc=coarse[pk];pco=(cc+30*(.5*pr+.5*pop))/(cc.sum()+30);ff=fine[fk];prob=(ff+50*pco)/(ff.sum()+50);j=FAMILIES.index(r.family)
    records.append(dict(game_pk=r.game_pk,at_bat_number=r.at_bat_number,pitch_number=r.pitch_number,date=day,family=r.family,prev_family=r.prev,prev2_family=r.prev2,prev_outcome=r.prev_outcome,surprise=-np.log(prob[j]),repertoire_logloss=-np.log(pr[j]),family_logloss=-np.log(prob[j]),family_brier=float(np.sum((prob-np.eye(4)[j])**2)),prior_pitcher_n=float(rr.sum()),**{f'prob_{f}':prob[k] for k,f in enumerate(FAMILIES)}))
  for r in g.itertuples():
   if r.family=='Missing':continue
   j=FAMILIES.index(r.family);ck=(r.count,r.stand,r.prev);pk=(r.pitcher,)+ck;fk=pk+(r.prev2,r.prev_outcome,r.phase,r.score_sign)
   glob[j]+=1;repertoire[r.pitcher][j]+=1;coarsepop[ck][j]+=1;coarse[pk][j]+=1;fine[fk][j]+=1
 f=pd.DataFrame(records);assert not f.duplicated(KEY).any();q=joined.merge(f.drop(columns='date'),on=KEY,validate='one_to_one');q=q[q.usable&~q.description.str.contains('bunt|pitchout|intent',case=False,na=False)].copy()
 q['swing']=q.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play']).astype(float);q['whiff']=q.description.isin(['swinging_strike','swinging_strike_blocked']).astype(float)
 q['z_norm']=(q.plate_z-q.sz_bot)/(q.sz_top-q.sz_bot);q['count_cat']=q.balls.astype(str)+':'+q.strikes.astype(str);q['score']=q.fld_score-q.bat_score;q['bases']=q.on_1b.notna().astype(int)+2*q.on_2b.notna().astype(int)+4*q.on_3b.notna().astype(int)
 numeric=['plate_x','z_norm','release_speed','pfx_x','pfx_z','surprise','miss','inning','outs_when_up','score']
 before=len(q);q=q.replace([np.inf,-np.inf],np.nan).dropna(subset=numeric+['pitcher','batter','pitch_type','stand','p_throws']);q=q.reset_index(drop=True);auth(q)
 q.to_pickle(OUT/'results/analysis.pkl.gz');f.to_pickle(OUT/'results/family_probabilities.pkl.gz')
 q['split']=np.where(q.date.lt('2025-09-15'),'train','evaluation')
 save('sample_counts.csv',q.groupby('split').agg(pitches=('game_pk','size'),games=('game_pk','nunique'),pitchers=('pitcher','nunique'),batters=('batter','nunique'),swings=('swing','sum'),whiffs=('whiff','sum'),date_min=('date','min'),date_max=('date','max')).reset_index())
 save('family_forecast_diagnostics.csv',q.groupby('split').agg(n=('game_pk','size'),logloss=('family_logloss','mean'),repertoire_logloss=('repertoire_logloss','mean'),multiclass_brier=('family_brier','mean'),median_pitcher_history=('prior_pitcher_n','median')).reset_index())
 save('joint_support.csv',q.assign(surprise_band=pd.cut(q.surprise,[0,.5,1,2,np.inf]),miss_band=pd.cut(q.miss,[0,5,10,15,25,np.inf])).groupby(['split','surprise_band','miss_band'],observed=True).agg(n=('game_pk','size'),games=('game_pk','nunique'),pitchers=('pitcher','nunique')).reset_index())
 dump('logs/features.json',dict(history_rows=len(p),eligible_before_complete_case=before,eligible_after=len(q),protected_outcomes_read=False,forecast='Daily past-only hierarchical counts, fixed shrinkage30/50, four predeclared families; no current-pitch physical information',target_days=[str(first.date()),str(last.date())]));print((OUT/'results/sample_counts.csv').read_text());print(preserve())
if __name__=='__main__':main()
