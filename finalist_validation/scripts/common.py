"""Authorized inputs and immutable prior-work checks for focused finalist validation."""
from pathlib import Path
import sys,os,json,hashlib,importlib.util,re
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;OUT=HERE.parent;ROOT=OUT.parent
sys.path.insert(0,str(ROOT/'analysis'))
KEY=['game_pk','at_bat_number','pitch_number']
SEED=2201201
def prose(text):
 text=re.sub(r'\b(All|all|only|Only|are|with|within|Within|and|about|approximately|over|across|contains|The|the|than|for|of|or|median|radius|height|df|AUC|alpha)(?=\d)',r'\1 ',text)
 text=re.sub(r'(?<=\d)(pp|in|mph)\b',r' \1',text)
 for a,b in [('Project19','Project 19'),('Project29','Project 29'),('Project46','Project 46'),('See[','See ['),('see[','see ['),('section3','section 3')]:text=text.replace(a,b)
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
def dynamic(name,path):
 spec=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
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
def auth(f):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483 and not yes&no
 assert set(f.game_pk)<=yes and not set(f.game_pk)&no
 return s,yes,no
def load():
 o=pd.read_pickle(ROOT/'abs_research_100_ideas/logs/opportunities.pkl.gz');auth(o)
 c=pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz');auth(c)
 o=o.merge(c[KEY+['challenging_player_id','person_role']],on=KEY,how='left',validate='one_to_one')
 o['own_score']=(o.bat_score-o.fld_score)*np.where(o.role.eq('Batter'),1,-1)
 return o
def subset19(d,definition='primary',buffer=.5):
 z=d[d.role.eq('Defense')&d.distance.between(-1.25,3)&d.distance.abs().gt(buffer)].copy()
 if definition=='primary':z=z[z.corner_arc|z.adjacent_face];z['corner_exposure']=z.corner_arc.astype(float)
 elif definition=='broad':z['corner_exposure']=z.corner_arc.astype(float)
 elif definition=='strict':z=z[z.strict_arc|z.adjacent_face];z['corner_exposure']=z.strict_arc.astype(float)
 elif definition=='vertex2':z['corner_exposure']=z.vertex2.astype(float)
 else:raise ValueError(definition)
 return z.copy()
