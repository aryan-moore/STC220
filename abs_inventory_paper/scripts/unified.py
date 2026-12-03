from common import *
from methods import raw,overlap,matched,summarize
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q);rows=[];weights_info=[];diagnostics=[];vrows=[]
def record(s,v,inf,w,meta,label):
 r,score=summarize(s,v,inf,label);rows.append(r)
 vrows.append(dict(method=label,role=s.role.iloc[0],request_one=v[0],correction_one=v[1],request_two=v[2],correction_two=v[3]))
 f=s[KEY+['role','own_inventory','attempt','won_request','actor','pitcher','batter','team']].copy();f['weight']=w
 for j in range(4):f['influence_'+str(j)]=inf[:,j]
 if 'propensity' in meta:f['propensity']=meta['propensity']
 slug=label+'_'+s.role.iloc[0];f.to_pickle(OUT/('logs/weights_'+slug+'.pkl.gz'),compression={'method':'gzip','mtime':0})
 for bank,g in f.groupby('own_inventory'):
  ww=g.weight.to_numpy();weighted_requests=ww*g.attempt.to_numpy();weights_info.append(dict(method=label,role=s.role.iloc[0],bank=bank,n=len(g),sum_weights=float(ww.sum()),effective_opportunities=float(ww.sum()**2/(ww@ww)),effective_requests=float(weighted_requests.sum()**2/(weighted_requests@weighted_requests)),requests=int(g.attempt.sum()),corrections=int(g.won_request.sum()),max_normalized_weight=float(ww.max()/ww.sum())))
 if 'balance' in meta:
  save('tables/balance_'+slug+'.csv',meta['balance']);dump('logs/model_'+slug+'.json',dict(diagnostics=meta['diagnostics'],beta=meta['beta'].tolist(),feature_names=meta['feature_names']))
  diagnostics.append(dict(method=label,role=s.role.iloc[0],**meta['diagnostics']))
 elif meta:diagnostics.append(dict(method=label,role=s.role.iloc[0],**meta))
 print(r[r.outcome.isin(['request_difference','success_difference','yield_difference'])][['method','role','outcome','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
 save('tables/unified_outcomes.csv',pd.concat(rows,ignore_index=True));save('tables/weight_support.csv',pd.DataFrame(weights_info));save('tables/base_probabilities.csv',pd.DataFrame(vrows))
for role in ['Batter','Defense']:
 s=q[q.role.eq(role)].reset_index(drop=True);print('Unified framework',role,len(s),flush=True)
 v,inf,w,meta=raw(s);record(s,v,inf,w,meta,'raw')
 for label,geo,hist in [('overlap_geometry',True,False),('overlap_context',False,False),('overlap_history',True,True)]:
  a=s[s.history_restricted].reset_index(drop=True) if hist else s
  print('Fit bank propensity',role,label,len(a),flush=True);v,inf,w,meta=overlap(a,geo,hist);record(a,v,inf,w,meta,label)
 a,v,inf,w,meta=matched(s);meta['retained_fraction']=len(a)/len(s);record(a,v,inf,w,meta,'exact_common_cells')
allresults=pd.concat(rows,ignore_index=True);primary=allresults[allresults.method.eq('overlap_geometry')&allresults.outcome.isin(['request_difference','success_difference','yield_difference'])].copy()
assert len(primary)==6;primary['holm_p6']=multipletests(primary.p_value,method='holm')[1];primary['simultaneous_ci_low']=primary.estimate-t.ppf(1-.05/12,29)*primary.se;primary['simultaneous_ci_high']=primary.estimate+t.ppf(1-.05/12,29)*primary.se
save('tables/primary_six_contrasts.csv',primary);save('tables/weight_model_diagnostics.csv',pd.DataFrame(diagnostics))
dump('logs/unified_run.json',dict(propensity_fits=6,retuned=False,primary_tests=6,standardized_identity='C=R×Q by common weighting and ratio;not a product of independent standardizations',preserved_files=preserve(),protected_outcomes_accessed=False))
print('Primary six contrasts');print(primary[['role','outcome','estimate','ci_low','ci_high','holm_p6']].to_string(index=False))
