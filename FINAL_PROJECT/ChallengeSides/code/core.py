from pathlib import Path
import os,sys,json
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];T=OUT/'tables';V=OUT/'verification';SEED=2201210
sys.path.insert(0,str(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts'))
import common as prev
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.linalg import cho_solve
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.stats import t,f as fdist
from sklearn.preprocessing import OneHotEncoder
os.environ['MPLCONFIGDIR']=str(V/'mplconfig')
K=prev.K;geo=prev.geo;load=prev.load
def save(n,x):pd.DataFrame(x).to_csv(T/f'{n}.csv',index=False)
def dump(n,x):(V/f'{n}.json').write_text(json.dumps(x,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else str(v))+'\n')
class Design(prev.Design):
 def __init__(self,q,variant='primary',team_slopes=False):
  self.variant=variant;self.pooled=True;self.interaction=True;self.team_slopes=team_slopes;self.context_interactions=variant=='progression';self.origin=False;self.pitch=False
  self.cats=['count','inning','outs_when_up','bases','team','stand','p_throws','edge']+(['month'] if variant=='month' else [])+(['score_band'] if variant=='score_bands' else [])
  self.enc=OneHotEncoder(handle_unknown='ignore',drop='first',sparse_output=False).fit(q[self.cats].astype(str));self.teams=sorted(q.team.unique())
  self.nums=['home']+([] if variant=='score_bands' else ['score_own'])+([] if variant=='month' else ['day'])+([] if variant=='no_history' else prev.HIST)+(['lateclose'] if self.context_interactions else [])
  z=self.numeric(q);self.med=np.nanmedian(z,axis=0);self.med=np.nan_to_num(self.med);a,n,p=self.raw(q);self.keep=(a.std(0)>1e-10)|np.array([x.endswith('intercept') for x in n]);self.names=[x for x,k in zip(n,self.keep) if k];self.pen=np.array(p,float)[self.keep];a=a[:,self.keep];self.mean=a.mean(0);self.scale=a.std(0);self.mean[self.pen==0]=0;self.scale[self.pen==0]=1;self.scale[self.scale<1e-10]=1
 def numeric(self,q):
  z=q[self.nums].copy()
  if 'score_own' in z:z['score_own']=z.score_own.clip(-5,5)
  for c in prev.HIST:
   if c in z:z[c]=np.log1p(z[c].clip(lower=0))
  return z.to_numpy(float)
 def raw(self,q):
  a,n,p=super().raw(q)
  if self.variant=='quadratic_time':
   role=q.role.eq('Defense').to_numpy(float);a=np.column_stack([a,q.day**2*(1-role),q.day**2*role]);n+=['Batter:day_squared','Defense:day_squared'];p+=[1,1]
  if self.variant=='distance_extension':
   role=q.role.eq('Defense').to_numpy(float)
   for label,mask in [('border',q.M.between(-1,1)),('favorable',q.M.gt(1))]:
    a=np.column_stack([a,mask,role*mask,q['last']*mask,q['last']*role*mask]);n+=['region_'+label,'role_region_'+label,'last_'+label,'role_last_'+label];p+=[1,1,0,0]
  return a,n,p
class Participants:
 def __init__(self,q,base):
  self.base=base;self.enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True).fit(pd.DataFrame({'participant':q.role+':'+q.actor.astype(str)}));self.names=base.names+self.enc.get_feature_names_out().tolist();self.pen=np.r_[base.pen,np.repeat(10,len(self.names)-len(base.names))]
 def transform(self,q):return sparse.hstack([sparse.csr_matrix(self.base.transform(q)),self.enc.transform(pd.DataFrame({'participant':q.role+':'+q.actor.astype(str)}))],format='csr')
class SparseFit:
 def __init__(self,q,design,start=None):
  self.q=q.reset_index(drop=True);self.d=design;self.A=design.base.transform(self.q);self.Z=design.enc.transform(pd.DataFrame({'participant':q.role+':'+q.actor.astype(str)}));self.codes=self.Z.indices;self.x=sparse.hstack([sparse.csr_matrix(self.A),self.Z],format='csr');self.y=q.attempt.to_numpy();self.w=np.ones(len(q));pen=design.pen;self.k=self.A.shape[1];b=np.zeros(len(pen))
  if start is not None:b[:len(start)]=start
  for j,n in enumerate(design.names):
   if start is None and n.endswith('intercept'):b[j]=np.log(self.y.mean()/(1-self.y.mean()))
  def obj(b):
   e=self.A@b[:self.k]+b[self.k:][self.codes];p=expit(e);r=p-self.y;grad=np.r_[self.A.T@r,np.bincount(self.codes,weights=r,minlength=len(b)-self.k)]+pen*b;return np.logaddexp(0,e).sum()-self.y@e+.5*(pen*b)@b,grad
  for it in range(60):
   val,g=obj(b)
   if abs(g).max()<2e-5:break
   p=expit(self.A@b[:self.k]+b[self.k:][self.codes]);self.set_hessian(p,pen);step=self.solve_hessian(g);rate=1
   while obj(b-rate*step)[0]>val-1e-4*rate*(g@step)+1e-8:rate/=2
   b-=rate*step
  self.b=b;self.p=expit(self.A@b[:self.k]+b[self.k:][self.codes]);self.set_hessian(self.p,pen);self.gradient=abs(obj(b)[1]).max();assert self.gradient<2e-4
 def set_hessian(self,p,pen):
  w=p*(1-p);aw=self.A*w[:,None];aa=self.A.T@aw+np.diag(pen[:self.k]);self.cross=np.asarray(self.Z.T@aw).T;self.diagonal=np.bincount(self.codes,weights=w,minlength=self.Z.shape[1])+pen[self.k:];self.schur=prev.cho_factor(aa-(self.cross/self.diagonal)@self.cross.T)
 def solve_hessian(self,g):
  if g.ndim==1:
   a=cho_solve(self.schur,g[:self.k]-self.cross@(g[self.k:]/self.diagonal));u=(g[self.k:]-self.cross.T@a)/self.diagonal;return np.r_[a,u]
  a=cho_solve(self.schur,g[:self.k]-self.cross@(g[self.k:]/self.diagonal[:,None]));u=(g[self.k:]-self.cross.T@a)/self.diagonal[:,None];return np.vstack([a,u])
 def influence(self,g):
  g=np.asarray(g);g=g[:,None] if g.ndim==1 else g;v=self.solve_hessian(g);a=self.A@v[:self.k]+v[self.k:][self.codes]
  if a.ndim==1:a=a[:,None]
  a=a*(self.y-self.p)[:,None];return a-a.mean(0)
 def predict(self,q):return expit(self.d.transform(q)@self.b)
def fit(q,variant='primary',design=None,start=None,weights=None,team_slopes=False):
 d=design or Design(q,variant,team_slopes)
 return SparseFit(q,d,start=start) if isinstance(d,Participants) else prev.Fit(q,design=d,start=start,weights=weights)
def exposure(f):
 q=f.q;role=q.role.eq('Defense').to_numpy(float);names=f.d.names;ii=[];cols=[]
 for j,name in enumerate(names):
  if name=='last':factor=np.ones(len(q))
  elif name=='role_last':factor=role
  elif name=='last_progress':factor=q.progress.to_numpy()
  elif name=='last_close':factor=q.lateclose.to_numpy()
  elif name=='role_last_progress':factor=role*q.progress.to_numpy()
  elif name=='role_last_close':factor=role*q.lateclose.to_numpy()
  elif name in ['last_border','role_last_border']:factor=q.M.between(-1,1).to_numpy(float)*(role if name.startswith('role') else 1)
  elif name in ['last_favorable','role_last_favorable']:factor=q.M.gt(1).to_numpy(float)*(role if name.startswith('role') else 1)
  elif name.startswith('inventory:'):
   _,r,tm=name.split(':');factor=(q.role.eq(r)&q.team.eq(tm)).to_numpy(float)
  else:continue
  ii.append(j);cols.append(factor)
 return np.array(ii),np.column_stack(cols)
def components(f,weights):
 idx,L=exposure(f);last=f.q['last'].to_numpy();base=np.asarray(f.x@f.b).ravel()-last*(L@f.b[idx]);values=[];grads=[]
 for role in ['Batter','Defense']:
  w=np.asarray(weights[role]);assert np.isclose(w.sum(),1);pr=[];gg=[]
  for state in [0,1]:
   p=expit(base+state*(L@f.b[idx]));pr.append(float(w@p));v=w*p*(1-p);g=np.asarray(f.x.T@v).ravel();g[idx]+=L.T@((state-last)*v);gg.append(g)
  values.extend(pr);grads.extend(gg)
 pb0,pb1,pd0,pd1=values;gb0,gb1,gd0,gd1=grads
 extra=[pb1-pb0,pd1-pd0,pb1/pb0,pd1/pd0,(pd1-pd0)-(pb1-pb0),(pd1/pd0)/(pb1/pb0)]
 ge=[gb1-gb0,gd1-gd0,gb1/pb0-gb0*pb1/pb0**2,gd1/pd0-gd0*pd1/pd0**2,(gd1-gd0)-(gb1-gb0)]
 ge.append(extra[-1]*(gd1/pd1-gd0/pd0-gb1/pb1+gb0/pb0))
 names=['bat_two','bat_one','def_two','def_one','bat_RD','def_RD','bat_RR','def_RR','RD_difference','RR_ratio'];return names,np.r_[values,extra],np.column_stack(grads+ge)
def summarize(f,weights,label):
 names,values,g=components(f,weights);a=f.influence(g);rows=[]
 for j,(name,v) in enumerate(zip(names,values)):
  r=prev.interval(v,a[:,j],f.q)
  if name in ['bat_RR','def_RR','RR_ratio']:
   rr=prev.interval(np.log(v),a[:,j]/v,f.q);r.update(low=np.exp(rr['low']),high=np.exp(rr['high']),p_null=rr['p'])
  else:r['p_null']=r['p'] if name in ['bat_RD','def_RD','RD_difference'] else np.nan
  r.pop('p',None);rows.append(dict(method=label,quantity=name,**r))
 return rows,a,g
def weights_for(q,mask=None):
 mask=np.ones(len(q),bool) if mask is None else np.asarray(mask);return {r:(q.role.eq(r).to_numpy()&mask).astype(float)/np.sum(q.role.eq(r).to_numpy()&mask) for r in ['Batter','Defense']}
