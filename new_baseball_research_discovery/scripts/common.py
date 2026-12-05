from pathlib import Path
import os,json,hashlib
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'new_baseball_research_discovery'
KEY=['game_pk','at_bat_number','pitch_number']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')
def save(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);x.to_csv(p,index=False)
def write(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(x.strip()+'\n')
def auth(p=None):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert len(yes)==1942 and len(no)==483
 if p is not None:assert set(p.game_pk)<=yes and not set(p.game_pk)&no
 return yes,no
def snapshot():
 r={}
 for b,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache',OUT.name}]
  for n in fs:
   p=Path(b)/n;s=p.stat();r[str(p.relative_to(ROOT))]=[s.st_size,s.st_mtime_ns]
 return r
def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot();assert old==now,[p for p in old if old[p]!=now.get(p)][:10];return len(old)
if __name__=='__main__':
 assert not (OUT/'logs/preservation_before.json').exists()
 dump('logs/preservation_before.json',snapshot())
 paths=['results/exploratory_directions/game_split.csv','results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz','abs_poster_final/poster_print.pdf','abs_poster_final/poster_editable.pptx','abs_causal_phase2/results/final_verification.json']
 dump('logs/input_manifest.json',{p:sha(ROOT/p) for p in paths})
 dump('logs/protocol.json',dict(date='2026-12-03',population='Only 1942 permitted 2026 games; no protected outcomes. New historical acquisition only after feasibility. TM.sqlite not used: public provenance not established.',
 discovery='100 exact IDs operationalized before fits; targeted shared-data screens, not 100 unreported regressions. All outcomes explored, including chronological pilot evaluation, remain exploratory.',
 chronology='Development through July31; August exploratory model comparison; September2026 not opened for new outcome screens. Prior ABS analyses already explored these games, so September is not pristine confirmation. Reserve 2027 regular season for final selected hypothesis; 2025 is a possible independently acquired replication, not future validation.',
 inference='Within-batter/pitcher controls and clustered working intervals; no causal claims. BH q over all executed primary screen hypotheses, not the 100 unexecuted ideas. Practical magnitude and novelty gates take precedence.',
 stopping='No full poster; one recommendation plus two alternatives; blocked finalists receive actual data audits and explicitly no manufactured effect.',
 priorities=[85,32,15,3,81,59,28,17,5,34,25,11,22,53,72],weights=dict(originality=.25,contribution=.25,data=.20,credibility=.15,scope=.15)))
 print('Frozen',preserve(),'previous files')
