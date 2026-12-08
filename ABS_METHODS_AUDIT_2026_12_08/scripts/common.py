"""Read-only inputs, explicit permitted-game gates and new audit outputs."""
from pathlib import Path
import os,sys,json,hashlib,importlib.util
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,pandas as pd
from scipy import sparse
from scipy.stats import t
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent;R=OUT/'results';S=OUT/'sources';F=OUT/'figures';B=OUT/'build';KEY=['game_pk','at_bat_number','pitch_number'];ROLES=['Batter','Defense']
for p in [R,S,F,B]:p.mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for c in iter(lambda:f.read(1048576),b''):h.update(c)
 return h.hexdigest()
def dump(name,x):
 def convert(v):
  if isinstance(v,(np.integer,np.floating,np.bool_)):return v.item()
  if isinstance(v,np.ndarray):return v.tolist()
  return str(v)
 (R/(name+'.json')).write_text(json.dumps(x,indent=2,default=convert)+'\n')
def save(name,q):q.to_csv(R/(name+'.csv'),index=False)
def module(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def splits():
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert len(no)==483 and len(yes)==1942 and not yes&no;return s,yes,no
def auth(q,exploration=True):
 s,yes,no=splits()
 if exploration:yes=set(s.loc[s.split.eq('exploration'),'game_pk'])
 assert set(q.game_pk)<=yes and not set(q.game_pk)&no
def load(role):
 q=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz').reset_index(drop=True);auth(q);return q
def distance(q,radius=1.45):
 x=12*q.plate_x.to_numpy();z=12*q.plate_z.to_numpy();lo=12*q.sz_bot.to_numpy();hi=12*q.sz_top.to_numpy();a=np.abs(x)-8.5;b=np.maximum(lo-z,z-hi)
 return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-radius
def covariance(score,q):
 def meat(cols):
  ids=pd.Index(q[cols[0]]) if len(cols)==1 else pd.MultiIndex.from_frame(q[cols]);c,l=pd.factorize(ids);n=len(l);g=sparse.csr_matrix((np.ones(len(q)),(np.arange(len(q)),c)),shape=(len(q),n));a=g.T@score
  return a.T@a*n/(n-1) if n>1 else np.zeros((score.shape[1],score.shape[1]))
 c={x:meat([x]) for x in ['game_pk','actor','pitcher','batter','team']};c['game_actor']=c['game_pk']+c['actor']-meat(['game_pk','actor']);c['game_team']=c['game_pk']+c['team']-meat(['game_pk','team']);c['game_actor_pitcher']=c['game_pk']+c['actor']+c['pitcher']-meat(['game_pk','actor'])-meat(['game_pk','pitcher'])-meat(['actor','pitcher'])+meat(['game_pk','actor','pitcher']);return c
def interval(values,influence,q):
 cov=covariance(influence,q);v=np.maximum.reduce([np.diag(c) for c in cov.values()]);se=np.sqrt(np.maximum(v,0));h=t.ppf(.975,29)*se;return np.column_stack([values,se,values-h,values+h]),cov
def functions(v):
 r1,c1,r2,c2=v;q1=c1/r1;q2=c2/r2
 return np.array([r1*1000,r2*1000,q1*100,q2*100,c1*1000,c2*1000,(r1-r2)*1000,(q1-q2)*100,(c1-c2)*1000,(r1-r2)*(q1+q2)*500,(q1-q2)*(r1+r2)*500])
NAMES=['request_one','request_two','success_one','success_two','yield_one','yield_two','request_difference','success_difference','yield_difference','frequency_component','accuracy_component']
def jacobian(v):return np.column_stack([np.imag(functions(v.astype(complex)+np.eye(4)[i]*1e-20j))/1e-20 for i in range(4)])
def support(q,min_n=5,min_g=3,margin=None):
 f=pd.DataFrame(dict(inning=q.inning,count=3*q.balls+q.strikes,stand=q.stand,score=np.select([q.score.lt(-2),q.score.gt(2)],[-1,1],0),band=pd.cut(q.margin if margin is None else margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False),bank=q.own_inventory.astype(int),game=q.game_pk));keys=['inning','count','stand','score','band'];g=f.groupby(keys+['bank'],observed=True).agg(n=('game','size'),games=('game','nunique')).unstack('bank').fillna(0);good=(g['n'][1]>=min_n)&(g['n'][2]>=min_n)&(g['games'][1]>=min_g)&(g['games'][2]>=min_g);return pd.MultiIndex.from_frame(f[keys]).isin(g.index[good]),g,good
def snapshot():
 a={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in ['.git','.venv','__pycache__'] and Path(base)/d!=OUT]
  for n in fs:
   p=Path(base)/n
   if p.is_file():a[str(p.relative_to(ROOT))]=[p.stat().st_size,p.stat().st_mtime_ns]
 return a
