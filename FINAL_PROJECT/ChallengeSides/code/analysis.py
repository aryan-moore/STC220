from core import *
from grids import Grid,smooth
from scipy.optimize import minimize
def targets(q):
 g=Grid(q,'A');keep=g.mask[g.strata,g.ii,g.mi];target=g.rawN.sum(0)*g.mask;target/=target.sum();shared={}
 for role in ['Batter','Defense']:
  m=q.role.eq(role).to_numpy();index=((g.strata[m]*9+g.ii[m])*37+g.mi[m]);n=np.bincount(index,minlength=36*9*37).reshape(36,9,37).astype(float);den=smooth(n);cell=smooth(np.divide(target,den,out=np.zeros_like(target),where=den>0));w=np.zeros(len(q));w[m]=cell[g.strata[m],g.ii[m],g.mi[m]];assert np.isclose(w.sum(),1,atol=1e-9);shared[role]=w/w.sum()
 return {'full_role':weights_for(q),'common_mask_role':weights_for(q,keep),'shared_grid':shared},g,keep,target
def conditional(f,label):
 j=f.d.names.index('role_last');grad=np.zeros(len(f.b));grad[j]=1;rr=prev.interval(f.b[j],f.influence(grad),f.q);return dict(specification=label,n=len(f.q),events=f.q.attempt.sum(),games=f.q.game_pk.nunique(),features=len(f.b),gradient=f.gradient,log_OR_ratio=f.b[j],OR_ratio=np.exp(f.b[j]),low=np.exp(rr['low']),high=np.exp(rr['high']),se=rr['se'],working_p=rr['p'])
