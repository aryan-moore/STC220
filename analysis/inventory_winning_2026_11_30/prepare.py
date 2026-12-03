"""Authorized cache reuse, explicit score supplement and landmark audit."""
import sqlite3,json
import numpy as np
import pandas as pd
from common import *

def endings(f,score):
 z=f.sort_values(KEY).groupby('game_pk',sort=False).tail(1).merge(score,on=KEY,validate='one_to_one')
 z['winner_home']=z.post_home_score.gt(z.post_away_score).astype(int)
 z['last_wp_endpoint']=z.home_win_exp+z.delta_home_win_exp
 # Ordinary final out events. A double/triple play can end an inning from fewer
 # than two pre-play outs. Triple plays always retire the side.
 one={'field_out','strikeout','force_out','sac_fly','sac_bunt','fielders_choice_out','caught_stealing_2b','caught_stealing_3b','caught_stealing_home','pickoff_1b','pickoff_2b','pickoff_3b','pickoff_caught_stealing_2b','pickoff_caught_stealing_3b','pickoff_caught_stealing_home','other_out','runner_double_play'}
 two={'double_play','grounded_into_double_play','strikeout_double_play','sac_fly_double_play','sac_bunt_double_play'}
 outs=(z.events.isin(one)&z.outs_when_up.eq(2))|(z.events.isin(two)&z.outs_when_up.ge(1))|z.events.eq('triple_play')
 z['terminal_by_baseball']=z.inning.ge(9)&(((z.inning_topbot.eq('Bot'))&z.winner_home.eq(1))|((z.inning_topbot.eq('Top'))&z.winner_home.eq(1)&outs)|((z.inning_topbot.eq('Bot'))&z.winner_home.eq(0)&outs))
 z['endpoint_agrees']=np.isclose(z.last_wp_endpoint,z.winner_home,atol=.00001)
 z['score_valid']=z[['post_home_score','post_away_score']].notna().all(axis=1)&z.post_home_score.ne(z.post_away_score)
 z['complete']=z.score_valid&(z.terminal_by_baseball|z.endpoint_agrees)
 return z

