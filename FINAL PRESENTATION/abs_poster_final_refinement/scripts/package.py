from pathlib import Path
import json,hashlib,zipfile
OUT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 check=json.loads((OUT/'results/verification.json').read_text());assert check['all_checks_passed']
 for name,h in check['artifacts'].items():assert sha(OUT/name)==h
 visual=json.loads((OUT/'results/visual_review.json').read_text())
 assert visual['pdf_sha256']==sha(OUT/'poster_abs_refined.pdf')
 assert visual['svg_sha256']==sha(OUT/'poster_abs_refined.svg')
 manifest={}
 for p in sorted(OUT.rglob('*')):
  if p.is_file() and 'build' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts and p.name!='delivery_manifest.json':manifest[str(p.relative_to(OUT))]=sha(p)
 (OUT/'results/delivery_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 target=OUT.parent/'abs_poster_final_refinement_package.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for p in sorted(OUT.rglob('*')):
   if p.is_file() and 'build' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts:z.write(p,arcname=str(Path(OUT.name)/p.relative_to(OUT)))
 with zipfile.ZipFile(target) as z:assert z.testzip() is None;number=len(z.namelist())
 print('Verified package',target,'files',number,'MB',round(target.stat().st_size/1e6,2))
if __name__=='__main__':main()
