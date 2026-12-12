"""Independent arithmetic, cohort, source reproduction, and preservation checks."""
from common import *

def main():
 checks=verify_preserved();q=pd.read_pickle(ROOT/'abs_inventory_paper/logs/analysis_rows.pkl.gz');auth(q)
 assert len(q)==188289 and q.game_pk.nunique()==1339
 f=pd.read_csv(OUT/'results/weighting_estimates.csv');d=pd.read_csv(OUT/'results/frequency_accuracy.csv')
 for (role,method),g in d.groupby(['role','method']):
  a=g.set_index('quantity').estimate
  assert abs(a.frequency_component+a.accuracy_component-a.yield_difference)<1e-9
  v=pd.read_csv(OUT/f'results/base_{role}_{method}.csv').iloc[0]
  assert 0<v.c1<v.r1<1 and 0<v.c2<v.r2<1,(role,method,v)
  assert abs((v.c1-v.c2)*1000-a.yield_difference)<1e-9
  jac=P.jacobian(v[['r1','c1','r2','c2']].to_numpy(float));assert np.max(abs(jac[12]+jac[13]-jac[8]))<1e-8
 # Recover the original published overlap and strict contrasts independently.
 prior=pd.read_csv(ROOT/'abs_poster_final/tables/bridge_results.csv')
 for role in ['Batter','Defense']:
  for method,oldmethod in [('overlap_full','full_overlap'),('strict_cells','strict_cell_weighting'),('fixed_fit_selected','full_fit_matched_target'),('selected_refit_overlap','matched_refit_overlap')]:
   x=f[f.role.eq(role)&f.method.eq(method)&f.outcome.eq('yield_difference')].iloc[0]
   y=prior[prior.role.eq(role)&prior.method.eq(oldmethod)&prior.outcome.eq('yield_difference')].iloc[0]
   assert abs(x.estimate-y.estimate)<1e-8,(role,method,x.estimate,y.estimate)
  z=f[f.role.eq(role)&f.outcome.eq('yield_difference')].set_index('method').estimate
  change=pd.read_csv(OUT/'results/selection_bridge_changes.csv');change=change[change.role.eq(role)]
  assert abs(change.change.sum()-(z.strict_cells-z.overlap_full))<1e-9
 # AJ incidence is the direct empirical event fraction here: no unknown follow-up.
 s=pd.read_csv(OUT/'results/survival_spells.csv');auth(s);c=pd.read_csv(OUT/'results/survival_curves.csv')
 for (role,bank),g in s.groupby(['role','bank']):
  cg=c[c.role.eq(role)&c.bank.eq(bank)]
  assert (cg.challenge_cif.diff().fillna(0)>=-1e-12).all()
  assert (cg.active_survival.diff().fillna(0)<=1e-12).all()
  for row in cg.itertuples():
   direct=((g.duration<=row.time)&g.cause.eq('request')).mean()
   assert abs(direct-row.challenge_cif)<1e-12
   assert abs(g.duration.gt(row.time).mean()-row.active_survival)<1e-12
  assert int(g.opportunities.sum())>=int(g.cause.eq('request').sum())
 assert s[s.cause.eq('request')].opportunities.gt(0).all()
 assert np.array_equal(s.duration,np.where(s.cause.eq('request'),s.opportunities,s.opportunities+.5))
 assert s.bank.isin([1,2]).all()
 diag=json.loads((OUT/'logs/survival_cohort.json').read_text());assert diag['bank_disagreements']==diag['review_without_bank']==diag['requests_outside_proxy']==0
 for role in ['Batter','Defense']:
  assert json.loads((OUT/f'logs/hazard_{role}.json').read_text())['converged']
 assert np.isfinite(f[['estimate','ci_low','ci_high']].to_numpy()).all()
 diagfit=pd.read_csv(OUT/'results/outcome_fit_diagnostics.csv');assert len(diagfit)==8 and diagfit.max_gradient.lt(1e-6).all()
 for p in (OUT/'logs/initial_batting').glob('base_*.csv'):
  a=pd.read_csv(p);b=pd.read_csv(OUT/'results'/p.name);assert np.max(abs(a.to_numpy()-b.to_numpy()))<1e-8
 checks.update(original_estimates_reproduced=True,compatible_decomposition_verified=True,AJ_equals_empirical_incidence=True,survival_replay_disagreements=0,analysis_rows=len(q),analysis_games=q.game_pk.nunique(),survival_spells=len(s),all_results_exploratory=True)
 dump('logs/verification.json',checks)
 dump('logs/delivery_manifest.json',{str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.py','.csv','.md','.png','.pdf']})
 print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
