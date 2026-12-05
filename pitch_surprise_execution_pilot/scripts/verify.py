from common import *
from features import MAP
from sklearn.metrics import log_loss,brier_score_loss

def main():
 checks=preserve();q=pd.read_pickle(OUT/'results/analysis.pkl.gz');auth(q);assert len(q)==76380 and not q.duplicated(KEY).any();assert q.date.min()==pd.Timestamp('2025-09-06') and q.date.max()==pd.Timestamp('2025-09-28')
 assert q.whiff.le(q.swing).all();assert int(q.whiff.sum())==8897;assert int(q.swing.sum())==36795
 prob=q[[f'prob_{f}' for f in ['Fastball','Breaking','Offspeed','Other']]].to_numpy();assert np.allclose(prob.sum(axis=1),1) and (prob>0).all();actual=np.array([['Fastball','Breaking','Offspeed','Other'].index(f) for f in q.family]);assert np.max(abs(q.surprise+np.log(prob[np.arange(len(q)),actual])))<1e-12
 # Independent SQL counts verify that recorded repertoire histories exclude the target day.
 sample=q.sort_values(KEY).iloc[np.linspace(0,len(q)-1,8).astype(int)];c=db();history=[]
 types=list(MAP)
 for row in sample.itertuples():
  n=c.execute(f'SELECT COUNT(*) FROM pitches WHERE game_year=2025 AND game_type="R" AND pitcher=? AND game_date < ? AND pitch_type IN ({",".join("?" for _ in types)}) AND description NOT IN ("automatic_ball","automatic_strike")',[int(row.pitcher),str(row.date.date())]+types).fetchone()[0];assert n==row.prior_pitcher_n,(n,row.prior_pitcher_n);history.append(dict(game_pk=row.game_pk,pitcher=row.pitcher,date=row.date,source_history=n,recorded_history=row.prior_pitcher_n))
 c.close();save('chronology_validation.csv',pd.DataFrame(history))
 assert np.allclose(q.miss,np.hypot(12*q.plate_x-q.naive_x_in,12*q.plate_z-q.naive_z_in))
 coord=pd.read_csv(OUT/'results/coordinate_validation.csv');assert coord[coord.field.isin(['vx0','vy0','vz0','ax','ay','az'])].max_abs_difference.lt(1e-10).all()
 ids=pd.read_csv(OUT/'results/identifier_validation.csv');assert ids.id_found.all() and ids.atbat_agrees.all() and ids.uuid_coordinates_agree.all();assert ids.loc[~ids.key_agrees,'pa_has_timer_violation'].all()
 metrics=pd.read_csv(OUT/'results/predictive_metrics.csv');gains=pd.read_csv(OUT/'results/predictive_gains.csv')
 for target in ['raw','training_only_calibrated']:
  p=pd.read_pickle(OUT/f'results/predictions_{target}.pkl.gz');auth(p);assert p.date.ge('2025-09-15').all()
  for model in ['A','B','C','D','D_additive']:
   row=metrics[(metrics.target==target)&(metrics.model==model)].iloc[0];assert abs(log_loss(p.whiff,p[model])-row.logloss)<1e-12;assert abs(brier_score_loss(p.whiff,p[model])-row.brier)<1e-12
  for row in gains[gains.target.eq(target)].itertuples():
   a=metrics[(metrics.target==target)&(metrics.model==row.before)][row.loss].iloc[0];b=metrics[(metrics.target==target)&(metrics.model==row.after)][row.loss].iloc[0];assert abs(a-b-row.gain)<1e-12
 assert pd.read_csv(OUT/'results/predictive_convergence.csv').converged.all()
 for p in (OUT/'scripts').glob('*.py'):compile(p.read_text(),str(p),'exec')
 checks.update(n=len(q),train_n=int(q.date.lt('2025-09-15').sum()),evaluation_n=int(q.date.ge('2025-09-15').sum()),independent_history_checks=len(history),surprise_probability_identity=True,identifier_validation_rows=len(ids),prediction_metrics_recomputed=True,all_models_converged=True,figures=len(list((OUT/'figures').glob('*.png'))),recommendation='NO-GO; finished ABS poster unchanged')
 assert checks['figures']==3
 dump('logs/verification.json',checks);dump('logs/artifact_manifest.json',{str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.csv','.png','.pdf']});print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
