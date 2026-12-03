from pathlib import Path
import os,sys,json,hashlib,importlib.util
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;OUT=HERE.parent;ROOT=OUT.parent
KEY=['game_pk','at_bat_number','pitch_number'];SEED=2201202
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(path,x):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a),allow_nan=False)+'\n')
def save(path,x):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);x.to_csv(p,index=False)
def dynamic(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def snapshot():
 x={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(base)/n;s=p.stat();x[str(p.relative_to(ROOT))]=dict(size=s.st_size,mtime_ns=s.st_mtime_ns)
 return x
def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot();assert old==now,[p for p in old if old[p]!=now.get(p)][:20];return len(old)
def auth(q):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and not yes&no and set(q.game_pk)<=yes and not set(q.game_pk)&no
 return s,yes,no
M=dynamic('gate_reused_association','finalist_validation/scripts/models.py')
F=dynamic('gate_reused_forecast','idea29_final_validation/scripts/forecast_methods.py')
