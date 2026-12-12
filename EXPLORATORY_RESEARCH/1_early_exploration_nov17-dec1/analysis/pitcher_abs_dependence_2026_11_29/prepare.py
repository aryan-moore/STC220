"""Read-only, explicitly bounded extraction; no protected pitch records."""
from pathlib import Path
import os, sys, json, hashlib, sqlite3
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/pitcher_abs_dependence_2026_11_29'
NAME='pitcher_abs_dependence_2026_11_29'
KEY=['game_pk','at_bat_number','pitch_number']

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()

def write(n,o):
    (OUT/n).write_text(json.dumps(o,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')

def snapshot():
    result={}
    for base,dirs,files in os.walk(ROOT):
        dirs[:]=[d for d in dirs if d not in {'.git','.venv','__pycache__','.mplconfig',NAME}]
        for name in files:
            p=Path(base)/name;s=p.stat();r=str(p.relative_to(ROOT))
            v=dict(size=s.st_size,mtime_ns=s.st_mtime_ns)
            # Do not open full-season outcome artifacts even for checksums.
            if p.suffix in {'.py','.md','.json','.txt'} and s.st_size<10_000_000:v['sha256']=sha(p)
            result[r]=v
    return result

def allowed(f):
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    yes=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
    no=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(yes)==1942 and len(no)==483 and not yes&no
    assert set(f.game_pk)<=yes and not set(f.game_pk)&no
    return split,yes,no

def audit(f,year):
    valid=f[['plate_x','plate_z','sz_top','sz_bot']].notna().all(axis=1)&f.sz_top.gt(f.sz_bot)
    z=f.loc[valid]
    b=z.groupby('batter').agg(n=('batter','size'),top_sd=('sz_top','std'),bot_sd=('sz_bot','std'))
    b=b[b.n.ge(100)]
    return dict(year=year,rows=len(f),games=f.game_pk.nunique(),pitchers=f.pitcher.nunique(),
        missing_coordinates=int(f[['plate_x','plate_z']].isna().any(axis=1).sum()),
        missing_zone=int(f[['sz_top','sz_bot']].isna().any(axis=1).sum()),invalid_zone=int(f.sz_top.le(f.sz_bot).sum()),
        missing_catcher=int(f.fielder_2.isna().sum()),missing_umpire=int(f.umpire.isna().sum()) if 'umpire' in f else None,
        median_top=float(z.sz_top.median()),median_bot=float(z.sz_bot.median()),median_zone_height=float((z.sz_top-z.sz_bot).median()),
        height_ratio_535_270_fraction=float(np.isclose(z.sz_top/z.sz_bot,53.5/27,atol=.005).mean()),
        median_within_batter_top_sd=float(b.top_sd.median()),median_within_batter_bot_sd=float(b.bot_sd.median()),
        batters_ge100=len(b),median_plate_x=float(z.plate_x.median()),median_plate_z=float(z.plate_z.median()))

def main():
    OUT.mkdir(exist_ok=True)
    before=snapshot();write('preservation_before.json',before)
    split,yes,no=allowed(pd.DataFrame({'game_pk':[]}));reserved=sorted(no)
    db=ROOT/'Data/MLB.sqlite';st=db.stat();ledger=[]
    cols=KEY+['year','game_year','game_date','pitcher','pitcher_name','batter','fielder_2','umpire','description','pitch_type',
        'balls','strikes','stand','p_throws','plate_x','plate_z','sz_top','sz_bot','release_speed','inning','home_team',
        'vx0','vy0','vz0','ax','ay','az']
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        schemas={t:c.execute(f'PRAGMA table_info({t})').fetchall() for t in ['pitches','abs_challenges','abs_games']}
        write('schema.json',schemas)
        for y in [2024,2025]:
            sql='SELECT '+','.join(cols)+" FROM pitches WHERE year=? AND game_type='R' AND description IN ('called_strike','ball','blocked_ball') AND game_pk NOT IN ("+','.join('?' for _ in reserved)+')'
            f=pd.read_sql_query(sql,c,params=[y]+reserved)
            assert f.year.eq(y).all() and f.game_year.eq(y).all() and not set(f.game_pk)&no
            assert not f.duplicated(KEY).any()
            f.to_pickle(OUT/f'history_{y}.pkl.gz',compression={'method':'gzip','mtime':0})
            ledger.append(dict(sql=sql,params=[y]+reserved,rows=len(f),protected_records_returned=0))
            print('Historical takes',y,len(f),flush=True)
    # Existing reconstruction includes only whitelisted games. Verify bytes and IDs before use.
    src=ROOT/'results/abs_swing_insurance_2026_11_28/analysis_pitches.pkl.gz'
    manifest=json.loads((src.parent/'source_manifest.json').read_text())
    assert sha(src)==manifest['analysis_sample_sha256']
    assert manifest['split_sha256']==sha(ROOT/'results/exploratory_directions/game_split.csv')
    f=pd.read_pickle(src);allowed(f)
    assert f.analysis_eligible.all() and f.inning.between(1,9).all() and not f.duplicated(KEY).any()
    f=f[f.is_called].copy()
    f['loss']=((f.original_call.eq('S'))&f.final_call.eq('B')&f.is_overturned.eq(1)&f.challenging_player_type.eq('batter')).astype(int)
    assert f.loc[f.loss.eq(1),'human_call'].eq('S').all()
    assert f.loc[f.loss.eq(1),'bat_inventory'].gt(0).all()
    # Stakes are a descriptive common ruler from the authorized training603 only.
    rv=pd.read_csv(ROOT/'results/longitudinal_abs/run_value_table.csv')
    bases=sum(f[f'on_{i}b'].notna().astype(int)*2**(i-1) for i in range(1,4))
    state=((bases*3+f.outs_when_up)*4+f.balls)*3+f.strikes
    f['stake']=state.map(rv.set_index('state').stake)
    assert f.stake.notna().all()
    f['lost_runs']=f.loss*f.stake
    f.to_pickle(OUT/'authorized_2026_takes.pkl.gz',compression={'method':'gzip','mtime':0})
    audits=[audit(pd.read_pickle(OUT/f'history_{y}.pkl.gz'),y) for y in [2024,2025]]+[audit(f,2026)]
    pd.DataFrame(audits).to_csv(OUT/'schema_by_year.csv',index=False)
    write('query_ledger.json',ledger)
    write('source_manifest.json',dict(database_size=st.st_size,database_mtime_ns=st.st_mtime_ns,
        split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),historical_years=[2024,2025],
        cache_2026=str(src.relative_to(ROOT)),cache_2026_sha256=sha(src),
        authorized_games=1942,training_games=603,exploration_games=1339,reserved_games_excluded=483,
        protected_records_accessed=False,statcast_live_data_downloaded=False,
        run_ruler_source='results/longitudinal_abs/run_value_table.csv',run_ruler_sha256=sha(ROOT/'results/longitudinal_abs/run_value_table.csv'),
        run_ruler_provenance='analysis/longitudinal/prepare.py: tables() on 603 whitelisted training games; RE288 with 100-pitch base/out shrinkage and nonnegative stakes',
        primary_2026_denominator='Tracked regulation ordinary takes from validated eligible-pitch cache; includes zero batting inventory',
        schema='One union pitches table, not distinct year-specific tables; actual historical nonmissing fields audited by year'))
    assert snapshot()==before,'Earlier files changed'
    assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
    print('Prepared authorized takes',len(f),flush=True)

if __name__=='__main__':main()
