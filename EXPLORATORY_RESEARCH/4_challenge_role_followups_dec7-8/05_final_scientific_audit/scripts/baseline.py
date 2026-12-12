"""Frozen simple models; no raw database access. Run from repository root."""
from pathlib import Path
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import json, hashlib, sys
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.optimize import minimize
from scipy.stats import t
from scipy.linalg import cho_factor, cho_solve
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import KFold
from sklearn.metrics import log_loss, brier_score_loss, roc_auc_score
import patsy

OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parent; R=OUT/'results'
KEY=['game_pk','at_bat_number','pitch_number']; SEED=2201208
def save(name,q): pd.DataFrame(q).to_csv(R/(name+'.csv'),index=False)
def auth(q):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 allowed=set(s.loc[s.split.eq('exploration'),'game_pk']); reserved=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(allowed)==1339 and len(reserved)==483 and set(q.game_pk)<=allowed and not set(q.game_pk)&reserved
 assert not q.duplicated(KEY).any()
def load(role):
 q=pd.read_pickle(ROOT/f'abs_spatial_challenge_extension/data/{role}.pkl.gz').reset_index(drop=True);auth(q)
 q['count']=q.balls.astype(str)+'-'+q.strikes.astype(str);q['home']=q.team.eq(q.home_team).astype(int)
 return q
def geometry(q):
 def bs(x,knots,lo,hi):return np.asarray(patsy.bs(np.clip(x,lo,hi),knots=knots,degree=3,include_intercept=False,lower_bound=lo,upper_bound=hi))
 m=bs(q.M,[-3,-1,0,1,3],-12,12);x=bs(q.x_norm,[-1,0,1],-2.5,2.5);z=bs(q.z_norm,[0,.5,1],-.75,1.75)
 return np.column_stack([m,x,z,q.x_norm.clip(-2.5,2.5)*q.z_norm.clip(-.75,1.75)]),m
class Design:
 cats=['count','inning','outs_when_up','bases','team','month','stand','p_throws','other_inventory']
 def __init__(self,q,spec):
  self.spec=spec
  self.ce=OneHotEncoder(handle_unknown='ignore',drop='first',sparse_output=False).fit(q[self.cats].astype(str)) if spec>0 else None
  self.ee=OneHotEncoder(handle_unknown='ignore',drop='first',sparse_output=False).fit(q[['edge']].astype(str)) if spec>1 else None
  a,self.names=self.raw(q);self.mean=a.mean(0);self.scale=a.std(0);self.scale[self.scale<1e-10]=1
  self.mean[0]=0;self.scale[0]=1
 def raw(self,q,state=None):
  last=q.last.to_numpy() if state is None else np.repeat(state,len(q))
  a=[np.ones((len(q),1)),last[:,None]];n=['intercept','last']
  if self.spec>0:
   a.extend([self.ce.transform(q[self.cats].astype(str)),q[['score_own','home']].to_numpy()]);n+=self.ce.get_feature_names_out().tolist()+['score_own','home']
  if self.spec>1:
   g,m=geometry(q);e=self.ee.transform(q[['edge']].astype(str));a.extend([g,e]);n+=[f'geo_{i}' for i in range(g.shape[1])]+self.ee.get_feature_names_out().tolist()
   if self.spec>2:
    l=np.column_stack([m,e]);a.append(l*last[:,None]);n += [f'last:margin_{i}' for i in range(m.shape[1])]+['last:'+v for v in self.ee.get_feature_names_out()]
  return np.column_stack(a),n
 def transform(self,q,state=None):return (self.raw(q,state)[0]-self.mean)/self.scale
