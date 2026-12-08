from common import *
from scipy.special import logsumexp,betaln,logit
from scipy.optimize import minimize
from sklearn.metrics import log_loss,brier_score_loss
UGRID=np.linspace(-3,3,601);SGRID=np.linspace(.01,1.5,150)
def offset_posterior(q,p,scale=.5):
 ids=sorted(q.catcher.unique());ll=[];raw=[]
 eta=logit(np.clip(p,1e-9,1-1e-9));y=q.catcher_attempt.to_numpy()
 for catcher in ids:
  ix=q.catcher.eq(catcher).to_numpy();likelihood=y[ix].sum()*UGRID-np.logaddexp(0,eta[ix,None]+UGRID[None,:]).sum(0);ll.append(likelihood-likelihood.max());raw.append(UGRID[np.argmax(likelihood)])
 ll=np.array(ll);prior=-.5*(UGRID[None,:]/SGRID[:,None])**2-np.log(SGRID[:,None])-.5*np.log(2*np.pi);logevidence=logsumexp(ll[:,None,:]+prior[None,:,:],axis=2)+np.log(UGRID[1]-UGRID[0]);ls=logevidence.sum(0)-.5*(SGRID/scale)**2;sw=np.exp(ls-logsumexp(ls));conditional=np.exp(ll[:,None,:]+prior[None,:,:]-logsumexp(ll[:,None,:]+prior[None,:,:],axis=2,keepdims=True));posterior=(conditional*sw[None,:,None]).sum(1)
 rows=[];means={};raws={};info=p*(1-p);mean_sigma2=(sw*SGRID**2).sum()
 for j,c in enumerate(ids):
  ix=q.catcher.eq(c).to_numpy();cdf=posterior[j].cumsum();mean=posterior[j]@UGRID;means[c]=mean;raws[c]=raw[j];I=info[ix].sum();reliability=(sw*(SGRID**2*I/(1+SGRID**2*I))).sum();rows.append(dict(catcher=c,n=int(ix.sum()),requests=int(y[ix].sum()),expected=p[ix].sum(),raw_rate=y[ix].mean(),raw_offset=raw[j],posterior_mean=mean,posterior_low=np.interp(.025,cdf,UGRID),posterior_high=np.interp(.975,cdf,UGRID),information=I,reliability=reliability))
 cdf=sw.cumsum();summary=dict(prior_scale=scale,sigma_mean=sw@SGRID,sigma_median=np.interp(.5,cdf,SGRID),sigma_low=np.interp(.025,cdf,SGRID),sigma_high=np.interp(.975,cdf,SGRID),prob_sigma_gt_02=sw[SGRID>.2].sum(),upper_grid_mass=sw[-1],mean_sigma2=mean_sigma2)
 return rows,summary,means,raws,sw,posterior
