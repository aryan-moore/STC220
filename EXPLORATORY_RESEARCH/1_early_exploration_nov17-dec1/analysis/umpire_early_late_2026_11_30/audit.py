"""Critical-data-gate audit only. Never substitute game IDs for umpire IDs."""
from pathlib import Path
import sqlite3,json,hashlib,os,sys
import numpy as np
import pandas as pd
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];NAME=HERE.name;OUT=ROOT/'results'/NAME
sys.path.insert(0,str(ROOT/'analysis'))
from abs_inventory import KEY,CALLED,reconstruct

def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(name,obj):(OUT/name).write_text(json.dumps(obj,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(name,f):f.to_csv(OUT/(name+'.csv'),index=False)
def snapshot():
 ans={}
 for base,dirs,files in os.walk(ROOT):
  dirs[:]=[x for x in dirs if x not in {'.git','.venv','__pycache__','.mplconfig',NAME}]
  for name in files:
   p=Path(base)/name;s=p.stat();v=dict(size=s.st_size,mtime_ns=s.st_mtime_ns)
   if p.suffix in {'.py','.md','.txt'} and s.st_size<1000000:v['sha256']=sha(p)
   ans[str(p.relative_to(ROOT))]=v
 return ans
def preserve():
 before=json.loads((OUT/'preservation_before.json').read_text());assert before==snapshot(),'Earlier artifacts changed'
 return len(before)

def main():
 OUT.mkdir(exist_ok=True);dump('preservation_before.json',snapshot())
 splitfile=ROOT/'results/exploratory_directions/game_split.csv';splits=pd.read_csv(splitfile)
 allowed=sorted(splits.loc[splits.split.isin(['training','exploration']),'game_pk'].astype(int));reserved=set(splits.loc[splits.split.eq('reserved_confirmation'),'game_pk'])
 assert len(allowed)==1942 and len(reserved)==483 and not set(allowed)&reserved
 db=ROOT/'Data/MLB.sqlite';st=db.stat();ledger=[]
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
  c.execute('PRAGMA query_only=ON')
  tables=[x[0] for x in c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
  schema={t:c.execute('PRAGMA table_info('+t+')').fetchall() for t in tables};dump('actual_schema.json',schema)
  ids=','.join('?' for _ in allowed)
  q="SELECT game_pk,COUNT(*) AS pitches,COUNT(umpire) AS nonnull_umpire_pitches,COUNT(DISTINCT umpire) AS distinct_umpire_values FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ("+ids+') GROUP BY game_pk'
  cover=pd.read_sql_query(q,c,params=allowed);ledger.append(dict(sql=q,params=allowed,rows=len(cover)));assert set(cover.game_pk)==set(allowed)
  cover=cover.merge(splits[['game_pk','split']],on='game_pk',validate='one_to_one');save('umpire_coverage_by_game',cover)
  q="SELECT * FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ("+ids+')'
  ch=pd.read_sql_query(q,c,params=allowed);ledger.append(dict(sql=q,params=allowed,rows=len(ch)));assert set(ch.game_pk)<=set(allowed) and not set(ch.game_pk)&reserved
 fields=[]
 for t,rows in schema.items():
  keys=[r[1] for r in rows if 'ump' in r[1].lower() or 'official' in r[1].lower()]
  fields.append(dict(table=t,umpire_related_columns=';'.join(keys),identity_join_available=False))
 save('identity_schema_audit',pd.DataFrame(fields))
 old=ROOT/'results/four_new_candidates_2026_11_29';source=json.loads((old/'source_manifest.json').read_text());cache=old/'authorized_2026.pkl.gz'
 assert sha(cache)==source['cache_sha256'] and source['protected_records_accessed'] is False
 p=pd.read_pickle(cache);assert set(p.game_pk)==set(allowed) and not set(p.game_pk)&reserved and not p.duplicated(KEY).any()
 rawcols=KEY+['description','inning','inning_topbot','batter','pitcher','fielder_2','home_team','away_team']
 rebuilt,issues,_=reconstruct(p[rawcols],ch);assert issues.empty
 pp=rebuilt[KEY+['human_call']].merge(p[KEY+['human_call']],on=KEY,suffixes=('_reconstructed','_cache'),validate='one_to_one')
 same=pp.human_call_reconstructed.eq(pp.human_call_cache)|(pp.human_call_reconstructed.isna()&pp.human_call_cache.isna());assert same.all()
 geometry=np.isfinite(p[['plate_x','plate_z','sz_bot','sz_top']]).all(axis=1)&p.sz_bot.gt(0)&p.sz_top.gt(p.sz_bot)
 # These are call-prediction observations, not legal ABS opportunities. Avoid
 # whole-game position-player classifications in a prospective data definition.
 called=p.description.isin(CALLED)&p.human_call.isin(['B','S'])&p.inning.between(1,9)&p.pitch_type.ne('PO')
 valid=called&geometry
 p['phase']=np.select([p.inning.between(1,3),p.inning.between(4,9)],['early1-3','later4-9'],default='outside')
 sample=[]
 for label in ['training','exploration']:
  f=p[p.split.eq(label)];ids0=set(f.game_pk);u=cover[cover.split.eq(label)];g=f[valid.loc[f.index]]
  early=g[g.phase.eq('early1-3')];late=g[g.phase.eq('later4-9')]
  sample.append(dict(split=label,authorized_games=len(ids0),raw_pitch_events=len(f),valid_original_calls_and_geometry=len(g),early_called_pitches=len(early),later_called_pitches=len(late),games_with_early_and_later_calls=len(set(early.game_pk)&set(late.game_pk)),nonnull_umpire_pitches=int(u.nonnull_umpire_pitches.sum()),games_with_umpire_id=int(u.nonnull_umpire_pitches.gt(0).sum()),historical_identity_control_games=0))
 save('results_table',pd.DataFrame(sample))
 save('call_phase_coverage',p.loc[valid].groupby(['split','phase']).agg(calls=('game_pk','size'),games=('game_pk','nunique'),original_strikes=('human_call',lambda x:int(x.eq('S').sum()))).reset_index())
 audit=[]
 for col in ['plate_x','plate_z','sz_bot','sz_top','balls','strikes','stand','p_throws','pitch_type','release_speed','fielder_2','pitcher','batter','inning','outs_when_up','home_team','away_team']:
  audit.append(dict(column=col,rows=len(p),missing=int(p[col].isna().sum())))
 save('required_field_audit',pd.DataFrame(audit))
 status=[]
 for metric in ['log_loss','brier_score','calibration','game_bootstrap_improvement_CI','identity_adjusted_increment']:
  status.append(dict(metric=metric,baseline_value=None,early_signal_value=None,increment=None,status='Not estimated: critical umpire-identity gate failed; not a zero-effect estimate'))
 save('forecast_result_status',pd.DataFrame(status))
 checks=[('1942 authorized source games',len(cover)==1942),('603 training games',int(cover.split.eq('training').sum())==603),('1339 exploration games',int(cover.split.eq('exploration').sum())==1339),('No reserved records returned',not set(cover.game_pk)&reserved),('573061 raw pitch rows',int(cover.pitches.sum())==573061),('Zero nonnull umpire IDs',int(cover.nonnull_umpire_pitches.sum())==0),('All cache game sizes agree with actual database',cover.set_index('game_pk').pitches.sort_index().eq(p.groupby('game_pk').size().sort_index()).all()),('Reconstructed initial human calls match validated cache',bool(same.all())),('8414 official reviews reconciled',len(ch)==8414 and int(p.review.sum())==8414),('No duplicate pitch keys',not p.duplicated(KEY).any()),('No usable identity mapping in MLB table schemas',all(not any('ump' in r[1].lower() or 'official' in r[1].lower() for r in schema[t]) for t in tables if t!='pitches'))]
 for name,ok in checks:assert ok,name
 save('verification_checks',pd.DataFrame([dict(check=n,passed=bool(v)) for n,v in checks]))
 dump('query_ledger.json',ledger);dump('source_manifest.json',dict(database=str(db),size=st.st_size,mtime_ns=st.st_mtime_ns,cache=str(cache),cache_sha256=sha(cache),split_sha256=sha(splitfile),protected_outcomes_accessed=False,authorized_games=1942,protected_games_excluded=483,raw_pitches=len(p),official_reviews=len(ch),valid_called_pitches=int(valid.sum()),geometry_missing_raw=int((~geometry).sum()),forecast_models_fitted=0,reason='Required historical umpire-identity control and same-person linkage unavailable'))
 n=preserve();assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
 dump('decision.json',dict(go=False,decision='Finalize the existing boundary-composition paper',reason='All authorized umpire IDs missing; mandatory identity-independent forecasting comparison cannot be completed with the current validated database',predictive_effect_tested=False,predictive_effect_zero_claimed=False,forecast_models_fitted=0,source_checks_passed=len(checks),earlier_artifacts_preserved=n,protected_games_accessed=False))
 print(pd.DataFrame(sample).to_string(index=False),flush=True);print(json.dumps(dict(source_checks=len(checks),earlier_artifacts_preserved=n,go=False)),flush=True)

if __name__=='__main__':main()
