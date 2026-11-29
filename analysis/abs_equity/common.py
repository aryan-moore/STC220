"""Shared I/O, exclusion safeguards and fixed exploratory geometry."""
from pathlib import Path
import hashlib, json, sys
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/abs_equity_feasibility'
sys.path.insert(0,str(ROOT/'analysis'))
from abs_inventory import KEY, reconstruct, CALLED
from trajectory_features import abs_geometry

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as s:
        for b in iter(lambda:s.read(1048576),b''): h.update(b)
    return h.hexdigest()
def jsave(name,obj):
    (OUT/(name+'.json')).write_text(json.dumps(obj,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(name,f): f.to_csv(OUT/(name+'.csv'),index=False)
def allowed(f):
    s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    permit=set(s.loc[s.split.isin(['training','exploration']),'game_pk'])
    reserve=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
    assert len(permit)==1942 and len(reserve)==483 and not permit&reserve
    assert set(f.game_pk)<=permit and not set(f.game_pk)&reserve
    return s, sorted(permit)
def protect():
    path=OUT/'preservation_manifest.json'
    if not path.exists():
        old={}
        for folder in ['analysis','results','figures','reports/proposals/trajectory_revision','reports']:
            for p in (ROOT/folder).rglob('*'):
                if not p.is_file() or any(v in p.parts for v in ['.venv','__pycache__','.mplconfig','.matplotlib_cache']): continue
                if OUT in p.parents or ROOT/'analysis/abs_equity' in p.parents: continue
                st=p.stat(); v=dict(size=st.st_size,mtime_ns=st.st_mtime_ns)
                # Never open all-season pitch-record artifacts for preservation hashing.
                if p.suffix in ['.py','.md','.json','.txt']: v['sha256']=sha(p)
                old[str(p.relative_to(ROOT))]=v
        jsave('preservation_manifest',old)
    old=json.loads(path.read_text())
    for n,v in old.items():
        p=ROOT/n; st=p.stat()
        assert (st.st_size,st.st_mtime_ns)==(v['size'],v['mtime_ns']), n
        if 'sha256' in v: assert sha(p)==v['sha256'], n
    m=json.loads((ROOT/'results/abs_research_candidates/data_manifest.json').read_text())
    st=(ROOT/'Data/MLB.sqlite').stat()
    assert (st.st_size,st.st_mtime_ns)==(m['source_size'],m['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==m['split_sha256']
    return len(old)

def classify(f,radius=1.45,buffer=.5):
    q=f.copy()
    g=abs_geometry(q.plate_x,q.plate_z,q.sz_bot,q.sz_top,radius)
    q['distance']=g.distance_inches.to_numpy()
    q['sector']=g.sector.to_numpy()
    # Catcher's perspective: negative x is inside to RHB, positive to LHB.
    side=q.sector.isin(['left','right'])
    inside=(q.stand.eq('R')&q.sector.eq('left'))|(q.stand.eq('L')&q.sector.eq('right'))
    q['boundary']=q.sector.replace({'top':'Upper','bottom':'Lower','corner':'Corner'})
    q.loc[side,'boundary']=np.where(inside[side],'Inside','Outside')
    q['certain']=q.distance.abs().gt(buffer)
    q['adverse']=(q.human_call.eq('S')&q.distance.gt(buffer)).astype(int)
    q['error']=((q.human_call.eq('S')&q.distance.gt(buffer))|(q.human_call.eq('B')&q.distance.lt(-buffer))).astype(int)
    q['attempt']=(q.challenging_player_type.eq('batter')&q.is_overturned.notna()).astype(int)
    q['corrected']=(q.attempt.eq(1)&q.is_overturned.eq(1)).astype(int)
    q['available']=q.bat_inventory.gt(0).astype(int)
    q['zone_inches']=(q.sz_top-q.sz_bot)*12
    q['z_norm']=(q.plate_z-q.sz_bot)/(q.sz_top-q.sz_bot)
    q['x_in']=q.plate_x*12*np.where(q.stand.eq('R'),-1,1)
    q['state']=((q.bases*3+q.outs_when_up)*4+q.balls)*3+q.strikes
    return q
