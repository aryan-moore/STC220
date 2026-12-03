from common import *
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q);q=q[q.split.eq('exploration')].copy()
old=pd.read_csv(ROOT/'finalist_validation/results/project29_models.csv')
role_parts=[];est={}
for role,sign in [('Batter',-1),('Defense',1)]:
 a=pd.read_pickle(ROOT/('finalist_validation/logs/project29_primary_'+role+'_influence.pkl.gz'))
 s=q[q.role.eq(role)];assert set(map(tuple,a[KEY].to_numpy()))==set(map(tuple,s[KEY].to_numpy()))
 r=old[old.model.eq('primary_'+role)].iloc[0];est[role]=float(r.estimate)
 factor=(r.n-1)/(r.n-r['rank']-r.fe_rank)
 a['comparison_score']=a.influence_attempt*sign*np.sqrt(factor);role_parts.append(a)
a=pd.concat(role_parts,ignore_index=True);mats=M.covariance(a[['comparison_score']].to_numpy(),a,1);se=float(np.sqrt(max(float(v[0,0]) for v in mats.values())));b=est['Defense']-est['Batter'];crit=t.ppf(.975,29)
tests=[dict(test='Role interaction: Defense minus Batter',role='Both',estimate=b,se=se,ci_low=b-crit*se,ci_high=b+crit*se,p_value=2*t.sf(abs(b/se),29),n=len(a),df=29,interpretation='Formal difference of separately adjusted role coefficients,shared cluster covariance')]
sub=[];information=[]
for role in ['Batter','Defense']:
 s=q[q.role.eq(role)].copy()
 z=s[s.family.isin(['Fastball','Offspeed'])&s.prev_family.isin(['Fastball','Offspeed'])].copy()
 feat={'F_to_O':z.prev_family.eq('Fastball')&z.family.eq('Offspeed'),'O_to_F':z.prev_family.eq('Offspeed')&z.family.eq('Fastball')}
 contrasts={'F_to_O_vs_repeat_O':[1,0],'O_to_F_vs_repeat_F':[0,1],'F_to_O_minus_O_to_F':[1,-1]}
 r,inf,_=M.fit(z,feat,'direction_'+role,sequence=True,prior_family=False,contrasts=contrasts);r['role']=role;sub.append(r);information.append(inf)
 a=r[r.term.eq('F_to_O_minus_O_to_F')].iloc[0]
 tests.append(dict(test='Direction interaction',role=role,**{k:a[k] for k in ['estimate','se','ci_low','ci_high','p_value','n','df']},interpretation='F->Offspeed versus Offspeed->F conditional request contrasts;Breaking excluded;reference repeat-current family'))
 feat={'switch_main':s.family_switch,'switch_x_late_close':s.family_switch*s.late_close,'late_close':s.late_close}
 contrasts={'other_context_switch':[1,0,0],'late_close_switch':[1,1,0],'late_close_minus_other':[0,1,0]}
 r,inf,_=M.fit(s,feat,'late_close_'+role,sequence=True,contrasts=contrasts);r['role']=role;sub.append(r);information.append(inf)
 a=r[r.term.eq('late_close_minus_other')].iloc[0]
 tests.append(dict(test='Late-close interaction',role=role,**{k:a[k] for k in ['estimate','se','ci_low','ci_high','p_value','n','df']},interpretation='Pressure proxy,not validated win-leverage index:inning>=7 and absolute score<=2'))
 print('Completed prespecified interactions',role,flush=True)
tt=pd.DataFrame(tests);tt['holm_p']=multipletests(tt.p_value,method='holm')[1];save('results/interaction_tests.csv',tt)
ss=pd.concat(sub,ignore_index=True);ss['holm_p_all_subgroup_rows']=multipletests(ss.p_value,method='holm')[1];save('results/subgroup_estimates.csv',ss);save('results/interaction_information.csv',pd.concat(information,ignore_index=True))
support=q.groupby(['role','prev_family','family','late_close']).agg(n=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique')).reset_index();save('results/subgroup_support.csv',support)
equiv=[]
for record in old[old.model.str.startswith(('primary_','buffer_','pitcher_game_','without_physics_','exact_overlap_'))&old.status.eq('Estimated')].to_dict('records'):
 role='Batter' if record['model'].endswith('Batter') else 'Defense';s=q[q.role.eq(role)];rate=float(s.attempt.mean())
 for label,delta in [('original',.01 if role=='Batter' else .005),('half_pp',.005),('quarter_pp',.0025)]:
  v={k:record[k] for k in ['model','estimate','se','ci_low','ci_high','ci90_low','ci90_high','df','n']};v.update(role=role,margin_name=label,**M.tost(record,delta),baseline_rate=rate,bound_per1000=1000*delta,bound_relative_rate_percent=100*delta/rate,effect_per1000=1000*record['estimate'],ci_low_per1000=1000*record['ci_low'],ci_high_per1000=1000*record['ci_high']);equiv.append(v)
save('results/equivalence.csv',pd.DataFrame(equiv));dump('logs/interactions_run.json',dict(formal_interaction_tests=5,primary_holm_family=5,leverage_proxy_only=True,reused_primary_coefficients=True,protected_outcomes_accessed=False,prior_files_preserved=preserve()))
print(tt.to_string(index=False));print(pd.DataFrame(equiv).query("model in ['primary_Batter','primary_Defense']").to_string(index=False))
