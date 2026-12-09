"""Audit artifacts and arithmetic without querying outcomes or rerunning a fit."""
from support import *
import json,math
import numpy as np,pandas as pd
from scipy.stats import t
from PIL import Image
import xml.etree.ElementTree as ET

def main():
 f=json.loads((OUT/'pre_analysis/FREEZE.json').read_text());checks={}
 def check(n,b):
  checks[n]=bool(b)
  if not b:raise AssertionError(n)
 for n,h in f['executable_sha256'].items():check('frozen_code:'+n,sha(OUT/n)==h)
 for n,h in f['pre_analysis_sha256'].items():check('frozen_input:'+n,sha(OUT/n)==h)
 check('freeze_document_hash',sha(OUT/'pre_analysis/FREEZE.json')==(OUT/'pre_analysis/FREEZE.sha256').read_text().split()[0])
 preserved=json.loads((OUT/'pre_analysis/corrected_release_before.json').read_text());changed=[n for n,v in preserved.items() if not (ROOT/n).is_file() or sha(ROOT/n)!=v['sha256']];check('corrected_release_preserved',not changed)
 reserved=set(pd.read_csv(OUT/'pre_analysis/permitted_primary_after_unlock_game_ids.csv').game_pk);other=set(pd.read_csv(OUT/'pre_analysis/prohibited_primary_fit_game_ids.csv').game_pk);check('split_483_disjoint',len(reserved)==483 and len(other)==1942 and not reserved&other)
 unlock=json.loads((OUT/'audit/UNLOCK_STARTED.json').read_text());start=json.loads((OUT/'audit/PRIMARY_FIT_STARTED.json').read_text());done=json.loads((OUT/'audit/EXECUTION_COMPLETED.json').read_text());check('freeze_precedes_access_fit',f['timestamp_utc']<unlock['timestamp_utc']<=start['timestamp_utc']<=done['timestamp_utc'])
 ledger=json.loads((OUT/'audit/query_ledger.json').read_text());check('queries_reserved_only',len(ledger)==3 and all(set(x['parameters'])==reserved and 'game_pk IN (' in x['sql'] for x in ledger))
 events=[json.loads(x) for x in (OUT/'audit/events.jsonl').read_text().splitlines()];prev='0'*64
 for i,e in enumerate(events):
  h=e.pop('event_hash');check('event_chain:'+str(i),e['previous_hash']==prev and hashlib.sha256(json.dumps(e,sort_keys=True,separators=(',',':')).encode()).hexdigest()==h);prev=h
 check('one_primary_fit',sum(x['event']=='primary_fit_started' for x in events)==1 and sum(x['event']=='primary_fit_completed' for x in events)==1 and done['primary_fit_count']==1)
 check('no_execution_failure',not (OUT/'audit/EXECUTION_FAILED.json').exists())
 q=pd.read_pickle(OUT/'audit/holdout_analysis_rows.pkl.gz');r=pd.read_csv(OUT/'tables/holdout_primary.csv').iloc[0];check('no_pooled_primary_rows',set(q.game_pk)<=reserved and not set(q.game_pk)&other);check('sample_counts',len(q)==r.n and q.attempt.sum()==r.requests and q.game_pk.nunique()==r.games)
 c=pd.read_csv(OUT/'tables/holdout_role_inventory_counts.csv');fresh=q.groupby(['role','own_inventory']).attempt.agg(['size','sum']).reset_index();check('four_role_inventory_counts',len(c)==4 and np.array_equal(c.opportunities,fresh['size']) and np.array_equal(c.requests,fresh['sum']))
 df=int(r.games)-1;z=r.log_OR_ratio;se=r.se_game;crit=t.ppf(.975,df);check('exact_interval_p',abs(r.low-np.exp(z-crit*se))<1e-10 and abs(r.high-np.exp(z+crit*se))<1e-10 and abs(r.p_two_sided-2*t.sf(abs(z/se),df))<1e-12);check('exact_effect',abs(np.log(r.OR_ratio)-z)<1e-12)
 scores=pd.read_csv(OUT/'tables/holdout_game_scores.csv');check('game_sandwich_arithmetic',abs(np.sqrt((scores.logOR_influence**2).sum()*len(scores)/(len(scores)-1))-se)<1e-10)
 ids=set(json.loads((OUT/'pre_analysis/position_player_policy_ids.json').read_text()));check('frozen_known_position_ids_excluded',not q.pitcher.isin(ids).any());check('model_converged',r.gradient<2e-4 and r.features==190)
 cmp=pd.read_csv(OUT/'tables/development_holdout_comparison.csv');check('figure_source_exact',np.allclose(cmp.iloc[1][['OR_ratio','low','high']].to_numpy(float),r[['OR_ratio','low','high']].to_numpy(float)))
 png=OUT/'figures/development_vs_holdout.png';im=Image.open(png);check('standalone_figure_300dpi',min(im.info['dpi'])>=299 and im.width>2000);ET.parse(OUT/'figures/development_vs_holdout.svg')
 check('one_figure_pair',len(list((OUT/'figures').glob('*.png')))==1 and len(list((OUT/'figures').glob('*.svg')))==1)
 decision=json.loads((OUT/'audit/decision.json').read_text());dev=cmp.iloc[0];check('decision_frozen_criterion',decision['primary_reproduced']==bool(r.high<1));check('magnitude_fixed_rule',decision['magnitude_compatible_by_prespecified_interval_rule']==bool(r.low<=dev.OR_ratio<=r.high))
 db=ROOT/'Data/MLB.sqlite';check('source_db_unchanged',db.stat().st_size==f['source_database_stat']['size'] and db.stat().st_mtime_ns==f['source_database_stat']['mtime_ns'])
 write_json(OUT/'audit/final_verification.json',dict(passed=True,checks_count=len(checks),checks=checks,preserved_corrected_files=len(preserved),changed_corrected_files=changed,primary_holdout_fit_count=1,alternative_holdout_models=0,pooled_primary=False));event('artifact_verification_passed',checks=len(checks));print('PASS:',len(checks),'artifact/arithmetic checks;',len(preserved),'corrected-release files unchanged; one holdout fit.',flush=True)
if __name__=='__main__':main()
