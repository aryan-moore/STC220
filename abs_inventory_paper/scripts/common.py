from pathlib import Path
import os,sys,json,hashlib,importlib.util,re
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;OUT=HERE.parent;ROOT=OUT.parent
SOURCE=ROOT/'results/abs_inventory_discovery_2026_12_01'
KEY=['game_pk','at_bat_number','pitch_number'];SEED=2201202
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(path,obj):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')
def save(path,x):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);x.to_csv(p,index=False)
def write(path,s):
 p=OUT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(format_prose(s).strip()+'\n')
def format_prose(s):
    # Mechanical prose spacing only; preserve fenced code, inline code, math and link targets.
    lines=[];fenced=False
    for line in s.splitlines():
        if line.startswith('```'):
            fenced=not fenced;lines.append(line);continue
        if fenced or '$$' in line:
            lines.append(line);continue
        parts=re.split(r'(`[^`]*`|\]\([^)]*\)|https?://[^\s)\]>]+)',line)
        for i in range(0,len(parts),2):
            v=parts[i]
            v=re.sub(r'\b([A-Za-z]{2,})(\d)',r'\1 \2',v)
            v=re.sub(r'(\d)([A-Za-z]{2,})\b',r'\1 \2',v)
            v=re.sub(r'%(?=[A-Za-z])','% ',v)
            v=re.sub(r',(?=[A-Za-z])',', ',v)
            v=re.sub(r'\b(\d{1,2}),(\d{4})\b',r'\1, \2',v)
            v=re.sub(r';(?=\S)','; ',v)
            v=re.sub(r':(?=[A-Za-z])',': ',v)
            v=re.sub(r'(?<=[a-zA-Z)\]])\.(?=[A-Z])','. ',v)
            v=re.sub(r'(?<=[.!?])(?=\[)',' ',v)
            v=re.sub(r'([A-Za-z]{2,})\((?=[\d−])',r'\1 (',v)
            parts[i]=v
        lines.append(''.join(parts))
    return '\n'.join(lines)
def dynamic(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def snapshot():
 a={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(base)/n;st=p.stat();a[str(p.relative_to(ROOT))]=dict(size=st.st_size,mtime_ns=st.st_mtime_ns)
 return a
def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot();assert old==now,[p for p in old if old[p]!=now.get(p)][:20];return len(old)
def auth(q):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and not yes&no and set(q.game_pk)<=yes and not set(q.game_pk)&no
 return s,yes,no
base=dynamic('inventory_original_base','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py')
M=dynamic('inventory_original_models','analysis/abs_inventory_discovery_2026_12_01/methods.py')
C=dynamic('inventory_joint_covariance','finalist_validation/scripts/models.py')
