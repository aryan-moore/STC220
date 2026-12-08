from common import *
from scipy import sparse
from scipy.linalg import eigh
from scipy.sparse.linalg import spsolve
from scipy.special import expit
from scipy.stats import t
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.linear_model import LogisticRegression
import warnings

NAMES=['request_one','request_two','success_one','success_two','yield_one','yield_two','request_difference','success_difference','yield_difference','request_ratio','success_ratio','yield_ratio','frequency_component','accuracy_component','break_even_success_one','success_minus_break_even']
def functions(v):
 r1,c1,r2,c2=v;q1=c1/r1;q2=c2/r2
 return np.array([r1*1000,r2*1000,q1*100,q2*100,c1*1000,c2*1000,(r1-r2)*1000,(q1-q2)*100,(c1-c2)*1000,r1/r2,q1/q2,c1/c2,(r1-r2)*(q1+q2)*500,(q1-q2)*(r1+r2)*500,c2/r1*100,(q1-c2/r1)*100])
def jacobian(v):
 return np.column_stack([np.imag(functions(np.array(v,dtype=complex)+np.eye(4)[j]*1e-20j))/1e-20 for j in range(4)])
def summarize(q,v,influence,label):
 values=functions(v);score=influence@jacobian(v).T;cov=C.covariance(score,q,1);vv=np.maximum.reduce([np.diag(a) for a in cov.values()]);se=np.sqrt(vv);rows=[];crit=t.ppf(.975,29)
 for j,name in enumerate(NAMES):
  b=float(values[j]);s=float(se[j]);lo=b-crit*s;hi=b+crit*s
  if name.endswith('_ratio'):lo=float(np.exp(np.log(b)-crit*s/b));hi=float(np.exp(np.log(b)+crit*s/b))
  rows.append(dict(method=label,role=q.role.iloc[0],outcome=name,estimate=b,se=s,ci_low=lo,ci_high=hi,p_value=float(2*t.sf(abs((b-1 if name.endswith('_ratio') else b)/s),29)) if s>0 else None,df=29,n=len(q),games=q.game_pk.nunique(),requests=int(q.attempt.sum()),overturns=int(q.won_request.sum()),units='ratio' if name.endswith('_ratio') else ('per100_challenges_or_percentage_points' if name.startswith('success') or name.startswith('break_even') else 'per1000_opportunities')))
 return pd.DataFrame(rows),score
def raw(q):
 v=[];scores=[]
 for bank in [1,2]:
  mask=q.own_inventory.eq(bank).to_numpy()
  for y in ['attempt','won_request']:
   b=float(q.loc[mask,y].mean());v.append(b);scores.append(mask*(q[y].to_numpy()-b)/mask.sum())
 return np.array(v),np.column_stack(scores),np.ones(len(q)),{}

