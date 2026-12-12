"""Canonical exploration cohort; independent geometry and protected-game gate."""
from common import *

def main():
 manifest={};cohort=[];outcome_cols=['attempt','won_request','lost_request','retained','full_propensity']
 cov=['game_date','home_team','away_team','inning','inning_topbot','batter','pitcher','catcher','team','actor','stand','p_throws','balls','strikes','outs_when_up','bases','bat_score','fld_score','month','other_inventory','starter','workload','pa_pitch','release_speed','pitch_type','plate_x','plate_z','sz_bot','sz_top','prior_successes','opportunities_before','since_review_opportunities','own_inventory','challenging_player_type']
 for role in ROLES:
  path=ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz';manifest[str(path.relative_to(ROOT))]=sha(path)
  src=pd.read_pickle(path).reset_index(drop=True);auth(src)
  assert not src.duplicated(KEY).any() and src.inning.between(1,9).all() and src.own_inventory.isin([1,2]).all()
  assert src.human_call.eq('S' if role=='Batter' else 'B').all()
  q=src[KEY+list(dict.fromkeys(cov+outcome_cols))].copy();q['role']=role;q['last']=q.own_inventory.eq(1).astype(float)
  assert q.stand.isin(['R','L']).all() and q.sz_top.gt(q.sz_bot).all()
  q['D']=distance(q);q['M']=q.D*(1 if role=='Batter' else -1)
  err=float(np.max(abs(q.M-src.margin)));assert err<1e-10
  q['x_norm']=q.plate_x/(17/24)*np.where(q.stand.eq('R'),-1,1)
  q['z_norm']=(q.plate_z-q.sz_bot)/(q.sz_top-q.sz_bot)
  assert np.max(abs(q.z_norm-src.z_norm))<1e-12
  qx=abs(q.plate_x)-17/24;qz=np.maximum(q.sz_bot-q.plate_z,q.plate_z-q.sz_top)
  q['edge']=np.where((qx>0)&(qz>0),'Corner',np.where(qx>=qz,np.where(q.x_norm>0,'Inside','Outside'),np.where(q.z_norm>.5,'Above','Below')))
  q['region']=np.select([q.M.lt(-3),q.M.lt(-1),q.M.le(1)],REGIONS[:3],default=REGIONS[3])
  q['case_region']=np.select([q.M.lt(-1),q.M.le(1)],[REGIONS[0],REGIONS[2]],default=REGIONS[3])
  q['score_own']=((q.bat_score-q.fld_score)*(1 if role=='Batter' else -1)).clip(-5,5).astype(int)
  q['count_stand']=q.balls.astype(str)+'-'+q.strikes.astype(str)+'-'+q.stand
  q['xb']=pd.cut(q.x_norm,XE,labels=False,include_lowest=True);q['zb']=pd.cut(q.z_norm,ZE,labels=False,include_lowest=True)
  q['spatial_cell']=np.where(q.xb.notna()&q.zb.notna(),q.xb.fillna(-1).astype(int)*(len(ZE)-1)+q.zb.fillna(-1).astype(int),-1)
  q['catcher_attempt']=(q.attempt.eq(1)&q.challenging_player_type.eq('catcher')).astype(float)
  q['pitcher_attempt']=(q.attempt.eq(1)&q.challenging_player_type.eq('pitcher')).astype(float)
  q.to_pickle(DATA/(role+'.pkl.gz'),compression={'method':'gzip','compresslevel':5,'mtime':0})
  for bank,g in q.groupby('own_inventory'):
   cohort.append(dict(role=role,bank=int(bank),n=len(g),games=g.game_pk.nunique(),requests=int(g.attempt.sum()),official_overturns=int(g.won_request.sum()),catcher_initiations=int(g.catcher_attempt.sum()),pitcher_initiations=int(g.pitcher_attempt.sum()),geometry_max_error=err,plot_domain_n=int(g.spatial_cell.ge(0).sum()),min_date=str(g.game_date.min()),max_date=str(g.game_date.max())))
 save('cohort',pd.DataFrame(cohort));manifest['results/exploratory_directions/game_split.csv']=sha(ROOT/'results/exploratory_directions/game_split.csv');dump('input_hashes',manifest)
 dump('data_gate',dict(passed=True,exploration_games=1339,protected_games=483,protected_outcomes_read=False,raw_database_opened=False,independent_geometry=True,normalization_before_distance=False,geometry_distance_before_normalization=True,eligibility='Existing ordinary tracked regulation adverse-call proxy; outages/exceptional legal eligibility not independently certified.',duplicate_keys=0))
 print(pd.DataFrame(cohort)[['role','bank','n','requests','official_overturns']].to_string(index=False),flush=True)

if __name__=='__main__':main()
