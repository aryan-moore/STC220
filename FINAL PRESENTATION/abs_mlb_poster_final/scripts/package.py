from pathlib import Path
import json,hashlib,zipfile
OUT=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 v=json.loads((OUT/'results/verification.json').read_text());assert v['all_checks_passed']
 for n,h in v['artifacts'].items():assert sha(OUT/n)==h
 r=json.loads((OUT/'results/visual_review.json').read_text());assert r['pdf_sha256']==sha(OUT/'poster_abs_mlb_final.pdf') and r['svg_sha256']==sha(OUT/'poster_abs_mlb_final.svg')
 manifest={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and 'build' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts and p.name!='delivery_manifest.json'}
 (OUT/'results/delivery_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 target=OUT.parent/'abs_mlb_poster_final_package.zip'
 with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for p in sorted(OUT.rglob('*')):
   if p.is_file() and 'build' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts:z.write(p,str(Path(OUT.name)/p.relative_to(OUT)))
 with zipfile.ZipFile(target) as z:assert z.testzip() is None;count=len(z.namelist())
 print('Verified package:',target,'files',count,'MB',round(target.stat().st_size/1e6,2))
if __name__=='__main__':main()
