from common import *
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.special import expit
from scipy.stats import t
q=pd.read_pickle(ROOT/'idea29_final_validation/logs/analysis_rows.pkl.gz');auth(q)
saved=pd.read_pickle(ROOT/'idea29_final_validation/logs/evaluation_predictions.pkl.gz');auth(saved)
rows=[];eq=[];diagnostics=[]
for role in ['Batter','Defense']:
 tr=q[q.role.eq(role)&q.forecast_sample.eq('fit')].reset_index(drop=True);te=q[q.role.eq(role)&q.forecast_sample.eq('evaluate')].reset_index(drop=True)
 print('Recover identical extended model',role,len(tr),len(te),flush=True)
 xb,xtb,x,xt,meta=F.design(tr,te,False);model,warnings=F.fit_model(x,tr.attempt.to_numpy())
 old=saved[saved.role.eq(role)&saved.variant.eq('current_pitch_baseline')].set_index(KEY).loc[pd.MultiIndex.from_frame(te[KEY])]
 pred=model.predict_proba(xt)[:,1];diff=float(np.max(abs(pred-old.extended_prediction.to_numpy())))
 assert diff<1e-7,(role,diff)
 z=sparse.hstack([x,np.ones((len(tr),1))],format='csc');zt=sparse.hstack([xt,np.ones((len(te),1))],format='csc');beta=np.r_[model.coef_[0],model.intercept_[0]]
 flagindex=xt.shape[1]-1;eta=np.asarray(zt@beta).ravel();unitbeta=beta[flagindex]/meta['switch_sd']
 p0=expit(eta-unitbeta*te.family_switch.to_numpy());p1=expit(eta+unitbeta*(1-te.family_switch.to_numpy()));rd=p1-p0;b=float(rd.mean())
 w0=p0*(1-p0);w1=p1*(1-p1);g=np.asarray(zt.T@(w1-w0)).ravel()/len(te)
 g[flagindex]=((1-meta['switch_mean'])*w1.sum()+meta['switch_mean']*w0.sum())/(meta['switch_sd']*len(te))
 pt=model.predict_proba(x)[:,1];pen=np.ones(z.shape[1]);pen[-1]=0
 h=(z.T@z.multiply((pt*(1-pt))[:,None])+sparse.diags(pen)).tocsc();a=spsolve(h,g);solveerr=float(np.max(abs(h@a-g)))
 train_score=(tr.attempt.to_numpy()-pt)*np.asarray(z@a).ravel();train_score-=train_score.mean();target_score=(rd-b)/len(te)
 joined=pd.concat([tr,te],ignore_index=True);score=np.r_[train_score,target_score]
 cov=M.covariance(score[:,None],joined,1);se=float(np.sqrt(max(float(v[0,0]) for v in cov.values())));df=29;crit=t.ppf(.975,df)
 out=dict(role=role,fit_n=len(tr),standardization_n=len(te),standardized_RD=b,se=se,ci_low=b-crit*se,ci_high=b+crit*se,ci90_low=b-t.ppf(.95,df)*se,ci90_high=b+t.ppf(.95,df)*se,per1000=1000*b,mean_probability_switch=float(p1.mean()),mean_probability_repeat=float(p0.mean()),df=df,interpretation='Model-standardized current-pitch ridge association on chronological evaluation target;not causal;different estimand from full-exploration LPM',fit_iterations=int(model.n_iter_[0]))
 rows.append(out)
 for label,delta in [('original',.01 if role=='Batter' else .005),('half_pp',.005),('quarter_pp',.0025)]:
  pv=max(t.sf((b+delta)/se,df),t.cdf((b-delta)/se,df));eq.append(dict(role=role,margin=label,bound=delta,rd=b,se=se,tost_p=pv,equivalent_05=pv<.05,qualifier='Secondary standardized-ridge estimand;does not replace original LPM inference'))
 diagnostics.append(dict(role=role,saved_prediction_max_difference=diff,solve_max_error=solveerr,influence_sum=float(score.sum()),warnings=warnings,gradient_norm=float(np.linalg.norm(g)),gamma_unit_scale=float(unitbeta),se_target_only=float(np.sqrt(max(float(v[0,0]) for v in M.covariance(target_score[:,None],te,1).values())))))
 outrows=te[KEY+['actor','batter','pitcher','team','family_switch']].copy();outrows['p_repeat']=p0;outrows['p_switch']=p1;outrows['rd']=rd;outrows['target_influence']=target_score;outrows.to_pickle(OUT/('logs/standardized_target_'+role+'.pkl.gz'),compression={'method':'gzip','mtime':0})
 influence=joined[KEY+['actor','batter','pitcher','team']].copy();influence['influence']=score;influence.to_pickle(OUT/('logs/standardized_influence_'+role+'.pkl.gz'),compression={'method':'gzip','mtime':0})
save('tables/standardized_risk_differences.csv',pd.DataFrame(rows));save('tables/standardized_equivalence_secondary.csv',pd.DataFrame(eq));dump('logs/standardization_diagnostics.json',diagnostics)
dump('logs/standardization_run.json',dict(existing_extended_models_recovered=2,baseline_refits=0,retuned=False,uncertainty='First-order joint training/target clustered sandwich,features fixed,ridge bias/model-selection uncertainty excluded',preserved_files=preserve(),protected_outcomes_accessed=False))
print(pd.DataFrame(rows).to_string(index=False));print(pd.DataFrame(eq).to_string(index=False))
