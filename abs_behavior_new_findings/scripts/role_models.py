from common import *
from scipy.special import logsumexp
from scipy.stats import norm
def meta_posterior(b,S,mu_sd=1,tau_scale=.5,draws=8000):
 tau=np.linspace(0,2,801);one=np.ones(len(b));ev,u=np.linalg.eigh(psd(S));bb=u.T@b;oo=u.T@one
 logs=[];means=[];vars=[]
 for tv in tau:
  inv=1/(ev+tv**2);v=1/(1/mu_sd**2+(oo**2*inv).sum());m=v*(oo*bb*inv).sum()
  log=-.5*(np.log(ev+tv**2).sum()+np.log(mu_sd**2/v)+(bb**2*inv).sum()-m*m/v)-.5*(tv/tau_scale)**2
  logs.append(log);means.append(m);vars.append(v)
 weights=np.exp(logs-logsumexp(logs));rng=np.random.default_rng(SEED);ix=rng.choice(len(tau),draws,p=weights);mu=rng.normal(np.array(means)[ix],np.sqrt(np.array(vars)[ix]));td=tau[ix];theta=np.empty((draws,len(b)))
 for j in np.unique(ix):
  select=ix==j;tv=tau[j];inv=1/(ev+tv**2);gain=tv**2*inv;conditional=(u@(gain*bb))[None,:]+mu[select,None]*(one-u@(gain*oo))[None,:];cov=(u*(tv**2*(1-gain)))@u.T
  theta[select]=conditional+rng.multivariate_normal(np.zeros(len(b)),psd(cov),select.sum())
 return dict(mu_mean=mu.mean(),mu_low=np.quantile(mu,.025),mu_high=np.quantile(mu,.975),ratio_mean=np.exp(mu).mean(),ratio_median=np.median(np.exp(mu)),ratio_low=np.quantile(np.exp(mu),.025),ratio_high=np.quantile(np.exp(mu),.975),prob_ratio_below_08=np.mean(mu<np.log(.8)),prob_ratio_below_1=np.mean(mu<0),tau_median=np.median(td),tau_low=np.quantile(td,.025),tau_high=np.quantile(td,.975),grid_boundary_mass=weights[-1]),mu,td,theta
class Restricted:
 def __init__(self,d,keep):self.parent=d;self.keep=keep;self.names=np.array(d.names)[keep].tolist();self.pen=d.pen[keep]
 def transform(self,q):return self.parent.transform(q)[:,self.keep]
def wild_test(q,f,names,B=3999):
 js=[f.d.names.index(n) for n in names];keep=np.ones(len(f.b),bool);keep[js]=False;d=Restricted(f.d,keep);null=Fit(q,design=d);X=null.x;G=f.x[:,js];W=null.p*(1-null.p);efficient=G-X@cho_solve(null.cf,X.T@(W[:,None]*G));a=efficient*(null.y-null.p)[:,None];gs=sums(a,q,['game_pk']);observed=gs.sum(0);centered=gs-gs.mean(0);V=centered.T@centered*len(gs)/(len(gs)-1);inv=np.linalg.inv(psd(V));stat=float(observed@inv@observed);rng=np.random.default_rng(SEED);w=rng.choice([-1,1],size=(B,len(gs)));draw=w@centered;stats=np.einsum('bi,ij,bj->b',draw,inv,draw);p=(1+(stats>=stat).sum())/(B+1)
 return dict(statistic=stat,df=len(names),wild_p=p,draws=B,null_gradient=null.gradient)
def main():
 q=load();tests=[];coeff=[]
 print('Fitting team-specific inventory effects',flush=True)
 fit=Fit(q,pooled=True,team_slopes=True);teams=fit.d.teams;G=np.zeros((len(fit.b),len(teams)))
 for j,tm in enumerate(teams):G[fit.d.names.index('inventory:Defense:'+tm),j]=1;G[fit.d.names.index('inventory:Batter:'+tm),j]=-1
 b=G.T@fit.b;a=fit.influence(G);S=covariance(a,q,['game_pk']);np.savez_compressed(R/'team_meta_inputs.npz',b=b,covariance=S,teams=teams)
 bayes=[]
 for label,ms,ts in [('primary',1,.5),('tighter',.5,.25),('wider',2,1)]:
  row,mu,tau,theta=meta_posterior(b,S,ms,ts);bayes.append(dict(prior=label,mu_sd=ms,tau_scale=ts,**row));np.savez_compressed(R/f'role_bayes_{label}.npz',mu=mu,tau=tau,theta=theta)
  if label=='primary':save('team_hierarchy',[dict(team=tm,stage1_log_ratio=b[j],stage1_se=np.sqrt(S[j,j]),posterior_mean=theta[:,j].mean(),posterior_low=np.quantile(theta[:,j],.025),posterior_high=np.quantile(theta[:,j],.975)) for j,tm in enumerate(teams)])
 save('role_bayesian',bayes);print(pd.DataFrame(bayes).to_string(index=False),flush=True)
 f=Fit(q,pooled=True);j=f.d.names.index('role_last');g=np.zeros(len(f.b));g[j]=1;working=interval(f.b[j],f.influence(g),q);wt=wild_test(q,f,['role_last']);dump('wild_role_test',dict(**wt,working_p=working['p'],primary_p=max(wt['wild_p'],working['p']),coefficient=working))
 print('Role wild test',wt,flush=True)
 print('Fitting prespecified contextual interactions',flush=True)
 fc=Fit(q,pooled=True,context_interactions=True);names=['role_last_progress','role_last_close'];js=[fc.d.names.index(x) for x in names];g=np.eye(len(fc.b))[:,js];a=fc.influence(g);v=fc.b[js];covs=covariances(a,q);joint=[]
 for name,c in covs.items():
  c=psd(c);stat=float(v@solve(c,v,assume_a='pos')/2);joint.append(dict(cluster=name,F=stat,p=fdist.sf(stat,2,29)))
 save('context_joint_tests',joint)
 for name,j in zip(names,js):coef=interval(fc.b[j],fc.influence(np.eye(len(fc.b))[:,j]),q);coeff.append(dict(name=name,**coef))
 save('context_coefficients',coeff);curves=[]
 for close in [0,1]:
  for inning in range(1,10):
   if close and inning<7:continue
   g=np.zeros(len(fc.b));g[fc.d.names.index('role_last')]=1;g[fc.d.names.index('role_last_progress')]=(inning-5)/4;g[fc.d.names.index('role_last_close')]=close;rr=interval(g@fc.b,fc.influence(g),q);curves.append(dict(inning=inning,lateclose=close,**rr))
 save('context_curves',curves)
 # Explicit game-score multiplier uncertainty for the two coefficient extensions.
 gs=sums(a,q,['game_pk']);rng=np.random.default_rng(SEED);draw=rng.choice([-1,1],size=(2000,len(gs)))@gs+v;save('context_game_bootstrap',[dict(name=n,estimate=v[j],low=np.quantile(draw[:,j],.025),high=np.quantile(draw[:,j],.975)) for j,n in enumerate(names)])
 dump('role_fit_diagnostics',dict(team_fit_gradient=fit.gradient,pooled_fit_gradient=f.gradient,context_fit_gradient=fc.gradient,team_min_events=q.groupby(['team','role'])['attempt'].sum().min(),stage1_max_se=np.sqrt(np.diag(S)).max(),covariance_min_eigenvalue=np.linalg.eigvalsh(S).min(),features_team=len(fit.b),features_context=len(fc.b),n=len(q),games=q.game_pk.nunique()))
 print(pd.DataFrame(joint).to_string(index=False),flush=True)
if __name__=='__main__':main()
