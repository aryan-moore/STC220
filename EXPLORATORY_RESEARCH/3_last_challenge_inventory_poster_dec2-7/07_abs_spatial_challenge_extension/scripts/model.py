"""Fixed request models, locally compatible standardization and influences."""
from common import *
import patsy
from sklearn.preprocessing import OneHotEncoder
from scipy.special import expit
from scipy.optimize import minimize
from scipy.sparse.linalg import splu
import warnings

def encoder():return OneHotEncoder(handle_unknown='ignore',drop='first',sparse_output=True,dtype=float)
def numeric(q,medians):
 x=q.x_norm.clip(-2.5,2.5).to_numpy();z=q.z_norm.clip(-.75,1.75).to_numpy();m=q.M.clip(-12,12).to_numpy()/3
 bx=np.asarray(patsy.bs(x,knots=[-1,-.5,0,.5,1],degree=3,include_intercept=False,lower_bound=-2.5,upper_bound=2.5))
 bz=np.asarray(patsy.bs(z,knots=[0,.25,.5,.75,1],degree=3,include_intercept=False,lower_bound=-.75,upper_bound=1.75))
 spatial=np.column_stack([bx,bz,(bx[:,:,None]*bz[:,None,:]).reshape(len(q),-1)])
 sn=[f'spatial_{i}' for i in range(spatial.shape[1])]
 hinge=np.column_stack([m]+[np.maximum(m-k/3,0) for k in [-6,-3,-1,-.5,0,.5,1,3,6]])
 hn=['margin']+[f'hinge_{k}' for k in [-6,-3,-1,-.5,0,.5,1,3,6]]
 speed=(q.release_speed.fillna(medians['speed']).to_numpy()-90)/10
 hist=np.maximum(q.since_review_opportunities,0).clip(upper=100).to_numpy()/50
 other=np.column_stack([speed,speed**2,q.release_speed.isna(),(q.sz_top-q.sz_bot),q.workload/100,(q.workload/100)**2,q.pa_pitch/10,(q.pa_pitch/10)**2,q.prior_successes.clip(upper=5),q.opportunities_before.clip(upper=200)/100,hist,q.since_review_opportunities.lt(0)])
 on=['speed','speed_sq','speed_missing','height','workload','workload_sq','pa_pitch','pa_pitch_sq','prior_successes','opportunities_before','since_review','no_prior_review']
 return np.column_stack([spatial,hinge,other]),sn+hn+on,len(sn),len(hn)

class Design:
 def __init__(self,q,spec='primary'):
  self.spec=spec;self.medians={'speed':float(q.release_speed.median())}
  num,names,sp,hn=numeric(q,self.medians);self.num_names=names
  self.means=num.mean(axis=0);self.scales=num.std(axis=0);self.valid=self.scales>1e-10
  self.scales=np.where(self.valid,self.scales,1);self.spatial_ix=np.arange(sp);self.margin_ix=np.arange(sp,sp+hn)
  self.cats=['count_stand','inning','outs_when_up','bases','score_own','month','team','home_team','stand','p_throws','other_inventory','starter','pitch_type']
  self.ids=['batter','pitcher','catcher']+(['game_pk'] if spec=='game' else [])
  self.ce=encoder().fit(self.catframe(q,self.cats));self.ie=OneHotEncoder(handle_unknown='ignore',drop=None,sparse_output=True,dtype=float).fit(self.catframe(q,self.ids))
  self.he=encoder().fit(self.catframe(q,['inning','count_stand']));self.ee=encoder().fit(self.catframe(q,['edge']))
  _,_,self.fixed_names,self.effect_names=self.transform(q)
 @staticmethod
 def catframe(q,cols):return q[cols].fillna('Missing').astype(str)
 def transform(self,q):
  num,names,sp,hn=numeric(q,self.medians);num=(num-self.means)/self.scales
  ce=self.ce.transform(self.catframe(q,self.cats));ie=self.ie.transform(self.catframe(q,self.ids))
  he=self.he.transform(self.catframe(q,['inning','count_stand']));ee=self.ee.transform(self.catframe(q,['edge']))
  fixed=sparse.hstack([np.ones((len(q),1)),sparse.csr_matrix(num[:,self.valid]),ce,ie],format='csr')
  fn=['intercept']+list(np.array(names)[self.valid])+list(self.ce.get_feature_names_out(self.cats))+list(self.ie.get_feature_names_out(self.ids))
  blocks=[np.ones((len(q),1)),he];en=['availability']+['availability:'+s for s in self.he.get_feature_names_out(['inning','count_stand'])]
  if self.spec!='additive':
   mi=self.margin_ix[self.valid[self.margin_ix]];blocks.extend([sparse.csr_matrix(num[:,mi]),ee]);en+=['availability:'+names[i] for i in mi]+['availability:'+s for s in self.ee.get_feature_names_out(['edge'])]
  if self.spec=='spatial':
   si=self.spatial_ix[self.valid[self.spatial_ix]];blocks.append(sparse.csr_matrix(num[:,si]));en+=['availability:'+names[i] for i in si]
  effect=sparse.hstack(blocks,format='csr')
  return fixed,effect,fn,en

