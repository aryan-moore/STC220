"""Document QA only: source stability, numerical examples, navigation and rendering."""
from pathlib import Path
import json,hashlib,re
import pandas as pd
from pypdf import PdfReader
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 checks=[]
 def ck(name,condition,detail=''):
  checks.append({'check':name,'passed':bool(condition),'detail':detail})
  assert condition,(name,detail)
 manifest=json.loads((OUT/'sources/source_manifest.json').read_text())
 ck('all report source hashes still match',all(sha(ROOT/p)==h for p,h in manifest['sources'].items()),str(len(manifest['sources']))+' source files')
 pdf=OUT/'output/pdf/Statistical_Methodology_Report.pdf';reader=PdfReader(pdf);texts=[p.extract_text() for p in reader.pages];full='\n'.join(texts)
 ck('25 substantive PDF pages',len(texts)==25 and all(len(t)>500 for t in texts))
 ck('23 bookmarked sections',len(reader.outline)==23)
 ck('each final PDF page rendered',len(list((OUT/'build').glob('review_page-*.png')))==len(texts))
 ck('all four raw denominator rows match recorded counts','16,567' in full and '41,936' in full and '37,321' in full and '92,465' in full)
 counts=pd.read_csv(ROOT/'ABS_METHODS_AUDIT_2026_12_08/results/raw_counts.csv')
 ck('raw source totals align with report',counts.n.sum()==188289 and counts.requests.sum()==5707 and counts.official_overturns.sum()==3093)
 estimates=pd.read_csv(ROOT/'ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/results/model_estimates.csv')
 for role in ['Batter','Defense']:
  for model in [1,2,3]:
   d=estimates.query('role==@role and model==@model and region=="all" and target=="pooled" and quantity=="difference"').iloc[0]
   snippet=f'{1000*d.estimate:.2f} [{1000*d.game_low:.2f}, {1000*d.game_high:.2f}]'
   ck(f'{role} M{model} numerical example matches source',snippet in full,snippet)
 ck('distinct methods and hierarchy disclosure present',all(s in full for s in ['Availability propensity','edge main effects','AIPW','Aalen-Johansen','Holm','isotonic','first-order','483']))
 ck('no placeholder or corrupted-glyph text',not any(s in full for s in ['PLACEHOLDER','TODO','\ufffd','\u25a0']))
 bounds=json.loads((OUT/'build/text_bound_checks.json').read_text())
 ck('no PDF text outside safe page bounds',not bounds['issues'])
 report={'passed':True,'checks':checks,'pages':len(texts),'word_count':sum(len(t.split()) for t in texts),'source_files':len(manifest['sources']),'source_hashes_unchanged':True,'visual_review':'All 25 pages inspected in seven contact sheets; no clipping, table overlap, blank spill pages or glyph defects observed.','new_models_fitted':0,'protected_outcomes_read':False,'scope':'Report and source consistency only; no new scientific validation or independent confirmation.'}
 (OUT/'build/report_verification.json').write_text(json.dumps(report,indent=2))
 (OUT/'sources/output_sha256.json').write_text(json.dumps({str(p.relative_to(OUT)):sha(p) for p in [pdf,OUT/'Statistical_Methodology_Report.html',OUT/'Statistical_Methodology_Report.txt',OUT/'scripts/content.py',OUT/'scripts/build_report.py',OUT/'scripts/verify_report.py']},indent=2))
 print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))
if __name__=='__main__':main()
