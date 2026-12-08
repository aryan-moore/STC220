"""Rebuild the revised poster and all numerical/layout checks in this workspace."""
from pathlib import Path
import os,subprocess,sys
BASE=Path(__file__).resolve().parent
env=os.environ.copy();env['PYTHONDONTWRITEBYTECODE']='1'
for script in ['audit_numbers.py','case_chronology.py','build_poster.py','build_reports.py','verify_revision.py']:
 subprocess.run([sys.executable,str(BASE/script)],check=True,env=env)
print('Completed numerical audit, vector builds, reports and export checks.')
