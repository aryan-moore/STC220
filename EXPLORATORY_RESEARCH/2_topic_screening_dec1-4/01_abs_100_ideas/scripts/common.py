"""Shared portfolio paths, authorized-source guards and preserved provenance."""
from pathlib import Path
import sys,os,json,hashlib,importlib.util
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;OUT=HERE.parent;ROOT=OUT.parent
sys.path.insert(0,str(ROOT/'analysis'))
KEY=['game_pk','at_bat_number','pitch_number']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def dump(path,x):
 p=OUT/path;p.parent.mkdir(exist_ok=True,parents=True)
 p.write_text(json.dumps(x,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a),allow_nan=False)+'\n')
def save(path,f):
 p=OUT/path;p.parent.mkdir(exist_ok=True,parents=True);f.to_csv(p,index=False)
def auth(f,historical=False):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and not yes&no
 assert not set(f.game_pk)&no
 if not historical:assert set(f.game_pk)<=yes
 return s,yes,no
def snapshot():
 ans={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(base)/n;st=p.stat();ans[str(p.relative_to(ROOT))]=dict(size=st.st_size,mtime_ns=st.st_mtime_ns)
 return ans
def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot()
 assert old==now,[k for k in old if old[k]!=now.get(k)][:20]
 return len(old)
def dynamic(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
