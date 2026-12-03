"""Focused final decision: permitted caches, immutable prior outputs, shared utilities."""
from pathlib import Path
import sys,os,json,hashlib,importlib.util,re
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;OUT=HERE.parent;ROOT=OUT.parent
sys.path.insert(0,str(ROOT/'analysis'))
KEY=['game_pk','at_bat_number','pitch_number'];SEED=2201202
def prose(text):
 text=re.sub(r'\b(All|all|Only|only|with|within|Within|per|and|about|approximately|over|across|contains|has|the|The|for|of|or|than|df|alpha|before|after|existing|additional|below|above|around|roughly|from|both|width|radius|height|inning)(?=\d)',r'\1 ',text)
 text=re.sub(r'(?<=\d)(pp|in|mph)\b',r' \1',text)
 text=re.sub(r'(?<=\d)%(?=CI)',r'% ',text)
 text=re.sub(r',(?=[A-Za-z])',', ',text)
 for a,b in [('December2,2026','December 2, 2026'),('July1','July 1'),('≥7','≥ 7'),('at least30','at least 30')]:text=text.replace(a,b)
 return text
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for x in iter(lambda:f.read(1048576),b''):h.update(x)
 return h.hexdigest()
def dump(path,x):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a),allow_nan=False)+'\n')
def save(path,f):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);f.to_csv(p,index=False)
def snapshot():
 a={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(base)/n;st=p.stat();a[str(p.relative_to(ROOT))]=dict(size=st.st_size,mtime_ns=st.st_mtime_ns)
 return a
def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot()
 assert old==now,[k for k in old if old[k]!=now.get(k)][:20]
 return len(old)
def auth(f):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and not yes&no
 assert set(f.game_pk)<=yes and not set(f.game_pk)&no
 return s,yes,no
def dynamic(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
# These methods read no datasets and perform no writes on import.
M=dynamic('reused_finalist_methods','finalist_validation/scripts/models.py')
