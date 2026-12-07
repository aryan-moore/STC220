from pathlib import Path
import os, sys, json, hashlib, importlib.util
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import t
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parents[1]
KEY=['game_pk','at_bat_number','pitch_number']
for p in ['results','logs','figures']: (OUT/p).mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(name,x):(OUT/name).write_text(json.dumps(x,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a),allow_nan=False)+'\n')
def save(name,x):x.to_csv(OUT/'results'/name,index=False)
def dynamic(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
base=dynamic('audit_original_base','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py')
M=dynamic('audit_original_design','analysis/abs_inventory_discovery_2026_12_01/methods.py')
C=dynamic('audit_original_clusters','finalist_validation/scripts/models.py')
P=dynamic('audit_original_estimands','abs_inventory_paper/scripts/methods.py')
def auth(q):
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 no=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk']);yes=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
 assert len(no)==483 and len(yes)==1942 and not set(q.game_pk)&no and set(q.game_pk)<=yes
def snapshot():
 ans={}
 for b,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','mplconfig','plot_cache'} and Path(b)/d!=OUT]
  for n in fs:
   p=Path(b)/n
   if n=='.DS_Store':continue
   st=p.stat();ans[str(p.relative_to(ROOT))]=[st.st_size,st.st_mtime_ns]
 return ans
def verify_inputs():
 m=json.loads((OUT/'logs/input_manifest.json').read_text())
 for p,h in m['inputs'].items():assert sha(ROOT/p)==h,p
 assert sha(OUT/'protocol.md')==m['protocol_sha256']
 assert m['rules']==[list(r) for r in RULES]
def preserved():
 old=json.loads((OUT/'logs/prior_files.json').read_text());now=snapshot()
 changed=[p for p,v in old.items() if now.get(p)!=v];assert not changed,changed[:20]
 posters=json.loads((OUT/'logs/poster_before.json').read_text())
 assert all(sha(ROOT/p)==h for p,h in posters.items())
 return dict(prior_files_preserved=len(old),poster_files_content_verified=len(posters),protected_games=483,protected_outcomes_opened=False)
RULES=[('F5',5,'fine','exact',True),('F3',3,'fine','exact',True),('F10',10,'fine','exact',True),
       ('M3',3,'medium','exact',True),('M5',5,'medium','exact',True),('M10',10,'medium','exact',True),
       ('I5',5,'fine','bands',True),('S5',5,'fine','exact',False),('IM5',5,'medium','bands',True)]
def support(s,rule):
 name,minn,bins,inning,score=rule
 a=pd.DataFrame({'inning':s.inning if inning=='exact' else (s.inning-1)//3,
                 'count_stand':s.count_stand,'margin_bin':pd.cut(s.margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf] if bins=='fine' else [-np.inf,-3,-1,0,1,3,np.inf],labels=False)})
 if score:a['score_band']=np.select([s.score.lt(-2),s.score.gt(2)],[-1,1],default=0)
 cell=pd.factorize(pd.MultiIndex.from_frame(a))[0]
 a['cell']=cell;a['bank']=s.own_inventory.to_numpy();a['game']=s.game_pk.to_numpy()
 tab=a.groupby(['cell','bank']).agg(n=('game','size'),games=('game','nunique')).unstack('bank').fillna(0)
 keep=(tab['n'][1]>=minn)&(tab['n'][2]>=minn)&(tab['games'][1]>=3)&(tab['games'][2]>=3)
 return np.isin(cell,tab.index[keep]),int(keep.sum())
def interval(s,score):
 if score.ndim==1:score=score[:,None]
 cov=C.covariance(score,s,1)
 variances=np.column_stack([np.diag(a) for a in cov.values()]);se=np.sqrt(np.maximum(variances.max(axis=1),0))
 return se,t.ppf(.975,29)*se
