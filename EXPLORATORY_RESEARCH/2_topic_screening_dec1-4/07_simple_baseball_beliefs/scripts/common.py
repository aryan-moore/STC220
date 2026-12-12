from pathlib import Path
import sys,os,json,hashlib,sqlite3
import re
import numpy as np
import pandas as pd
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'simple_baseball_beliefs';KEY=['game_pk','at_bat_number','pitch_number'];SEED=22029

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(n,x):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v))+'\n')
def save(n,x):x.to_csv(OUT/'results'/n,index=False)
def write(n,x):
 parts=re.split(r'(`[^`]*`|\]\([^)]*\)|https?://[^\s)]+)',x)
 for i in range(0,len(parts),2):
  parts[i]=re.sub(r'\b([A-Za-z]{2,})(\d)',r'\1 \2',parts[i]);parts[i]=re.sub(r'(\d)([A-Za-z]{2,})\b',r'\1 \2',parts[i])
 (OUT/n).write_text(''.join(parts).strip()+'\n')
def auth(p):
 protected=set(pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv').query("split=='reserved_confirmation'").game_pk);assert len(protected)==483 and not set(p.game_pk)&protected

def snapshot():
 d={}
 for b,ds,fs in os.walk(ROOT):
  ds[:]=[s for s in ds if s not in {'.git','.venv','__pycache__',OUT.name,'.mplconfig','plot_cache'}]
  for n in fs:
   p=Path(b)/n;d[str(p.relative_to(ROOT))]=[p.stat().st_size,p.stat().st_mtime_ns]
 return d

def preserve():
 old=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot();assert old==now,[p for p in old if old[p]!=now.get(p)][:10]
 hashes=json.loads((OUT/'logs/poster_hashes.json').read_text());assert all(sha(ROOT/p)==v for p,v in hashes.items());return dict(prior_files_preserved=len(old),poster_hashes_verified=len(hashes),protected_games=483,protected_outcomes_read=False)

def db():
 c=sqlite3.connect(f'file:{ROOT}/Data/MLB.sqlite?mode=ro',uri=True);c.execute('PRAGMA query_only=ON');return c
if __name__=='__main__':
 if not (OUT/'logs/preservation_before.json').exists():
  dump('logs/preservation_before.json',snapshot());dump('logs/poster_hashes.json',{str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'abs_poster_final').rglob('*') if p.is_file() and '__pycache__' not in p.parts})
 print(preserve())

def event_states(p):
 """Use the state immediately before the terminal event, not the PA's opening state."""
 p=p.copy()
 p['transition']=p.end_bases.fillna(-1).astype(int).astype(str)+':'+p.end_outs_when_up.fillna(-1).astype(int).astype(str)+'>'+p.next_bases.fillna(-1).astype(int).astype(str)+':'+p.next_outs_when_up.fillna(-1).astype(int).astype(str)+':'+p.runs.fillna(-1).astype(int).astype(str)
 common=p.H1_candidate&p.pair_ok&p.runs.eq(0)&p.next_outs_when_up.eq(p.end_outs_when_up+1)
 p['H1']=common&(p.end_launch_speed.ge(95)|p.end_launch_speed.lt(80));p['H1_continuous']=common
 return p
