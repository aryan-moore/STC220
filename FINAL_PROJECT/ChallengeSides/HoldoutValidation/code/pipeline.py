"""Frozen cohort definition shared by development preflight and the one-time holdout."""
from pathlib import Path
import numpy as np,pandas as pd
from inventory import reconstruct,KEY,CALLED
RAW_COLUMNS=KEY+['year','game_date','game_type','home_team','away_team','inning','inning_topbot','description','balls','strikes','outs_when_up','on_1b','on_2b','on_3b','plate_x','plate_z','sz_bot','sz_top','batter','pitcher','pitch_type','release_speed','stand','p_throws','bat_score','fld_score']+[f'fielder_{j}' for j in range(2,10)]
ANOMALY_KEYS={(824212,43,5),(824212,43,7),(824212,43,9)}
K=KEY

def cohort(raw,reviews,identified_ids):
 raw=raw[RAW_COLUMNS].copy();reviews=reviews.copy();raw=raw.sort_values(K).reset_index(drop=True)
 p,issues,matched=reconstruct(raw,reviews)
 if len(issues):raise ValueError('Source/inventory reconstruction issues: '+issues.to_json(orient='records'))
 p=p.sort_values(K).reset_index(drop=True);p['seq']=p.groupby('game_pk').cumcount()
 if (p.groupby('game_pk').apply(lambda z:(2*(z.inning-1)+z.inning_topbot.eq('Bot')).diff().lt(0).any(),include_groups=False)).any():raise ValueError('Inconsistent event chronology')
 pos=pd.concat([raw[['game_pk',f'fielder_{j}']].rename(columns={f'fielder_{j}':'person'}) for j in range(2,10)]).dropna().drop_duplicates()
 same_game=pd.MultiIndex.from_frame(p[['game_pk','pitcher']]).isin(pd.MultiIndex.from_frame(pos[['game_pk','person']]))
 valid=np.isfinite(p[['plate_x','plate_z','sz_top','sz_bot']]).all(1)&p.sz_top.gt(p.sz_bot)
 ordinary=p.description.isin(CALLED)&p.human_call.isin(['S','B'])&p.inning.between(1,9)&p.pitch_type.ne('PO')&~same_game
 p['field_bank']=p.home_challenges_before.where(p.inning_topbot.eq('Top'),p.away_challenges_before).astype(float)
 p['bat_bank']=p.batting_challenges_before.astype(float)
 p['role']=np.where(p.human_call.eq('S'),'Batter','Defense');p['team']=np.where(p.role.eq('Batter'),p.batting_team,p.fielding_team);p['opponent']=np.where(p.team.eq(p.home_team),p.away_team,p.home_team)
 p['own_inventory']=np.where(p.role.eq('Batter'),p.bat_bank,p.field_bank);p['other_inventory']=np.where(p.role.eq('Batter'),p.field_bank,p.bat_bank)
 p['attempt']=(p.is_overturned.notna()&p.challenge_team.eq(p.team)).astype(float)
 # Histories use the historical upstream opportunities before added identity/key exclusions.
 o=p[ordinary&valid].copy().reset_index(drop=True);regreviews=p[p.inning.le(9)&p.is_overturned.notna()].copy();o['opportunities_before']=o.groupby(['game_pk','team']).cumcount();o['since_review_opportunities']=-1;o['own_successes']=0;o['opp_successes']=0
 rrmap={k:z for k,z in regreviews.groupby(['game_pk','challenge_team'],sort=False)}
 for (game,tm),index in o.groupby(['game_pk','team'],sort=False).groups.items():
  z=o.loc[index];rr=rrmap.get((game,tm));opp=z.opponent.iloc[0];rr2=rrmap.get((game,opp));cur=z.seq.to_numpy()
  if rr is not None:
   keys=rr.seq.to_numpy();k=np.searchsorted(keys,cur,'left');last=np.where(k>0,keys[np.maximum(k-1,0)],-1);gap=np.where(k>0,np.arange(len(z))-np.searchsorted(cur,last,'right')+1,-1);o.loc[index,'since_review_opportunities']=gap;success=rr.loc[rr.is_overturned.eq(1),'seq'].to_numpy();o.loc[index,'own_successes']=np.searchsorted(success,cur,'left')
  if rr2 is not None:o.loc[index,'opp_successes']=np.searchsorted(rr2.loc[rr2.is_overturned.eq(1),'seq'].to_numpy(),cur,'left')
 old=o[o.own_inventory.isin([1,2])].copy().reset_index(drop=True)
 cleanmask=~old.pitcher.isin(identified_ids)&~pd.MultiIndex.from_frame(old[K]).isin(pd.MultiIndex.from_tuples(sorted(ANOMALY_KEYS)))
 q=old[cleanmask].copy().reset_index(drop=True)
 def features(z):
  z=z.copy();z['catcher']=z.fielder_2;z['actor']=np.where(z.role.eq('Batter'),z.batter,z.catcher);z['last']=z.own_inventory.eq(1).astype(float);z['exhausted']=z.other_inventory.eq(0).astype(int);z['count']=z.balls.astype(int).astype(str)+'-'+z.strikes.astype(int).astype(str);z['home']=z.team.eq(z.home_team).astype(int);z['bases']=sum(z[f'on_{j}b'].notna().astype(int)*2**(j-1) for j in range(1,4))
  z['D']=12*(np.hypot(np.maximum(abs(z.plate_x)-17/24,0),np.maximum(np.maximum(z.sz_bot-z.plate_z,z.plate_z-z.sz_top),0))+np.minimum(np.maximum(abs(z.plate_x)-17/24,np.maximum(z.sz_bot-z.plate_z,z.plate_z-z.sz_top)),0))-1.45;z['M']=z.D*np.where(z.role.eq('Batter'),1,-1);z['x_norm']=z.plate_x/(17/24)*np.where(z.stand.eq('R'),-1,1);z['z_norm']=(z.plate_z-z.sz_bot)/(z.sz_top-z.sz_bot);qx=abs(z.plate_x)-17/24;qz=np.maximum(z.sz_bot-z.plate_z,z.plate_z-z.sz_top);z['edge']=np.where((qx>0)&(qz>0),'Corner',np.where(qx>=qz,np.where(z.x_norm>0,'Inside','Outside'),np.where(z.z_norm>.5,'Above','Below')));z['score_own']=((z.bat_score-z.fld_score)*np.where(z.role.eq('Batter'),1,-1)).clip(-5,5).astype(int);z['day']=(pd.to_datetime(z.game_date)-pd.Timestamp('2026-03-25')).dt.days/100
  return z
 q=features(q);old=features(old)
 if not q.stand.isin(['R','L']).all() or not q.p_throws.isin(['R','L']).all():raise ValueError('Invalid handedness; frozen encoding not changed')
 if not q.balls.between(0,3).all() or not q.strikes.between(0,2).all():raise ValueError('Invalid stored count outside frozen valid range')
 if q.duplicated(K).any() or not q.own_inventory.isin([1,2]).all():raise ValueError('Invalid analytic keys/banks')
 funnel=[]
 masks=[('all_events',np.ones(len(p),bool)),('regulation',p.inning.le(9)),('ordinary_original_calls',ordinary),('ordinary_geometry_valid',ordinary&valid),('positive_inventory_historical',ordinary&valid&p.own_inventory.isin([1,2])),('exclude_known_position_ids',ordinary&valid&p.own_inventory.isin([1,2])&~p.pitcher.isin(identified_ids))]
 for label,mask in masks:funnel.append(dict(stage=label,events=int(mask.sum()),requests=int(p.loc[mask,'attempt'].sum()),games=int(p.loc[mask,'game_pk'].nunique())))
 funnel.append(dict(stage='final_known_count_keys_removed',events=len(q),requests=int(q.attempt.sum()),games=int(q.game_pk.nunique())))
 # Independent loop inventory replay; current outcome is processed after its opportunity.
 mismatches=0
 for game,z in p[p.inning.le(9)].groupby('game_pk',sort=False):
  bank={z.home_team.iloc[0]:2,z.away_team.iloc[0]:2}
  for r in z.itertuples():
   if r.bat_bank!=bank[r.batting_team] or r.field_bank!=bank[r.fielding_team]:mismatches+=1
   if pd.notna(r.is_overturned) and r.is_overturned==0:bank[r.challenge_team]-=1
 if mismatches:raise ValueError('Independent loop inventory mismatch')
 info=dict(raw_events=len(p),raw_games=int(p.game_pk.nunique()),raw_reviews=len(reviews),regulation_reviews=len(regreviews),historical_n=len(old),final_n=len(q),final_requests=int(q.attempt.sum()),known_position_rows_excluded=int(old.pitcher.isin(identified_ids).sum()),known_count_rows_excluded=int((~cleanmask&~old.pitcher.isin(identified_ids)).sum()),missing_geometry_called=int((p.inning.le(9)&p.description.isin(CALLED)&p.human_call.isin(['S','B'])&~valid).sum()),independent_inventory_mismatches=mismatches,duplicate_keys=0)
 return q,old,pd.DataFrame(funnel),info
