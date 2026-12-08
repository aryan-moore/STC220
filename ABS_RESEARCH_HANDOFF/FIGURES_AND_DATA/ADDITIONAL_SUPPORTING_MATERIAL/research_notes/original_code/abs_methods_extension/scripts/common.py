from pathlib import Path
import os,sys,json,hashlib,importlib.util
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'abs_methods_extension'; KEY=['game_pk','at_bat_number','pitch_number']; SEED=2201203
sys.dont_write_bytecode=True

def dynamic(name,path):
 s=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
# These modules contain definitions only, and never invoke the poster's build scripts.
base=dynamic('extension_original_base','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py')
P=dynamic('extension_existing_methods','abs_inventory_paper/scripts/methods.py')
M=dynamic('extension_design','analysis/abs_inventory_discovery_2026_12_01/methods.py')
C=dynamic('extension_covariance','finalist_validation/scripts/models.py')
P.C=C; P.M=M

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dump(name,x): (OUT/name).write_text(json.dumps(x,indent=2,default=lambda a:a.item() if hasattr(a,'item') else str(a))+'\n')
def save(name,x): x.to_csv(OUT/'results'/name,index=False)
def auth(q):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv'); no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']); yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk'])
 assert len(no)==483 and not set(q.game_pk)&no and set(q.game_pk)<=yes

def freeze():
 paths=[p for p in ROOT.rglob('*') if p.is_file() and not any(k in p.parts for k in ['.git','.venv','__pycache__']) and OUT not in p.parents]
 state={str(p.relative_to(ROOT)):[p.stat().st_size,p.stat().st_mtime_ns] for p in paths}
 dump('logs/prior_files.json',state)
 dump('logs/poster_hashes.json',{str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'abs_poster_final').rglob('*') if p.is_file() and '__pycache__' not in p.parts})

def verify_preserved():
 old=json.loads((OUT/'logs/prior_files.json').read_text()); changed=[]
 for name,st in old.items():
  p=ROOT/name
  if not p.exists() or [p.stat().st_size,p.stat().st_mtime_ns]!=st: changed.append(name)
 assert not changed,changed
 hashes=json.loads((OUT/'logs/poster_hashes.json').read_text());assert all(sha(ROOT/p)==v for p,v in hashes.items())
 return dict(prior_files_unchanged=len(old),poster_files_hash_verified=len(hashes),protected_games=483,protected_outcomes_read=False)
