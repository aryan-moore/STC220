from common import *
import zipfile
def main():
 verified=json.loads((OUT/'logs/verification.json').read_text());assert verified['all_checks_passed']
 visual=json.loads((OUT/'logs/visual_review.json').read_text())
 assert visual['pdf_sha256']==sha(OUT/'poster_abs_final_review.pdf')
 assert visual['svg_sha256']==sha(OUT/'poster_abs_final_review.svg')
 manifest={}
 for p in sorted(OUT.rglob('*')):
  if not p.is_file() or 'build' in p.relative_to(OUT).parts or '__pycache__' in p.parts or p.name=='delivery_manifest.json':continue
  manifest[str(p.relative_to(OUT))]=sha(p)
 dump('logs/delivery_manifest.json',manifest)
 destination=OUT.parent/'abs_hostile_review_package.zip'
 with zipfile.ZipFile(destination,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
  for p in sorted(OUT.rglob('*')):
   if not p.is_file() or 'build' in p.relative_to(OUT).parts or '__pycache__' in p.parts:continue
   z.write(p,arcname=str(Path(OUT.name)/p.relative_to(OUT)))
 with zipfile.ZipFile(destination) as z:assert z.testzip() is None;count=len(z.namelist())
 print('Verified package:',destination,'files',count,'MB',round(destination.stat().st_size/1e6,2))
if __name__=='__main__':main()
