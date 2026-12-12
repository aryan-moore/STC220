"""Whitelist-only preparation; reuse validated inventory, preserve all prior artifacts."""
from pathlib import Path
import sys,json,hashlib,sqlite3
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis'))
from abs_inventory import reconstruct,KEY,AUTOMATIC
from trajectory_features import abs_geometry
OUT=ROOT/'results/pitcher_location_abs'
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as s:
        for b in iter(lambda:s.read(1048576),b''):h.update(b)
    return h.hexdigest()
def jsave(n,o):
    (OUT/(n+'.json')).write_text(json.dumps(o,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a),allow_nan=False)+'\n')
def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)
def whitelist(f,training=False):
    s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    ids=set(s.loc[s.split.eq('training') if training else s.split.isin(['training','exploration']),'game_pk'])
    reserved=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
    if len(reserved)!=483 or len(ids)!=(603 if training else 1942) or not set(f.game_pk)<=ids or set(f.game_pk)&reserved:raise ValueError('Reserved or unknown game rejected')
    return s,ids
def protect():
    p=OUT/'preservation_manifest.json'
    if not p.exists():
        old={}
        for folder in ['analysis','results','reports/proposals/trajectory_revision','figures']:
            for q in (ROOT/folder).rglob('*'):
                if not q.is_file() or any(x in q.parts for x in ['.venv','__pycache__','.matplotlib_cache','.mplconfig']):continue
                if OUT in q.parents or ROOT/'analysis/pitcher_location' in q.parents:continue
                st=q.stat();entry=dict(size=st.st_size,mtime_ns=st.st_mtime_ns)
                # Never open full-season pitch-record artifacts, even for hashes.
                if q.suffix in ['.py','.md','.json','.txt']:entry['sha256']=sha(q)
                old[str(q.relative_to(ROOT))]=entry
        jsave('preservation_manifest',old)
    old=json.loads(p.read_text())
    for n,v in old.items():
        q=ROOT/n;st=q.stat();assert (st.st_size,st.st_mtime_ns)==(v['size'],v['mtime_ns']),n
        if 'sha256' in v:assert sha(q)==v['sha256'],n
    m=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text());st=(ROOT/'Data/MLB.sqlite').stat()
    assert (st.st_size,st.st_mtime_ns)==(m['source_size'],m['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==m['split_sha256']
    return len(old)
def metrics(f,radius=1.45):
    f=f.copy();g=abs_geometry(f.plate_x,f.plate_z,f.sz_bot,f.sz_top,radius)
    f['distance']=g.distance_inches.to_numpy();f['sector']=g.sector.to_numpy()
    for w in [1,2,3]:
        f[f'edge{w}']=f.distance.abs().le(w).astype(float)
        f[f'outside{w}']=(f.distance.gt(0)&f.distance.le(w)).astype(float)
    f['horizontal_outside2']=(f.outside2.eq(1)&f.sector.isin(['left','right'])).astype(float)
    f['vertical_outside2']=(f.outside2.eq(1)&f.sector.isin(['top','bottom'])).astype(float)
    f['corner_outside2']=(f.outside2.eq(1)&f.sector.eq('corner')).astype(float)
    f['abs_x_inches']=f.plate_x.abs()*12
    f['z_norm']=(f.plate_z-f.sz_bot)/(f.sz_top-f.sz_bot)
    f['vertical_inches']=(f.z_norm-.5)*(f.sz_top-f.sz_bot)*12
    f['far_outside']=f.distance.gt(6).astype(float)
    f['deep_inside']=f.distance.lt(-3).astype(float)
    return f
def main():
    OUT.mkdir(exist_ok=True);protect()
    design=dict(created='2026-11-13; saved before new outcome contrasts',purpose='Feasibility and exploratory association, no reserved evaluation or proposal commitment',
        sample='603 training/1339 exploration only; regulation delivered non-pitchouts with valid midplate x,z, ABS bounds. Include HBP, swings and called pitches; never select on take/challenge outcome.',
        geometry='Validated rounded 17in rectangle expanded by 1.45in radius; signed distance positive outside. Main band2in; all1/3in and radius endpoints reported, inherited from earlier geometric sensitivity grid, not selected by effects.',
        primary='Exploration within-pitcher zero versus one batting-inventory association in P(0<signed distance<=2in)',
        secondary=['abs(distance)<=2in','horizontal/vertical/corner outside2 shares','absolute horizontal inches','normalized height','signed distance','far-outside>6in and deep-inside<-3in specificity diagnostics'],
        controls='Exact count, inning, pitch type, stand, outs, base occupancy, score clipped -5..5 categories, month, batting team, fielding inventory, starter proxy, pitcher-game cumulative delivered count and square, ABS zone height',
        models=['Raw','pitcher FE+context','pitcher-game FE+context','pitcher-game FE on context-support sample'],
        support='0vs1 exact inning*count*pitch-family*stand*score-bin(trailing>=3/within2/ahead>=3)*starter cells: >=10 pitches and >=5 games per state. Same pitcher-game>=5 pitches per state for strongest restriction. All thresholds fixed.',
        uncertainty='Two-way game/pitcher CR1 covariance. Report game-only and pitcher-only SE alongside two-way; no p-value-driven model selection. Conditional linear associations, no intent or causal claim.',
        event='Batting-team failed challenges1to0 vs failed2to1 controls; exclude anchor; same pitcher and half throughout balanced +/-10 or +/-5 delivered-pitch slots; no other challenge in window. Match with replacement exact phase, two-strike flag, >=2balls flag, score-bin, starter; nearest inning, abs inning gap<=1; deterministic ID tie-break. Report all counts and both windows.',
        event_checks=['Five-pitch binned pretrend for10-window','Successful batter challenge with one left as alternative control','Fielding-role inventory exhaustion onset separately tabulated; not pooled into immediate batting event'],
        event_uncertainty='Event-weighted matched differences; aggregate all reuse contributions by game and pitcher before two-way sandwich. No independent treatment/control reuse assumption.',
        practical_yardstick='1 percentage point outside2 = one extra pitch just outside per100 delivered pitches; planning convention, not externally proven run value',
        negative_controls='Far-outside/deep-inside location shares are specificity diagnostics, not valid causal placebos. First-loss and successful-review event controls test generic review/late-game explanations, not randomization.',
        final='No reserved-game evaluation, final protocol freeze or proposal written by this script.')
    if (OUT/'analysis_design.json').exists():assert json.loads((OUT/'analysis_design.json').read_text())==design
    else:jsave('analysis_design',design)
    split,ids=whitelist(pd.DataFrame({'game_pk':[]}));ids=sorted(ids);ledger=[]
    cols=KEY+['game_date','home_team','away_team','inning','inning_topbot','batter','pitcher','fielder_2','description','pitch_type','balls','strikes','stand','p_throws','plate_x','plate_z','sz_top','sz_bot','release_speed','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b']
    with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as con:
        con.execute('PRAGMA query_only=ON')
        def query(table,fields):
            sql='SELECT '+fields+' FROM '+table+" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
            r=pd.read_sql_query(sql,con,params=ids);whitelist(r);ledger.append(dict(table=table,sql=sql,ids=ids,rows=len(r)));return r
        p=query('pitches',','.join(cols));a=query('abs_challenges','*');games=query('abs_games','*')
    p,issues,joined=reconstruct(p,a);assert issues.empty
    totals=a.groupby('game_pk').agg(n=('is_overturned','size'),wins=('is_overturned','sum')).reindex(ids,fill_value=0)
    gm=games.set_index('game_pk').reindex(ids);assert gm.has_abs.eq(1).all() and totals.n.eq(gm.n_challenges).all() and totals.wins.eq(gm.n_overturned).all()
    p=p.merge(split[['game_pk','split']],on='game_pk',validate='many_to_one').sort_values(KEY).reset_index(drop=True)
    p['bat_inventory']=p.batting_challenges_before.astype('Float64').astype(float)
    p['def_inventory']=p.home_challenges_before.where(p.inning_topbot.eq('Top'),p.away_challenges_before).astype('Float64').astype(float)
    old=pd.read_pickle(ROOT/'results/late_game_abs_research/validated_opportunities.pkl.gz');whitelist(old)
    check=old.merge(p,on=KEY,suffixes=('_old','_new'),validate='one_to_one');assert len(check)==len(old)
    assert check.bat_inventory_old.eq(check.bat_inventory_new).all() and check.def_inventory_old.eq(check.def_inventory_new).all()
    p['delivered']=~p.description.isin(AUTOMATIC);p['half']=p.inning.astype(str)+p.inning_topbot
    p['order']=p.groupby('game_pk').cumcount()
    p['delivered_order']=p.delivered.astype(int).groupby(p.game_pk).cumsum()-1
    p['pitcher_game']=pd.factorize(pd.MultiIndex.from_frame(p[['game_pk','pitcher']]))[0]
    p['workload']=p.delivered.astype(int).groupby(p.pitcher_game).cumsum()-p.delivered.astype(int)
    first=p.groupby(['game_pk','fielding_team']).pitcher.transform('first');p['starter']=p.pitcher.eq(first).astype(int)
    p['bases']=sum(p['on_'+str(i)+'b'].notna().astype(int)*2**(i-1) for i in range(1,4))
    p['count']=p.balls.astype(int).astype(str)+'-'+p.strikes.astype(int).astype(str)
    p['score']=(p.bat_score-p.fld_score).clip(-5,5).astype(int)
    p['score_bin']=np.select([p.score.lt(-2),p.score.gt(2)],[-1,1],default=0)
    p['phase']=((p.inning-1)//3).clip(upper=2).astype(int)
    p['month']=pd.to_datetime(p.game_date).dt.month.clip(lower=4)
    p['family']=np.select([p.pitch_type.isin(['FF','SI','FC']),p.pitch_type.isin(['SL','ST','CU','KC','CS','SV']),p.pitch_type.isin(['CH','FS','FO','SC'])],['Fastball','Breaking','Offspeed'],default='Other')
    p['geometry_valid']=np.isfinite(p[['plate_x','plate_z','sz_top','sz_bot']]).all(axis=1)&p.sz_top.gt(p.sz_bot)
    p['eligible']=p.inning.le(9)&p.delivered&~p.pitch_type.eq('PO')&~p.description.isin(['pitchout','swinging_pitchout','foul_pitchout'])&p.geometry_valid
    # Reconcile all ordinary called inventory-supported keys; full-season audit is never opened.
    p.to_pickle(OUT/'permitted_pitch_events.pkl.gz',compression={'method':'gzip','mtime':0})
    f=metrics(p[p.eligible].copy()).reset_index(drop=True)
    f.to_pickle(OUT/'location_sample.pkl.gz',compression={'method':'gzip','mtime':0})
    save('inventory_issues',issues)
    save('sample_flow',pd.DataFrame([dict(stage=k,pitches=int(v.sum()),games=int(p.loc[v,'game_pk'].nunique())) for k,v in [('queried',pd.Series(True,index=p.index)),('regulation',p.inning.le(9)),('delivered_regulation',p.inning.le(9)&p.delivered),('tracked_location_analysis',p.eligible)]]))
    for label,q in [('raw_delivered',p[p.inning.le(9)&p.delivered]),('tracked_location',f)]:
        save('counts_'+label,q.groupby(['split','bat_inventory']).agg(pitches=('game_pk','size'),games=('game_pk','nunique'),pitchers=('pitcher','nunique')).reset_index())
    jsave('query_ledger',ledger)
    jsave('data_manifest',dict(source_size=(ROOT/'Data/MLB.sqlite').stat().st_size,split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),permitted_games=1942,reserved_records_accessed=False,raw_rows=len(p),location_rows=len(f),validated_cache_keys_matched=len(check),location_sha256=sha(OUT/'location_sample.pkl.gz'),events_sha256=sha(OUT/'permitted_pitch_events.pkl.gz')))
    protect();print(pd.read_csv(OUT/'counts_tracked_location.csv').to_string(index=False),flush=True)
if __name__=='__main__':main()
