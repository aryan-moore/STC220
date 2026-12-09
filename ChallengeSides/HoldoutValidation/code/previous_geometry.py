"""Bounded frozen analyses; only audit.py's authorized cached exploration rows."""
from pathlib import Path
import os,sys,json,warnings
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
os.environ['MPLCONFIGDIR']=str(Path(__file__).resolve().parents[1]/'audit/mplconfig')
import numpy as np,pandas as pd
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.special import expit
from scipy.stats import t,spearmanr
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import log_loss,brier_score_loss
from scipy.optimize import minimize
from scipy.linalg import solve
import patsy
warnings.filterwarnings('ignore',message='Found unknown categories')
warnings.filterwarnings('ignore',category=FutureWarning)
OUT=Path(__file__).resolve().parents[1];ROOT=Path(__file__).resolve().parents[3];R=OUT/'results';SEED=2201208
def save(n,x):
 z=pd.DataFrame(x)
 if n=='estimates':z=z.drop(columns=['p'],errors='ignore')
 z.to_csv(R/f'{n}.csv',index=False)
def dump(n,x):(R/f'{n}.json').write_text(json.dumps(x,indent=2,default=lambda v:float(v) if np.isscalar(v) else str(v)))
def bs(x,knots,lo,hi):return np.asarray(patsy.bs(np.clip(x,lo,hi),knots=knots,degree=3,include_intercept=False,lower_bound=lo,upper_bound=hi))
def geo(q):return np.column_stack([bs(q.M,[-3,-1,0,1,3],-12,12),bs(q.x_norm,[-1,0,1],-2.5,2.5),bs(q.z_norm,[0,.5,1],-.75,1.75),q.x_norm.clip(-2.5,2.5)*q.z_norm.clip(-.75,1.75)])
CATS=['count','inning','outs_when_up','bases','team','month','stand','p_throws','edge']
HIST=['own_successes','opp_successes','opportunities_before','since_review_opportunities']
PITCH=['release_speed','release_spin_rate','pfx_x','pfx_z','release_pos_x','release_pos_z','release_extension','haa_deg','vaa_deg']
class Design:
 def __init__(self,q,kind='B',ids=(),opp=True,pooled=False,interaction=False,history=True,origin=False):
  self.kind=kind;self.ids=ids;self.opp=opp;self.pooled=pooled;self.interaction=interaction;self.history=history;self.origin=origin
  self.cats=CATS.copy() if kind!='A' else ['edge']
  if kind in ['C','D']:self.cats+=['pitch_type']
  self.enc=OneHotEncoder(handle_unknown='ignore',drop='first',sparse_output=False).fit(q[self.cats].astype(str))
  self.nums=[] if kind=='A' else ['score_own','home']+(HIST if history else [])
  if kind in ['C','D']:self.nums+=PITCH
  if origin:self.nums+=['elapsed_eligible','elapsed_physical','failure_inning']
  self.medians=q[self.nums].median().fillna(0) if self.nums else None
  self.idenc=OneHotEncoder(handle_unknown='ignore',sparse_output=True).fit(q[list(ids)].astype(str)) if ids else None
  a,names,pen=self.raw_dense(q);self.mean=a.mean(0);self.scale=a.std(0);keep=(self.scale>1e-9)|np.array([n.endswith('intercept') for n in names])
  self.keep=keep;self.names=[n for n,k in zip(names,keep) if k];self.pen=np.array(pen)[keep]
  self.mean=self.mean[keep];self.scale=self.scale[keep]
  for j,(n,penalty) in enumerate(zip(self.names,self.pen)):
   if penalty==0:self.mean[j]=0;self.scale[j]=1
  self.scale[self.scale<1e-9]=1
  if ids:self.names+=self.idenc.get_feature_names_out().tolist();self.pen=np.r_[self.pen,np.repeat(10,len(self.names)-len(self.pen))]
 def raw_dense(self,q):
  a=[np.ones((len(q),1)),geo(q),self.enc.transform(q[self.cats].astype(str))];n=['intercept']+[f'geo{i}' for i in range(a[1].shape[1])]+self.enc.get_feature_names_out().tolist();pen=[0]+[1]*(len(n)-1)
  if self.nums:
   z=q[self.nums].copy()
   if 'score_own' in z:z['score_own']=z.score_own.clip(-5,5)
   for c in HIST:
    if c in z:z[c]=np.log1p(z[c].clip(lower=0))
   # Medians computed from raw training values; monotonic history has no missing values.
   med=self.medians.copy()
   for c in HIST:
    if c in med:med[c]=np.log1p(max(med[c],0))
   a += [z.fillna(med).to_numpy(),z.isna().to_numpy(float)];n+=self.nums+['missing:'+c for c in self.nums];pen += [1]*(2*len(self.nums))
  if self.kind!='A':
   a.append(q.other_inventory.eq(1).to_numpy(float)[:,None]);n+=['opp_one'];pen+=[1]
   if self.opp:a.append(q.exhausted.to_numpy(float)[:,None]);n+=['exhausted'];pen+=[0]
  base=np.column_stack(a)
  if self.pooled:
   role=q.role.eq('Defense').to_numpy(float);base=np.column_stack([base*(1-role[:,None]),base*role[:,None]]);n=['Batter:'+x for x in n]+['Defense:'+x for x in n];pen=pen*2
  if self.kind!='A':base=np.column_stack([base,q['last']]);n+=['last'];pen+=[0]
  if self.interaction:base=np.column_stack([base,q['last']*q.role.eq('Defense')]);n+=['role_last'];pen+=[0]
  if self.origin:base=np.column_stack([base,q.offense_origin]);n+=['offense_origin'];pen+=[0]
  return base,n,pen
 def transform(self,q):
  a=self.raw_dense(q)[0][:,self.keep];x=(a-self.mean)/self.scale
  if self.ids:x=sparse.hstack([sparse.csr_matrix(x),self.idenc.transform(q[list(self.ids)].astype(str))],format='csr')
  return x
