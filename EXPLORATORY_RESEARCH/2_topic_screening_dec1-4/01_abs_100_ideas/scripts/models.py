"""Reusable exploratory associations; no identity duplication or optimal-policy claims."""
from common import *
from scipy.linalg import eigh
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
BASE=dynamic('validated_absorption','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py')

def nuisance(q,omit=(),geometry='signed',rich=False):
 omit=set(omit);parts=[];names=[]
 def add(v,n):parts.append(np.asarray(v,float)[:,None]);names.append(n)
 cats={'count':'count_stand','inning':'inning','outs':'outs_when_up','bases':'bases','score':'own_score','month':'month','type':'pitch_type','hand':'stand','throws':'p_throws','inventory':'own_inventory','opponent_inventory':'other_inventory','team':'team','park':'venue_id','starter':'starter'}
 for block,c in cats.items():
  if block in omit or c not in q:continue
  v=q[c]
  if block=='score':v=v.clip(-5,5)
  v=v.fillna('Missing').astype(str)
  for level in sorted(v.unique())[1:]:add(v.eq(level),c+'='+level)
 if 'role' not in omit and 'role' in q and q.role.nunique()>1:
  for level in sorted(q.role.unique())[1:]:add(q.role.eq(level),'role='+level)
 for key,v in [('workload',q.workload/100),('pa_pitch',q.pa_pitch/10),('zone_height',(q.sz_top-q.sz_bot).fillna(2))]:
  if key not in omit:add(v,key)
 if 'workload' not in omit:add((q.workload/100)**2,'workload_sq')
 if geometry:
  d=q.margin.clip(-8,8).to_numpy(float)/8
  if geometry=='absolute':d=abs(d)
  add(d,'boundary_distance')
  for knot in ([-3,-1,-.5,0,.5,1,3] if geometry=='signed' else [.5,1,2,3]):add(np.maximum(d-knot/8,0),'hinge'+str(knot))
  if geometry=='signed':add(d>0,'estimated_wrong')
  if 'sector' not in omit:
   sec=q.sector.fillna('Missing')
   for level in sorted(sec.unique())[1:]:add(sec.eq(level),'sector='+level)
  x=q.plate_x.to_numpy(float)/2;z=q.z_norm.to_numpy(float)-.5
  for n,v in [('x',x),('z',z),('x2',x*x),('z2',z*z),('xz',x*z)]:add(v,n)
  if rich:
   for n,v in [('x3',x**3),('z3',z**3),('x2z',x*x*z),('xz2',x*z*z),('x2z2',x*x*z*z)]:add(v,n)
 if 'speed' not in omit:
  speed=(q.release_speed.fillna(90)-90)/10;add(speed,'speed');add(speed**2,'speed_sq')
 return np.column_stack(parts) if parts else np.zeros((len(q),0)),names

def cov(score,q,correction=1):
 def one(group):
  g,n,c=BASE.grouper(group);s=g.T@score
  return s.T@s*len(n)/(len(n)-1)*correction if len(n)>1 else np.full((score.shape[1],score.shape[1]),np.nan)
 vg=one(q.game_pk);va=one(q.actor);vi=one(pd.MultiIndex.from_frame(q[['game_pk','actor']]));vt=one(q.team)
 vtwo=vg+va-vi
 se=np.sqrt(np.maximum.reduce([np.diag(vg),np.diag(va),np.diag(vtwo),np.diag(vt)]))
 return se,dict(game=vg,actor=va,team=vt,two_way=vtwo)

