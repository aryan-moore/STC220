from common import *
b=pd.read_csv(OUT/'tables/bridge_results.csv');tot=pd.read_csv(OUT/'tables/retention_totals.csv').set_index('role');b['influence_frame_n']=b.n
b['target_n']=[int(tot.loc[r.role,'n' if r.method=='full_overlap' else 'retained']) for r in b.itertuples()]
b['fit_n']=[int(tot.loc[r.role,'n']) if r.method in ['full_overlap','full_fit_matched_target'] else (int(tot.loc[r.role,'retained']) if r.method=='matched_refit_overlap' else 0) for r in b.itertuples()]
save('tables/bridge_results.csv',b)
print('Separated fit, target and influence-frame sample sizes')
