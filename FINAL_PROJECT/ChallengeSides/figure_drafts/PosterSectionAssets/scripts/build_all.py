"""Build all 24 candidate visuals, the plotted-values table, and the contact sheet.

Run from anywhere:  .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/PosterSectionAssets/scripts/build_all.py
"""
import csv, subprocess, sys
from common import D, LOG, ROOT, HERE
import sections_01_04, sections_05_08

D.verify()
for f in sections_01_04.ALL + sections_05_08.ALL:
    f()
with open(ROOT / "source_values.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["figure", "quantity", "value", "low", "high", "source"])
    w.writeheader(); w.writerows(LOG)
print("wrote source_values.csv rows:", len(LOG))
subprocess.run([sys.executable, str(HERE / "contact_sheet.py")], check=True, cwd=HERE)
