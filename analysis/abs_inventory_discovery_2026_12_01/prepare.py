from common import *
SWINGS={'swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play','foul_bunt','missed_bunt','bunt_foul_tip','swinging_pitchout','foul_pitchout'}
WHIFF={'swinging_strike','swinging_strike_blocked','missed_bunt'}
def main():
    OUT.mkdir(exist_ok=True)
    if not (OUT/'preservation_before.json').exists():dump('preservation_before',snapshot())
    preserve()
    a=ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz'
    b=ROOT/'results/four_new_candidates_2026_11_29/authorized_2026.pkl.gz'
    p=pd.read_pickle(a);z=pd.read_pickle(b);auth(p);auth(z)
    check=p[KEY+['bat_inventory','def_inventory','human_call','split']].merge(z[KEY+['bat_inventory','def_inventory','human_call','split']],on=KEY,suffixes=('_a','_b'),validate='one_to_one')
    for c in ['bat_inventory','def_inventory','human_call','split']:
        assert (check[c+'_a'].eq(check[c+'_b'])|(check[c+'_a'].isna()&check[c+'_b'].isna())).all()
    extra=['events','post_bat_score','launch_speed','launch_angle','bb_type','possible_position_pitcher','ordinary']
    p=p.merge(z[KEY+extra],on=KEY,validate='one_to_one')
    geo=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/analysis_sample.pkl.gz');auth(geo)
    fields=['distance','in_zone','edge2','outside2','z_norm']
    if 'z_norm' not in geo:geo['z_norm']=(geo.plate_z-geo.sz_bot)/(geo.sz_top-geo.sz_bot)
    p=p.merge(geo[KEY+fields],on=KEY,how='left',validate='one_to_one')
    p['sector']=np.select([p.plate_x.lt(-17/24),p.plate_x.gt(17/24),p.plate_z.lt(p.sz_bot),p.plate_z.gt(p.sz_top)],['left','right','bottom','top'],default='inside')
    p['swing']=p.description.isin(SWINGS).astype(float)
    p['whiff']=p.description.isin(WHIFF).astype(float)
    p['contact']=(p.swing.eq(1)&p.whiff.eq(0)).astype(float)
    p['foul']=p.description.isin(['foul','foul_tip','foul_bunt','bunt_foul_tip']).astype(float)
    p['in_play']=p.description.eq('hit_into_play').astype(float)
    p['hbp']=p.description.eq('hit_by_pitch').astype(float)
    p['initial_strike']=p.human_call.eq('S').astype(float)
    p['wrong_initial']=np.where(p.human_call.eq('S'),p.distance.gt(0),p.distance.lt(0)).astype(float)
    p['final_call']=p.final_call.where(p.final_call.notna(),p.human_call)
    p['wrong_final']=np.where(p.final_call.eq('S'),p.distance.gt(0),p.distance.lt(0)).astype(float)
    p['unreviewed_wrong']=(p.wrong_initial.eq(1)&~p.review_anchor).astype(float)
    p['hard_hit']=p.launch_speed.ge(95).astype(float).where(p.launch_speed.notna())
    for label in ['ground_ball','fly_ball','line_drive','popup']:p[label]=p.bb_type.eq(label).astype(float)
    p['team']=p.batting_team;p['actor']=p.batter
    p.to_pickle(OUT/'authorized_pitches.pkl.gz',compression={'method':'gzip','compresslevel':1,'mtime':0})
    opps=[]
    for role,call,bank,other in [('Batter','S','bat_inventory','def_inventory'),('Defense','B','def_inventory','bat_inventory')]:
        s=p[p.ordinary&p.geometry_valid&p.human_call.eq(call)].copy()
        s['role']=role;s['own_inventory']=s[bank];s['other_inventory']=s[other]
        s['team']=s.batting_team if role=='Batter' else s.fielding_team
        s['actor']=s.batter if role=='Batter' else s.catcher
        s['other_actor']=s.pitcher if role=='Batter' else s.batter
        s['actor_game']=s.actor.astype(str)+':'+s.game_pk.astype(str)
        s['margin']=s.distance if role=='Batter' else -s.distance
        s['wrong']=s.margin.gt(0).astype(float)
        s['attempt']=(s.challenging_player_type.eq('batter') if role=='Batter' else s.challenging_player_type.isin(['catcher','pitcher'])).astype(float)
        s['won_request']=(s.attempt.eq(1)&s.is_overturned.eq(1)).astype(float)
        s['lost_request']=(s.attempt.eq(1)&s.is_overturned.eq(0)).astype(float)
        s['wrong_unchallenged']=(s.wrong.eq(1)&s.attempt.eq(0)).astype(float)
        s['correct_challenged']=(s.wrong.eq(0)&s.attempt.eq(1)).astype(float)
        s['success']=s.is_overturned.where(s.attempt.eq(1))
        s['request_abs_margin']=s.margin.abs().where(s.attempt.eq(1))
        s['request_wrong']=s.wrong.where(s.attempt.eq(1))
        opps.append(s)
    o=pd.concat(opps,ignore_index=True);auth(o)
    o.to_pickle(OUT/'opportunities.pkl.gz',compression={'method':'gzip','compresslevel':1,'mtime':0})
    rows=[]
    for (sp,role,state),s in o.groupby(['split','role','own_inventory']):
        rows.append(dict(split=sp,role=role,inventory=state,n=len(s),games=s.game_pk.nunique(),attempts=int(s.attempt.sum()),attempt_rate=s.attempt.mean(),wrong_calls=int(s.wrong.sum()),wrong_challenged_rate=s.loc[s.wrong.eq(1),'attempt'].mean(),correct_challenged_rate=s.loc[s.wrong.eq(0),'attempt'].mean(),request_success=s.loc[s.attempt.eq(1),'success'].mean(),mean_inning=s.inning.mean(),wrong_share=s.wrong.mean()))
    save('raw_challenge_rates',pd.DataFrame(rows))
    save('inventory_by_inning',o.groupby(['split','role','inning','own_inventory']).agg(n=('game_pk','size'),attempts=('attempt','sum'),request_rate=('attempt','mean')).reset_index())
    # Every PA is assigned the inventory observed at its first raw event; never use end-of-PA inventory as exposure.
    pa=[]
    for (game,ab),s in p.groupby(['game_pk','at_bat_number'],sort=False):
        first=s.iloc[0];last=s.iloc[-1]
        if first.inning>9 or first.possible_position_pitcher or pd.isna(last.events) or last.events in ['truncated_pa','intent_walk']:continue
        r=first.to_dict();event=last.events
        r['pa_strikeout']=float(event in ['strikeout','strikeout_double_play'])
        r['pa_walk']=float(event=='walk');r['pa_hit']=float(event in ['single','double','triple','home_run'])
        r['pa_xbh']=float(event in ['double','triple','home_run']);r['pa_hr']=float(event=='home_run')
        r['pa_hbp']=float(event=='hit_by_pitch')
        r['pa_reach']=float(event in ['single','double','triple','home_run','walk','hit_by_pitch','field_error','catcher_interf'])
        r['pa_delivered']=float(s.delivered.sum());r['pa_runs']=float(last.post_bat_score-first.bat_score)
        r['pa_full_count']=float((s.balls.eq(3)&s.strikes.eq(2)).any())
        pa.append(r)
    pa=pd.DataFrame(pa);auth(pa)
    pa.to_pickle(OUT/'plate_appearances.pkl.gz',compression={'method':'gzip','compresslevel':1,'mtime':0})
    dump('source_manifest',dict(inputs={str(x.relative_to(ROOT)):sha(x) for x in [a,b,ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/analysis_sample.pkl.gz']},split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),protocol_sha256=sha(HERE/'protocol.json'),authorized_games=1942,protected_excluded=483,protected_outcomes_accessed=False,raw_rows=len(p),opportunities=len(o),plate_appearances=len(pa),cache_sha256={x.name:sha(x) for x in OUT.glob('*.pkl.gz')}))
    preserve();print(pd.DataFrame(rows).query("split=='exploration'").to_string(index=False),flush=True)
if __name__=='__main__':main()
