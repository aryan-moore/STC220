from pathlib import Path
import os,sys,json,importlib.util
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
OUT=Path(__file__).resolve().parents[1];ROOT=Path(__file__).resolve().parents[3];R=OUT/'results';F=OUT/'figures';SEED=2201209
os.environ['MPLCONFIGDIR']=str(OUT/'audit/mplconfig')
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.linalg import solve,cho_factor,cho_solve
from scipy.stats import t,f as fdist
from sklearn.preprocessing import OneHotEncoder
import warnings
warnings.filterwarnings('ignore',message='Found unknown categories')
spec=importlib.util.spec_from_file_location('previous_abs',Path(__file__).resolve().parent/'previous_geometry.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
geo=old.geo;PITCH=old.PITCH;HIST=old.HIST;K=['game_pk','at_bat_number','pitch_number']
def save(n,x):pd.DataFrame(x).to_csv(R/f'{n}.csv',index=False)
def dump(n,x):(R/f'{n}.json').write_text(json.dumps(x,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))+'\n')
def prepare(q):
 q=q.copy().reset_index(drop=True);q['day']=(pd.to_datetime(q.game_date)-pd.Timestamp('2026-03-25')).dt.days/100;q['progress']=(q.inning-5)/4;q['lateclose']=(q.inning.ge(7)&q.score_own.abs().le(2)).astype(int);q['score_band']=np.select([q.score_own.lt(-2),q.score_own.gt(2)],[-1,1],0)
 return q
def load():
 q=prepare(pd.read_pickle(ROOT/'ABS_FIVE_FOCUSED_2026_12_08/results/analysis_cache.pkl.gz'));s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');a=set(s.loc[s.split.eq('exploration'),'game_pk']);b=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert len(b)==483 and set(q.game_pk)<=a and not set(q.game_pk)&b and not q.duplicated(K).any();return q
class Design:
 def __init__(self,q,pooled=False,interaction=True,team_slopes=False,context_interactions=False,origin=False,pitch=False):
  self.pooled=pooled;self.interaction=interaction;self.team_slopes=team_slopes;self.context_interactions=context_interactions;self.origin=origin;self.pitch=pitch
  self.cats=['count','inning','outs_when_up','bases','team','stand','p_throws','edge']+(['pitch_type'] if pitch else [])
  self.enc=OneHotEncoder(handle_unknown='ignore',drop='first',sparse_output=False).fit(q[self.cats].astype(str));self.teams=sorted(q.team.unique())
  self.nums=['score_own','home','day']+HIST+(['lateclose'] if context_interactions else [])+(['elapsed_eligible','elapsed_physical','failure_inning'] if origin else [])+(PITCH if pitch else [])
  z=self.numeric(q);self.med=np.nanmedian(z,axis=0);self.med=np.nan_to_num(self.med)
  a,n,p=self.raw(q);self.keep=(a.std(0)>1e-10)|np.array([x.endswith('intercept') for x in n]);self.names=[x for x,k in zip(n,self.keep) if k];self.pen=np.array(p,float)[self.keep];a=a[:,self.keep];self.mean=a.mean(0);self.scale=a.std(0)
  self.mean[self.pen==0]=0;self.scale[self.pen==0]=1;self.scale[self.scale<1e-10]=1
 def numeric(self,q):
  z=q[self.nums].copy();z['score_own']=z.score_own.clip(-5,5)
  for c in HIST:
   if c in z:z[c]=np.log1p(z[c].clip(lower=0))
  if 'elapsed_physical' in z:z['elapsed_physical']=np.log1p(z.elapsed_physical)
  return z.to_numpy(float)
 def raw(self,q):
  g=geo(q);cat=self.enc.transform(q[self.cats].astype(str));num=self.numeric(q);miss=np.isnan(num);num=np.where(miss,self.med,num)
  a=np.column_stack([np.ones(len(q)),g,cat,num,miss,q.other_inventory.eq(1),q.exhausted]);n=['intercept']+[f'geo{i}' for i in range(g.shape[1])]+self.enc.get_feature_names_out().tolist()+self.nums+['missing:'+x for x in self.nums]+['opp_one','exhausted'];p=[0]+[1]*(a.shape[1]-1);p[-1]=0
  role=q.role.eq('Defense').to_numpy(float)
  if self.pooled:a=np.column_stack([a*(1-role[:,None]),a*role[:,None]]);n=['Batter:'+x for x in n]+['Defense:'+x for x in n];p=p*2
  if self.team_slopes:
   cols=[]
   for r in ['Batter','Defense']:
    for tm in self.teams:cols.append((q.team.eq(tm)&q.role.eq(r)).to_numpy(float)*q['last'].to_numpy());n.append(f'inventory:{r}:{tm}');p.append(0)
   a=np.column_stack([a,*cols])
  else:
   a=np.column_stack([a,q['last']]);n+=['last'];p+=[0]
   if self.pooled and self.interaction:a=np.column_stack([a,q['last']*role]);n+=['role_last'];p+=[0]
  if self.context_interactions:
   a=np.column_stack([a,q['last']*q.progress,q['last']*q.lateclose,q['last']*role*q.progress,q['last']*role*q.lateclose]);n+=['last_progress','last_close','role_last_progress','role_last_close'];p+=[0]*4
  return a,n,p
 def transform(self,q):return (self.raw(q)[0][:,self.keep]-self.mean)/self.scale