def fit(q,features,outcomes=('attempt',),omit=(),geometry='signed',fe=('actor','other_actor'),rich=False,stage='primary',label='',contrasts=None):
 f=q.copy()
 ex=pd.DataFrame({k:np.asarray(v) for k,v in features.items()},index=f.index)
 good=np.isfinite(ex.to_numpy(float)).all(axis=1)&np.isfinite(f[list(outcomes)].to_numpy(float)).all(axis=1)
 if geometry:good&=np.isfinite(f[['margin','plate_x','z_norm']].to_numpy(float)).all(axis=1)
 f=f.loc[good].copy().reset_index(drop=True);ex=ex.loc[good].reset_index(drop=True)
 names=list(ex);nc=len(names)
 if not len(f):return pd.DataFrame([dict(model=label,stage=stage,status='Empty sample')])
 zz,nn=nuisance(f,omit,geometry,rich)
 x=np.column_stack([ex.to_numpy(float),zz]);p=x.shape[1]
 if not fe:x=np.column_stack([x,np.ones(len(f))]);p=x.shape[1]
 block=np.column_stack([x,f[list(outcomes)].to_numpy(float)])
 if fe:block,ad=BASE.absorb(block,[f[g] for g in fe])
 else:ad=dict(fe_levels=[],error=0)
 x,y=block[:,:p],block[:,p:]
 gram=x.T@x;val,vec=eigh(gram);use=val>max(val.max(),1)*1e-10
 inv=(vec[:,use]/val[use])@vec[:,use].T;beta=inv@(x.T@y);res=y-x@beta
 df_res=len(f)-sum(ad['fe_levels'])-int(use.sum())
 if df_res<30:return pd.DataFrame([dict(model=label,stage=stage,n=len(f),status='Insufficient residual degrees of freedom')])
 factor=(len(f)-1)/df_res;df=min(f.game_pk.nunique(),f.actor.nunique(),f.team.nunique())-1
 if contrasts is None:contrasts={n:np.eye(nc)[i] for i,n in enumerate(names)}
 rows=[]
 for term,v0 in contrasts.items():
  v=np.r_[np.asarray(v0,float),np.zeros(p-nc)]
  unidentified=np.linalg.norm(v-inv@gram@v)>1e-5
  for j,outcome in enumerate(outcomes):
   r=dict(model=label,stage=stage,term=term,outcome=outcome,n=len(f),games=f.game_pk.nunique(),actors=f.actor.nunique(),teams=f.team.nunique(),events=int(f[outcome].sum()) if f[outcome].isin([0,1]).all() else np.nan,base_rate=f[outcome].mean(),parameters=int(use.sum()),fe_levels=sum(ad['fe_levels']),df=df,condition=val[use].max()/val[use].min(),geometry=geometry or 'none',fixed_effects=';'.join(fe),omitted_blocks=';'.join(omit))
   if unidentified:r.update(status='Exposure not identified after controls',estimate=np.nan,se=np.nan,ci_low=np.nan,ci_high=np.nan,p_value=np.nan)
   else:
    b=float(v@beta[:,j]);score=(x@(inv@v))*res[:,j];se,covs=cov(score[:,None],f,factor);se=float(se[0])
    rare=f[outcome].isin([0,1]).all() and min(f[outcome].sum(),len(f)-f[outcome].sum())<20
    valid=not rare and df>=19 and se>0
    crit=t.ppf(.975,df)
    r.update(estimate=b,se=se,ci_low=b-crit*se if valid else np.nan,ci_high=b+crit*se if valid else np.nan,p_value=2*t.sf(abs(b/se),df) if valid else np.nan,mde80=(crit+.84)*se,status='Estimated' if valid else 'Sparse; descriptive only',se_game=float(np.sqrt(covs['game'][0,0])),se_actor=float(np.sqrt(covs['actor'][0,0])),se_team=float(np.sqrt(covs['team'][0,0])),exposure_mean=float(np.mean(ex.iloc[:,0])) if nc==1 else np.nan)
   rows.append(r)
 return pd.DataFrame(rows)

def scalar_screen(q,feature,exposure_name,outcome,omit=(),geometry='signed',fe=('actor','other_actor'),label='',rich=False,stage='primary'):
 return fit(q,{exposure_name:feature},[outcome],omit,geometry,fe,rich,stage,label)

def simple_rate(q,y):
 f=q.dropna(subset=[y]);v=f[y].to_numpy(float);m=v.mean();score=(v-m)/len(f)
 se,_=cov(score[:,None],f);se=float(se[0]);df=min(f.game_pk.nunique(),f.actor.nunique(),f.team.nunique())-1
 return dict(n=len(f),games=f.game_pk.nunique(),actors=f.actor.nunique(),events=int(v.sum()) if set(v)<={0,1} else np.nan,estimate=m,se=se,ci_low=m-t.ppf(.975,df)*se,ci_high=m+t.ppf(.975,df)*se)