def main():
 OUT.mkdir(exist_ok=True);dump('preservation_before.json',snapshot());split,yes,no=split_sets()
 old=ROOT/'results/four_new_candidates_2026_11_29';manifest=json.loads((old/'source_manifest.json').read_text());cache=old/'authorized_2026.pkl.gz'
 assert sha(cache)==manifest['cache_sha256'] and manifest['protected_records_accessed'] is False
 p=pd.read_pickle(cache);auth(p);assert len(p)==573061 and not p.duplicated(KEY).any()
 h=pd.read_pickle(old/'historical_2025.pkl.gz');assert h.year.eq(2025).all() and not set(h.game_pk)&no
 fields=KEY+['home_score','away_score','post_home_score','post_away_score','home_win_exp','delta_home_win_exp']
 db=ROOT/'Data/MLB.sqlite';st=db.stat();ledger=[]
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
  c.execute('PRAGMA query_only=ON')
  schemas={t:c.execute('PRAGMA table_info('+t+')').fetchall() for t in ['pitches','games','abs_games','abs_challenges']};dump('actual_schema.json',schemas)
  ids=sorted(yes);sql="SELECT "+','.join(fields)+" FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
  score=pd.read_sql_query(sql,c,params=ids);auth(score);assert not score.duplicated(KEY).any();ledger.append(dict(sql=sql,params=ids,rows=len(score)))
  keys=h.sort_values(KEY).groupby('game_pk',sort=False).tail(1)[KEY]
  # idx_game_pk bounds each endpoint lookup to one historical game.
  query='SELECT '+','.join(fields)+' FROM pitches WHERE year=2025 AND game_type=\'R\' AND game_pk=? AND at_bat_number=? AND pitch_number=?'
  histrows=[]
  for k in keys.itertuples(index=False,name=None):
   assert k[0] not in no
   r=c.execute(query,tuple(int(x) for x in k)).fetchall();assert len(r)==1;histrows+=r
  hs=pd.DataFrame(histrows,columns=fields);assert not set(hs.game_pk)&no;ledger.append(dict(sql=query,params=keys.astype(int).values.tolist(),rows=len(hs)))
  q="SELECT * FROM abs_games WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
  games=pd.read_sql_query(q,c,params=ids);auth(games);ledger.append(dict(sql=q,params=ids,rows=len(games)))
  q="SELECT * FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
  challenges=pd.read_sql_query(q,c,params=ids);auth(challenges);ledger.append(dict(sql=q,params=ids,rows=len(challenges)))
 assert len(score)==len(p) and set(map(tuple,score[KEY].values))==set(map(tuple,p[KEY].values))
 # Recover inventory independently from official authorized logs, not stored
 # final descriptions. Cached columns are not accepted as a reconstruction.
 rawcols=KEY+['description','inning','inning_topbot','batter','pitcher','fielder_2','home_team','away_team']
 rec,issues,_=reconstruct(p[rawcols],challenges);assert issues.empty
 check=rec[KEY+['human_call','home_challenges_before','away_challenges_before']].merge(p[KEY+['human_call','home_challenges_before','away_challenges_before']],on=KEY,suffixes=('_new','_cache'),validate='one_to_one')
 for v in ['human_call','home_challenges_before','away_challenges_before']:
  assert (check[v+'_new'].eq(check[v+'_cache'])|(check[v+'_new'].isna()&check[v+'_cache'].isna())).all()
 totals=challenges.groupby('game_pk').agg(n=('is_overturned','size'),overturns=('is_overturned','sum')).reindex(ids,fill_value=0)
 gm=games.set_index('game_pk').reindex(ids);assert gm.has_abs.eq(1).all() and gm.n_challenges.eq(totals.n).all() and gm.n_overturned.eq(totals.overturns).all()
 end=endings(p,score);he=endings(h,hs)
 save('game_endings_audit',end[KEY+['game_date','home_team','away_team','split','inning','inning_topbot','outs_when_up','events','post_home_score','post_away_score','winner_home','last_wp_endpoint','terminal_by_baseball','endpoint_agrees','score_valid','complete']])
 save('historical_2025_endings_audit',he[KEY+['game_date','home_team','away_team','inning','inning_topbot','events','post_home_score','post_away_score','winner_home','terminal_by_baseball','endpoint_agrees','complete']])
 valid_prior=he[he.complete];assert valid_prior.game_pk.nunique()>2400
 histteam=pd.concat([valid_prior[['home_team','winner_home']].rename(columns={'home_team':'team','winner_home':'win'}),valid_prior[['away_team','winner_home']].assign(winner_home=lambda x:1-x.winner_home).rename(columns={'away_team':'team','winner_home':'win'})])
 prior=histteam.groupby('team').win.agg(['sum','size']).reset_index().rename(columns={'sum':'wins','size':'games'});prior['prior_win_fraction']=(prior.wins+5)/(prior.games+10);save('prior_2025_team_strength',prior)
 prior_map=prior.set_index('team').prior_win_fraction
 p=p.merge(score,on=KEY,validate='one_to_one').sort_values(KEY).reset_index(drop=True)
 p['delivered']=~p.description.isin(AUTOMATIC)
 p['home_batting']=p.inning_topbot.eq('Bot')
 # Opportunity stream independent of availability: original strikes against
 # your hitters, original balls while your team fields.
 # Prediction features cannot use the cached ordinary-pitching flag: its
 # conservative position-player proxy looks across the whole game. Count all
 # already-observed ordinary calls here, without any future roster information.
 preknown_call=p.description.isin(CALLED)&p.human_call.isin(['B','S'])&p.inning.between(1,9)&p.pitch_type.ne('PO')
 p['home_adverse_opportunity']=preknown_call&((p.home_batting&p.human_call.eq('S'))|(~p.home_batting&p.human_call.eq('B')))
 p['away_adverse_opportunity']=preknown_call&((~p.home_batting&p.human_call.eq('S'))|(p.home_batting&p.human_call.eq('B')))
 for side in ['home','away']:
  val=p.delivered&(p.home_batting if side=='home' else ~p.home_batting)
  p[side+'_delivered_before']=val.groupby(p.game_pk).cumsum()-val.astype(int)
  val=p[side+'_adverse_opportunity'].astype(int);p[side+'_opps_before']=val.groupby(p.game_pk).cumsum()-val
 # Onsets are after the unsuccessful review. Their keys must strictly precede
 # each landmark before elapsed-time features can be populated.
 failed=challenges[challenges.is_overturned.eq(0)].merge(p[KEY+['inning','home_team','away_team','home_challenges_before','away_challenges_before']],on=KEY,validate='one_to_one')
 failed['bank_before']=failed.home_challenges_before.where(failed.challenge_team.eq(failed.home_team),failed.away_challenges_before)
 onset=failed[failed.bank_before.eq(1)&failed.inning.le(9)].copy();assert not onset.duplicated(['game_pk','challenge_team']).any()
 onset=onset.rename(columns={'challenge_team':'team','inning':'first_exhaustion_inning'});save('first_exhaustion_onsets',onset[['game_pk','team','at_bat_number','pitch_number','first_exhaustion_inning','challenging_player_type']])
 landmarks=[];audit=[]
 for inning in [5,7,9]:
  x=p[p.inning.eq(inning)&p.inning_topbot.eq('Top')].groupby('game_pk',sort=False).head(1).copy()
  x=x.merge(end[['game_pk','complete','winner_home']],on='game_pk',validate='one_to_one')
  x['state_valid']=x.outs_when_up.eq(0)&x.bases.eq(0)&x.balls.eq(0)&x.strikes.eq(0)&x.home_challenges_before.isin([0,1,2])&x.away_challenges_before.isin([0,1,2])
  save(f'landmark_{inning}_excluded',x.loc[~(x.complete&x.state_valid),KEY+['home_team','away_team','complete','state_valid','balls','strikes','outs_when_up','bases']])
  for side in ['home','away']:
   z=x[x.complete&x.state_valid].copy();z['landmark']=inning;z['team']=z[side+'_team'];z['opponent']=z['away_team' if side=='home' else 'home_team'];z['home_sign']=1 if side=='home' else -1
   z['inventory']=z[side+'_challenges_before'].astype(int);z['opp_inventory']=z['away_challenges_before' if side=='home' else 'home_challenges_before'].astype(int)
   z['won']=z.winner_home if side=='home' else 1-z.winner_home
   z['margin']=(z.home_score-z.away_score)*z.home_sign
   z['prior_strength_diff']=z.team.map(prior_map)-z.opponent.map(prior_map);assert z.prior_strength_diff.notna().all()
   z['delivered_diff']=(z.home_delivered_before-z.away_delivered_before)*z.home_sign
   z['opportunity_diff']=(z.home_opps_before-z.away_opps_before)*z.home_sign
   for which in ['own','opp']:
    z=z.merge(onset[['game_pk','team','at_bat_number','pitch_number','first_exhaustion_inning']].rename(columns={'team':'team' if which=='own' else 'opponent','at_bat_number':which+'_onset_pa','pitch_number':which+'_onset_pitch','first_exhaustion_inning':which+'_onset_inning'}),on=['game_pk','team' if which=='own' else 'opponent'],how='left',validate='one_to_one')
    seen=z[which+'_onset_pa'].lt(z.at_bat_number)|(z[which+'_onset_pa'].eq(z.at_bat_number)&z[which+'_onset_pitch'].lt(z.pitch_number))
    z[which+'_observed_exhaustion_inning']=z[which+'_onset_inning'].where(seen)
    bank=z.inventory if which=='own' else z.opp_inventory
    assert seen.eq(bank.eq(0)).all()
    z[which+'_elapsed_zero']=np.where(seen,inning-z[which+'_onset_inning'],0)
   z['elapsed_zero_diff']=z.own_elapsed_zero-z.opp_elapsed_zero
   cols=KEY+['game_date','split','landmark','team','opponent','home_sign','inventory','opp_inventory','margin','won','prior_strength_diff','delivered_diff','opportunity_diff','own_observed_exhaustion_inning','opp_observed_exhaustion_inning','own_elapsed_zero','opp_elapsed_zero','elapsed_zero_diff']
   landmarks.append(z[cols]);audit.append(dict(landmark=inning,team_side=side,candidate_games=len(x),excluded_invalid_state=int((~x.state_valid).sum()),excluded_incomplete=int((~x.complete).sum()),included=len(z)))
 lm=pd.concat(landmarks,ignore_index=True);assert not lm.duplicated(['game_pk','landmark','team']).any();auth(lm)
 save('landmarks',lm);save('landmark_construction_audit',pd.DataFrame(audit))
 save('inventory_by_inning',lm.groupby(['split','landmark','inventory']).agg(team_games=('won','size'),wins=('won','sum'),win_rate=('won','mean'),games=('game_pk','nunique'),mean_margin=('margin','mean')).reset_index())
 save('joint_inventory_support',lm[lm.home_sign.eq(1)].groupby(['split','landmark','inventory','opp_inventory']).agg(games=('game_pk','size'),home_wins=('won','sum'),mean_home_margin=('margin','mean')).reset_index())
 save('exact_score_support',lm.groupby(['split','landmark','inventory','opp_inventory','home_sign','margin']).size().rename('n').reset_index())
 save('exhaustion_timing_support',lm.groupby(['split','landmark','own_observed_exhaustion_inning'],dropna=False).agg(team_games=('won','size'),wins=('won','sum'),mean_margin=('margin','mean')).reset_index())
 save('field_audit',score.isna().sum().rename('missing').reset_index().rename(columns={'index':'column'}).assign(rows=len(score)))
 p.to_pickle(OUT/'authorized_pitches.pkl.gz',compression={'method':'gzip','compresslevel':1,'mtime':0})
 dump('query_ledger.json',ledger);dump('source_manifest.json',dict(database=str(db),size=st.st_size,mtime_ns=st.st_mtime_ns,cache_source=str(cache),cache_source_sha256=sha(cache),split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),authorized_2026_games=1942,training_games=603,exploration_games=1339,protected_games_excluded=483,protected_outcomes_accessed=False,authorized_pitch_rows=len(p),official_reviews=len(challenges),complete_2026_games=int(end.complete.sum()),incomplete_2026_games=int((~end.complete).sum()),complete_2025_games=int(he.complete.sum()),future_extra_games_retained=int(end.loc[end.complete,'inning'].gt(9).sum()),landmark_rows=len(lm),protocol_sha256=sha(HERE/'protocol.json')))
 n=preserve();assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
 print(json.dumps(dict(complete_2026=int(end.complete.sum()),quarantined_2026=int((~end.complete).sum()),complete_2025=int(he.complete.sum()),landmark_rows=len(lm),prior_artifacts_preserved=n)),flush=True)

if __name__=='__main__':main()
