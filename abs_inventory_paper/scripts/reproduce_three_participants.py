from common import *
from methods import legacy
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q);old=pd.read_csv(SOURCE/'accuracy_robustness.csv');rows=[];checks=[]
label='Selected context + three participants'
for role in ['Batter','Defense']:
 s=q[q.role.eq(role)&q.attempt.eq(1)].copy();third='pitcher' if role=='Defense' else 'catcher'
 r,_=legacy(s,False,['success'],('actor','other_actor',third),label);a=r.iloc[0];z=old[old.role.eq(role)&old.model.eq('Three-player FEs')].iloc[0]
 assert abs(a.estimate-z.estimate)<1e-7 and abs(a.original_se-z.se)<1e-7
 rows.append(r);checks.append(dict(role=role,model=label,outcome='success',old_estimate=z.estimate,reproduced=a.estimate,max_difference=abs(a.estimate-z.estimate),se_difference=abs(a.original_se-z.se),n=a.n))
previous=pd.read_csv(OUT/'tables/legacy_reproduction.csv');previous=previous[previous.model.ne(label)];save('tables/legacy_reproduction.csv',pd.concat([previous]+rows,ignore_index=True))
previous=pd.read_csv(OUT/'tables/reproduction_differences.csv');previous=previous[previous.model.ne(label)];save('tables/reproduction_differences.csv',pd.concat([previous,pd.DataFrame(checks)],ignore_index=True))
dump('logs/three_participant_reproduction.json',dict(existing_models_reproduced=2,purpose='Hold the three participant effects fixed while comparing existing context-only success models against the prespecified geometry sensitivity. This reproduces existing robustness,not new hypothesis testing.',max_estimate_difference=max(x['max_difference'] for x in checks),preserved_files=preserve()))
print(pd.concat(rows)[['role','estimate','ci_low','ci_high']].to_string(index=False))