class Fit:
 def __init__(self,q,spec='primary',factor=True,restore=False):
  self.q=q.reset_index(drop=True);self.spec=spec;self.design=Design(self.q,spec)
  self.fixed,self.effect,fn,en=self.design.transform(self.q);self.nfixed=self.fixed.shape[1];self.names=fn+en
  self.x=sparse.hstack([self.fixed,self.effect.multiply(self.q.last.to_numpy()[:,None])],format='csr')
  y=self.q.attempt.to_numpy(float);pen=np.ones(self.x.shape[1]);pen[0]=0;beta=np.zeros(self.x.shape[1]);beta[0]=np.log(y.mean()/(1-y.mean()))
  def objective(b):
   eta=self.x@b;p=expit(eta)
   return float(np.logaddexp(0,eta).sum()-y@eta+.5*np.dot(pen*b,b)),np.asarray(self.x.T@(p-y)).ravel()+pen*b
  restored=False;prior=R/f'model_{spec}_{self.q.role.iloc[0]}.npz'
  if restore and prior.exists():
   old=np.load(prior)
   if old['names'].tolist()==self.names and abs(objective(old['beta'])[1]).max()<1e-5:
    from types import SimpleNamespace
    opt=SimpleNamespace(x=old['beta'],success=True,nit=0);restored=True
  if not restored:opt=minimize(objective,beta,jac=True,method='L-BFGS-B',options=dict(maxiter=300,ftol=1e-12,gtol=2e-6,maxcor=30))
  self.beta=opt.x
  # Newton polishing addresses solver accuracy only; it does not change the model.
  for it in range(30):
   loss,grad=objective(self.beta)
   if abs(grad).max()<1e-5:break
   eta=self.x@self.beta;p=expit(eta);h=(self.x.T@self.x.multiply((p*(1-p))[:,None])+sparse.diags(pen)).tocsc();lu=splu(h);step=lu.solve(grad);rate=1.
   while objective(self.beta-rate*step)[0]>loss-1e-4*rate*np.dot(grad,step):
    rate/=2
    if rate<1e-10:raise RuntimeError('Newton line search failed')
   self.beta-=rate*step
  eta=self.x@self.beta;self.p=expit(eta);self.res=y-self.p
  self.lu=splu((self.x.T@self.x.multiply((self.p*(1-self.p))[:,None])+sparse.diags(pen)).tocsc()) if factor else None
  self.diag=dict(role=self.q.role.iloc[0],spec=spec,n=len(q),events=int(y.sum()),parameters=len(self.beta),logloss=float(np.mean(np.logaddexp(0,eta)-y*eta)),brier=float(np.mean((self.p-y)**2)),optimizer_success=bool(opt.success),optimizer_iterations=int(opt.nit),gradient_max=float(abs(objective(self.beta)[1]).max()),polish_iterations=it,restored_full_fit=restored,converged=bool(abs(objective(self.beta)[1]).max()<1e-4))
  assert self.diag['gradient_max']<1e-4,self.diag
  self.group=grouping(self.q);self.locations=[i for i,n in enumerate(self.names) if n.startswith('availability:margin') or n.startswith('availability:hinge') or n.startswith('availability:edge') or n.startswith('availability:spatial')]
  print('Fit',self.diag,flush=True)
 def predict(self,q):
  f,e,_,_=self.design.transform(q);eta=f@self.beta[:self.nfixed]+(e@self.beta[self.nfixed:])*q.last.to_numpy()
  return expit(eta)
 def potentials(self):
  eta0=self.fixed@self.beta[:self.nfixed];delta=self.effect@self.beta[self.nfixed:]
  return expit(eta0),expit(eta0+delta)
 def influence(self,gradient,direct=None):
  """Return centered cluster sums for fitted-model and empirical-target variation."""
  grad=np.asarray(gradient);grad=grad[:,None] if grad.ndim==1 else grad;u=self.lu.solve(grad);k=grad.shape[1]
  ans={name:np.zeros((len(ids),k)) for name,(_,ids) in self.group.items()}
  for start in range(0,k,20):
   stop=min(start+20,k);v=np.asarray(self.x@u[:,start:stop])*self.res[:,None];v-=v.mean(axis=0)
   for name,(g,_) in self.group.items():ans[name][:,start:stop]=g.T@v
  if direct is not None:
   for name,(g,_) in self.group.items():ans[name]+=np.asarray((g.T@direct).toarray() if sparse.issparse(direct) else g.T@direct)
  return ans
 def standardize(self,weights):
  """Columns are normalized pooled empirical targets, without changing geometry."""
  w=weights.tocsc();p0,p1=self.potentials();values=[];gradients=[];directs=[]
  for state,p in [(0,p0),(1,p1)]:
   theta=np.asarray(w.T@p).ravel();slope=p*(1-p)
   base=np.asarray((self.fixed.T@w.multiply(slope[:,None])).toarray());stategrad=np.asarray((self.effect.T@w.multiply(slope[:,None])).toarray())*state
   gradients.append(np.vstack([base,stategrad]));values.append(theta)
   directs.append(w.multiply(p[:,None])-w@sparse.diags(theta))
  g=np.column_stack(gradients);direct=sparse.hstack(directs,format='csc');sums=self.influence(g,direct)
  return np.concatenate(values),sums,g,direct
 def coefficient_influence(self,indices):
  g=np.zeros((len(self.beta),len(indices)));g[indices,np.arange(len(indices))]=1
  return self.influence(g)
