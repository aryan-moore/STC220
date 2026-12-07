"""Reproduce the bounded audit without replacing its original preservation baseline."""
from common import *
import subprocess
def main():
 frozen=json.loads((OUT/'logs/inputs.json').read_text())
 for p,h in frozen.items():assert sha(OUT/p if p=='protocol.md' else ROOT/p)==h,p
 dep=OUT/'logs/code_dependencies.json'
 if dep.exists():
  for p,h in json.loads(dep.read_text())['files'].items():assert sha(ROOT/p)==h,p
 for name in ['audit_raw.py','mechanism.py','inference.py','bootstrap_support.py','diagnostics.py','assemble.py','reports.py','review_scope.py','build_poster.py','documents.py','verify.py']:
  print('Run',name,flush=True)
  subprocess.run([sys.executable,str(OUT/'scripts'/name)],cwd=ROOT,check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'})
 print('Numerical/export verification complete. Inspect new renders before recording a new visual review and packaging.',flush=True)
if __name__=='__main__':main()
