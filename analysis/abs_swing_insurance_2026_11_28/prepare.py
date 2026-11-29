"""Reconstruct only authorized games, including BOTH swing and take pitches."""
from pathlib import Path
import sys,os,json,hashlib,sqlite3
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/abs_swing_insurance_2026_11_28';OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'analysis'))
import numpy as np
import pandas as pd
from abs_inventory import KEY,CALLED,reconstruct
from defensive_inventory_methods import team_inventories
from trajectory_features import abs_geometry

SWING={'swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play','foul_bunt','missed_bunt','bunt_foul_tip'}
TAKE=set(CALLED)|{'hit_by_pitch'}
PITCHOUT={'pitchout','swinging_pitchout','foul_pitchout'}

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def write(n,v):(OUT/n).write_text(json.dumps(v,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)

def fingerprint():
    ans={}
    for p in ROOT.rglob('*'):
        r=p.relative_to(ROOT)
        if not p.is_file() or any(x in r.parts for x in ['.git','.venv','__pycache__','abs_swing_insurance_2026_11_28']):continue
        s=p.stat();v={'size':s.st_size,'mtime_ns':s.st_mtime_ns}
        if s.st_size<10_000_000:v['sha256']=sha(p)
        ans[str(r)]=v
    return ans

def main():
    before=fingerprint();write('preservation_before.json',before)
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    allowed=split[split.split.isin(['training','exploration'])].copy();ids=allowed.game_pk.astype(int).tolist()
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(ids)==1942 and len(reserved)==483 and not set(ids)&reserved
    save('authorized_games',allowed)
    db=ROOT/'Data/MLB.sqlite';st=db.stat();old=json.loads((ROOT/'analysis/.trajectory_cache/manifest.json').read_text())
    assert (st.st_size,st.st_mtime_ns)==(old['source_size'],old['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==old['split_sha256']
    fielders=[f'fielder_{i}' for i in range(2,10)]
    cols=list(dict.fromkeys(KEY+['game_date','inning','inning_topbot','home_team','away_team','batter','pitcher',
        'description','balls','strikes','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b','plate_x','plate_z',
        'sz_top','sz_bot','release_speed','pitch_type','stand','p_throws','pfx_x','pfx_z']+fielders))
    clause=" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    ledger=[]
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        write('schema.json',{tab:c.execute(f'PRAGMA table_info({tab})').fetchall() for tab in ['pitches','abs_challenges','abs_games']})
        def query(tab,fields):
            sql='SELECT '+fields+' FROM '+tab+clause
            f=pd.read_sql_query(sql,c,params=ids)
            assert set(f.game_pk)<=set(ids) and not set(f.game_pk)&reserved
            ledger.append({'table':tab,'sql':sql,'rows':len(f),'allowed_id_count':len(ids),'allowed_ids_sha256':hashlib.sha256(','.join(map(str,ids)).encode()).hexdigest()})
            return f
        raw=query('pitches',','.join(cols));a=query('abs_challenges','*');g=query('abs_games','*')
    assert g.has_abs.eq(1).all()
    assert a.groupby('game_pk').size().reindex(ids,fill_value=0).sort_index().equals(g.set_index('game_pk').n_challenges.sort_index())
    print('Authorized raw records:',len(raw),'pitch events;',len(a),'reviews',flush=True)
    p,issues,linked=reconstruct(raw,a);save('inventory_issues',issues);assert issues.empty
    p=p.sort_values(KEY).reset_index(drop=True)
    p=p.merge(allowed[['game_pk','split']],on='game_pk',validate='many_to_one')
    p['bat_inventory']=p.batting_challenges_before
    p['def_inventory'],_=team_inventories(p)
    p['exhausted']=p.bat_inventory.eq(0).fillna(False).astype(int)
    p['event_order']=p.groupby('game_pk').cumcount()
    # Detect a pitcher also recorded at a nonpitcher defensive position in the
    # same whitelisted game. This is a conservative legal-availability proxy.
    positions=pd.concat([raw[['game_pk',col]].rename(columns={col:'person'}) for col in fielders],ignore_index=True).dropna().drop_duplicates()
    players=pd.MultiIndex.from_frame(positions[['game_pk','person']])
    p['possible_position_pitcher']=pd.MultiIndex.from_frame(p[['game_pk','pitcher']]).isin(players)
    finite=np.isfinite(p[['plate_x','plate_z','sz_bot','sz_top']].fillna(np.inf)).all(axis=1)
    p['tracked']=finite&p.sz_top.gt(p.sz_bot)
    p['delivered_regulation']=p.is_delivered_pitch&p.inning.between(1,9)
    p['swing']=p.description.isin(SWING).astype(int)
    p['known_action']=p.description.isin(SWING|TAKE)
    p['ambiguous_review']=p.is_overturned.notna()&~p.description.isin(CALLED)
    p['pitchout']=p.pitch_type.eq('PO')|p.description.isin(PITCHOUT)
    p['analysis_eligible']=p.delivered_regulation&p.tracked&p.known_action&~p.ambiguous_review&~p.pitchout&~p.possible_position_pitcher
    p['distance_inches']=np.nan;p['sector']='missing'
    geo=abs_geometry(p.loc[p.tracked,'plate_x'],p.loc[p.tracked,'plate_z'],p.loc[p.tracked,'sz_bot'],p.loc[p.tracked,'sz_top'])
    p.loc[p.tracked,'distance_inches']=geo.distance_inches.to_numpy();p.loc[p.tracked,'sector']=geo.sector.to_numpy()
    p['region']=np.select([p.distance_inches.abs().le(1),p.distance_inches.between(-5,-3),p.distance_inches.between(3,5)],['borderline','far_inside','far_outside'],default='other')
    p['z_norm']=(p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot)
    p['score_diff']=(p.bat_score-p.fld_score).clip(-10,10)
    p['base_out']=3*(p.on_1b.notna().astype(int)+2*p.on_2b.notna().astype(int)+4*p.on_3b.notna().astype(int))+p.outs_when_up
    p['team']=p.batting_team;p['home']=p.team.eq(p.home_team).astype(int);p['month']=pd.to_datetime(p.game_date).dt.month
    p['count']=p.balls.astype(str)+'-'+p.strikes.astype(str)
    p['late']=p.inning.between(7,9)
    # Save ALL tracked delivered two-strike rows, even exclusions, for an explicit audit.
    alltwo=p[p.delivered_regulation&p.tracked&p.strikes.eq(2)].copy()
    alltwo.to_pickle(OUT/'all_tracked_two_strike_pitches.pkl.gz')
    f=p[p.analysis_eligible].copy();assert f.bat_inventory.isin([0,1,2]).all()
    f['bat_inventory']=f.bat_inventory.astype(int);f['def_inventory']=f.def_inventory.astype(int)
    f.to_pickle(OUT/'analysis_pitches.pkl.gz');a.to_pickle(OUT/'authorized_challenges.pkl.gz')
    save('description_audit',p[p.delivered_regulation&p.tracked].groupby(['description','strikes']).agg(
        pitches=('game_pk','size'),analysis_eligible=('analysis_eligible','sum'),swings=('swing','sum')).reset_index())
    stages=[]
    for label,mask in [('raw_events',pd.Series(True,index=p.index)),('delivered_regulation',p.delivered_regulation),
        ('tracked_delivered',p.delivered_regulation&p.tracked),('all_tracked_two_strikes',p.delivered_regulation&p.tracked&p.strikes.eq(2)),
        ('eligible_swing_decisions',p.analysis_eligible),('eligible_two_strikes',p.analysis_eligible&p.strikes.eq(2)),
        ('eligible_borderline_two_strikes',p.analysis_eligible&p.strikes.eq(2)&p.region.eq('borderline'))]:
        for sn in ['training','exploration','combined']:
            z=p[mask&(p.split.eq(sn) if sn!='combined' else True)]
            stages.append({'stage':label,'split':sn,'pitches':len(z),'games':z.game_pk.nunique(),'hitters':z.batter.nunique(),'swings':int(z.swing.sum())})
    save('sample_flow',pd.DataFrame(stages))
    exclusions={k:int((p.delivered_regulation&p.tracked&mask).sum()) for k,mask in {
        'unknown_action':~p.known_action,'ambiguous_review':p.ambiguous_review,'pitchout':p.pitchout,
        'possible_position_pitching':p.possible_position_pitcher}.items()}
    write('exclusions.json',exclusions)
    save('sample_counts_by_inventory_strikes',f.groupby(['split','region','strikes','bat_inventory']).agg(
        opportunities=('swing','size'),swings=('swing','sum'),hitters=('batter','nunique'),pitchers=('pitcher','nunique'),games=('game_pk','nunique')).reset_index())
    save('sample_counts_by_exact_count',f.groupby(['split','region','balls','strikes','bat_inventory']).agg(
        opportunities=('swing','size'),swings=('swing','sum'),hitters=('batter','nunique'),games=('game_pk','nunique')).reset_index())
    save('sample_counts_by_inning',f[f.region.eq('borderline')].groupby(['split','inning','strikes','bat_inventory']).agg(
        opportunities=('swing','size'),swings=('swing','sum'),hitters=('batter','nunique'),games=('game_pk','nunique')).reset_index())
    write('query_ledger.json',ledger)
    write('source_manifest.json',{'source_size':st.st_size,'source_mtime_ns':st.st_mtime_ns,'split_sha256':sha(ROOT/'results/exploratory_directions/game_split.csv'),
        'authorized_games':len(ids),'protected_games_excluded':len(reserved),'protected_game_records_accessed':False,
        'analysis_sample_sha256':sha(OUT/'analysis_pitches.pkl.gz'),'raw_pitch_events':len(raw),'geometry_radius_inches':1.45})
    assert fingerprint()==before,'Earlier files changed'
    print(pd.DataFrame(stages).query("split=='combined'").to_string(index=False),flush=True)
    print('Exclusions:',exclusions,flush=True)

if __name__=='__main__':main()