class Fit:
 def __init__(self,q,spec):
  self.design=Design(q,spec);self.q=q;self.spec=spec;self.x=self.design.transform(q);self.y=q.attempt.to_numpy(float)
  pen=np.ones(self.x.shape[1]);pen[0]=0
  def objective(b):
   eta=self.x@b;p=expit(eta)
   return np.sum(np.logaddexp(0,eta)-self.y*eta)+.5*(pen*b)@b,self.x.T@(p-self.y)+pen*b
  b=np.zeros(self.x.shape[1]);b[0]=np.log(self.y.mean()/(1-self.y.mean()))
  opt=minimize(objective,b,jac=True,method='L-BFGS-B',options={'gtol':1e-6,'ftol':1e-12,'maxiter':500});b=opt.x
  for it in range(20):
   loss,grad=objective(b)
   if abs(grad).max()<1e-5:break
   p=expit(self.x@b);h=self.x.T@(self.x*(p*(1-p))[:,None])+np.diag(pen)
   step=np.linalg.solve(h,grad);rate=1
   while objective(b-rate*step)[0]>loss-1e-4*rate*(grad@step)+1e-8:rate/=2
   b-=rate*step
  self.b=b;self.p=expit(self.x@b);self.res=self.y-self.p
  self.cf=cho_factor(self.x.T@(self.x*(self.p*(1-self.p))[:,None])+np.diag(pen))
  self.gradient=float(abs(objective(b)[1]).max());assert self.gradient<1e-4,(q.role.iloc[0],spec,self.gradient,opt.message)
 def predict(self,q):return expit(self.design.transform(q)@self.b)
 def influence(self,grad,direct=None):
  a=(self.x@cho_solve(self.cf,grad))*self.res[:,None]
  if direct is not None:a+=direct
  return a-a.mean(0)
 def summarize(self,mask,weights=None):
  q=self.q;n=len(q);w=np.asarray(mask,float)*(np.ones(n) if weights is None else weights);w=w/w.sum()
  x0=self.design.transform(q,0);x1=self.design.transform(q,1);p0=expit(x0@self.b);p1=expit(x1@self.b)
  v=np.array([w@p1,w@p0,w@(p1-p0),(w@p1)/(w@p0)])
  g1=x1.T@(w*p1*(1-p1));g0=x0.T@(w*p0*(1-p0));g=np.column_stack([g1,g0,g1-g0,g1/v[1]-g0*v[0]/v[1]**2])
  d1=w*(p1-v[0]);d0=w*(p0-v[1]);direct=np.column_stack([d1,d0,d1-d0,d1/v[1]-d0*v[0]/v[1]**2])
  return v,self.influence(g,direct)
def cluster_sums(a,q,cols):
 ids=pd.MultiIndex.from_frame(q[cols]) if len(cols)>1 else pd.Index(q[cols[0]])
 code,ids=pd.factorize(ids);b=np.zeros((len(ids),a.shape[1]));np.add.at(b,code,a);return b
def cov(a,q,cols):
 b=cluster_sums(a,q,cols);return b.T@b*len(b)/(len(b)-1)
def intervals(v,a,q):
 game=cov(a,q,['game_pk']);team=cov(a,q,['team']);both=cov(a,q,['game_pk','team']);two=game+team-both
 rows=[]
 for j,value in enumerate(v):
  r={'estimate':value}
  for name,c,df in [('game',game,q.game_pk.nunique()-1),('two_way_team',two,q.team.nunique()-1)]:
   se=np.sqrt(max(c[j,j],0));half=t.ppf(.975,df)*se;r.update({f'{name}_se':se,f'{name}_low':value-half,f'{name}_high':value+half})
  rows.append(r)
 return rows
def calibration(y,p):
 lp=np.log(np.clip(p,1e-9,1-1e-9)/(1-np.clip(p,1e-9,1-1e-9)));x=np.column_stack([np.ones(len(p)),lp])
 def f(b):
  e=x@b;return np.logaddexp(0,e).sum()-y@e,x.T@(expit(e)-y)
 z=minimize(f,[0,1],jac=True,method='BFGS');return z.x
