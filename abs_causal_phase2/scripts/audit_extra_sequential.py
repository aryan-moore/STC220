"""Counts and history/support audits only. No causal effect or IPW models."""
from common import *
p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');auth(p)
p=p.sort_values(KEY).reset_index(drop=True)
teaminnings=[];states=[];issues=[]
for gid,f in p.groupby('game_pk',sort=False):
 home=f.home_team.iloc[0];away=f.away_team.iloc[0];bank={home:2,away:2};last=None;records={}
 for r in f.itertuples():
  inning=int(r.inning)
  if inning!=last:
   for team in [home,away]:
    before=bank[team];grant=int(inning>=10 and before==0)
    bank[team]+=grant
    records[(team,inning)]=dict(game_pk=int(gid),team=team,inning=inning,bank_before_refill=before,replenished=grant,
     bank_start=bank[team],bank_end=None,delivered_pitches=0,adverse_takes=0,available_take_proxy=0,
     unavailable_takes=0,requests=0,corrections=0,batting_takes=0,defensive_takes=0,low_speed_pitcher_proxy_takes=0)
   last=inning
  st=dict(zip(KEY,[int(gid),int(r.at_bat_number),int(r.pitch_number)]));st.update(home_bank=bank[home],away_bank=bank[away])
  states.append(st)
  if inning<=9:
   if bank[home]!=r.home_challenges_before or bank[away]!=r.away_challenges_before:
    issues.append(dict(**st,reason='Regulation cache/replay disagreement'))
  for team in [home,away]:records[(team,inning)]['delivered_pitches']+=int(r.delivered)
  ordinary=bool(r.delivered and r.human_call in ['B','S'] and r.description in ['ball','blocked_ball','called_strike'])
  if ordinary:
   team=r.batting_team if r.human_call=='S' else r.fielding_team;rec=records[(team,inning)]
   rec['adverse_takes']+=1;rec['available_take_proxy']+=int(bank[team]>0);rec['unavailable_takes']+=int(bank[team]<=0)
   rec['batting_takes']+=int(r.human_call=='S');rec['defensive_takes']+=int(r.human_call=='B')
   rec['low_speed_pitcher_proxy_takes']+=int(bool(r.possible_position_pitching))
  if r.is_overturned in [0.,1.]:
   team=r.challenge_team
   if team not in bank:issues.append(dict(**st,reason='Review team absent'));continue
   if bank[team]<=0:issues.append(dict(**st,reason='Review without replayed bank'))
   rec=records[(team,inning)];rec['requests']+=1;rec['corrections']+=int(r.is_overturned)
   if r.is_overturned==0:bank[team]-=1
   if bank[team]<0:issues.append(dict(**st,reason='Negative replayed bank'))
  for team in [home,away]:records[(team,inning)]['bank_end']=bank[team]
 teaminnings.extend(records.values())
t=pd.DataFrame(teaminnings);st=pd.DataFrame(states)
save('results/replay_issues.csv',pd.DataFrame(issues))
assert not issues,issues[:5]
save('results/team_inning_inventory.csv',t)
st.to_pickle(OUT/'results/replayed_pitch_states.pkl.gz',compression={'method':'gzip','mtime':0})
extra_ids=set(t.loc[t.inning.ge(10),'game_pk'])
index=t[t.inning.eq(9)&t.game_pk.isin(extra_ids)][['game_pk','team','bank_end']].rename(columns={'bank_end':'end9_inventory'})
index['receives_at10']=index.end9_inventory.eq(0)
index=index.merge(t[t.inning.eq(10)].drop(columns=['bank_before_refill']).rename(columns={'bank_start':'start10_inventory'}),on=['game_pk','team'],validate='one_to_one')
assert len(index)==2*len(extra_ids) and index.receives_at10.eq(index.replenished.eq(1)).all()
save('results/extra_entry_team_games.csv',index)
profile=t.merge(index[['game_pk','team','end9_inventory']],on=['game_pk','team'],validate='many_to_one')
profile['window']=np.where(profile.inning.ge(11),'11+',profile.inning.astype(str))
profile=profile[profile.inning.ge(8)]
summ=profile.groupby(['end9_inventory','window']).agg(team_innings=('team','size'),games=('game_pk','nunique'),
 replenishments=('replenished','sum'),adverse_takes=('adverse_takes','sum'),available_take_proxy=('available_take_proxy','sum'),unavailable_takes=('unavailable_takes','sum'),requests=('requests','sum'),corrections=('corrections','sum'),zero_adverse_team_innings=('adverse_takes',lambda z:int(z.eq(0).sum()))).reset_index()
save('results/extra_windows_by_end9_inventory.csv',summ)
availability=[]
for bank,f in index.groupby('end9_inventory'):
 for threshold in [0,1,5,10]:
  v=f if threshold==0 else f[f.available_take_proxy.ge(threshold)]
  availability.append(dict(end9_inventory=int(bank),available_take_threshold=threshold,team_games=len(v),games=v.game_pk.nunique(),requests=int(v.requests.sum()),corrections=int(v.corrections.sum())))