class Fit:
 def __init__(self,q,y='attempt',weights=None,design=None,start=None,**kw):
  self.q=q.reset_index(drop=True);self.d=design or Design(self.q,**kw);self.x=self.d.transform(self.q);self.y=self.q[y].to_numpy(float);self.w=np.ones(len(q)) if weights is None else np.asarray(weights);pen=self.d.pen
  b=np.zeros(self.x.shape[1]) if start is None else start.copy()
  if start is None:
   for j,n in enumerate(self.d.names):
    if n.endswith('intercept'):b[j]=np.log((self.w@self.y+.5)/(self.w.sum()-self.w@self.y+.5))
  def objective(b):
   e=self.x@b;p=expit(e);return self.w@(np.logaddexp(0,e)-self.y*e)+.5*(pen*b)@b,self.x.T@(self.w*(p-self.y))+pen*b
  for it in range(60):
   loss,grad=objective(b)
   if abs(grad).max()<2e-5:break
   p=expit(self.x@b);h=self.x.T@(self.x*(self.w*p*(1-p))[:,None])+np.diag(pen);step=solve(h,grad,assume_a='pos');rate=1
   while objective(b-rate*step)[0]>loss-1e-4*rate*(grad@step)+1e-8:
    rate/=2
    if rate<1e-9:break
   b-=rate*step
  self.b=b;self.p=expit(self.x@b);self.h=self.x.T@(self.x*(self.w*self.p*(1-self.p))[:,None])+np.diag(pen);self.cf=cho_factor(self.h);self.gradient=abs(objective(b)[1]).max();assert self.gradient<2e-4,(self.gradient,it)
 def predict(self,q):return expit(self.d.transform(q)@self.b)
 def influence(self,g):
  g=np.asarray(g);g=g[:,None] if g.ndim==1 else g;a=(self.x@cho_solve(self.cf,g))*(self.w*(self.y-self.p))[:,None];return a-a.mean(0)
def sums(a,q,cols):
 a=np.asarray(a);a=a[:,None] if a.ndim==1 else a;c,u=pd.factorize(pd.MultiIndex.from_frame(q[cols]));v=np.zeros((len(u),a.shape[1]));np.add.at(v,c,a);return v
def covariance(a,q,cols):
 b=sums(a,q,cols);return b.T@b*len(b)/(len(b)-1)
def covariances(a,q):
 g=covariance(a,q,['game_pk']);out={'game':g}
 for col in ['team','catcher','pitcher']:out['game_'+col]=g+covariance(a,q,[col])-covariance(a,q,['game_pk',col])
 return out
def psd(c):
 v,u=np.linalg.eigh(c);return (u*np.maximum(v,1e-12))@u.T
def interval(v,a,q,df=29):
 c=covariances(a,q);se=max(np.sqrt(max(x[0,0],0)) for x in c.values());h=t.ppf(.975,df)*se;return dict(estimate=float(v),se=float(se),low=float(v-h),high=float(v+h),p=float(2*t.sf(abs(v/se),df)) if se else 1.)
def bootstrap_summary(value,draws,df=29):
 draws=np.asarray(draws);se=float(np.nanstd(draws,ddof=1));h=t.ppf(.975,df)*se
 return dict(estimate=float(value),se=se,low=float(min(value-h,np.nanquantile(draws,.025))),high=float(max(value+h,np.nanquantile(draws,.975))),p=float(2*t.sf(abs(value/se),df)) if se else 1.)
def losses(y,p):
 eps=np.finfo(float).eps;p=np.clip(p,eps,1-eps);return -y*np.log(p)-(1-y)*np.log1p(-p)
def prediction_intervals(q,y,p0,p1,label,B=2000):
 rng=np.random.default_rng(SEED);rows=[]
 for metric,d in [('logloss',losses(y,p0)-losses(y,p1)),('brier',(y-p0)**2-(y-p1)**2)]:
  v=d.mean();r=interval(v,(d-v)/len(d),q);g=pd.DataFrame({'game':q.game_pk,'d':d,'n':1}).groupby('game').sum();ix=rng.integers(0,len(g),(B,len(g)));draw=g.d.to_numpy()[ix].sum(1)/g.n.to_numpy()[ix].sum(1);r['game_low']=float(np.quantile(draw,.025));r['game_high']=float(np.quantile(draw,.975));r['low']=min(r['low'],r['game_low']);r['high']=max(r['high'],r['game_high']);r['low90']=min(v-t.ppf(.95,29)*r['se'],float(np.quantile(draw,.05)));r['high90']=max(v+t.ppf(.95,29)*r['se'],float(np.quantile(draw,.95)));rows.append(dict(comparison=label,metric=metric,**r))
 return rows
