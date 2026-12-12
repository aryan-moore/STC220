from pathlib import Path
import os,json,hashlib
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'build/mplconfig'))
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import t

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent;R=OUT/'results';S=OUT/'sources';F=OUT/'figures';B=OUT/'build';DATA=OUT/'data'
KEY=['game_pk','at_bat_number','pitch_number'];ROLES=['Batter','Defense']
REGIONS=['Call-favoring far','Call-favoring near','Borderline','Overturn-favoring']
EDGES=['Above','Below','Inside','Outside','Corner']
XE=np.arange(-1.75,1.7501,.25);ZE=np.arange(-.5,1.5001,.125)
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(name,obj):
 def conv(v):
  if isinstance(v,(np.integer,np.floating,np.bool_)):return v.item()
  if isinstance(v,np.ndarray):return v.tolist()
  return str(v)
 (R/(name+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=conv)+'\n')
def save(name,df):df.to_csv(R/(name+'.csv'),index=False)
def auth(q):
 split=pd.read_csv(S/'split_manifest.csv');yes=set(split.loc[split.split.eq('exploration'),'game_pk']);no=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1339 and len(no)==483 and set(q.game_pk)<=yes and not set(q.game_pk)&no
def load(role):
 q=pd.read_pickle(DATA/(role+'.pkl.gz'));auth(q);return q
def distance(q,radius=1.45):
 qx=np.abs(q.plate_x.to_numpy())-17/24
 qz=np.maximum(q.sz_bot.to_numpy()-q.plate_z.to_numpy(),q.plate_z.to_numpy()-q.sz_top.to_numpy())
 return 12*(np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0))-radius
def grouping(q):
 groups={}
 for name,cols in [('game',['game_pk']),('actor',['actor']),('team',['team']),('game_team',['game_pk','team'])]:
  idx=pd.MultiIndex.from_frame(q[cols]) if len(cols)>1 else pd.Index(q[cols[0]].astype(str))
  codes,ids=pd.factorize(idx,sort=True)
  ids=[str(v) for v in ids]
  mat=sparse.csr_matrix((np.ones(len(q)),(np.arange(len(q)),codes)),shape=(len(q),len(ids)))
  groups[name]=(mat,ids)
 return groups
def component_cov(s):
 n=len(s)
 return s.T@s*n/(n-1) if n>1 else np.full((s.shape[1],s.shape[1]),np.nan)
def candidates(sums):
 cov={k:component_cov(v) for k,v in sums.items() if len(v)>1}
 if all(k in cov for k in ['game','team','game_team']):cov['game_team_two_way']=cov['game']+cov['team']-cov['game_team']
 return cov
def inference(values,sums,bounded=False,only_game=False):
 vals=np.atleast_1d(values);cov=candidates(sums)
 if only_game:cov={k:v for k,v in cov.items() if k=='game'}
 if not cov:return [dict(estimate=v,se=np.nan,ci_low=np.nan,ci_high=np.nan) for v in vals]
 variance=np.maximum.reduce([np.diag(v) for v in cov.values()]);variance=np.maximum(variance,0)
 cluster_n=[len(sums[k]) for k in (['game'] if only_game else ['game','actor','team']) if k in sums and len(sums[k])>1]
 df=min(cluster_n)-1;critical=t.ppf(.975,df);rows=[]
 for j,v in enumerate(vals):
  se=np.sqrt(variance[j]);lo=v-critical*se;hi=v+critical*se
  if bounded and 0<v<1:
   eta=np.log(v/(1-v));sl=se/(v*(1-v));lo=1/(1+np.exp(np.clip(-eta+critical*sl,-700,700)));hi=1/(1+np.exp(np.clip(-eta-critical*sl,-700,700)))
  r=dict(estimate=float(v),se=float(se),ci_low=float(lo),ci_high=float(hi),df=df)
  for k,c in cov.items():r['se_'+k]=float(np.sqrt(max(c[j,j],0)))
  rows.append(r)
 return rows
def raw_pair(q,mask,ycol='attempt',only_game=False):
 sub=q.loc[np.asarray(mask)].reset_index(drop=True);y=sub[ycol].to_numpy(float);n=len(sub);z=sub.last.to_numpy(bool)
 rows=[];infs=[]
 for state in [0,1]:
  m=z==state;nn=m.sum();value=y[m].mean() if nn else np.nan
  inf=np.where(m,(y-value)/nn,0) if nn else np.zeros(n)
  rows.append(dict(bank=1 if state else 2,n=int(nn),requests=int(y[m].sum()),games=int(sub.loc[m,'game_pk'].nunique()),estimate=value,degenerate=not nn or y[m].sum() in [0,nn]))
  infs.append(inf)
 if n and all(r['n'] for r in rows):
  a=np.column_stack(infs);a=np.column_stack([a,a[:,1]-a[:,0]])
  gp=grouping(sub);sums={k:np.asarray(g.T@a) for k,(g,_) in gp.items()}
  ci=inference([rows[0]['estimate'],rows[1]['estimate'],rows[1]['estimate']-rows[0]['estimate']],sums,only_game=only_game)
  for j,r in enumerate(rows):
   r.update({k:v for k,v in ci[j].items() if k!='estimate'})
   if not r['degenerate']:
    eta=np.log(r['estimate']/(1-r['estimate']));half=t.ppf(.975,r['df'])*r['se']/(r['estimate']*(1-r['estimate']))
    r['ci_low']=float(1/(1+np.exp(np.clip(-eta+half,-700,700))));r['ci_high']=float(1/(1+np.exp(np.clip(-eta-half,-700,700))))
   if r['degenerate']:r['ci_low']=r['ci_high']=r['se']=np.nan
  delta=ci[2]
  if any(r['degenerate'] for r in rows):delta.update(ci_low=np.nan,ci_high=np.nan,se=np.nan,uncertainty_status='zero/all events in a raw state; cluster interval unavailable')
  else:delta['uncertainty_status']='working clustered interval'
 else:sums={};delta=dict(estimate=np.nan,se=np.nan,ci_low=np.nan,ci_high=np.nan,uncertainty_status='missing availability state')
 return rows,delta,sums
