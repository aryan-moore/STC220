"""Assemble checked small tables for the poster and a numerical claim ledger."""
from common import *
import shutil
def main():
 base=pd.read_csv(ROOT/'abs_inventory_paper/tables/unified_outcomes.csv');base=base[(base.method=='overlap_geometry')&base.outcome.isin([v+'_'+k for v in ['request','success','yield'] for k in ['one','two','difference']])].copy()
 bridge=pd.read_csv(ROOT/'abs_poster_final/tables/bridge_results.csv');bridge=bridge[(bridge.role=='Defense')&bridge.method.isin(['full_overlap','full_fit_matched_target','matched_refit_overlap','strict_cell_weighting'])].copy()
 sensitivity=pd.read_csv(ROOT/'FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv');paired=pd.read_csv(ROOT/'abs_methods_extension/results/selection_bridge_changes.csv')
 count=pd.read_csv(OUT/'results/count_retention.csv');count=count[(count.role=='Defense')&(count.bank=='all')&(count.side=='all')].copy()
 relax=pd.read_csv(OUT/'results/restriction_relaxations.csv');relax=relax[relax.role=='Defense'];est=pd.read_csv(OUT/'results/relaxation_estimates.csv').query('role=="Defense"')
 raw=pd.read_csv(ROOT/'abs_inventory_paper/tables/raw_counts_rates.csv')
 components=pd.read_csv(ROOT/'abs_methods_extension/results/frequency_accuracy.csv');components=components[(components.method=='overlap_full')&components.quantity.isin(['frequency_component','accuracy_component'])]
 profiles=pd.read_csv(OUT/'results/retained_excluded_profiles.csv');sides=profiles[(profiles.role=='Defense')&(profiles.dimension=='geometry_side')]
 bal=pd.read_csv(OUT/'results/balance_all_features.csv').query('rule=="full"');balance=[]
 for role,g in bal.groupby('role'):balance.append(dict(role=role,max_smd_before=float(g.smd_before_full.abs().max()),max_smd_after=float(g.smd_after.abs().max())))
 sizes=pd.read_csv(OUT/'results/target_ess.csv').query('rule in ["full","reference"]');ex=pd.read_csv(OUT/'results/worked_support_example.csv')
 yy=bridge[(bridge.outcome=='yield_difference')].set_index('method');shrink=100*(1-abs(yy.loc['full_fit_matched_target','estimate'])/abs(yy.loc['full_overlap','estimate']))
 data=dict(baseline=base.to_dict('records'),bridge=bridge.to_dict('records'),sensitivity=sensitivity.query('role=="Defense"').to_dict('records'),paired=paired.query('role=="Defense"').to_dict('records'),counts=count.to_dict('records'),relaxations=relax.to_dict('records'),relaxation_estimates=est.to_dict('records'),raw=raw.to_dict('records'),components=components.to_dict('records'),sides=sides.to_dict('records'),balance=balance,ess=sizes.to_dict('records'),example=ex.to_dict('records'),shrink_pct=shrink)
 dump('results/poster_data.json',data)
 claims=[]
 def add(claim,value,unit,source,selector,low=None,high=None,scope='Exploration cohort; descriptive or adjusted association, never causal'):
  claims.append(dict(claim=claim,value=value,unit=unit,ci_low=low,ci_high=high,source=source,selector=selector,scope=scope))
 for r in base.itertuples():add(r.role+' '+r.outcome,r.estimate,r.units,'abs_inventory_paper/tables/unified_outcomes.csv',f'method=overlap_geometry; role={r.role}; outcome={r.outcome}',r.ci_low,r.ci_high)
 for r in bridge[bridge.outcome.isin(['yield_difference','yield_one','yield_two','yield_ratio'])].itertuples():add(r.method+' '+r.outcome,r.estimate,r.units,'abs_poster_final/tables/bridge_results.csv',f'role=Defense; method={r.method}; outcome={r.outcome}',r.ci_low,r.ci_high)
 for label,k,n in [('Defensive opportunity retention',114908,129786),('Defensive request retention',797,3103),('Defensive correction retention',198,1799)]:add(label,k/n*100,'percent','results/raw_audit.json / results/retained_excluded_profiles.csv',f'{k}/{n}',scope='Exact observed-cohort retention; no sampling interval claimed')
 for r in relax.itertuples():add(r.rule+' correction retention',r.correction_pct,'percent','results/restriction_relaxations.csv','role=Defense; rule='+r.rule,scope='Post-result diagnostic; exact observed cohort')
 for r in count.itertuples():
  for k in ['opportunity_pct','correction_pct']:add(f'{r.balls}-{r.strikes} {k}',getattr(r,k),'percent','results/count_retention.csv',f'role=Defense; bank=all; side=all; balls={r.balls}; strikes={r.strikes}',scope='Exact observed count-specific retention; no sampling interval claimed')
 add('Point magnitude reduction',shrink,'percent','abs_poster_final/tables/bridge_results.csv','100*(1-|restricted gap|/|full gap|)',scope='Point estimate magnitude only; no causal reduction or CI asserted')
 pp=paired.query('role=="Defense" and before=="overlap_full"').iloc[0];add('Paired population shift',pp.change,'corrections per 1000 opportunities','abs_methods_extension/results/selection_bridge_changes.csv','Defense; overlap_full to fixed_fit_selected',pp.ci_low,pp.ci_high)
 add('0-0 retained correction composition',181/198*100,'percent','results/count_retention.csv','181/198; denominator is retained corrections, not all 0-0 corrections')
 add('Overturn-favoring opportunity retention',847/5657*100,'percent','results/retained_excluded_profiles.csv','Defense; geometry_side; 847/(847+4810)')
 for label,val,unit,source,selector in [
  ('Analysis opportunities',188289,'pitches','results/raw_audit.json','sum of role checks'),
  ('Exploration games',1339,'games','results/raw_audit.json','source_games'),
  ('Defense opportunities',129786,'pitches','results/raw_audit.json','role_checks; Defense'),
  ('Batting opportunities',58503,'pitches','results/raw_audit.json','role_checks; Batter'),
  ('Overturn-favoring defensive opportunities',5657,'pitches','results/retained_excluded_profiles.csv','Defense; geometry_side=overturn_favoring; sum n'),
  ('Overturn-favoring share',5657/129786*100,'percent','results/retained_excluded_profiles.csv','5657/129786'),
  ('Overturn-favoring populated cells',1416,'cells','results/cells_Defense.csv','geometry>=4'),
  ('Overturn-favoring retained cells',40,'cells','results/cells_Defense.csv','geometry>=4 and keep'),
  ('Counts with zero retained corrections',9,'counts','results/count_retention.csv','Defense; bank=all; side=all; retained_corrections=0')]:
  add(label,val,unit,source,selector,scope='Exact observed cohort or sample-design diagnostic')
 for r in balance:
  for key in ['max_smd_before','max_smd_after']:add(r['role']+' '+key,r[key],'standardized mean difference','results/balance_all_features.csv',f'role={r["role"]}; rule=full; max abs feature difference')
 for r in sizes.itertuples():
  for key in ['ess','request_ess','correction_ess']:add(f'{r.role} {r.rule} group {r.bank} {key}',getattr(r,key),'effective weighted observations','results/target_ess.csv',f'role={r.role}; rule={r.rule}; bank={r.bank}',scope='Weight-concentration diagnostic, not independent cluster count')
 for r in components.itertuples():add(r.role+' '+r.quantity,r.estimate,'corrections per 1000 opportunities','abs_methods_extension/results/frequency_accuracy.csv',f'method=overlap_full; role={r.role}; quantity={r.quantity}',r.ci_low,r.ci_high)
 save('numerical_claims.csv',pd.DataFrame(claims))
 for path in ['abs_inventory_paper/tables/unified_outcomes.csv','abs_poster_final/tables/bridge_results.csv','abs_methods_extension/results/frequency_accuracy.csv','abs_methods_extension/results/selection_bridge_changes.csv','FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv','abs_inventory_paper/tables/raw_counts_rates.csv']:
  shutil.copyfile(ROOT/path,OUT/'sources'/Path(path).name)
 print('Assembled',len(claims),'quantitative claims; original point estimates unchanged.')
if __name__=='__main__':main()