def overlap(q,geometry=True,history=False):
 # Reuse fixed original context/geometry construction;remove exposure before fitting bank propensity.
 a,names,_,_=M.design(q,'challenge',geometry,False);a=a[:,1:];names=names[1:]
 if history:
  z=np.column_stack([q.prior_successes.clip(upper=8),q.opportunities_before.clip(upper=150)/100,q.since_review_opportunities.clip(upper=100)/50])
  a=np.column_stack([a,z]);names+=['prior_successes','opportunities_before100','since_review_opportunities50']
 assert np.isfinite(a).all()
 scale=StandardScaler().fit(a);a=scale.transform(a)
 cat=q[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str);enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cat)
 x=sparse.hstack([sparse.csr_matrix(a),enc.transform(cat),np.ones((len(q),1))],format='csr');names+=list(enc.get_feature_names_out(cat.columns))+['intercept']
 z=q.own_inventory.eq(1).to_numpy(float)
 # Exact same C=1 ridge objective,using the existing Newton infrastructure pattern.
 # Paired expit(eta)/expit(-eta) avoids cancellation in 1-p near numerical endpoints.
 pen=np.ones(x.shape[1]);pen[-1]=0;beta=np.zeros(x.shape[1]);beta[-1]=np.log(z.mean()/(1-z.mean()))
 def objective(bb):
  eta=x@bb;ee=expit(eta);complement=expit(-eta);residual=np.where(z==1,-complement,ee)
  loss=np.where(z==1,np.logaddexp(0,-eta),np.logaddexp(0,eta)).sum()+.5*np.sum(pen*bb*bb)
  return float(loss),np.asarray(x.T@residual).ravel()+pen*bb
 for iteration in range(60):
  value,grad=objective(beta)
  if np.max(abs(grad))<1e-6:break
  eta=x@beta;curv=expit(eta)*expit(-eta);hh=(x.T@x.multiply(curv[:,None])+sparse.diags(pen)).tocsc();stepdir=spsolve(hh,grad);decrement=float(grad@stepdir);step=1.
  while objective(beta-step*stepdir)[0]>value-1e-4*step*decrement:
   step/=2
   if step<1e-10:raise RuntimeError('Ridge Newton line search failed')
  beta-=step*stepdir
 else:raise RuntimeError('Ridge Newton convergence failed')
 eta=x@beta;e=expit(eta);complement=expit(-eta);weights=np.where(z==1,complement,e);curv=e*complement;assert np.isfinite(beta).all() and (weights>0).all()
 h=(x.T@x.multiply(curv[:,None])+sparse.diags(pen)).tocsc()
 v=[];direct=[];grad=[]
 for bank in [1,2]:
  mask=q.own_inventory.eq(bank).to_numpy();w=mask*weights;den=w.sum();dw=mask*curv*(-1 if bank==1 else 1)
  for y in ['attempt','won_request']:
   yy=q[y].to_numpy();b=float(w@yy/den);v.append(b);direct.append(w*(yy-b)/den);grad.append(np.asarray(x.T@(dw*(yy-b))).ravel()/den)
 g=np.column_stack(grad);u=spsolve(h,g);residual=np.where(z==1,complement,-e);fitpart=residual[:,None]*(x@u);fitpart-=fitpart.mean(axis=0);influence=np.column_stack(direct)+fitpart
 solveerr=float(np.max(abs(h@u-g)));assert solveerr<1e-8
 # Numerical check of weight-estimator derivatives without refitting.
 gradient_errors=[];eps=1e-5
 def values_at(bb):
  eta=x@bb;w=np.where(z==1,expit(-eta),expit(eta));out=[]
  for bank in [1,2]:
   ww=w*q.own_inventory.eq(bank).to_numpy()
   for y in ['attempt','won_request']:out.append(float(ww@q[y].to_numpy()/ww.sum()))
  return np.array(out)
 for j in [0,x.shape[1]//2,x.shape[1]-1]:
  b1=beta.copy();b2=beta.copy();b1[j]+=eps;b2[j]-=eps;gradient_errors.append(float(np.max(abs((values_at(b1)-values_at(b2))/(2*eps)-g[j]))))
 # Standardized mean differences use the same unweighted pooled SD before and after weighting.
 x2=x.power(2);mean=[];var=[];wm=[]
 for bank in [1,2]:
  mask=q.own_inventory.eq(bank).to_numpy(float);w=mask*weights;mu=np.asarray(x.T@mask).ravel()/mask.sum();mean.append(mu);var.append(np.maximum(np.asarray(x2.T@mask).ravel()/mask.sum()-mu**2,0));wm.append(np.asarray(x.T@w).ravel()/w.sum())
 sd=np.sqrt((var[0]+var[1])/2);valid=sd>1e-8
 balance=pd.DataFrame(dict(feature=np.array(names)[valid],smd_before=(mean[0]-mean[1])[valid]/sd[valid],smd_after=(wm[0]-wm[1])[valid]/sd[valid]))
 diagnostics=dict(iterations=iteration,warnings=[],optimizer='Newton same fixed C1 objective',objective_gradient_max=float(np.max(abs(objective(beta)[1]))),features=x.shape[1],hessian_solve_error=solveerr,gradient_check_error=max(gradient_errors),weight_min=float(weights.min()),weight_max=float(weights.max()),e_min=float(e.min()),e_max=float(e.max()),outside_05_95_fraction=float(((e<.05)|(e>.95)).mean()),max_abs_smd_before=float(balance.smd_before.abs().max()),max_abs_smd_after=float(balance.smd_after.abs().max()),note='Ridge propensity,approximate balance;fixed preprocessing;first-order fit+empirical sandwich,shrinkage bias excluded')
 # Store small model/score artifacts for review and independent arithmetic checks.
 return np.array(v),influence,weights,dict(diagnostics=diagnostics,balance=balance,propensity=e,beta=beta,feature_names=names)

def matched(q):
 q=q.copy();q['margin_bin']=pd.cut(q.margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False);q['score_band']=np.select([q.score.lt(-2),q.score.gt(2)],[-1,1],default=0)
 cols=['inning','count_stand','margin_bin','score_band'];q['cell']=pd.factorize(pd.MultiIndex.from_frame(q[cols]))[0]
 a=q.groupby(['cell','own_inventory']).agg(n=('attempt','size'),games=('game_pk','nunique'),r=('attempt','mean'),c=('won_request','mean')).unstack('own_inventory')
 keep=(a['n'][1]>=5)&(a['n'][2]>=5)&(a['games'][1]>=3)&(a['games'][2]>=3);a=a[keep];q=q[q.cell.isin(a.index)].reset_index(drop=True)
 n1=a['n'][1];n2=a['n'][2];harm=n1*n2/(n1+n2);total=harm.sum();v=[];scores=[]
 dh={1:(n2/(n1+n2))**2,2:(n1/(n1+n2))**2};t=q.own_inventory.astype(int)
 derivative=np.where(t.eq(1),q.cell.map(dh[1]),q.cell.map(dh[2]))/total
 for bank in [1,2]:
  mask=q.own_inventory.eq(bank).to_numpy();nn=q.cell.map(a['n'][bank]).to_numpy();hh=q.cell.map(harm).to_numpy()/total
  for outcome,col in [('attempt','r'),('won_request','c')]:
   means=a[col][bank];b=float(harm@means/total);v.append(b);mu=q.cell.map(means).to_numpy();scores.append(mask*hh/nn*(q[outcome].to_numpy()-mu)+derivative*(mu-b))
 weights=q.cell.map(harm).to_numpy()/np.where(t.eq(1),q.cell.map(n1),q.cell.map(n2))/total
 return q,np.array(v),np.column_stack(scores),weights,dict(cells=len(a),retained_n=len(q),retained_fraction=None,target='Harmonic common-cell population;support conditional;cell frequencies and target-weight uncertainty included')

def legacy(q,geometry,outcomes,groups,label):
 q=q.reset_index(drop=True);x,names,_,_=M.design(q,'challenge',geometry,False);p=x.shape[1]
 if len(groups)==2:block,ad=base.absorb(np.column_stack([x,q[outcomes].to_numpy(float)]),[q[g] for g in groups]);levels=ad['fe_levels']
 else:block,dd=C.absorb(np.column_stack([x,q[outcomes].to_numpy(float)]),q,groups);levels=[q[g].nunique() for g in groups];ad=dict(error=dd['max_group_mean'])
 xx=block[:,:p];y=block[:,p:];gram=xx.T@xx;ev,vec=eigh(gram);ok=ev>max(ev.max(),1)*1e-10;inv=(vec[:,ok]/ev[ok])@vec[:,ok].T;beta=inv@(xx.T@y);res=y-xx@beta
 v=np.r_[1,np.zeros(p-1)];assert np.linalg.norm(v-inv@gram@v)<1e-5
 score=(xx@(inv@v))[:,None]*res;correction=(len(q)-1)/(len(q)-sum(levels)-int(ok.sum()));cov=C.covariance(score,q,correction);se=np.sqrt(np.maximum.reduce([np.diag(a) for a in cov.values()]));rows=[]
 # Original published uncertainty for exact reproduction,plus harmonized wider candidate set.
 vg,_=M.grouped_cov(score,q.game_pk,correction);va,_=M.grouped_cov(score,q.actor,correction);vi,_=M.grouped_cov(score,pd.MultiIndex.from_frame(q[['game_pk','actor']]),correction)
 original_se=np.sqrt(np.maximum.reduce([np.diag(vg),np.diag(va),np.diag(vg+va-vi)]));old_df=min(q.game_pk.nunique(),q.actor.nunique())-1
 for j,name in enumerate(outcomes):
  b=float(beta[0,j]);s=float(se[j]);rows.append(dict(role=q.role.iloc[0],model=label,outcome=name,estimate=b,se=s,ci_low=b-t.ppf(.975,29)*s,ci_high=b+t.ppf(.975,29)*s,p_value=2*t.sf(abs(b/s),29),df=29,n=len(q),events=int(q[name].sum()),original_se=float(original_se[j]),original_df=old_df,rank=int(ok.sum()),fe_levels=sum(levels),condition=float(ev[ok].max()/ev[ok].min()),projection_error=float(np.linalg.norm(v-inv@gram@v)),fe_error=ad['error'],correction=correction))
 return pd.DataFrame(rows),score
