"""Reuse permitted caches, query only whitelisted additional physical fields."""
import sqlite3
from common import *
from abs_inventory import reconstruct
from trajectory_features import abs_geometry

def main():
    OUT.mkdir(exist_ok=True)
    if not (OUT/'preservation_before.json').exists(): dump('preservation_before',snapshot())
    preserve()
    p=pd.read_pickle(ROOT/'results/pitcher_location_abs/permitted_pitch_events.pkl.gz')
    split,yes,no=auth(p)
    t=pd.read_pickle(ROOT/'analysis/.trajectory_cache/prepared.pkl.gz');auth(t)
    db=ROOT/'Data/MLB.sqlite';st=db.stat()
    source=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text())
    assert (st.st_size,st.st_mtime_ns)==(source['source_size'],source['source_mtime_ns'])
    ids=sorted(yes)
    fields=KEY+['release_extension','arm_angle','n_thruorder_pitcher']
    ledger=[]
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
        con.execute('PRAGMA query_only=ON')
        def query(table,cols):
            sql='SELECT '+','.join(cols)+' FROM '+table+" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
            q=pd.read_sql_query(sql,con,params=ids);auth(q)
            ledger.append(dict(sql=sql,game_ids=ids,rows=len(q)))
            return q
        extra=query('pitches',fields)
        reviews=query('abs_challenges',['*'])
    # Independently replay losses using raw reviews rather than trusting cached state.
    for side in ['home','away']:
        loss=reviews[reviews.is_overturned.eq(0)&reviews.inning.le(9)].copy() if 'inning' in reviews else reviews[reviews.is_overturned.eq(0)].merge(p[KEY+['inning']],on=KEY,validate='one_to_one').query('inning<=9')
        loss=loss.merge(p[KEY+[side+'_team']],on=KEY,validate='one_to_one')
        loss=loss[loss.challenge_team.eq(loss[side+'_team'])]
        marker=p[KEY+[side+'_team','inning']].merge(loss[KEY].assign(loss=1),on=KEY,how='left',validate='one_to_one')
        fail=marker.loss.fillna(0)
        expected=2-fail.groupby(marker.game_pk).cumsum()+fail
        assert expected[p.inning.le(9)].eq(p.loc[p.inning.le(9),side+'_challenges_before']).all()
    # All delivered raw slots remain available for event exclusion/window logic.
    cols=KEY+['release_spin_rate','pfx_x','pfx_z','release_pos_x','release_pos_y','release_pos_z','haa_deg','vaa_deg','motion_valid']
    p=p.merge(t[cols],on=KEY,how='left',validate='one_to_one').merge(extra,on=KEY,how='left',validate='one_to_one')
    p['game_half']=p.game_pk.astype(str)+':'+p.half
    p['pitcher_game_type']=p.pitcher_game.astype(str)+':'+p.pitch_type.fillna('Missing')
    p['matchup']=p.pitcher.astype(str)+':'+p.batter.astype(str)
    p['count_stand']=p['count']+':'+p.stand.fillna('Missing')
    p['pa_pitch']=p.pitch_number.clip(upper=12)
    hand=np.where(p.p_throws.eq('R'),-1.,1.)
    p['arm_side_move']=p.pfx_x*12*hand
    p['vertical_move']=p.pfx_z*12
    p['release_arm_side']=p.release_pos_x*12*hand
    p['release_height']=p.release_pos_z*12
    p['extension_inches']=p.release_extension*12
    p['haa_arm_side']=p.haa_deg*hand
    p['speed']=p.release_speed
    p['spin']=p.release_spin_rate
    # Coherent family partition and common exact-type indicators, predeclared.
    for label in ['Fastball','Breaking','Offspeed','Other']:
        p[label.lower()]=p.family.eq(label).astype(float)
    for label in ['FF','SI','FC','SL','ST','CU','CH']:
        p['type_'+label]=p.pitch_type.eq(label).astype(float)
    p['review_anchor']=p.is_overturned.notna()
    near=p.review_anchor.copy()
    delivered=p[p.delivered]
    delivered_near=delivered.review_anchor.copy()
    for lag in [1,2,3]:delivered_near|=delivered.groupby('game_pk').review_anchor.shift(lag,fill_value=False)
    near.loc[delivered.index]=delivered_near
    p['review_or_next3']=near
    # Appearance-average speed below 75mph is a transparent proxy, not a verified position flag.
    p['possible_position_pitching']=p.groupby('pitcher_game').release_speed.transform('median').lt(75)
    p['first_pitch']=p.pitch_number.eq(1).astype(float)
    p.to_pickle(OUT/'authorized_events.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
    f=p[p.eligible].copy().reset_index(drop=True)
    g=abs_geometry(f.plate_x,f.plate_z,f.sz_bot,f.sz_top)
    f['distance']=g.distance_inches.to_numpy()
    for w in [1,2,3]:
        f[f'outside{w}']=((f.distance>0)&(f.distance<=w)).astype(float)
        f[f'edge{w}']=f.distance.abs().le(w).astype(float)
    f['in_zone']=f.distance.le(0).astype(float)
    f['heart']=f.distance.lt(-3).astype(float)
    f['far_outside']=f.distance.gt(6).astype(float)
    f['x_batter_in']=f.plate_x*12*np.where(f.stand.eq('R'),1.,-1.)
    f['abs_x_inches']=f.plate_x.abs()*12
    f['z_center_inches']=(f.plate_z-(f.sz_top+f.sz_bot)/2)*12
    f['low']=f.plate_z.lt(f.sz_bot).astype(float)
    f['high']=f.plate_z.gt(f.sz_top).astype(float)
    f.to_pickle(OUT/'analysis_sample.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
    save('sample_counts',f.groupby(['split','bat_inventory','def_inventory']).agg(pitches=('game_pk','size'),games=('game_pk','nunique'),pitchers=('pitcher','nunique')).reset_index())
    miss=[]
    for state,q in p[p.inning.le(9)&p.delivered].groupby(['split','bat_inventory','def_inventory']):
        for c in ['plate_x','plate_z','speed','spin','pfx_x','pfx_z','release_extension','arm_angle','pitch_type']:
            miss.append(dict(split=state[0],bat_inventory=state[1],def_inventory=state[2],variable=c,n=len(q),missing=int(q[c].isna().sum())))
    save('missingness',pd.DataFrame(miss));save('authorized_games',split[split.game_pk.isin(yes)])
    dump('query_ledger',ledger)
    dump('source_manifest',dict(database_size=st.st_size,database_mtime_ns=st.st_mtime_ns,split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),protocol_sha256=sha(HERE/'protocol.json'),permitted_games=1942,protected_excluded=483,protected_outcomes_accessed=False,raw_rows=len(p),analysis_rows=len(f),cache_sha256=sha(OUT/'analysis_sample.pkl.gz'),inventory_independent_replay=True,inputs={str(x.relative_to(ROOT)):sha(x) for x in [ROOT/'results/pitcher_location_abs/permitted_pitch_events.pkl.gz',ROOT/'analysis/.trajectory_cache/prepared.pkl.gz']}))
    assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
    preserve();print(f.groupby('split').size(),flush=True)
if __name__=='__main__':main()