def main():
 metrics=[];summaries=[];coeff=[];cvrows=[];cal=[];cvlocal=[];scores=[];interaction=[]
 all_games=sorted(set(load('Batter').game_pk)|set(load('Defense').game_pk));foldmap={g:k for k,(_,test) in enumerate(KFold(5,shuffle=True,random_state=SEED).split(all_games)) for g in np.array(all_games)[test]}
 save('fold_assignment',[{'game_pk':g,'fold':k} for g,k in foldmap.items()])
 for role in ['Batter','Defense']:
  q=load(role);fold=q.game_pk.map(foldmap).to_numpy();pred={};fits={}
  for spec in range(4):
   fit=Fit(q,spec);fits[spec]=fit
   metrics.append({'role':role,'model':spec,'n':len(q),'events':int(q.attempt.sum()),'games':q.game_pk.nunique(),'parameters':len(fit.b),'gradient_max':fit.gradient,'train_logloss':log_loss(q.attempt,fit.p),'train_brier':brier_score_loss(q.attempt,fit.p),'prob_below_1e6':int((fit.p<1e-6).sum())})
   for n,b,mean,scale in zip(fit.design.names,fit.b,fit.design.mean,fit.design.scale):coeff.append({'role':role,'model':spec,'name':n,'coefficient_standardized':b,'mean':mean,'scale':scale})
   masks={'all':np.ones(len(q),bool)}|{region:q.region.eq(region).to_numpy() for region in ['Call-favoring far','Call-favoring near','Borderline','Overturn-favoring']}
   for region,mask in masks.items():
    for target,weights in [('pooled',None)]+([('pooled_h',q.full_propensity.to_numpy()*(1-q.full_propensity.to_numpy()))] if region=='all' else []):
     v,a=fit.summarize(mask,weights)
     for name,r in zip(['p_one','p_two','difference','ratio'],intervals(v,a,q)):
      summaries.append({'role':role,'model':spec,'region':region,'target':target,'quantity':name,'n_target':int(mask.sum()),**r})
   p=np.empty(len(q))
   for k in range(5):
    tr=q.loc[fold!=k].reset_index(drop=True);te=q.loc[fold==k];f=Fit(tr,spec);p[fold==k]=f.predict(te)
    cvrows.append({'role':role,'model':spec,'fold':k,'n':len(te),'games':te.game_pk.nunique(),'logloss':log_loss(te.attempt,p[fold==k]),'brier':brier_score_loss(te.attempt,p[fold==k]),'gradient_max':f.gradient})
   pred[spec]=p;y=q.attempt.to_numpy();ci,cs=calibration(y,p)
   scores.append({'role':role,'model':spec,'logloss':log_loss(y,p),'brier':brier_score_loss(y,p),'auc':roc_auc_score(y,p),'calibration_intercept':ci,'calibration_slope':cs,'mean_observed':y.mean(),'mean_predicted':p.mean()})
   bins=pd.cut(p,[0,.001,.005,.01,.02,.05,.10,.20,.40,.70,1],include_lowest=True)
   for label,g in pd.DataFrame({'y':y,'p':p,'bin':bins}).groupby('bin',observed=True):cal.append({'role':role,'model':spec,'bin':str(label),'n':len(g),'observed':g.y.mean(),'predicted':g.p.mean()})
   for (region,bank),ix in q.groupby(['region','own_inventory']).groups.items():cvlocal.append({'role':role,'model':spec,'region':region,'bank':bank,'n':len(ix),'observed':q.loc[ix,'attempt'].mean(),'predicted':p[ix].mean()})
   print(role,spec,scores[-1],flush=True)
  fit=fits[3];x1=fit.design.transform(q,1);x0=fit.design.transform(q,0);m=q.region.eq('Overturn-favoring').to_numpy();b=q.region.eq('Borderline').to_numpy()
  g=(x1-x0)[m].mean(0)-(x1-x0)[b].mean(0);value=g@fit.b
  shifts=(x1-x0)@fit.b;direct=m*(shifts-shifts[m].mean())/m.sum()-b*(shifts-shifts[b].mean())/b.sum()
  row=intervals([value],fit.influence(g[:,None],direct[:,None]),q)[0];interaction.append({'role':role,'contrast':'log_odds_shift_clear_minus_borderline','odds_ratio_of_odds_ratios':np.exp(value),**row})
  eps=np.finfo(float).eps;lp=np.clip(pred[3],eps,1-eps);lq=np.clip(pred[2],eps,1-eps);y=q.attempt.to_numpy()
  d=-y*np.log(lp)-(1-y)*np.log1p(-lp)+y*np.log(lq)+(1-y)*np.log1p(-lq)
  per=pd.DataFrame({'game':q.game_pk,'loss_sum':d,'n':1}).groupby('game').sum();rng=np.random.default_rng(SEED);ix=rng.integers(0,len(per),(1000,len(per)));draw=per.loss_sum.to_numpy()[ix].sum(1)/per.n.to_numpy()[ix].sum(1)
  interaction.append({'role':role,'contrast':'cv_logloss_M3_minus_M2','estimate':d.mean(),'game_low':np.quantile(draw,.025),'game_high':np.quantile(draw,.975)})
  save('oof_'+role,pd.DataFrame({'game_pk':q.game_pk,'attempt':q.attempt,'fold':fold,**{f'M{k}':v for k,v in pred.items()}}))
 save('model_fits',metrics);save('model_estimates',summaries);save('model_coefficients',coeff);save('cv_folds',cvrows);save('cv_metrics',scores);save('cv_calibration',cal);save('cv_region_inventory',cvlocal);save('interaction_assessment',interaction)
if __name__=='__main__':main()
