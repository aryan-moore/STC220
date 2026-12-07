from common import *
from methods import legacy
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q);old=pd.read_csv(SOURCE/'challenge_models.csv');rows=[];checks=[]
for role in ['Batter','Defense']:
 s=q[q.role.eq(role)].copy()
 for label,ss,geo,outs in [('Challenge geometry',s,True,['attempt','won_request']),('Selected request success',s[s.attempt.eq(1)],False,['success'])]:
  print('Reproduce',role,label,len(ss),flush=True);r,score=legacy(ss,geo,outs,('actor','other_actor'),label)
  for a in r.itertuples():
   z=old[old.role.eq(role)&old.model.eq(label)&old.outcome.eq(a.outcome)].iloc[0]
   error=abs(a.estimate-z.estimate);serror=abs(a.original_se-z.se);assert error<1e-7 and serror<1e-7,(role,label,error,serror)
   checks.append(dict(role=role,model=label,outcome=a.outcome,old_estimate=z.estimate,reproduced=a.estimate,max_difference=error,se_difference=serror,n=a.n))
  rows.append(r)
 third='pitcher' if role=='Defense' else 'catcher';ss=s[s.attempt.eq(1)]
 print('Prespecified selected-success geometry sensitivity',role,len(ss),flush=True)
 r,_=legacy(ss,True,['success'],('actor','other_actor',third),'Selected geometry + three participants');rows.append(r)
 save('tables/legacy_reproduction.csv',pd.concat(rows,ignore_index=True));save('tables/reproduction_differences.csv',pd.DataFrame(checks))
for name in ['challenge_robustness','accuracy_robustness','logistic_robustness']:
 save('tables/'+name+'_reused.csv',pd.read_csv(SOURCE/(name+'.csv')))
dump('logs/reproduction.json',dict(original_models_reproduced=4,new_selected_geometry_sensitivities=2,comparison_checks=len(checks),max_estimate_difference=max(r['max_difference'] for r in checks),max_original_se_difference=max(r['se_difference'] for r in checks),harmonized_intervals='Same candidate cluster routine and t29 as unified table,not the narrower published actor-df intervals',protected_outcomes_accessed=False,prior_files_preserved=preserve()))
print(pd.concat(rows)[['role','model','outcome','estimate','ci_low','ci_high']].to_string(index=False))
