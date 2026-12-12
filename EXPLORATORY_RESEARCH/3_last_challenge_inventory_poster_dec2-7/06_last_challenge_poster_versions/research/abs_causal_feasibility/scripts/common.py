from pathlib import Path
import os,sys,json,hashlib
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'abs_causal_feasibility'
KEY=['game_pk','at_bat_number','pitch_number']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as stream:
  for block in iter(lambda:stream.read(1048576),b''):h.update(block)
 return h.hexdigest()
def dump(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(x,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);x.to_csv(p,index=False)
def write(name,x):
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(x.strip()+'\n')
def auth(q=None):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 yes=set(s.loc[s.split.isin(['training','exploration']),'game_pk'])
 no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk'])
 assert len(yes)==1942 and len(no)==483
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
 before=json.loads((OUT/'logs/preservation_before.json').read_text());now=snapshot()
 assert before==now,[p for p in before if before[p]!=now.get(p)][:10]
 return len(before)
if __name__=='__main__':
 assert not (OUT/'logs/preservation_before.json').exists(),'Do not overwrite freeze'
 dump('logs/preservation_before.json',snapshot())
 inputs=['results/exploratory_directions/game_split.csv','results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz',
  'abs_poster_final/logs/final_verification.json','abs_poster_final/poster_print.pdf','abs_poster_final/poster_editable.pptx',
  'abs_poster_final/poster_preview.png','abs_poster_final/logs/course_requirements.json']
 dump('logs/input_manifest.json',dict(inputs={p:sha(ROOT/p) for p in inputs},database_stat=[(ROOT/'Data/MLB.sqlite').stat().st_size,(ROOT/'Data/MLB.sqlite').stat().st_mtime_ns],prior_files=preserve()))
 dump('logs/protocol.json',dict(objective='Feasibility gates before causal estimation; preserve fallback poster',
  rd='First own-team review in regulation; independently replay prior losses, verify two before index. Test source edge distance provenance, continuity, threshold, precision and role-specific bandwidth support (.25,.5,1 inch). No outcome RD if assignment margin cannot be verified. Local linear pre-treatment balance and assignment diagnostics allowed.',
  rd_followup='Only if gate passes: all index cases retained, fixed next 30 delivered game pitches or regulation remainder; requests and realized eligible opportunity counts jointly, zero availability retained. Opportunity-index survival descriptive; no survivor-only causal rate.',
  did='Verify June25 2024 IL three-to-two and PCL three retained. Metadata season schedule and bounded feeds only. Restrict comparable Fri-Sun challenge fixtures, audit actual status/exceptions. No DiD until outcome completeness, assignment and trend/comparator gates pass.',
  resource_cap='At most 18 Triple-A feeds spanning pre-weekday/pre-weekend/post and leagues; <=2 permitted MLB provenance feeds if necessary. No full-season play-by-play download. No protected MLB IDs requested.',
  secondary='Assess survival/MSM assumptions without causal effect fitting',protected=483,causal_effect_models_authorized_only_after_gate=True))
 print('Frozen',preserve(),'prior files')