def main():
 q=load();q=q[q.role.eq('Defense')].reset_index(drop=True);tr=q[q.game_date.lt('2026-08-01')].reset_index(drop=True);te=q[q.game_date.ge('2026-08-01')].reset_index(drop=True)
 context=Fit(tr,y='catcher_attempt');p=context.p;pt=context.predict(te);y=te.catcher_attempt.to_numpy();summ=[];preds={};postrows=[]
 for scale in [.25,.5,1.]:
  rows,s,means,raw,sw,post=offset_posterior(tr,p,scale);summ.append(s);preds[f'Bayes_{scale}']=expit(logit(np.clip(pt,1e-9,1-1e-9))+te.catcher.map(means).fillna(0).to_numpy());print('Catcher sigma',s,flush=True)
  if scale==.5:
   save('catcher_posteriors',rows);np.savez_compressed(R/'catcher_posterior_grid.npz',sigma_grid=SGRID,sigma_weights=sw,u_grid=UGRID,posterior=post,ids=np.array(sorted(tr.catcher.unique())))
   raw_offsets=te.catcher.map(raw).fillna(0).to_numpy();preds['unpooled_offset']=expit(logit(np.clip(pt,1e-9,1-1e-9))+raw_offsets)
   rel=[];reference=tr.catcher_attempt.mean()
   for n in [25,50,100,200,500,1000,2000,5000,10000]:
    vals=SGRID**2*n*reference*(1-reference)/(1+SGRID**2*n*reference*(1-reference));rel.append(dict(n=n,reference_risk=reference,posterior_mean_reliability=sw@vals))
   save('catcher_reliability_curve',rel)
   req=[]
   for target in [.5,.8]:
    vals=target/(1-target)/(SGRID**2*reference*(1-reference));order=np.argsort(vals);cdf=sw[order].cumsum();req.append(dict(target_reliability=target,reference_risk=reference,n_median=np.interp(.5,cdf,vals[order]),n_low=np.interp(.025,cdf,vals[order]),n_high=np.interp(.975,cdf,vals[order])))
   save('catcher_required_opportunities',req)
 save('catcher_hyperparameters',summ)
 ag=tr.groupby('catcher').agg(n=('attempt','size'),y=('catcher_attempt','sum'));rawrate=(ag.y+.5)/(ag.n+1);league=(tr.catcher_attempt.sum()+.5)/(len(tr)+1);preds['league']=np.repeat(league,len(te));preds['raw_rate']=te.catcher.map(rawrate).fillna(league).to_numpy();preds['context']=pt
 met=[];comparisons=[]
 for name,pred in preds.items():
  ci,cs=old.calibration(y,pred);met.append(dict(model=name,n=len(te),games=te.game_pk.nunique(),logloss=log_loss(y,pred),brier=brier_score_loss(y,pred),calibration_intercept=ci,calibration_slope=cs,predicted=pred.mean(),observed=y.mean()));comparisons+=prediction_intervals(te,y,pt,pred,'context_to_'+name)
 save('catcher_prediction_metrics',met);save('catcher_prediction_comparisons',comparisons)
 # Raw beta-binomial is a diagnostic; contextual trial probabilities differ.
 yy=ag.y.to_numpy();nn=ag.n.to_numpy()
 def objective(z):
  mu=expit(z[0]);k=np.exp(z[1]);return -(betaln(yy+mu*k,nn-yy+(1-mu)*k)-betaln(mu*k,(1-mu)*k)).sum()
 opt=minimize(objective,[logit(league),np.log(100)],bounds=[(-8,-1),(-2,12)],method='L-BFGS-B');mu=expit(opt.x[0]);k=np.exp(opt.x[1]);dump('raw_beta_binomial_diagnostic',dict(mean=mu,concentration=k,latent_sd=np.sqrt(mu*(1-mu)/(k+1)),converged=bool(opt.success),interpretation='Unadjusted diagnostic, not skill: varying geometry/context violates exchangeable equal-risk trials within catcher.'))
 # Regression to the mean: groups chosen from early adjusted unpooled effects only.
 early=q[q.game_date.lt('2026-07-01')].reset_index(drop=True);later=q[q.game_date.ge('2026-07-01')].reset_index(drop=True);f=Fit(early,y='catcher_attempt');er,es,emeans,eraw,_,_=offset_posterior(early,f.p,.5);ee=pd.DataFrame(er);latecounts=later.groupby('catcher').size();eligible=ee[ee.n.ge(30)&ee.catcher.map(latecounts).fillna(0).ge(30)].copy();eligible['quartile']=pd.qcut(eligible.raw_offset.rank(method='first'),4,labels=['Low early','Middle low','Middle high','High early']);mapping=eligible.set_index('catcher').quartile
 rt=[];rng=np.random.default_rng(SEED)
 for period,z in [('early',early),('later',later)]:
  z=z[z.catcher.isin(mapping.index)].copy();z['q']=z.catcher.map(mapping);z['expected']=f.predict(z);z['residual']=z.catcher_attempt-z.expected
  for group,zz in z.groupby('q',observed=True):
   g=zz.groupby('game_pk').agg(s=('residual','sum'),n=('residual','size'));ix=rng.integers(0,len(g),(2000,len(g)));draw=g.s.to_numpy()[ix].sum(1)/g.n.to_numpy()[ix].sum(1);rt.append(dict(period=period,group=str(group),n=len(zz),catchers=zz.catcher.nunique(),excess_rate=zz.residual.mean(),low=np.quantile(draw,.025),high=np.quantile(draw,.975)))
 save('catcher_regression_to_mean',rt);dump('catcher_diagnostics',dict(context_gradient=context.gradient,n_training=len(tr),training_games=tr.game_pk.nunique(),n_test=len(te),test_games=te.game_pk.nunique(),training_catchers=tr.catcher.nunique(),test_catchers=te.catcher.nunique(),known_catcher_fraction=te.catcher.isin(tr.catcher).mean(),catcher_requests_training=tr.catcher_attempt.sum(),pitcher_requests_training=tr.pitcher_attempt.sum(),posterior_context_uncertainty_included=False))
 print(pd.DataFrame(met).to_string(index=False),flush=True)
if __name__=='__main__':main()
