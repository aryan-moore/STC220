from pathlib import Path
import sys,os,json,hashlib
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];NAME=HERE.name;OUT=ROOT/'results'/NAME
sys.path.insert(0,str(ROOT/'analysis'))
from abs_inventory import KEY,CALLED,AUTOMATIC,reconstruct

def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(n,x):(OUT/n).write_text(json.dumps(x,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)
def snapshot():
 ans={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig',NAME}]
  for n in fs:
   p=Path(base)/n;s=p.stat();r=dict(size=s.st_size,mtime_ns=s.st_mtime_ns)
   if p.suffix in {'.py','.md','.txt'} and s.st_size<1000000:r['sha256']=sha(p)
   ans[str(p.relative_to(ROOT))]=r
 return ans
def preserve():
 before=json.loads((OUT/'preservation_before.json').read_text());assert snapshot()==before,'Prior research changed'
 return len(before)
def split_sets():
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and not yes&no
 return s,yes,no
def auth(f):
 s,yes,no=split_sets();assert set(f.game_pk)<=yes and not set(f.game_pk)&no
 return s,yes,no
