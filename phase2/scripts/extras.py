"""Joint value-adjustment comparison and fixed matched-magnitude diagnostics."""
import numpy as np,pandas as pd
from scipy.stats import chi2
from analysis import ROOT,T,sha,save,jsave,enrich,Fit,summarize_model,cluster_cov,result

def main():
 f=enrich(pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz'))
 f['global_index']=np.arange(len(f));f['cluster_actor']=f.actor_id.astype(int)
 g=f[f.split.eq('exploration')&~f.catcher_mismatch].copy().reset_index(drop=True)
 models={}
 for label,val in [('M1_context',False),('M2_value',True)]:models[label]={r:Fit.restore(g[g.role.eq(r)],val,1,label) for r in ['Batter','Defense']}
 # Joint log-odds test of both role differences in score×phase coefficients.
 coefficient=[];fit_by_model={};fits=models['M1_context']
 for label,fits in models.items():
  estimate=[];influences=[]
  for term in ['leading_phase1','leading_phase2']:
   est=0;inf=np.zeros(len(g));pos=pd.Series(np.arange(len(g)),index=g.global_index)
   for role,sgn in [('Batter',-1),('Defense',1)]:
    fit=fits[role];v=np.zeros(len(fit.beta));v[fit.names.index(term)]=sgn
    est+=v@fit.beta;inf[pos.reindex(fit.f.global_index).to_numpy()]+=(fit.x@fit.lu.solve(v))*(fit.f.attempt.to_numpy()-fit.p)
   estimate.append(est);influences.append(inf);coefficient.append(result(est,inf,g,model=label,term='Defense_minus_Batter_'+term,scale='Log odds'))
  vv=cluster_cov(g,np.column_stack(influences));stat=float(np.array(estimate)@np.linalg.solve(vv,np.array(estimate)))
  coefficient.append(dict(model=label,term='Joint role differences in middle/late score interactions',scale='Wald chi square',estimate=stat,degrees_of_freedom=2,p_exploratory=float(chi2.sf(stat,2))))
 save('formal_coefficient_interactions',pd.DataFrame(coefficient))
 # Values held fixed is a residual association diagnostic, not a causal direct effect.
 comparisons={}
 for label,consistent in [('M1_context',True),('M2_value',True),('M2_values_held',False)]:
  rr,inf=summarize_model(g,models['M1_context' if label=='M1_context' else 'M2_value'],label,consistent)
  estimate=rr[(rr.role=='Defense_minus_Batter')&rr.contrast.eq('late_minus_early_score_gap')].estimate.iloc[0]
  comparisons[label]=(estimate,inf)
 rows=[]
 for label in ['M2_value','M2_values_held']:
  a,ia=comparisons[label];b,ib=comparisons['M1_context'];rows.append(result(a-b,ia-ib,g,comparison=label+'_minus_M1',interpretation='Change in fitted triple risk contrast; not causal mediation or optimal strategy'))
 save('value_adjustment_change',pd.DataFrame(rows))
 # Each score magnitude has its own matched target; no ±5 tail bin enters.
 magnitudes=[]
 for mag in [1,2,3]:
  print('Matched magnitude',mag,flush=True)
  rr,_=summarize_model(g,models['M1_context'],'M1_magnitude_'+str(mag),target_rule=lambda x:x.abs_margin.eq(mag));magnitudes.append(rr)
 save('matched_magnitude_sensitivity',pd.concat(magnitudes,ignore_index=True))
 inventory=[]
 for inv in [1,2]:
  gg=g.copy();gg['own_inventory']=inv
  rr,_=summarize_model(gg,models['M1_context'],'M1_fixed_inventory_'+str(inv));inventory.append(rr)
 save('fixed_inventory_targets',pd.concat(inventory,ignore_index=True))
 # Actual game-state descriptions include large margins/decided games rather
 # than imposing unsupported matched-score counterfactuals on those cells.
 rows=[]
 for role,r in g.groupby('role'):
  for phase,z in r.groupby('phase'):
   for state,mask in [('close_abs1_2',z.abs_margin.between(1,2)),('large_margin5plus',z.abs_margin.ge(5)),('competitive_WP',z.pre_own_wp.between(.1,.9)),('decided_WP',~z.pre_own_wp.between(.1,.9))]:
    for status,s in z[mask].groupby('status'):
     rate=s.attempt.mean();v=(s.attempt.to_numpy()-rate)/len(s)
     entry=result(rate,v,s) if rate not in [0,1] else dict(estimate=rate,se=np.nan,ci_low=np.nan,ci_high=np.nan)
     rows.append(dict(role=role,phase=phase,state=state,status=status,n=len(s),challenges=int(s.attempt.sum()),overturns=int(s.success.sum()),mean_run_stake=s.run_stake.mean(),mean_wp_stake=s.wp_stake.mean(),corrected_win_units_per1000=float(1000*(s.success*s.wp_stake).mean()),**entry))
 save('observed_strategic_states',pd.DataFrame(rows))
 jsave('extras_manifest',dict(status='completed',reserved_records_accessed=False,script_sha256=sha(__file__),note='Uses saved coefficients; rebuilds score-checked Hessians. Magnitude and inventory target sensitivity, joint value-adjustment comparison and formal coefficient interactions.'))
 print(pd.DataFrame(rows).head().to_string(index=False));print(pd.read_csv(T/'value_adjustment_change.csv').to_string(index=False))
if __name__=='__main__':main()
