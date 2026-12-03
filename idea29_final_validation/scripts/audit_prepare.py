from common import *
o=pd.read_pickle(ROOT/'finalist_validation/logs/authorized_opportunities.pkl.gz');auth(o)
p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
old=pd.read_pickle(ROOT/'finalist_validation/logs/project29_analysis_rows.pkl.gz');auth(old)
assert not p.duplicated(KEY).any() and not o.duplicated(KEY).any()
families={'Fastball':['FF','SI','FC'],'Breaking':['SL','ST','CU','KC','CS','SV'],'Offspeed':['CH','FS','FO','SC']}
expected=np.select([p.pitch_type.isin(v) for v in families.values()],list(families),default='Other')
family_mismatch=int(np.sum(p.family.ne(expected)));assert family_mismatch==0
save('results/family_definitions.csv',p.groupby(['pitch_type','family'],dropna=False).size().rename('rows').reset_index())

# Independent imperative replay of regulation losses, shared across batting/fielding roles.
inventory=[];bad=[]
cols=['game_pk','at_bat_number','pitch_number','home_team','away_team','inning','inning_topbot','challenge_team','is_overturned','bat_inventory','def_inventory']
for game,s in p.sort_values(KEY).groupby('game_pk',sort=False):
 home=s.home_team.iloc[0];away=s.away_team.iloc[0];banks={home:2,away:2}
 for r in s[cols].itertuples(index=False):
  if r.inning>9:continue
  bat=away if r.inning_topbot=='Top' else home;fld=home if bat==away else away
  if not (r.bat_inventory==banks[bat] and r.def_inventory==banks[fld]):bad.append(dict(game_pk=game,at_bat_number=r.at_bat_number,pitch_number=r.pitch_number,reason='cached_inventory_mismatch'))
  if pd.notna(r.is_overturned):
   if r.challenge_team not in banks or banks[r.challenge_team]<=0:bad.append(dict(game_pk=game,reason='illegal_review'))
   elif r.is_overturned==0:banks[r.challenge_team]-=1
 inventory.append(dict(game_pk=game,home_final_regulation=banks[home],away_final_regulation=banks[away]))
assert not bad,bad[:5];save('results/inventory_replay.csv',pd.DataFrame(inventory))

# Pre-pitch count timing checked against the preceding FINAL result within the same PA.
v=p.sort_values(KEY).reset_index(drop=True);prev=v.groupby(['game_pk','at_bat_number'])[['pitch_number','balls','strikes','description','final_call','is_overturned']].shift()
des=prev.description;called=prev.is_overturned.notna()|des.isin(['ball','blocked_ball','called_strike'])
isball=(called&prev.final_call.eq('B'))|des.isin(['automatic_ball','pitchout','intent_ball'])
isstrike=(called&prev.final_call.eq('S'))|des.isin(['swinging_strike','swinging_strike_blocked','foul_tip','missed_bunt','bunt_foul_tip','foul_bunt','automatic_strike'])
isfoul=~called&des.isin(['foul','foul_pitchout'])
why=np.select([called&prev.final_call.eq('B'),called&prev.final_call.eq('S'),isball,isstrike,isfoul],['final_called_ball','final_called_strike','other_ball','strike','foul'],default='unchecked')
eb=prev.balls+isball.astype(float);es=np.where(isfoul,np.minimum(prev.strikes+1,2),prev.strikes+isstrike.astype(float));checked=prev.pitch_number.notna()&(why!='unchecked')
matched=eb.eq(v.balls)&np.equal(es,v.strikes)
cc=pd.DataFrame(dict(previous_review=prev.is_overturned.notna(),reason=why,matched=matched))[checked]
count_checks=len(cc);badcount=checked&~matched
cb=v.loc[badcount,KEY+['description','balls','strikes']].copy();cb['prior_pitch']=prev.loc[badcount,'pitch_number'];cb['prior_description']=des[badcount];cb['prior_final_call']=prev.loc[badcount,'final_call'];cb['expected_balls']=eb[badcount];cb['expected_strikes']=np.asarray(es)[badcount]
count_bad=cb.to_dict('records')
save('results/count_replay_summary.csv',cc.groupby(['previous_review','reason']).agg(checked=('matched','size'),matched=('matched','sum')).reset_index())
save('results/count_replay_discrepancies.csv',cb)

