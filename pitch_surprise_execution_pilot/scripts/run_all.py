from common import *
import subprocess,importlib.metadata
if not (OUT/'logs/preservation_before.json').exists():subprocess.run([sys.executable,str(OUT/'scripts/common.py')],check=True)
preserve()
dump('logs/environment.json',{x:importlib.metadata.version(x) for x in ['numpy','pandas','scipy','scikit-learn','statsmodels','matplotlib','tabulate']})
for script in ['audit','features','models','report','figures','verify']:
 print('Running',script,flush=True)
 with (OUT/f'logs/{script}.log').open('w') as log:
  subprocess.run([sys.executable,str(OUT/'scripts'/f'{script}.py')],check=True,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1','MPLCONFIGDIR':str(OUT/'logs/mplconfig')})
print('Pilot completed and verified')
