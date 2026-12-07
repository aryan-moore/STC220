"""Run from any directory, using the project environment. Writes only this folder."""
from common import *
import subprocess
if not (OUT/'logs/prior_files.json').exists():freeze()
verify_preserved()
inputs=['abs_inventory_paper/logs/analysis_rows.pkl.gz','results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz','results/exploratory_directions/game_split.csv']
for role in ['Batter','Defense']:
 inputs += [f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json',f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz',f'abs_poster_final/logs/audited_rows_{role}.pkl.gz',f'abs_poster_final/logs/bridge_influence_matched_refit_overlap_{role}.pkl.gz']
inputs += ['abs_poster_final/tables/bridge_base_probabilities.csv','abs_poster_final/tables/bridge_results.csv','abs_inventory_paper/scripts/methods.py','analysis/abs_inventory_discovery_2026_12_01/methods.py','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py','finalist_validation/scripts/models.py']
current={p:sha(ROOT/p) for p in inputs};manifest=OUT/'logs/input_manifest.json'
if manifest.exists():assert json.loads(manifest.read_text())==current,'Input hashes changed; do not silently reuse this package/cache.'
else:dump('logs/input_manifest.json',current)
for script in ['weighting','selection','survival','report','figures','verify']:
 print('Running',script,flush=True)
 with (OUT/f'logs/{script}.log').open('w') as log:
  subprocess.run([sys.executable,str(OUT/'scripts'/f'{script}.py')],check=True,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1','MPLCONFIGDIR':str(OUT/'logs/mplconfig')})
print('All analyses and verification completed.')
