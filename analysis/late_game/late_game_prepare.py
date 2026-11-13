"""Independent call/inventory/geometry audit, querying only1942 permitted games."""
from pathlib import Path
import hashlib,json,sqlite3
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/late_game_abs_research'
OLD=ROOT/'results/abs_research_candidates'
KEY=['game_pk','at_bat_number','pitch_number']

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as s:
        for b in iter(lambda:s.read(1048576),b''):h.update(b)
    return h.hexdigest()
def jsave(name,obj):
    (OUT/(name+'.json')).write_text(json.dumps(obj,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')
def save(name,f):f.to_csv(OUT/(name+'.csv'),index=False)
def protect():
    originals=json.loads((OUT/'earlier_file_hashes.json').read_text())
    assert all(sha(ROOT/p)==v for p,v in originals.items())
    m=json.loads((OLD/'data_manifest.json').read_text());s=(ROOT/'Data/MLB.sqlite').stat()
    assert (s.st_size,s.st_mtime_ns)==(m['source_size'],m['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==m['split_sha256']
    return len(originals)
def allowed(f):
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    keep=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(keep)==1942 and len(reserved)==483 and not keep&reserved
    assert set(f.game_pk)<=keep and not set(f.game_pk)&reserved
    return split,keep

def geometry(f,radius=1.45,z_offset=0.):
    """Independent signed-distance-to-rectangle formulation, in inches."""
    x=f.plate_x.to_numpy()*12;z=f.plate_z.to_numpy()*12+z_offset
    lo=f.sz_bot.to_numpy()*12;hi=f.sz_top.to_numpy()*12
    qx=np.abs(x)-8.5;qz=np.abs(z-(hi+lo)/2)-(hi-lo)/2
    return np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0)-radius

def sector_labels(f,z_offset=0.):
    x=f.plate_x.to_numpy();z=f.plate_z.to_numpy()+z_offset/12
    lo=f.sz_bot.to_numpy();hi=f.sz_top.to_numpy();w=17/24
    ox=x-np.clip(x,-w,w);oz=z-np.clip(z,lo,hi)
    face=np.column_stack([x+w,w-x,z-lo,hi-z]).argmin(axis=1)
    inside=np.array(['left','right','bottom','top'])[face]
    return np.where((np.abs(ox)>1e-12)&(np.abs(oz)>1e-12),'corner',np.where(np.abs(ox)>1e-12,np.where(ox<0,'left','right'),np.where(np.abs(oz)>1e-12,np.where(oz<0,'bottom','top'),inside)))

def main():
    protect();split,keep=allowed(pd.DataFrame({'game_pk':[]}));ids=sorted(keep)
    cols=KEY+['game_date','inning','inning_topbot','home_team','away_team','batter','pitcher','fielder_2','batter_name','pitcher_name',
        'description','balls','strikes','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b','plate_x','plate_z','sz_top','sz_bot',
        'release_speed','pitch_type','stand','p_throws']+[f'fielder_{i}' for i in range(3,10)]
    ledger=[]
    with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        def query(table,fields):
            assert table in ['pitches','abs_challenges','abs_games']
            sql='SELECT '+fields+' FROM '+table+" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
            f=pd.read_sql_query(sql,c,params=ids);allowed(f)
            ledger.append(dict(table=table,sql=sql,permitted_ids=ids,rows=len(f)))
            return f
        p=query('pitches',','.join(cols));a=query('abs_challenges','*');g=query('abs_games','*')
    assert not p.duplicated(KEY).any() and not a.duplicated(KEY).any()
    assert p[KEY].notna().all().all() and a[KEY].notna().all().all()
    assert a.is_in_progress.eq(0).all() and a.is_overturned.isin([0,1]).all()
    assert a.original_call.ne(a.final_call).eq(a.is_overturned.eq(1)).all()
    assert a.original_call.eq(a.challenging_player_type.map({'batter':'S','catcher':'B','pitcher':'B'})).all()
    aa=a.groupby('game_pk').agg(n=('is_overturned','size'),k=('is_overturned','sum')).reindex(ids,fill_value=0)
    gg=g.set_index('game_pk').reindex(ids)
    assert gg.has_abs.eq(1).all() and (aa.n.to_numpy()==gg.n_challenges.to_numpy()).all() and (aa.k.to_numpy()==gg.n_overturned.to_numpy()).all()
    p=p.sort_values(KEY).reset_index(drop=True);p['order']=p.groupby('game_pk').cumcount()
    p['batting_team']=p.away_team.where(p.inning_topbot.eq('Top'),p.home_team)
    p['fielding_team']=p.home_team.where(p.inning_topbot.eq('Top'),p.away_team)
    actual=p.merge(a,on=KEY,how='inner',suffixes=('','_abs'),validate='one_to_one')
    assert len(actual)==len(a)
    assert actual.batter.eq(actual.batter_abs).all() and actual.pitcher.eq(actual.pitcher_abs).all()
    assert actual.challenging_player_id.eq(actual.batter.where(actual.challenging_player_type.eq('batter'),
        actual.pitcher.where(actual.challenging_player_type.eq('pitcher'),actual.catcher))).all()
    assert actual.challenge_team.eq(actual.batting_team.where(actual.challenging_player_type.eq('batter'),actual.fielding_team)).all()
    assert actual.description.isin(['ball','blocked_ball','called_strike']).all()
    metadata=a[KEY+['challenge_team','challenging_player_type','challenging_player_id','original_call','final_call','is_overturned','edge_distance_ft']]
    p=p.merge(metadata,on=KEY,how='left',validate='one_to_one')
    p['human_call']=p.original_call.fillna(p.description.map({'called_strike':'S','ball':'B','blocked_ball':'B'}))
    p['attempt']=p.is_overturned.notna().astype(int);p['success']=p.is_overturned.fillna(0).astype(int)
    # Search strictly earlier failed challenge positions, independently of cumsum.
    home=np.zeros(len(p),dtype=int);away=home.copy()
    for _,s in p.groupby('game_pk',sort=False):
        assert (s.inning.iloc[0],s.at_bat_number.iloc[0],s.pitch_number.iloc[0])==(1,1,1)
        fail=s[s.attempt.eq(1)&s.success.eq(0)&s.inning.le(9)]
        for team,dest in [(s.home_team.iloc[0],home),(s.away_team.iloc[0],away)]:
            losses=fail.loc[fail.challenge_team.eq(team),'order'].to_numpy()
            dest[s.index]=2-np.searchsorted(losses,s.order.to_numpy(),side='left')
    p['bat_inventory']=np.where(p.inning_topbot.eq('Top'),away,home)
    p['def_inventory']=np.where(p.inning_topbot.eq('Top'),home,away)
    p['role']=np.where(p.human_call.eq('S'),'Batter','Defense')
    p['own_inventory']=p.bat_inventory.where(p.role.eq('Batter'),p.def_inventory)
    assert p.loc[p.inning.le(9)&p.attempt.eq(1),'own_inventory'].ge(1).all()
    assert p.loc[p.inning.le(9),['bat_inventory','def_inventory']].ge(0).all().all()
    starts=p.groupby(['game_pk','fielding_team']).pitcher.first().rename('first_pitcher')
    p=p.join(starts,on=['game_pk','fielding_team']);p['starting_pitcher_proxy']=p.pitcher.eq(p.first_pitcher).astype(int)
    # In-game earlier fielding is evidence of a position switch, not complete
    # rulebook position-player status. Never use speed as a legal classifier.
    appearances=[]
    for field in [f'fielder_{i}' for i in range(2,10)]:
        appearances.append(p[['game_pk','order',field]].rename(columns={field:'person'}).dropna())
    positions=pd.concat(appearances,ignore_index=True).groupby(['game_pk','person']).order.min().rename('first_nonpitcher_fielding')
    p=p.join(positions,on=['game_pk','pitcher'])
    p['prior_fielding_pitcher_flag']=p.first_nonpitcher_fielding.lt(p.order)
    ordinary=p.description.isin(['ball','blocked_ball','called_strike'])
    f=p[p.inning.le(9)&ordinary&p.own_inventory.ge(1)].copy()
    f=f.merge(split[['game_pk','split']],on='game_pk',validate='many_to_one')
    f['actor_id']=f.batter.where(f.role.eq('Batter'),f.fielder_2).astype(int)
    f['phase']=((f.inning-1)//3).astype(int);f['late']=f.inning.ge(7).astype(int)
    f['month']=pd.to_datetime(f.game_date).dt.month.clip(lower=4)
    f['raw_score_diff']=f.bat_score-f.fld_score;f['score_diff']=f.raw_score_diff.clip(-5,5)
    f['runners']=f[['on_1b','on_2b','on_3b']].notna().sum(axis=1)
    f['pitch_family']=np.select([f.pitch_type.isin(['FF','SI','FC']),f.pitch_type.isin(['SL','ST','CU','KC','SV']),f.pitch_type.isin(['CH','FS','FO'])],['Fastball','Breaking','Offspeed'],default='Other')
    f['geometry_missing']=~(np.isfinite(f[['plate_x','plate_z','sz_top','sz_bot']]).all(axis=1)&f.sz_top.gt(f.sz_bot))
    f['distance_inches']=geometry(f);f['oriented_margin']=f.distance_inches.where(f.role.eq('Batter'),-f.distance_inches)
    f['z_norm']=(f.plate_z-f.sz_bot)/(f.sz_top-f.sz_bot)
    # Sectors independently reconstructed with nearest faces/corner distances.
    f['sector']=sector_labels(f)
    f.loc[f.geometry_missing,'sector']=None
    old=pd.read_pickle(OLD/'mlb_opportunities.pkl.gz')
    paired=f.merge(old,on=KEY,validate='one_to_one',suffixes=('_new','_old'))
    assert len(f)==len(old)==len(paired)==273270
    for field in ['human_call','role','actor_id','own_inventory','bat_inventory','def_inventory','attempt','success','geometry_missing']:
        assert paired[field+'_new'].eq(paired[field+'_old']).all(),field
    for field in ['distance_inches','oriented_margin']:
        assert np.allclose(paired[field+'_new'],paired[field+'_old'],equal_nan=True,atol=1e-12),field
    good=~paired.geometry_missing_new
    assert paired.loc[good,'sector_new'].eq(paired.loc[good,'sector_old']).all()
    challenged=f[f.attempt.eq(1)&~f.geometry_missing].copy()
    challenged['geometry_predicts_overturn']=challenged.oriented_margin.gt(0)
    agreement=[]
    for label,sub in [('all_tracked',challenged),('outside_half_inch',challenged[challenged.oriented_margin.abs().gt(.5)])]:
        for role,s in sub.groupby('role'):
            agreement.append(dict(sample=label,role=role,n=len(s),disagreements=int(s.geometry_predicts_overturn.ne(s.success).sum()),
                median_absolute_source_edge_difference_inches=float((s.distance_inches.abs()-s.edge_distance_ft.abs()*12).abs().median())))
    save('geometry_review_agreement',pd.DataFrame(agreement))
    save('geometry_review_disagreements',challenged.loc[challenged.geometry_predicts_overturn.ne(challenged.success),
        KEY+['role','human_call','distance_inches','oriented_margin','success','edge_distance_ft']])
    stages=[]
    for (sn,role),a0 in f.groupby(['split','role']):
        for stage,s0 in [('inventory_supported',a0),('tracked',a0[~a0.geometry_missing]),
            ('early_late',a0[~a0.geometry_missing&(a0.inning.le(3)|a0.inning.ge(7))]),
            ('correct_buffer',a0[~a0.geometry_missing&(a0.inning.le(3)|a0.inning.ge(7))&a0.oriented_margin.lt(-.5)]),
            ('wrong_buffer',a0[~a0.geometry_missing&(a0.inning.le(3)|a0.inning.ge(7))&a0.oriented_margin.gt(.5)])]:
            stages.append(dict(split=sn,role=role,stage=stage,opportunities=len(s0),challenges=int(s0.attempt.sum())))
    save('detailed_sample_flow',pd.DataFrame(stages))
    invalid_geometry=f.geometry_missing.sum();desc_call=actual.description.map({'called_strike':'S','ball':'B','blocked_ball':'B'})
    zone_ratio=(f.sz_top/.535-f.sz_bot/.27).abs()*12
    audit=dict(status='independent reconstruction matches earlier sample',queried_games=len(ids),raw_pitches=len(p),raw_challenges=len(a),
        opportunities=len(f),challenges=int(f.attempt.sum()),overturns=int(f.success.sum()),
        extra_inning_challenges=int(actual.inning.gt(9).sum()),regulation_challenges=int(actual.inning.le(9).sum()),
        original_call_differs_recorded_description=int(actual.original_call.ne(desc_call).sum()),
        final_call_differs_description=int(actual.final_call.ne(desc_call).sum()),
        unmatched_challenges=0,duplicate_keys=0,illegal_inventory_challenges=0,missing_geometry=int(invalid_geometry),
        catcher_source_discrepancies=int(actual.fielder_2.ne(actual.catcher).sum()),
        max_height_implied_bound_difference_inches=float(zone_ratio.max()),
        prior_nonpitcher_fielding_opportunities=int(f.prior_fielding_pitcher_flag.sum()),
        prior_nonpitcher_fielding_challenges=int(f.loc[f.prior_fielding_pitcher_flag,'attempt'].sum()),
        no_position_or_outage_flag='Neither authoritative per-pitch position-player pitching status nor technical-outage flag exists. Original inventory-supported proxy retained; fielding/speed checks exploratory only.',
        primary_geometry='Midplate2026 Statcast x/z and saved ABS top/bottom.17-inch rectangle, spherical cross-section radius1.45in; independent signed-rectangle distance matches original to1e-12in.',
        reserved_records_accessed=False)
    save('sample_flow',f.groupby(['split','role']).agg(opportunities=('attempt','size'),challenges=('attempt','sum'),overturns=('success','sum'),games=('game_pk','nunique')).reset_index())
    f.to_pickle(OUT/'validated_opportunities.pkl.gz',compression={'method':'gzip','mtime':0})
    jsave('data_quality_audit',audit);jsave('query_ledger',ledger)
    jsave('data_manifest',dict(sample_sha256=sha(OUT/'validated_opportunities.pkl.gz'),source_metadata=json.loads((OLD/'data_manifest.json').read_text()),reserved_records_accessed=False))
    protect();print(json.dumps(audit,indent=2),flush=True)

if __name__=='__main__':main()