d=p[p.delivered.eq(1)].sort_values(['game_pk','order']).copy();g=d.groupby(['game_pk','at_bat_number'],sort=False)
for c,new in [('family','prev_family'),('pitch_number','prev_pitch_number'),('release_speed','prev_speed'),('arm_side_move','prev_arm_move'),('vertical_move','prev_vert_move'),('order','prev_order'),('pitcher','prev_pitcher'),('batter','prev_batter')]:d[new]=g[c].shift()
base=o[o.own_inventory.isin([1,2])].copy()
base=base.drop(columns=[c for c in ['prev_family','prev_pitch_number','prev_speed','prev_arm_move','prev_vert_move','prev_order','prev_pitcher','prev_batter','family_switch'] if c in base])
q=base.merge(d[KEY+['prev_family','prev_pitch_number','prev_speed','prev_arm_move','prev_vert_move','prev_order','prev_pitcher','prev_batter']],on=KEY,how='left',validate='one_to_one')
flow=[]
def stage(name,mask):
 global q
 q=q[mask].copy()
 for (split,role),s in q.groupby(['split','role']):flow.append(dict(stage=name,split=split,role=role,n=len(s),requests=int(s.attempt.sum()),games=s.game_pk.nunique()))
stage('Positive inventory ordinary geometry opportunities',np.ones(len(q),bool))
stage('Has previous delivered pitch in same PA',q.prev_order.notna())
stage('Immediate prior has same pitcher and batter',q.pitcher.eq(q.prev_pitcher)&q.batter.eq(q.prev_batter))
stage('Three known families and strict order',q.family.isin(families)&q.prev_family.isin(families)&q.order.gt(q.prev_order)&q.pitch_number.gt(q.prev_pitch_number))
q['family_switch']=q.family.ne(q.prev_family).astype(float)
q['late_close']=(q.inning.ge(7)&q.own_score.abs().le(2)).astype(float)
# Count-replay problems, if any, are disclosed and quarantined from later modeling.
if count_bad:
 badkeys=pd.DataFrame(count_bad)[KEY]
 q=q.merge(badkeys.drop_duplicates().assign(count_timing_bad=True),on=KEY,how='left',validate='one_to_one');q=q[~q.count_timing_bad.eq(True)].copy()
 stage('Quarantine unverifiable count timing',np.ones(len(q),bool))
save('results/sample_flow.csv',pd.DataFrame(flow))
ex=q[q.split.eq('exploration')];oldkeys=set(map(tuple,old[KEY].to_numpy()));newkeys=set(map(tuple,ex[KEY].to_numpy()))
delta=dict(old_exploration=len(old),new_exploration=len(ex),old_only=len(oldkeys-newkeys),new_only=len(newkeys-oldkeys))
q['forecast_sample']=np.where(pd.to_datetime(q.game_date).lt('2026-07-01'),'fit',np.where(q.split.eq('exploration'),'evaluate','exclude_late_training'))
save('results/forecast_sample_counts.csv',q.groupby(['forecast_sample','role']).agg(n=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique'),date_min=('game_date','min'),date_max=('game_date','max'),switch_rate=('family_switch','mean')).reset_index())
assert q.inning.le(9).all() and q.balls.between(0,3).all() and q.strikes.between(0,2).all()
assert q.own_inventory.isin([1,2]).all();assert q.attempt.isin([0,1]).all()
q.to_pickle(OUT/'logs/analysis_rows.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
dump('logs/audit.json',dict(raw_rows=len(p),raw_games=p.game_pk.nunique(),opportunity_rows=len(o),family_mismatches=family_mismatch,family_source='analysis/pitcher_location/prepare.py mapping used by existing29;FA explicitly Other,not silently combined with broader mapping in another older study',unique_keys=True,review_rows=int(p.is_overturned.notna().sum()),inventory_discrepancies=len(bad),count_checks=count_checks,count_discrepancies=len(count_bad),cohort_change=delta,eligible_proxy_not_fully_verified='Technical outages and all position-player/legal eligibility exclusions cannot be authenticated from these caches; do not call this exact official legal population.',count_timing='Current count validated against preceding final outcome where replayable; terminal PA rows need no later count; source documented pre-pitch counts; individual catcher initiator not assumed from receiver',prior_files_preserved=preserve(),protected_outcomes_accessed=False))
print(json.dumps(delta));print('Count discrepancies',len(count_bad),'of',count_checks);print(q.groupby(['forecast_sample','role']).agg(n=('attempt','size'),requests=('attempt','sum')).to_string())
