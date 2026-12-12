from forecast_methods import *
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q)
metrics=[];gains=[];bins=[];refits=[];pred=[];modelmeta=[]
rng=np.random.default_rng(SEED)
for role in ['Batter','Defense']:
 tr=q[q.role.eq(role)&q.forecast_sample.eq('fit')].reset_index(drop=True);te=q[q.role.eq(role)&q.forecast_sample.eq('evaluate')].reset_index(drop=True)
 assert pd.to_datetime(tr.game_date).max()<pd.to_datetime(te.game_date).min()
 y=tr.attempt.to_numpy();yt=te.attempt.to_numpy();cg=pd.factorize(te.game_pk)[0];ng=cg.max()+1;counts=np.bincount(cg)
 boot=rng.multinomial(ng,np.full(ng,1/ng),size=1000);den=boot@counts
 for history,variant in [(False,'current_pitch_baseline'),(True,'prior_context_sensitivity')]:
  print(role,variant,len(tr),len(te),flush=True)
  x,xt,xx,xxt,meta=design(tr,te,history);base,w0=fit_model(x,y);ext,w1=fit_model(xx,y)
  p0=base.predict_proba(xt)[:,1];p1=ext.predict_proba(xxt)[:,1];l0=losses(yt,p0);l1=losses(yt,p1);delta=l0-l1
  meta.update(role=role,variant=variant,train_n=len(tr),evaluation_n=len(te),warnings=w0+w1,baseline_iterations=int(base.n_iter_[0]),extended_iterations=int(ext.n_iter_[0]),switch_logit_coefficient=float(ext.coef_[0,-1]/meta['switch_sd']))
  modelmeta.append(meta)
  for name,pp,ll in [('baseline',p0,l0),('extended',p1,l1)]:
   metrics.append(dict(role=role,variant=variant,model=name,n=len(te),events=int(yt.sum()),games=ng,log_loss=float(ll[:,0].mean()),brier=float(ll[:,1].mean()),**calibration(te,pp)))
   bb=np.clip(np.digitize(pp,[0,.01,.02,.04,.08,.16,.32,.64,1],right=False)-1,0,7)
   for bi in sorted(set(bb)):
    ss=te[bb==bi].copy();raw=M.rate(ss)
    bins.append(dict(role=role,variant=variant,model=name,bin=int(bi),n=len(ss),mean_prediction=float(pp[bb==bi].mean()),observed=float(ss.attempt.mean()),ci_low=raw['ci_low'],ci_high=raw['ci_high']))
  for j,name in enumerate(['log_loss','brier']):
   gain=float(delta[:,j].mean());score=(delta[:,j]-gain)[:,None]/len(te);mats=M.covariance(score,te,1);se=float(np.sqrt(max(float(v[0,0]) for v in mats.values())));df=29
   bg=np.bincount(cg,weights=delta[:,j]);rep=boot@bg/den;ci=np.quantile(rep,[.025,.975])
   gains.append(dict(role=role,variant=variant,metric=name,n=len(te),games=ng,gain_baseline_minus_extended=gain,se=se,ci_low=gain-t.ppf(.975,df)*se,ci_high=gain+t.ppf(.975,df)*se,upper_one_sided95=gain+t.ppf(.95,df)*se,baseline_score=float(l0[:,j].mean()),relative_gain_percent=100*gain/l0[:,j].mean(),relative_upper95_percent=100*(gain+t.ppf(.975,df)*se)/l0[:,j].mean(),eval_boot_ci_low=float(ci[0]),eval_boot_ci_high=float(ci[1]),qualifier='Conditional on fitted models; already-explored chronological evaluation'))
  pp=te[KEY+['game_date','role','game_pk','actor','pitcher','batter','team','family_switch','attempt']].copy();pp=pp.loc[:,~pp.columns.duplicated()];pp['variant']=variant;pp['baseline_prediction']=p0;pp['extended_prediction']=p1;pred.append(pp)
  save('results/prediction_metrics.csv',pd.DataFrame(metrics));save('results/prediction_gains.csv',pd.DataFrame(gains))
  if not history:
   train_groups=pd.factorize(tr.game_pk)[0];ntg=train_groups.max()+1
   for rep in range(100):
    tw=rng.multinomial(ntg,np.full(ntg,1/ntg))[train_groups];ew=rng.multinomial(ng,np.full(ng,1/ng))[cg]
    m0,_=fit_model(x,y,tw,start=base);m1,_=fit_model(xx,y,tw,start=ext)
    v0=losses(yt,m0.predict_proba(xt)[:,1]);v1=losses(yt,m1.predict_proba(xxt)[:,1]);val=np.sum((v0-v1)*ew[:,None],axis=0)/ew.sum()
    refits.append(dict(role=role,replicate=rep,log_loss_gain=float(val[0]),brier_gain=float(val[1])))
    if (rep+1)%20==0:print(role,'refit bootstrap',rep+1,flush=True);save('results/prediction_refit_bootstrap.csv',pd.DataFrame(refits))
pd.concat(pred,ignore_index=True).to_pickle(OUT/'logs/evaluation_predictions.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
save('results/prediction_metrics.csv',pd.DataFrame(metrics));save('results/prediction_gains.csv',pd.DataFrame(gains));save('results/calibration_bins.csv',pd.DataFrame(bins));save('results/prediction_refit_bootstrap.csv',pd.DataFrame(refits))
summary=[]
for role,s in pd.DataFrame(refits).groupby('role'):
 for col in ['log_loss_gain','brier_gain']:
  v=s[col];summary.append(dict(role=role,metric=col.replace('_gain',''),replicates=len(v),median=float(v.median()),ci_low=float(v.quantile(.025)),ci_high=float(v.quantile(.975)),positive_fraction=float(v.gt(0).mean()),qualification='Paired training/evaluation GAME bootstrap,preprocessing fixed; exploratory,not a future-season guarantee; cross-period actor dependence not fully modeled'))
save('results/prediction_refit_summary.csv',pd.DataFrame(summary));dump('logs/prediction_models.json',modelmeta)
dump('logs/prediction_run.json',dict(chronological=True,independent_confirmation=False,training_refits=100,evaluation_bootstraps=1000,prior_files_preserved=preserve(),protected_outcomes_accessed=False))
print(pd.DataFrame(gains).to_string(index=False));print(pd.DataFrame(summary).to_string(index=False))
