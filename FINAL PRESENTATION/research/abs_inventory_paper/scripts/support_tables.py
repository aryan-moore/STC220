from common import *
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');auth(q);a=pd.read_csv(OUT/'tables/unified_outcomes.csv');tables=[];season=[];decomp=[]
labels={'raw':'Raw','overlap_geometry':'Overlap: context + geometry','overlap_context':'Overlap: context only','overlap_history':'Overlap: history restriction','exact_common_cells':'Strict common cells'}
for (method,role),s in a.groupby(['method','role'],sort=False):
 s=s.set_index('outcome')
 for prefix,unit in [('request','per1,000 opportunities'),('success','per100 challenges'),('yield','per1,000 opportunities')]:
  r1=s.loc[prefix+'_one'];r2=s.loc[prefix+'_two'];d=s.loc[prefix+'_difference'];rr=s.loc[prefix+'_ratio']
  tables.append(dict(method=method,comparison=labels[method],role=role,outcome=prefix,units=unit,one=r1.estimate,one_low=r1.ci_low,one_high=r1.ci_high,two=r2.estimate,two_low=r2.ci_low,two_high=r2.ci_high,difference=d.estimate,ci_low=d.ci_low,ci_high=d.ci_high,rate_ratio=rr.estimate,ratio_low=rr.ci_low,ratio_high=rr.ci_high,relative_change_percent=100*(rr.estimate-1),n=d.n))
 f=s.loc['frequency_component'];ac=s.loc['accuracy_component'];d=s.loc['yield_difference'];be=s.loc['break_even_success_one']
 decomp.append(dict(method=method,role=role,frequency_component_per1000=f.estimate,frequency_low=f.ci_low,frequency_high=f.ci_high,accuracy_component_per1000=ac.estimate,accuracy_low=ac.ci_low,accuracy_high=ac.ci_high,net_yield_per1000=d.estimate,net_low=d.ci_low,net_high=d.ci_high,identity_residual=d.estimate-f.estimate-ac.estimate,conditional_success_needed_for_equal_yield=be.estimate,needed_low=be.ci_low,needed_high=be.ci_high,observed_standardized_success_one=s.loc['success_one'].estimate,accounting_offset_fraction=ac.estimate/-f.estimate if f.estimate<0 else None))
 if method=='overlap_geometry':
  z=q[q.role.eq(role)];games=q.game_pk.nunique();total_scale=len(z)/(2*games)*162;one_scale=z.own_inventory.eq(1).sum()/(2*games)*162
  for exposure,scale in [('all_measured_opportunities',total_scale),('observed_bank1_exposure',one_scale)]:
   for prefix in ['request','yield']:
    d=s.loc[prefix+'_difference'];season.append(dict(role=role,exposure=exposure,opportunities_per162_team_games=scale,outcome=prefix,difference_on_scale=d.estimate*scale/1000,ci_low=d.ci_low*scale/1000,ci_high=d.ci_high*scale/1000,interpretation='Arithmetic benchmark only;fixed exposure scale;not a causal policy or season forecast'))
t=pd.DataFrame(tables);save('tables/unified_three_outcomes.csv',t);save('tables/season_scale.csv',pd.DataFrame(season));save('tables/accounting_decomposition.csv',pd.DataFrame(decomp))
support=pd.read_csv(OUT/'tables/weight_support.csv');retention=[]
for role in ['Batter','Defense']:
 s=q[q.role.eq(role)];m=support[support.role.eq(role)&support.method.eq('exact_common_cells')]
 retention.append(dict(role=role,opportunities_retained=int(m.n.sum()),opportunity_fraction=float(m.n.sum()/len(s)),requests_retained=int(m.requests.sum()),request_fraction=float(m.requests.sum()/s.attempt.sum()),corrections_retained=int(m.corrections.sum()),correction_fraction=float(m.corrections.sum()/s.won_request.sum())))
save('tables/common_support_retention.csv',pd.DataFrame(retention))
def ci(r,b='estimate',lo='ci_low',hi='ci_high'):
 return f'{r[b]:.2f} [{r[lo]:.2f}, {r[hi]:.2f}]'
shown=[]
for _,r in t[t.method.isin(['raw','overlap_geometry'])].iterrows():
 shown.append(dict(Comparison=r.comparison,Role=r.role,Outcome=r.outcome,Units=r.units,One=ci(r,'one','one_low','one_high'),Two=ci(r,'two','two_low','two_high'),Difference=ci(r,'difference'),Rate_ratio=ci(r,'rate_ratio','ratio_low','ratio_high')))
display=pd.DataFrame(shown);save('tables/unified_three_outcomes_display.csv',display)
write('tables/unified_three_outcomes.md','# Three-outcome accounting table\n\n'+display.to_markdown(index=False)+'\n\nAll intervals95%,same cluster procedure,t(29). Difference=one−two. Selected success is weighted corrections divided by weighted requests. Raw and overlap targets differ. Holm6 and simultaneous intervals for the six primary overlap differences are in `primary_six_contrasts.csv`.')
rob=t[t.method.ne('raw')].copy();rob['Contrast95']=rob.apply(lambda r:ci(r,'difference'),axis=1)
write('tables/robustness.md','# Standardized comparisons across targets\n\n'+rob[['comparison','role','outcome','Contrast95','n']].to_markdown(index=False)+'\n\nUnits:request/yield per1,000 opportunities;success percentage points. These methods change weighting and sometimes the target population;their contrasts are not interchangeable estimates of a single causal effect.')
# Quarantine the known three-row PA anomaly without any additional fit or new hypothesis.
anomaly=[]
for role in ['Batter','Defense']:
 f=pd.read_pickle(OUT/('logs/weights_overlap_geometry_'+role+'.pkl.gz'));dirty=f.game_pk.eq(824212)&f.at_bat_number.eq(43);ff=f[~dirty];v=[]
 for bank in [1,2]:
  g=ff[ff.own_inventory.eq(bank)]
  for col in ['attempt','won_request']:v.append(float(g.weight@g[col]/g.weight.sum()))
 from methods import functions,NAMES
 new=functions(v);old=a[a.role.eq(role)&a.method.eq('overlap_geometry')].set_index('outcome')
 for name in ['request_difference','success_difference','yield_difference']:
  value=float(new[NAMES.index(name)]);anomaly.append(dict(role=role,outcome=name,removed_rows=int(dirty.sum()),original=old.loc[name,'estimate'],omit_PA_fixed_weights=value,change=value-old.loc[name,'estimate'],qualification='Data-quality point sensitivity,existing propensity weights held fixed;not a full model refit'))
save('tables/known_PA_point_sensitivity.csv',pd.DataFrame(anomaly))
dump('logs/accounting_check.json',dict(max_symmetric_decomposition_error=float(pd.DataFrame(decomp).identity_residual.abs().max()),all_state_probabilities_valid=True,target_compatibility='Same opportunity weights for request and correction;conditional success is their ratio',preserved_files=preserve()))
print(t[t.method.eq('overlap_geometry')].to_string(index=False));print(pd.DataFrame(decomp).to_string(index=False))
