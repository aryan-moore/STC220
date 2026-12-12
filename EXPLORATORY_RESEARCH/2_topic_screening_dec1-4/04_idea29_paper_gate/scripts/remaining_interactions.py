from common import *
from statsmodels.stats.multitest import multipletests
q=pd.read_pickle(ROOT/'idea29_final_validation/logs/analysis_rows.pkl.gz');auth(q);q=q[q.split.eq('exploration')].copy()
sub=[];info=[];new=[];support=[]
for role in ['Batter','Defense']:
 s=q[q.role.eq(role)].copy()
 features={'switch':s.family_switch,'switch_x_bank1':s.family_switch*s.own_inventory.eq(1)}
 contrasts={'bank2_switch':[1,0],'bank1_switch':[1,1],'bank1_minus_bank2':[0,1]}
 r,i,_=M.fit(s,features,'inventory_'+role,sequence=True,contrasts=contrasts);r['role']=role;sub.append(r);info.append(i)
 a=r[r.term.eq('bank1_minus_bank2')].iloc[0];new.append(dict(test='Inventory interaction:bank1 minus bank2',role=role,**{k:a[k] for k in ['estimate','se','ci_low','ci_high','p_value','n','df']}))
 for bank,z in s.groupby('own_inventory'):support.append(dict(test='inventory',role=role,group=str(bank),n=len(z),requests=int(z.attempt.sum()),switches=int(z.family_switch.sum()),games=z.game_pk.nunique()))
 s=s[s.inning.le(3)|s.inning.ge(7)].copy();late=s.inning.ge(7)
 features={'switch':s.family_switch,'switch_x_late':s.family_switch*late}
 contrasts={'early_switch':[1,0],'late_switch':[1,1],'late_minus_early':[0,1]}
 r,i,_=M.fit(s,features,'phase_'+role,sequence=True,contrasts=contrasts);r['role']=role;sub.append(r);info.append(i)
 a=r[r.term.eq('late_minus_early')].iloc[0];new.append(dict(test='Inning interaction:late minus early',role=role,**{k:a[k] for k in ['estimate','se','ci_low','ci_high','p_value','n','df']}))
 for group,z in s.groupby(late):support.append(dict(test='phase',role=role,group='late7-9' if group else 'early1-3',n=len(z),requests=int(z.attempt.sum()),switches=int(z.family_switch.sum()),games=z.game_pk.nunique()))
 print('Completed remaining interactions',role,flush=True)
old=pd.read_csv(ROOT/'idea29_final_validation/results/interaction_tests.csv').drop(columns=['holm_p']);alltests=pd.concat([old,pd.DataFrame(new)],ignore_index=True);alltests['holm_p9']=multipletests(alltests.p_value,method='holm')[1]
save('tables/interaction_family.csv',alltests);save('tables/new_subgroup_estimates.csv',pd.concat(sub,ignore_index=True));save('tables/interaction_information.csv',pd.concat(info,ignore_index=True));save('tables/interaction_support.csv',pd.DataFrame(support))
dump('logs/interaction_run.json',dict(new_joint_models=4,new_formal_tests=4,total_holm_family=9,preserved_files=preserve(),protected_outcomes_accessed=False))
print(alltests[['test','role','estimate','ci_low','ci_high','p_value','holm_p9']].to_string(index=False))