def hessian(x,p,pen):
 w=p*(1-p)
 return (x.T@x.multiply(w[:,None])+sparse.diags(pen,dtype=float)).tocsc() if sparse.issparse(x) else x.T@(x*w[:,None])+np.diag(pen)
def linsolve(h,g):return spsolve(h,g) if sparse.issparse(h) else solve(h,g,assume_a='pos')
class Fit:
 def __init__(self,q,y='attempt',**kw):
  self.q=q.reset_index(drop=True);self.d=Design(self.q,**kw);self.x=self.d.transform(self.q);self.y=self.q[y].to_numpy(float);self.pen=self.d.pen
  def fun(b):
   eta=self.x@b;return np.logaddexp(0,eta).sum()-self.y@eta+.5*(self.pen*b)@b,np.asarray(self.x.T@(expit(eta)-self.y)).ravel()+self.pen*b
  b=np.zeros(self.x.shape[1])
  for j,n in enumerate(self.d.names):
   if n.endswith('intercept'):b[j]=np.log(self.y.mean()/(1-self.y.mean()))
  for it in range(60):
   loss,g=fun(b)
   if abs(g).max()<1e-5:break
   p=expit(self.x@b);h=hessian(self.x,p,self.pen);step=linsolve(h,g);rate=1
   while fun(b-rate*step)[0]>loss-1e-4*rate*(g@step)+1e-8:
    rate/=2
    if rate<1e-9:break
   b-=rate*step
  self.b=b;self.p=expit(self.x@b);self.h=hessian(self.x,self.p,self.pen);self.grad=abs(fun(b)[1]).max()
  assert self.grad<1e-4,('convergence',self.grad,it)
  diagnostics.append(dict(n=len(q),events=self.y.sum(),features=len(b),gradient=self.grad,iterations=it,**{k:str(v) for k,v in kw.items()}))
 def predict(self,q):return expit(self.d.transform(q)@self.b)
 def influence(self,g):
  g=np.asarray(g);g=g[:,None] if g.ndim==1 else g;v=linsolve(self.h,g);v=v[:,None] if v.ndim==1 else v
  a=np.asarray(self.x@v)*(self.y-self.p)[:,None];return a-a.mean(0)
 def coefficient(self,name):
  j=self.d.names.index(name);g=np.zeros(len(self.b));g[j]=1;return ci(self.b[j],self.influence(g)[:,0],self.q)
