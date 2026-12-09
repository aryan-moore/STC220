"""Freeze-gated, single-use reserved-game test. Refuses another unlock or primary fit."""
from support import *
import os,sys,sqlite3,pickle,traceback
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import numpy as np,pandas as pd
import model_core as model
from pipeline import cohort,RAW_COLUMNS,K
from inference import result

def confirm_freeze():
 f=json.loads((OUT/'pre_analysis/FREEZE.json').read_text());assert f['status']=='FROZEN_BEFORE_RESERVED_ACCESS'
 for name,h in f['executable_sha256'].items():assert sha(OUT/name)==h,('Frozen executable changed',name)
 for name,h in f['pre_analysis_sha256'].items():assert sha(OUT/name)==h,('Frozen input changed',name)
 db=ROOT/'Data/MLB.sqlite';assert db.stat().st_size==f['source_database_stat']['size'] and db.stat().st_mtime_ns==f['source_database_stat']['mtime_ns'],'Source database metadata changed'
 assert json.loads((OUT/'pre_analysis/development_consistency.json').read_text())['passed'];return f

def main():
 f=confirm_freeze();reserved=pd.read_csv(OUT/'pre_analysis/permitted_primary_after_unlock_game_ids.csv').game_pk.astype(int).tolist();assert len(reserved)==483 and len(set(reserved))==483
 for n in ['audit/UNLOCK_STARTED.json','audit/PRIMARY_FIT_STARTED.json','tables/holdout_primary.csv']:
  if (OUT/n).exists():raise RuntimeError('Single-use guard: a prior unlock or primary run exists; no second test permitted.')
 stamp=dict(timestamp_utc=utc(),freeze_sha256=sha(OUT/'pre_analysis/FREEZE.json'),authorized_games=reserved,authorization='User explicitly authorized one-time reserved validation after pre-analysis freeze.')
 with (OUT/'audit/UNLOCK_STARTED.json').open('x') as g:json.dump(stamp,g,indent=2)
 event('reserved_access_unlocked',freeze_sha256=stamp['freeze_sha256'],games=483)
 try:
  db=ROOT/'Data/MLB.sqlite';ledger=[];ph=','.join('?' for _ in reserved);where="year=2026 AND game_type='R' AND game_pk IN ("+ph+")"
  with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
   con.execute('PRAGMA query_only=ON')
   def query(table,columns):
    sql='SELECT '+columns+' FROM '+table+' WHERE '+where+' ORDER BY game_pk'+(',at_bat_number,pitch_number' if table!='abs_games' else '')
    frame=pd.read_sql_query(sql,con,params=reserved);assert set(frame.game_pk)<=set(reserved)
    h=hashlib.sha256(pd.util.hash_pandas_object(frame,index=False).to_numpy().tobytes()).hexdigest();entry=dict(timestamp_utc=utc(),table=table,sql=sql,parameters=reserved,rows=len(frame),returned_value_hash=h);ledger.append(entry);event('reserved_query_completed',table=table,rows=len(frame),returned_value_hash=h);write_json(OUT/'audit/query_ledger.json',ledger);return frame
   raw=query('pitches',','.join(RAW_COLUMNS));reviews=query('abs_challenges','*');games=query('abs_games','*')
  assert set(raw.game_pk)==set(reserved),'At least one frozen reserved game has no source pitches'
  assert not games.game_pk.duplicated().any() and set(games.game_pk)==set(reserved) and games.has_abs.eq(1).all(),'ABS game metadata unavailable or inconsistent'
  totals=reviews.groupby('game_pk').agg(n=('is_overturned','size'),wins=('is_overturned','sum')).reindex(reserved,fill_value=0);gm=games.set_index('game_pk').reindex(reserved);assert totals.n.eq(gm.n_challenges).all() and totals.wins.eq(gm.n_overturned).all(),'Review totals disagree with game metadata'
  ids=json.loads((OUT/'pre_analysis/position_player_policy_ids.json').read_text());q,old,flow,info=cohort(raw,reviews,ids);assert set(q.game_pk)<=set(reserved) and not set(q.game_pk)&set(pd.read_csv(OUT/'pre_analysis/prohibited_primary_fit_game_ids.csv').game_pk)
  # Fixed adequacy gates, all specified before access; no alternative model if they fail.
  counts=q.groupby(['role','own_inventory']).attempt.agg(['size','sum']).reset_index().rename(columns={'size':'opportunities','sum':'requests'});counts['raw_request_rate']=counts.requests/counts.opportunities;counts.to_csv(OUT/'tables/holdout_role_inventory_counts.csv',index=False);flow.to_csv(OUT/'tables/holdout_funnel.csv',index=False);games.to_csv(OUT/'audit/holdout_game_metadata.csv',index=False)
  assert q.game_pk.nunique()>=50 and len(counts)==4 and (counts.opportunities>=100).all() and (counts.requests>=20).all(),'Frozen minimum support gate failed'
  for field in ['own_successes','opp_successes','opportunities_before','since_review_opportunities','day','score_own']:assert np.isfinite(q[field]).all(),('Invalid required covariate',field)
  with (OUT/'pre_analysis/frozen_design.pkl').open('rb') as g:d=pickle.load(g)
  X=d.transform(q);assert np.isfinite(X).all(),'Nonfinite frozen design';unknown={c:sorted(set(q[c].astype(str))-set(d.enc.categories_[j])) for j,c in enumerate(d.cats)};write_json(OUT/'audit/unknown_categories.json',unknown)
  q.to_pickle(OUT/'audit/holdout_analysis_rows.pkl.gz',compression={'method':'gzip','mtime':0});write_json(OUT/'audit/cohort_audit.json',dict(**info,requested_reserved_games=483,contributing_games=int(q.game_pk.nunique()),all_queries_reserved_only=True,holdout_analysis_sha256=sha(OUT/'audit/holdout_analysis_rows.pkl.gz'),new_specifications=0,unknown_category_policy='Frozen handle_unknown=ignore; no new category fitting.'))
  event('frozen_cohort_built',records=len(q),requests=int(q.attempt.sum()),contributing_games=int(q.game_pk.nunique()))
  with (OUT/'audit/PRIMARY_FIT_STARTED.json').open('x') as g:json.dump(dict(timestamp_utc=utc(),model_sha256=sha(OUT/'code/model_core.py'),n=len(q),primary_fit_number=1),g,indent=2)
  event('primary_fit_started',fit_number=1,n=len(q),features=len(d.names))
  fitted=model.fit(q,design=d);res,scores=result(fitted,'Reserved_holdout');pd.DataFrame([res]).to_csv(OUT/'tables/holdout_primary.csv',index=False);scores.to_csv(OUT/'tables/holdout_game_scores.csv',index=False);pd.DataFrame({'name':d.names,'beta':fitted.b}).to_csv(OUT/'tables/holdout_coefficients.csv',index=False)
  # Arithmetic verification of this same fitted contrast; no second optimization/model/test.
  j=d.names.index('role_last');g=np.zeros(len(d.names));g[j]=1;v=np.linalg.solve(fitted.h,g);u=(fitted.x@v)*(fitted.y-fitted.p);u-=u.mean();s=pd.DataFrame({'game':q.game_pk,'u':u}).groupby('game').u.sum();se=float(np.sqrt((s@s)*len(s)/(len(s)-1)));assert abs(se-res['se_game'])<1e-10
  write_json(OUT/'audit/numerical_check.json',dict(passed=True,independent_same_fit_game_se=se,primary_fit_count=1,alternative_holdout_models=0,development_outcomes_in_primary_fit=0))
  event('primary_fit_completed',fit_number=1,OR_ratio=res['OR_ratio'],low=res['low'],high=res['high'],p_two_sided=res['p_two_sided'],criterion=res['criterion_upper95_below1']);write_json(OUT/'audit/EXECUTION_COMPLETED.json',dict(timestamp_utc=utc(),status='PRIMARY_COMPLETED',primary_fit_count=1,primary_result_sha256=sha(OUT/'tables/holdout_primary.csv')))
  print(json.dumps(res,indent=2),flush=True)
 except Exception as error:
  write_json(OUT/'audit/EXECUTION_FAILED.json',dict(timestamp_utc=utc(),status='FROZEN_EXECUTION_FAILED_NO_REPLACEMENT_TEST',error=str(error),traceback=traceback.format_exc()));event('frozen_execution_failed',error=str(error));raise
if __name__=='__main__':main()
