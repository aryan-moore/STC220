from pathlib import Path
import os,sys,json,hashlib
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'abs_causal_phase2';PRE=ROOT/'abs_causal_feasibility'
KEY=['game_pk','at_bat_number','pitch_number']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);x.to_csv(p,index=False)
def write(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(x.strip()+'\n')
def auth(q=None):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert len(yes)==1942 and len(no)==483
 if q is not None:assert set(q.game_pk)<=yes and not set(q.game_pk)&no
 return yes,no
def snapshot():
 result={}
 for b,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(b)/n;s=p.stat();result[str(p.relative_to(ROOT))]=[s.st_size,s.st_mtime_ns]
 return result
def preserve():
 old=json.loads((OUT/'results/preservation_before.json').read_text());now=snapshot();assert old==now,[p for p in old if old[p]!=now.get(p)][:10];return len(old)
if __name__=='__main__':
 assert not (OUT/'results/preservation_before.json').exists()
 dump('results/preservation_before.json',snapshot())
 inputs=['results/exploratory_directions/game_split.csv','results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz',
 'abs_causal_feasibility/logs/final_verification.json','abs_causal_feasibility/logs/authorized_raw_reviews.pkl.gz','abs_causal_feasibility/tables/rd_first_reviews.csv',
 'abs_causal_feasibility/tables/rd_bandwidth_support.csv','abs_causal_feasibility/tables/rd_covariate_diagnostics.csv','abs_causal_feasibility/logs/rd_gate.json',
 'abs_poster_final/poster_print.pdf','abs_poster_final/poster_editable.pptx','abs_poster_final/poster_preview.png','abs_inventory_paper/logs/final_verification.json',
 'analysis/abs_inventory.py','analysis/trajectory_features.py','abs_research_100_ideas/literature_review.md']
 dump('results/input_manifest.json',dict(inputs={p:sha(ROOT/p) for p in inputs},database_stat=[(ROOT/'Data/MLB.sqlite').stat().st_size,(ROOT/'Data/MLB.sqlite').stat().st_mtime_ns],prior_files=preserve()))
 dump('results/protocol.json',dict(scope='Final identification gates for RD, extra-inning replenishment, sequential policy methods and IV; preserve fallback',
  RD='Reuse all previous independent geometry diagnostics; further trace source fields/docs/static code and at most one permitted outlier feed. No outcome RD without verified independent signed assignment variable.',
  extras='Independently replay all authorized games from two initial challenges; losses after pitch; at each new extra inning replace zero with one, otherwise retain. Count all eligible team-innings and zeros; end9 group is pre10 classification. Fixed inning windows8,9,10,11+, availability thresholds1,5,10 diagnostics only; do not survivor-filter main cohort.',
  sequential='Specify observable-history stochastic action policies; audit unknown unchosen review outcomes and empirical support, no causal fitting if exchangeability fails. No RL/DP project.',
  IV='Assess relevance/exclusion/independence/monotonicity/power, no 2SLS unless gate passes.',
  scoring=dict(identification=.30,originality=.25,data_power=.20,baseball=.15,poster=.10,hard_gate='Identification cannot be overridden by score'),
  protected_games=483,new_causal_models_only_after_gate=True,network_cap='One authorized outlier MLB feed plus one static public leaderboard JS; no season-wide MLB outcome request'))
 print('Frozen',preserve(),'prior files')