save('results/extra_availability_thresholds.csv',pd.DataFrame(availability))
save('results/extra_refill_all_innings.csv',t[t.inning.ge(10)].groupby('inning').agg(games=('game_pk','nunique'),team_innings=('team','size'),replenishments=('replenished','sum'),adverse_takes=('adverse_takes','sum'),available_take_proxy=('available_take_proxy','sum'),requests=('requests','sum'),corrections=('corrections','sum')).reset_index())
receivers=index[index.receives_at10]
dump('results/extra_summary.json',dict(authorized_games=p.game_pk.nunique(),extra_games=len(extra_ids),entering10_team_games=len(index),end9_inventory_counts=index.end9_inventory.value_counts().sort_index().to_dict(),
 recipients_team_games=len(receivers),recipient_games=receivers.game_pk.nunique(),recipient_tenth_adverse_takes=int(receivers.adverse_takes.sum()),recipient_tenth_available_proxy=int(receivers.available_take_proxy.sum()),recipient_tenth_requests=int(receivers.requests.sum()),recipient_tenth_corrections=int(receivers.corrections.sum()),
 recipient_zero_tenth_adverse=int(receivers.adverse_takes.eq(0).sum()),recipient_zero_tenth_available=int(receivers.available_take_proxy.eq(0).sum()),
 all_extra_replenishments=int(t.loc[t.inning.ge(10),'replenished'].sum()),low_speed_pitcher_proxy_extra_takes=int(t.loc[t.inning.ge(10),'low_speed_pitcher_proxy_takes'].sum()),
 replay_issues=0,legal_opportunities_exact=False,causal_models_fit=0,decision='NO-GO for causal strategic response/per-legal-opportunity effects; deterministic known-zero access accounting assessed separately.'))

# One opportunity per original adverse called pitch, independent of bank.
o=p[p.delivered&p.human_call.isin(['B','S'])&p.description.isin(['ball','blocked_ball','called_strike'])&p.inning.le(9)].copy()
o=o.merge(st,on=KEY,validate='one_to_one');o['team']=np.where(o.human_call.eq('S'),o.batting_team,o.fielding_team)
o['inventory']=np.where(o.team.eq(o.home_team),o.home_bank,o.away_bank)
o['role']=np.where(o.human_call.eq('S'),'Batter','Defense');o['request']=o.is_overturned.notna().astype(int);o['correction']=o.is_overturned.eq(1).astype(int);o['lost']=o.is_overturned.eq(0).astype(int)
o['prior_own_failures']=o.groupby(['game_pk','team']).lost.cumsum()-o.lost
assert np.array_equal(o.inventory,2-o.prior_own_failures)
save('results/sequential_history_determinism.csv',o.groupby(['prior_own_failures','inventory']).agg(opportunities=('team','size'),requests=('request','sum')).reset_index())
save('results/sequential_observation_counts.csv',o.groupby(['split','role','inventory']).agg(adverse_takes=('team','size'),requests=('request','sum'),observed_overturns=('correction','sum'),official_review_outcome_missing=('is_overturned',lambda z:int(z.isna().sum())),geometry_missing=('geometry_valid',lambda z:int((~z).sum()))).reset_index())
a=o[o.inventory.gt(0)].copy();a['phase']=((a.inning-1)//3).astype(int);a['own_score_sign']=np.sign((a.bat_score-a.fld_score)*np.where(a.role.eq('Batter'),1,-1))
cells=a.groupby(['role','balls','strikes','phase','inventory','own_score_sign']).agg(n=('team','size'),requests=('request','sum'),corrections=('correction','sum')).reset_index();cells['empirical_request_rate']=cells.requests/cells.n
save('results/sequential_context_support.csv',cells)
dump('results/sequential_summary.json',dict(regulation_adverse_takes=len(o),available_take_proxy=len(a),available_requests=int(a.request.sum()),available_observed_overturns=int(a.correction.sum()),
 unrequested_available_takes=int(a.request.eq(0).sum()),unknown_potential_review_outcomes=int(a.request.eq(0).sum()),
 coarse_history_cells=len(cells),zero_request_cells=int(cells.requests.eq(0).sum()),opportunities_in_zero_request_cells=int(cells.loc[cells.requests.eq(0),'n'].sum()),
 zero_pass_cells=int(cells.requests.eq(cells.n).sum()),complete_history_bank_deterministic=True,
 private_player_confidence_observed=False,important_in_game_communication_observed=False,unchallenged_official_truth_observed=False,
 causal_models_fit=0,ipw_models_fit=0,reason='Sequential exchangeability and counterfactual outcome observation unverified; no propensity model or weights fit just to illustrate sophistication.'))
print((OUT/'results/extra_summary.json').read_text());print(summ.to_string(index=False));print((OUT/'results/sequential_summary.json').read_text())
assert preserve()>0
