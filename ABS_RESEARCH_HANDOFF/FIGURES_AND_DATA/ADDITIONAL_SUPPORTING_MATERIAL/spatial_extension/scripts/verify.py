"""Finite, declared checks of the spatial evidence and preservation."""
from common import *

def main():
 checks={};split=pd.read_csv(S/'split_manifest.csv');allowed=set(split.loc[split.split.eq('exploration'),'game_pk']);reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 for role in ROLES:
  q=load(role);assert len(q)==(58503 if role=='Batter' else 129786);assert not q.duplicated(KEY).any();assert q.won_request.le(q.attempt).all();assert q.own_inventory.isin([1,2]).all()
  assert set(q.game_pk)<=allowed and not set(q.game_pk)&reserved
  assert np.max(abs(distance(q)*(1 if role=='Batter' else -1)-q.M))<1e-10
  assert np.max(abs(q.x_norm-q.plate_x/(17/24)*np.where(q.stand.eq('R'),-1,1)))<1e-12
  raw=pd.read_csv(R/f'raw_rates_{role}.csv');cells=raw[raw.kind.eq('region')]
  assert cells.n.sum()==len(q) and cells.requests.sum()==q.attempt.sum()
  for _,r in cells.iterrows():assert abs(r.estimate-r.requests/r.n)<1e-12
  a=pd.read_csv(R/f'adjusted_rates_{role}.csv');d=pd.read_csv(R/f'adjusted_differences_{role}.csv')
  assert a.estimate.between(0,1).all() and (a.ci_low<=a.estimate).all() and (a.ci_high>=a.estimate).all()
  for spec in ['primary','additive','spatial','game']:
   x=a[a.spec.eq(spec)].pivot(index='key',columns='bank',values='estimate');dd=d[d.spec.eq(spec)].set_index('key').estimate
   assert np.max(abs((x[1]-x[2])-dd))<1e-12
   coef=pd.read_csv(R/f'coefficients_{spec}_{role}.csv');p=np.load(R/f'model_{spec}_{role}.npz');assert coef.term.tolist()==p['names'].tolist();assert np.max(abs(coef.coefficient-p['beta']))<1e-12
  diag=pd.read_csv(R/f'model_diagnostics_{role}.csv');cv=pd.read_csv(R/f'cv_{role}.csv');assert diag.converged.all() and diag.gradient_max.lt(1e-4).all() and cv.training_gradient.lt(1e-4).all()
  pred=pd.read_pickle(R/f'cv_predictions_{role}.pkl.gz')
  for spec,x in pred.groupby('spec'):
   assert len(x)==len(q) and not x.duplicated(KEY).any() and np.array_equal((x.game_pk%3).to_numpy(),x.fold.to_numpy())
   z=x.merge(q[KEY+['attempt']],on=KEY,validate='one_to_one');assert z.observed.eq(z.attempt).all() and z.probability.between(0,1).all()
  accounting=pd.read_csv(R/f'raw_location_accounting_{role}.csv').set_index(['region','component']);gap=q.loc[q.last.eq(1),'attempt'].mean()-q.loc[q.last.eq(0),'attempt'].mean()
  parts=accounting.loc[('All','location_composition'),'estimate']+accounting.loc[('All','within_region_request_rate'),'estimate'];assert abs(parts-gap)<1e-12
  checks[role]=dict(n=len(q),games=q.game_pk.nunique(),requests=int(q.attempt.sum()),official_overturns=int(q.won_request.sum()),converged_specs=len(diag),cv_model_folds=len(cv),identity_checks_passed=True)
 caseq=load('Defense');s=caseq[caseq.catcher.eq(676439)];assert len(s)==1975 and s.catcher_attempt.sum()==43 and s.pitcher_attempt.sum()==1
 casepitch=caseq[caseq.game_pk.eq(822946)&caseq.at_bat_number.eq(53)&caseq.pitch_number.eq(6)];assert len(casepitch)==1 and casepitch.won_request.iloc[0]==1 and not casepitch.retained.iloc[0]
 assert abs(casepitch.M.iloc[0]-.03502063670251815)<1e-10
 old=json.loads((R/'prior_files.json').read_text());changed=[]
 for name,st in old.items():
  path=ROOT/name
  if not path.exists() or [path.stat().st_size,path.stat().st_mtime_ns]!=st:changed.append(name)
 posters=json.loads((R/'poster_hashes_before.json').read_text());bad=[name for name,hash_ in posters.items() if sha(ROOT/name)!=hash_]
 assert not changed,changed;assert not bad,bad
 checks.update(passed=True,protected_games=len(reserved),protected_outcomes_read=False,raw_database_opened=False,prior_file_metadata_unchanged=len(old),poster_hashes_unchanged=len(posters),case_verified=True,pointwise_intervals_not_independent_validation=True)
 dump('verification',checks);print(json.dumps(checks,indent=2))

if __name__=='__main__':main()
