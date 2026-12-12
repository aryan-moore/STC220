"""One audit-safety check,not a new hypothesis: quarantine the anomalous count PA."""
from forecast_methods import *
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q)
bad=pd.read_csv(OUT/'results/count_replay_discrepancies.csv')[['game_pk','at_bat_number']].drop_duplicates()
marked=q.merge(bad.assign(anomalous_pa=True),on=['game_pk','at_bat_number'],how='left',validate='many_to_one');dirty=marked.anomalous_pa.eq(True)
save('results/anomalous_PA_model_rows.csv',marked.loc[dirty,KEY+['role','split','forecast_sample','attempt']])
clean=marked[~dirty].copy();results=[]
for role in sorted(marked.loc[dirty,'role'].unique()):
 ex=clean[clean.role.eq(role)&clean.split.eq('exploration')]
 r,_,_=M.fit(ex,{'family_switch':ex.family_switch},'omit_count_anomaly_PA_'+role,sequence=True);r['role']=role;save('results/audit_PA_association_sensitivity.csv',r)
 tr=clean[clean.role.eq(role)&clean.forecast_sample.eq('fit')].reset_index(drop=True);te=clean[clean.role.eq(role)&clean.forecast_sample.eq('evaluate')].reset_index(drop=True)
 x,xt,xx,xxt,meta=design(tr,te,False);base,_=fit_model(x,tr.attempt.to_numpy());ext,_=fit_model(xx,tr.attempt.to_numpy())
 p0=base.predict_proba(xt)[:,1];p1=ext.predict_proba(xxt)[:,1];l0=losses(te.attempt.to_numpy(),p0);l1=losses(te.attempt.to_numpy(),p1)
 for j,name in enumerate(['log_loss','brier']):
  delta=l0[:,j]-l1[:,j];b=float(delta.mean());mats=M.covariance(((delta-b)/len(te))[:,None],te,1);se=float(np.sqrt(max(float(v[0,0]) for v in mats.values())))
  results.append(dict(role=role,metric=name,fit_n=len(tr),evaluation_n=len(te),removed_rows=int(dirty.sum()),gain=b,ci_low=b-t.ppf(.975,29)*se,ci_high=b+t.ppf(.975,29)*se,baseline_score=float(l0[:,j].mean()),extended_score=float(l1[:,j].mean())))
save('results/audit_PA_prediction_sensitivity.csv',pd.DataFrame(results))
dump('logs/audit_sensitivity.json',dict(reason='Count replay found one raw foul-row inconsistency;three later defensive nonrequests in same PA are also quarantined here to assess uncertainty',new_hypothesis=False,primary_cohort_unchanged=True,extra_model_fits='One previously defined conditional model and one baseline/extended forecast pair;no model selection',removed_model_rows=int(dirty.sum()),removed_fitting_rows=int((dirty&marked.forecast_sample.eq('fit')).sum()),removed_evaluation_rows=int((dirty&marked.forecast_sample.eq('evaluate')).sum()),prior_files_preserved=preserve(),protected_outcomes_accessed=False))
print(pd.DataFrame(results).to_string(index=False));print(r[['model','n','estimate','ci_low','ci_high']].to_string(index=False))
