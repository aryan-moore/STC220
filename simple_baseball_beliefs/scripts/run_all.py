from common import *
import subprocess,importlib.metadata
if not (OUT/'logs/preservation_before.json').exists():subprocess.run([sys.executable,str(OUT/'scripts/common.py')],check=True)
preserve()
inputs=['results/exploratory_directions/game_split.csv','finalist_validation/scripts/models.py'];state={p:sha(ROOT/p) for p in inputs};st=(ROOT/'Data/MLB.sqlite').stat();state['database_stat']=[st.st_size,st.st_mtime_ns]
manifest=OUT/'logs/input_manifest.json'
if manifest.exists():assert json.loads(manifest.read_text())==state,'Inputs changed; do not silently reuse this pilot.'
else:dump('logs/input_manifest.json',state)
dump('logs/environment.json',{x:importlib.metadata.version(x) for x in ['numpy','pandas','scipy','scikit-learn','matplotlib','tabulate']})
for script in ['prepare','models','sequence_audit','report','figures','verify']:
 print('Running',script,flush=True)
 with (OUT/f'logs/{script}.log').open('w') as log:
  subprocess.run([sys.executable,str(OUT/'scripts'/f'{script}.py')],check=True,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','MPLCONFIGDIR':str(OUT/'logs/mplconfig')})
print('Three hypotheses complete and verified')
