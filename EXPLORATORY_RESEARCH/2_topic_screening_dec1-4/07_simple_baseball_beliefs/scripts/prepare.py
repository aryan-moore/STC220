from common import *
import re
MAP={**dict.fromkeys(['FF','SI','FC','FA'],'Fastball'),**dict.fromkeys(['SL','ST','CU','KC','CS','SV','SW'],'Breaking'),**dict.fromkeys(['CH','FS','FO','SC'],'Offspeed'),**dict.fromkeys(['KN','EP'],'Other')}
FIELDS=KEY+['game_year','game_date','game_type','inning','inning_topbot','home_team','away_team','pitcher','batter','pitch_type','description','events','des','hit_location','bb_type','launch_speed','launch_angle','plate_x','plate_z','sz_top','sz_bot','release_speed','balls','strikes','stand','p_throws','outs_when_up','on_1b','on_2b','on_3b','bat_score','fld_score','post_bat_score']

def build(year):
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');no=sorted(split.loc[split.split.eq('reserved_confirmation'),'game_pk']);yes=sorted(split.loc[split.split.isin(['training','exploration']),'game_pk']);ids=yes if year==2026 else no
 clause='IN' if year==2026 else 'NOT IN';sql=f'SELECT {",".join(FIELDS)} FROM pitches WHERE game_year=? AND game_type="R" AND game_pk {clause} ({",".join("?" for _ in ids)})'
 c=db();p=pd.read_sql_query(sql,c,params=[year]+ids);meta=pd.read_sql_query('SELECT game_pk,venue_id,temperature,condition,wind_speed,day_night,is_dome_closed FROM games WHERE game_year=? AND game_type="R"',c,params=[year]);c.close();auth(p);p=p.sort_values(KEY).reset_index(drop=True);raw=len(p)
 dup=p.duplicated(KEY,keep=False);badgames=set(p.loc[dup,'game_pk']);p=p[~p.game_pk.isin(badgames)].copy()
 p['delivered']=p.pitch_type.notna()&~p.description.isin(['automatic_ball','automatic_strike','intent_ball']);p['auto']=p.description.isin(['automatic_ball','automatic_strike']);p['family']=p.pitch_type.map(MAP).fillna('Unknown')
 valid=np.isfinite(p.plate_x)&np.isfinite(p.plate_z)&np.isfinite(p.sz_top)&np.isfinite(p.sz_bot)&p.sz_top.gt(p.sz_bot)
 p['geo_zone']=np.where(valid,((p.plate_x.abs()<=17/24)&p.plate_z.between(p.sz_bot,p.sz_top)).astype(float),np.nan)
 p['bases']=p.on_1b.notna().astype(int)+2*p.on_2b.notna().astype(int)+4*p.on_3b.notna().astype(int)
 p['pitcher_game']=p.game_pk.astype(str)+':'+p.pitcher.astype(str);p['pitcher_season']=str(year)+':'+p.pitcher.astype(str)
 p['delivered_cum']=p.groupby('pitcher_game').delivered.cumsum();p['workload_before']=p.delivered_cum-p.delivered
 # Prior delivered pitching performance, computed before the anchor PA starts.
 d=p[p.delivered].copy();gg=d.groupby('pitcher_game',sort=False)
 for col,out in [('geo_zone','prior10_zone'),('release_speed','prior10_speed')]:d[out]=gg[col].transform(lambda a:a.shift().rolling(10,min_periods=3).mean())
 p=p.merge(d[KEY+['prior10_zone','prior10_speed']],on=KEY,how='left',validate='one_to_one')
 group=['game_pk','at_bat_number'];g=p.groupby(group,sort=False);first_all=g.head(1).set_index(group);last_all=g.tail(1).set_index(group)
 n=g.agg(rows=('game_pk','size'),pitcher_n=('pitcher','nunique'),batter_n=('batter','nunique'),has_auto=('auto','max'),delivered_n=('delivered','sum')).reset_index()
 fd=p[p.delivered].groupby(group,sort=False).head(1).set_index(group)
 # Terminal row must actually contain a completed PA outcome. Do not carry a stale event forward.
 terminal=last_all[['events','des','hit_location','bb_type','launch_speed','launch_angle','family','pitcher','batter','outs_when_up','bases','bat_score','post_bat_score','delivered']].add_prefix('end_')
 cols=['game_year','game_date','inning','inning_topbot','home_team','away_team','pitcher','batter','stand','p_throws','outs_when_up','bases','balls','strikes','geo_zone','release_speed','plate_x','plate_z','family','workload_before','prior10_zone','prior10_speed','bat_score','fld_score','pitch_number','pitcher_game','pitcher_season']
 pa=fd[cols].join(terminal,how='outer').reset_index().merge(n,on=group,validate='one_to_one')
 tracked=p[p.delivered&p.plate_x.notna()&p.plate_z.notna()].groupby(group)
 ag=tracked.agg(tracked_n=('plate_x','size'),var_x=('plate_x','var'),var_z=('plate_z','var'))
 ag['location_spread']=np.sqrt((ag.var_x+ag.var_z)*(ag.tracked_n-1)/ag.tracked_n);ag.loc[ag.tracked_n.lt(3),'location_spread']=np.nan
 ag=ag.join(p[p.delivered].groupby(group).geo_zone.mean().rename('pa_zone'),how='outer')
 pa=pa.merge(ag[['pa_zone','tracked_n','location_spread']],on=group,how='left',validate='one_to_one');pa['game_date']=pd.to_datetime(pa.game_date)
 pa['complete']=pa.end_events.notna()&~pa.end_events.eq('truncated_pa')&pa.end_delivered.eq(True)&pa.delivered_n.gt(0)&pa.pitcher_n.eq(1)&pa.batter_n.eq(1)
 pa['walk']=pa.end_events.eq('walk').astype(float);pa['complete_walk']=np.where(pa.complete,pa.walk,np.nan)
 # Past completed PA walk rate in the current outing, before this PA (not future season performance).
 pa=pa.sort_values(group).reset_index(drop=True);pg=pa.groupby('pitcher_game',sort=False);pa['prior_pa_n']=pg.cumcount();pa['prior_walk_rate']=(pg.walk.cumsum()-pa.walk)/(pa.prior_pa_n.replace(0,np.nan))
 nxt=pa.add_prefix('next_').rename(columns={'next_game_pk':'game_pk'});pa['next_ab_key']=pa.at_bat_number+1
 pairs=pa.merge(nxt,left_on=['game_pk','next_ab_key'],right_on=['game_pk','next_at_bat_number'],how='left',validate='one_to_one')
 pairs['has_next']=pairs.next_at_bat_number.notna();pairs['same_half']=pairs.inning.eq(pairs.next_inning)&pairs.inning_topbot.eq(pairs.next_inning_topbot)
 pairs['same_pitcher']=pairs.pitcher.eq(pairs.next_pitcher)&pairs.end_pitcher.eq(pairs.next_pitcher)
 pairs['next_00']=pairs.next_balls.eq(0)&pairs.next_strikes.eq(0)
 pairs['pair_ok']=pairs.complete&~pairs.has_auto&pairs.has_next&pairs.same_half&pairs.same_pitcher&pairs.next_00&pairs.next_delivered_n.gt(0)&pairs.batter.ne(pairs.next_batter)&pairs.next_batter_n.eq(1)
 pairs['runs']=pairs.end_post_bat_score-pairs.end_bat_score
 pairs['transition']=pairs.bases.fillna(-1).astype(int).astype(str)+':'+pairs.outs_when_up.fillna(-1).astype(int).astype(str)+'>'+pairs.next_bases.fillna(-1).astype(int).astype(str)+':'+pairs.next_outs_when_up.fillna(-1).astype(int).astype(str)+':'+pairs.runs.fillna(-1).astype(int).astype(str)
 pairs['repeat']=np.where(pairs.end_family.ne('Unknown')&pairs.next_family.ne('Unknown'),pairs.end_family.eq(pairs.next_family).astype(float),np.nan)
 pairs['next_walk_y']=np.where(pairs.next_complete.eq(True)&pairs.next_pitcher_n.eq(1)&pairs.next_pitcher.eq(pairs.next_end_pitcher),pairs.next_walk,np.nan)
 pairs['next_spread_y']=np.where(pairs.next_complete.eq(True)&pairs.next_pitcher_n.eq(1),pairs.next_location_spread,np.nan)
 pairs['next_geo_zone']=pairs.next_geo_zone.astype(float);pairs['next_release_speed']=pairs.next_release_speed.astype(float)
 pairs['batting_team']=np.where(pairs.inning_topbot.eq('Top'),pairs.away_team,pairs.home_team);pairs['fielding_team']=np.where(pairs.inning_topbot.eq('Top'),pairs.home_team,pairs.away_team);pairs['team_season']=str(year)+':'+pairs.batting_team.astype(str);pairs['park_season']=str(year)+':'+pairs.home_team.astype(str);pairs['score']=pairs.fld_score-pairs.bat_score
 pairs['error_position']=pairs.end_des.str.extract(r'error by (first baseman|second baseman|third baseman|shortstop)',expand=False).map({'first baseman':3,'second baseman':4,'third baseman':5,'shortstop':6})
 pairs['H1_candidate']=pairs.end_events.eq('field_out')&pairs.end_launch_speed.notna()&~pairs.end_des.str.contains('bunt',case=False,na=False)&pairs.end_delivered.eq(True)
 pairs['H1']=pairs.H1_candidate&pairs.pair_ok&pairs.runs.eq(0)&pairs.next_outs_when_up.eq(pairs.outs_when_up+1)&(pairs.end_launch_speed.ge(95)|pairs.end_launch_speed.lt(80))
 pairs['H1_continuous']=pairs.H1_candidate&pairs.pair_ok&pairs.runs.eq(0)&pairs.next_outs_when_up.eq(pairs.outs_when_up+1)
 pairs['H2_candidate']=pairs.end_events.isin(['walk','single'])&pairs.bases.eq(0)
 pairs['H2']=pairs.H2_candidate&pairs.pair_ok&pairs.runs.eq(0)&pairs.next_bases.eq(1)&pairs.next_outs_when_up.eq(pairs.outs_when_up)
 err=pairs.end_events.eq('field_error')&pairs.error_position.notna()&pairs.end_hit_location.eq(pairs.error_position)&pairs.end_des.str.count('error').eq(1)
 single=pairs.end_events.eq('single')&pairs.end_hit_location.isin([3,4,5,6])
 pairs['H3_candidate']=(err|single)&pairs.end_bb_type.eq('ground_ball')&~pairs.end_des.str.contains('bunt',case=False,na=False)
 pairs['H3']=pairs.H3_candidate&pairs.pair_ok&pairs.runs.notna()
 pairs['H1_exposure']=pairs.end_launch_speed.ge(95).astype(float);pairs['H1_EV10']=pairs.end_launch_speed/10;pairs['H2_exposure']=pairs.end_events.eq('walk').astype(float);pairs['H3_exposure']=pairs.end_events.eq('field_error').astype(float)
 keep=[c for c in pairs if not c.startswith('next_') or c in ['next_at_bat_number','next_inning','next_inning_topbot','next_pitcher','next_batter','next_stand','next_outs_when_up','next_bases','next_family','next_geo_zone','next_release_speed','next_walk_y','next_spread_y','next_pitcher_n','next_complete','next_balls','next_strikes','next_has_auto']]
 pairs=pairs.merge(meta,on='game_pk',how='left',validate='many_to_one');keep+=['venue_id','temperature','condition','wind_speed','day_night','is_dome_closed']
 pairs[keep].to_pickle(OUT/f'results/pairs_{year}.pkl.gz')
 flow=[]
 for h in ['H1','H2','H3']:
  for label,mask in [('candidate',pairs[h+'_candidate']),('has_next_same_half',pairs[h+'_candidate']&pairs.has_next&pairs.same_half),('same_pitcher_next',pairs[h+'_candidate']&pairs.has_next&pairs.same_half&pairs.same_pitcher),('final_event_cohort',pairs[h])]:
   for ex,z in pairs.loc[mask].groupby(h+'_exposure'):flow.append(dict(year=year,hypothesis=h,stage=label,exposure=ex,n=len(z),games=z.game_pk.nunique(),pitchers=z.pitcher.nunique()))
 save(f'flow_{year}.csv',pd.DataFrame(flow))
 audit=dict(year=year,raw_rows=raw,duplicate_rows=int(dup.sum()),duplicate_games_excluded=len(badgames),PA_rows=len(pa),incomplete_PA=int((~pa.complete).sum()),event_counts=pa.end_events.value_counts().to_dict(),eligible={h:int(pairs[h].sum()) for h in ['H1','H2','H3']},protected_outcomes_read=False,sql=sql,parameter_count=len(ids)+1)
 dump(f'logs/audit_{year}.json',audit);print(year,audit['eligible'],flush=True)
if __name__=='__main__':
 for year in range(2021,2027):build(year)
 print(preserve())
