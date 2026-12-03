from pathlib import Path
import os,sys,json,hashlib,importlib.util
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'abs_poster_final';PAPER=ROOT/'abs_inventory_paper'
KEY=['game_pk','at_bat_number','pitch_number'];SEED=2201202
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(path,x):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')
def save(path,x):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);x.to_csv(p,index=False)
def write(path,s):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(STYLE.format_prose(s).strip()+'\n')
def dynamic(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def snapshot():
 a={}
 for b,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(b)/n;st=p.stat();a[str(p.relative_to(ROOT))]=dict(size=st.st_size,mtime_ns=st.st_mtime_ns)
 return a
def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot();assert old==now,[p for p in old if old[p]!=now.get(p)][:15];return len(old)
def auth(q):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and set(q.game_pk)<=yes and not set(q.game_pk)&no
 return yes,no
base=dynamic('poster_original_base','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py')
M=dynamic('poster_original_models','analysis/abs_inventory_discovery_2026_12_01/methods.py')
C=dynamic('poster_cluster_covariance','finalist_validation/scripts/models.py')
P=dynamic('poster_existing_framework','abs_inventory_paper/scripts/methods.py')
STYLE=dynamic('poster_reused_prose_spacing','abs_inventory_paper/scripts/common.py')