def main():
 q=load();f=fit(q);ws,g,keep,target=targets(q);rows=[]
 for name,w in ws.items():
  rr,a,gg=summarize(f,w,'Regression_'+name);rows+=rr
 save('regression_probability_effects',rows);save('conditional_effect',[conditional(f,'primary')]);save('primary_coefficients',[dict(name=n,beta=b,mean=m,scale=s,penalty=p) for n,b,m,s,p in zip(f.d.names,f.b,f.d.mean,f.d.scale,f.d.pen)])
 sup=[]
 for (role,bank),z in q.assign(common_mask=keep).groupby(['role','own_inventory']):
  zz=z[z.common_mask];sup.append(dict(role=role,bank=bank,n=len(z),requests=z.attempt.sum(),retained_n=len(zz),retained_requests=zz.attempt.sum(),opportunity_retention=len(zz)/len(z),event_retention=zz.attempt.sum()/z.attempt.sum()))
 save('support_retention',sup)
 # Uncertainty components: keep game-only versus repeated-unit variance visible.
 rr,a,gg=summarize(f,ws['full_role'],'Regression_full_role');names,values,_=components(f,ws['full_role']);j=f.d.names.index('role_last');grad=np.zeros(len(f.b));grad[j]=1;aa=f.influence(grad);parts=[]
 for name,cv in prev.covariances(np.column_stack([aa,a[:,names.index('RR_ratio')]/values[names.index('RR_ratio')]]),q).items():parts.append(dict(cluster=name,conditional_logOR_se=np.sqrt(max(cv[0,0],0)),marginal_logRRratio_se=np.sqrt(max(cv[1,1],0))))
 save('uncertainty_components',parts)
 # Sensitivity allowing the empirical role-target composition to vary.
 idx,L=exposure(f);last=q['last'].to_numpy();eta0=f.x@f.b-last*(L@f.b[idx]);p0=expit(eta0);p1=expit(eta0+L@f.b[idx]);wb,wd=ws['full_role']['Batter'],ws['full_role']['Defense'];b0,b1,d0,d1=values[:4]
 db0=wb*(p0-b0);db1=wb*(p1-b1);dd0=wd*(p0-d0);dd1=wd*(p1-d1);direct=[db0,db1,dd0,dd1,db1-db0,dd1-dd0,db1/b0-db0*b1/b0**2,dd1/d0-dd0*d1/d0**2,(dd1-dd0)-(db1-db0),values[-1]*(dd1/d1-dd0/d0-db1/b1+db0/b0)];sensitivity=[]
 for i,name in enumerate(names):
  aa=a[:,i]+direct[i];rr=prev.interval(values[i],aa,q)
  if name in ['bat_RR','def_RR','RR_ratio']:
   z=prev.interval(np.log(values[i]),aa/values[i],q);rr.update(low=np.exp(z['low']),high=np.exp(z['high']))
  rr.pop('p',None);sensitivity.append(dict(quantity=name,**rr))
 save('empirical_target_variation_sensitivity',sensitivity)
 # Independent BFGS fit of the same objective; no reuse of the fitting loop.
 X=f.x;y=f.y;pen=f.d.pen
 def obj(b):
  eta=X@b;p=1/(1+np.exp(np.clip(-eta,-700,700)));return np.sum(np.logaddexp(0,eta)-y*eta)+.5*np.dot(pen*b,b),X.T@(p-y)+pen*b
 opt=minimize(obj,f.b+.005*np.sin(np.arange(len(f.b))),jac=True,method='BFGS',options={'gtol':2e-5,'maxiter':1500});diff=float(np.max(abs(expit(X@opt.x)-f.p)));assert diff<2e-5,(opt.message,diff)
 # Independently reconstruct clustered SEs with pandas groupby and direct H inverse.
 hinv=np.linalg.solve(X.T@(X*(f.p*(1-f.p))[:,None])+np.diag(pen),grad);u=(X@hinv)*(y-f.p);u-=u.mean();dd=q[['game_pk','team','catcher','pitcher']].copy();dd['u']=u
 def var(cols):
  ss=dd.groupby(cols).u.sum();return float((ss*ss).sum()*len(ss)/(len(ss)-1))
 vg=var(['game_pk']);vv=[vg]+[vg+var([c])-var(['game_pk',c]) for c in ['team','catcher','pitcher']];ise=np.sqrt(max(vv));assert abs(ise-conditional(f,'x')['se'])<1e-10
 # Finite-difference check of the nonlinear marginal RR-ratio gradient.
 n,v,der=components(f,ws['full_role']);jj=n.index('RR_ratio');base=f.b.copy();errors=[]
 for j in np.unique(np.r_[np.argsort(abs(der[:,jj]))[-8:],f.d.names.index('last'),f.d.names.index('role_last')]):
  h=1e-5;f.b=base.copy();f.b[j]+=h;vp=components(f,ws['full_role'])[1][jj];f.b=base.copy();f.b[j]-=h;vm=components(f,ws['full_role'])[1][jj];errors.append(abs((vp-vm)/(2*h)-der[j,jj]))
 f.b=base;assert max(errors)<2e-6
 dump('primary_independent_checks',dict(BFGS_probability_max_difference=diff,BFGS_gradient_max=float(abs(obj(opt.x)[1]).max()),independent_cluster_se=ise,finite_difference_gradient_max_error=max(errors),primary_gradient=f.gradient,fit_features=len(f.b),all_checks_passed=True))
 # Reproduce original categorical-month estimates using their original frozen code.
 original=prev.old.Fit(q,pooled=True,interaction=True);originalrows=[]
 for role in ['Batter','Defense']:
  out,_=prev.old.standardized(original,q[q.role.eq(role)]);originalrows += [dict(role=role,quantity=x['quantity'],estimate=x['estimate'],low=x['low'],high=x['high']) for x in out]
 save('original_model_reproduction',originalrows);j=original.d.names.index('role_last');g0=np.zeros(len(original.b));g0[j]=1;orow=prev.old.ci(original.b[j],original.influence(g0)[:,0],original.q);dump('original_headline_reproduction',dict(log_OR_ratio=original.b[j],OR_ratio=np.exp(original.b[j]),low=np.exp(orow['low']),high=np.exp(orow['high']),p=orow['p']))
 print(pd.DataFrame(rows).to_string(index=False),flush=True)
if __name__=='__main__':main()