def clvar(a,q,cols):
 idx=pd.MultiIndex.from_frame(q[cols]);c,levels=pd.factorize(idx);b=np.bincount(c,weights=a,minlength=len(levels));return b@b*len(b)/max(len(b)-1,1)
def variance(a,q):
 a=a-np.mean(a);v=clvar(a,q,['game_pk']);vv=[v]
 for c in ['team','catcher','pitcher']:
  if c in q:vv.append(v+clvar(a,q,[c])-clvar(a,q,['game_pk',c]))
 return max(vv)
def ci(v,a,q):
 se=np.sqrt(max(variance(a,q),0));crit=t.ppf(.975,29);h=crit*se
 return dict(estimate=float(v),se=float(se),low=float(v-h),high=float(v+h),p=float(2*t.sf(abs(v/se),29)) if se else 1.)
def standardized(f,q,variable='last',weights=None):
 q=q.reset_index(drop=True);w=np.ones(len(q)) if weights is None else np.asarray(weights);w=w/w.sum();xs=[];ps=[];gs=[];ds=[]
 for value in [1,0]:
  z=q.copy();z[variable]=value
  if variable=='exhausted':z['other_inventory']=np.where(value==1,0,np.where(q.other_inventory.gt(0),q.other_inventory,1))
  x=f.d.transform(z);p=expit(x@f.b);v=w@p;xs.append(x);ps.append(p);gs.append(np.asarray(x.T@(w*p*(1-p))).ravel());ds.append(w*(p-v))
 p1=w@ps[0];p0=w@ps[1];g1,g0=gs;d1,d0=ds
 vals=[p1,p0,p1-p0,p1/p0];grads=[g1,g0,g1-g0,g1/p0-g0*p1/p0**2];direct=[d1,d0,d1-d0,d1/p0-d0*p1/p0**2]
 rows=[];infs=[]
 # Direct target uncertainty needs alignment when q is a subset of the fit population.
 keys=['game_pk','at_bat_number','pitch_number'];index=pd.MultiIndex.from_frame(f.q[keys]);ix=index.get_indexer(pd.MultiIndex.from_frame(q[keys]));assert (ix>=0).all()
 for name,v,g,d in zip(['p1','p0','difference','ratio'],vals,grads,direct):
  a=f.influence(g)[:,0];np.add.at(a,ix,d);rows.append(dict(quantity=name,**ci(v,a,f.q)));infs.append(a)
 return rows,infs
def losses(y,p):p=np.clip(p,1e-12,1-1e-12);return -y*np.log(p)-(1-y)*np.log1p(-p)
def paired(q,y,p0,p1,label):
 rows=[];rng=np.random.default_rng(SEED)
 for metric,d in [('logloss',losses(y,p0)-losses(y,p1)),('brier',(y-p0)**2-(y-p1)**2)]:
  a=(d-d.mean())/len(d);r=ci(d.mean(),a,q);per=pd.DataFrame({'g':q.game_pk,'s':d,'n':1}).groupby('g').sum();ix=rng.integers(0,len(per),(2000,len(per)));draw=per.s.to_numpy()[ix].sum(1)/per.n.to_numpy()[ix].sum(1)
  r.update(bootstrap_low=float(np.quantile(draw,.025)),bootstrap_high=float(np.quantile(draw,.975)),low90=float(d.mean()-t.ppf(.95,29)*r['se']),high90=float(d.mean()+t.ppf(.95,29)*r['se']))
  r['low']=min(r['low'],r['bootstrap_low']);r['high']=max(r['high'],r['bootstrap_high']);r['low90']=min(r['low90'],float(np.quantile(draw,.05)));r['high90']=max(r['high90'],float(np.quantile(draw,.95)))
  rows.append(dict(comparison=label,metric=metric,**r))
 return rows
def calibration(y,p):
 lp=np.log(np.clip(p,1e-9,1-1e-9)/(1-np.clip(p,1e-9,1-1e-9)));x=np.column_stack([np.ones(len(p)),lp])
 def fun(b):e=x@b;return np.logaddexp(0,e).sum()-y@e,x.T@(expit(e)-y)
 return minimize(fun,[0,1],jac=True,method='BFGS').x
diagnostics=[];tests=[]
def main():
 q=pd.read_pickle(R/'analysis_cache.pkl.gz');d=q[q.role.eq('Defense')].reset_index(drop=True);allest=[];predrows=[];metrics=[];reliability=[]
 print('Investigation 1',flush=True)
 for label,z in [('primary',d),('innings4to9',d[d.inning.ge(4)]),('history_restricted',d[d.inning.ge(4)&d.own_successes.le(2)&d.opp_successes.le(2)])]:
  f=Fit(z);r=f.coefficient('exhausted');allest.append(dict(investigation=1,spec=label,quantity='log_OR',n=len(z),**r));ss,_=standardized(f,z,'exhausted');allest += [dict(investigation=1,spec=label,n=len(z),**a) for a in ss]
  if label=='primary':tests.append(dict(investigation=1,test='opponent exhaustion coefficient',p=r['p']))
 save('estimates',allest)
 print('Investigation 2/5 chronological models',flush=True)
 for cutoff,end,label in [('2026-08-01','2026-10-01','primary'),('2026-07-01','2026-08-01','earlier_check')]:
  tr=d[d.game_date.lt(cutoff)].reset_index(drop=True);te=d[d.game_date.ge(cutoff)&d.game_date.lt(end)].reset_index(drop=True);assert not set(tr.game_pk)&set(te.game_pk)
  # Same training/test rows for all nested models, including missing pitch values.
  predictions={}
  for name,kw in [('A',{'kind':'A'}),('B',{}),('C',{'kind':'C'}),('D',{'kind':'D','ids':('catcher','pitcher','batter')}),('B_no_exhaustion',{'opp':False})]:
   f=Fit(tr,**kw);p=f.predict(te);predictions[name]=p;y=te.attempt.to_numpy();cal=calibration(y,p)
   metrics.append(dict(investigation=5 if name!='B_no_exhaustion' else 1,period=label,model=name,n=len(te),games=te.game_pk.nunique(),logloss=log_loss(y,p),brier=brier_score_loss(y,p),calibration_intercept=cal[0],calibration_slope=cal[1],observed=y.mean(),predicted=p.mean()))
   if label=='primary':
    bins=pd.cut(p,[0,.001,.005,.01,.02,.05,.1,.2,.4,.7,1],include_lowest=True)
    for b,ix in pd.Series(np.arange(len(te))).groupby(bins,observed=True):reliability.append(dict(model=name,bin=str(b),n=len(ix),observed=y[ix].mean(),predicted=p[ix].mean()))
   print(label,name,metrics[-1]['logloss'],flush=True)
  for a,b,inv in [('A','B',5),('B','C',5),('C','D',5),('B_no_exhaustion','B',1)]:
   rr=paired(te,te.attempt.to_numpy(),predictions[a],predictions[b],a+'_to_'+b);predrows += [dict(investigation=inv,period=label,**r) for r in rr]
   if inv==5 and a=='B' and label=='primary':tests.append(dict(investigation=5,test='pitch-characteristic logloss improvement',p=rr[0]['p']))
  f0=Fit(tr,y='catcher_attempt');f1=Fit(tr,y='catcher_attempt',ids=('catcher',));y=te.catcher_attempt.to_numpy();p0=f0.predict(te);p1=f1.predict(te)
  rr=paired(te,y,p0,p1,'context_to_catcher');predrows += [dict(investigation=2,period=label,**r) for r in rr]
  if label=='primary':tests.append(dict(investigation=2,test='catcher-history logloss improvement',p=rr[0]['p']))
  for name,p in [('context',p0),('catcher',p1)]:
   ca=calibration(y,p);metrics.append(dict(investigation=2,period=label,model=name,n=len(te),games=te.game_pk.nunique(),logloss=log_loss(y,p),brier=brier_score_loss(y,p),calibration_intercept=ca[0],calibration_slope=ca[1],observed=y.mean(),predicted=p.mean()))
  if label=='primary':
   mask=te.pitcher_attempt.eq(0).to_numpy();predrows += [dict(investigation=2,period='exclude_pitcher_requests_fixed_fit',**r) for r in paired(te[mask],y[mask],p0[mask],p1[mask],'context_to_catcher')]
  save('prediction_comparisons',predrows);save('prediction_metrics',metrics);save('calibration',reliability)
 print('Catcher adjusted repeatability',flush=True)
 early=d[d.game_date.lt('2026-07-01')].reset_index(drop=True);f=Fit(early,y='catcher_attempt');d['expected']=f.predict(d);d['residual']=d.catcher_attempt-d.expected;d['information']=d.expected*(1-d.expected);d['half']=d.game_date.ge('2026-07-01').astype(int)
 ag=d.groupby(['catcher','half']).agg(n=('attempt','size'),g=('game_pk','nunique'),s=('residual','sum'),i=('information','sum')).unstack('half');ok=(ag.n.min(axis=1)>=30)&(ag.g.min(axis=1)>=5)&ag.n.notna().all(axis=1);players=ag.index[ok];effects=ag.s/(ag.i+10);rho=spearmanr(effects.loc[players,0],effects.loc[players,1]).statistic
 dd=d[d.catcher.isin(players)];games=np.sort(dd.game_pk.unique());c=pd.Categorical(dd.catcher,categories=players).codes;g=pd.Categorical(dd.game_pk,categories=games).codes;h=dd['half'].to_numpy();rng=np.random.default_rng(SEED);draw=[];pdraw=[]
 mats=[]
 for half in [0,1]:
  ix=h==half;mats.append([sparse.coo_matrix((dd.loc[ix,col],(g[ix],c[ix])),shape=(len(games),len(players))).tocsr() for col in ['residual','information']])
 for _ in range(2000):
  weights=np.bincount(rng.integers(0,len(games),len(games)),minlength=len(games));u=[np.asarray(weights@a).ravel()/(np.asarray(weights@b).ravel()+10) for a,b in mats];draw.append(spearmanr(*u).statistic)
  ix=rng.integers(0,len(players),len(players));pdraw.append(spearmanr(effects.loc[players,0].to_numpy()[ix],effects.loc[players,1].to_numpy()[ix]).statistic)
 dump('repeatability',dict(n_catchers=len(players),rho=rho,low=min(np.quantile(draw,.025),np.quantile(pdraw,.025)),high=max(np.quantile(draw,.975),np.quantile(pdraw,.975)),game_low=np.quantile(draw,.025),game_high=np.quantile(draw,.975)))
 save('repeatability_effects',[dict(catcher=c,early=effects.loc[c,0],late=effects.loc[c,1],early_n=ag.n.loc[c,0],late_n=ag.n.loc[c,1]) for c in players])
 print('Investigation 3 pooled roles',flush=True)
 q['mband']=pd.cut(q.M,[-np.inf,-1,1,np.inf],labels=False);tab=q.groupby(['role','stage','mband','own_inventory'],observed=True).agg(n=('attempt','size'),g=('game_pk','nunique')).unstack('own_inventory').fillna(0);keep=(tab.n.min(axis=1)>=20)&(tab.g.min(axis=1)>=5);coarse=pd.MultiIndex.from_frame(q[['role','stage','mband']]).isin(tab.index[keep])
 role_results=[]
 for label,z,history in [('primary',q,True),('simple_context',q,False),('coarse_support',q[coarse],True)]:
  f=Fit(z,pooled=True,interaction=True,history=history);r=f.coefficient('role_last');allest.append(dict(investigation=3,spec=label,quantity='log_ratio_OR',n=len(z),**r))
  if label=='primary':tests.append(dict(investigation=3,test='role by inventory interaction',p=r['p']))
  sr=[];ai=[]
  for role in ['Batter','Defense']:
   target=z[z.role.eq(role)];ss,aa=standardized(f,target);sr.append(ss);ai.append(aa);allest += [dict(investigation=3,spec=label,role=role,n=len(target),**a) for a in ss]
   j=f.d.names.index('last');grad=np.zeros(len(f.b));grad[j]=1
   if role=='Defense':grad[f.d.names.index('role_last')]=1
   allest.append(dict(investigation=3,spec=label,role=role,quantity='log_OR',n=len(target),**ci(grad@f.b,f.influence(grad)[:,0],f.q)))
  allest.append(dict(investigation=3,spec=label,quantity='between_role_RD',n=len(z),**ci(sr[1][2]['estimate']-sr[0][2]['estimate'],ai[1][2]-ai[0][2],f.q)))
  r1=sr[1][3]['estimate'];r0=sr[0][3]['estimate'];allest.append(dict(investigation=3,spec=label,quantity='ratio_probability_ratios',n=len(z),**ci(r1/r0,ai[1][3]/r0-ai[0][3]*r1/r0**2,f.q)))
  # Same fixed target, saved overlap propensities used only as a secondary target.
  if label=='primary':
   for role in ['Batter','Defense']:
    target=z[z.role.eq(role)];w=target.full_propensity*(1-target.full_propensity);ss,_=standardized(f,target,weights=w);allest += [dict(investigation=3,spec='pooled_overlap_target',role=role,n=len(target),**a) for a in ss]
  save('estimates',allest);print('role',label,r,flush=True)
 # The nested common-OR baseline is compared on exactly the same chronological rows.
 tr=q[q.game_date.lt('2026-08-01')];te=q[q.game_date.ge('2026-08-01')];f0=Fit(tr,pooled=True);f1=Fit(tr,pooled=True,interaction=True);predrows += [dict(investigation=3,period='primary',**r) for r in paired(te,te.attempt.to_numpy(),f0.predict(te),f1.predict(te),'common_to_role_inventory')]
 print('Investigation 4 fixed follow-up',flush=True)
 z=pd.read_pickle(R/'origin_cache.pkl.gz').copy();z['elapsed_physical']=z.seq-z.failure_seq;meta=q[['game_pk','team','failure_seq','failure_half']].drop_duplicates();z['failure_inning']=(z.failure_half//2+1)
 support=z.groupby('offense_origin').agg(events=('attempt','sum'),games=('game_pk','nunique'))
 if len(support)==2 and support.events.min()>=50 and support.games.min()>=30:
  f=Fit(z,origin=True);r=f.coefficient('offense_origin');tests.append(dict(investigation=4,test='first failed review origin',p=r['p']));allest.append(dict(investigation=4,spec='primary',quantity='log_OR',n=len(z),**r));ss,_=standardized(f,z,'offense_origin');allest += [dict(investigation=4,spec='primary',n=len(z),**a) for a in ss]
 else:tests.append(dict(investigation=4,test='not feasible',p=1))
 save('estimates',allest);save('prediction_comparisons',predrows);save('fit_diagnostics',diagnostics)
 tt=pd.DataFrame(tests).sort_values('p');adjusted=np.maximum.accumulate(np.minimum(1,tt.p.to_numpy()*np.arange(5,0,-1)));tt['holm_p']=adjusted;save('primary_tests',tt.sort_values('investigation'));print(tt.to_string(index=False),flush=True)
if __name__=='__main__':main()
