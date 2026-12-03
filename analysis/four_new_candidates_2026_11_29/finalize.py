"""Package checks after numerical verification and visual inspection."""
from pathlib import Path
import sys,json,platform,importlib.metadata
import pandas as pd
import numpy as np
from scipy.stats import t
import pymupdf
sys.path.insert(0,str(Path(__file__).resolve().parent))
from prepare import ROOT,OUT,sha,protect,dump,save

def main():
 e=pd.read_csv(OUT/'effects.csv');v=json.loads((OUT/'verification_summary.json').read_text());m=json.loads((OUT/'report_manifest.json').read_text())
 checks=[]
 def check(label,value):
  assert value,label;checks.append(dict(check=label,passed=bool(value)))
 check('All 77 numerical/source checks passed',v['checks']==77 and v['passed']==77)
 check('Exactly four headline contrasts and one historical benchmark',len(e)==5 and int(e.headline.sum())==4)
 for _,r in e.iterrows():
  q=t.ppf(.975,r.df);qb=t.ppf(1-.05/8,r.df)
  check(r.candidate+' 95% interval formula',abs(r.lo95_pp-(r.effect_pp-q*r.se_pp))<1e-9 and abs(r.hi95_pp-(r.effect_pp+q*r.se_pp))<1e-9)
  check(r.candidate+' 98.75% interval formula',abs(r.lo_family_pp-(r.effect_pp-qb*r.se_pp))<1e-9 and abs(r.hi_family_pp-(r.effect_pp+qb*r.se_pp))<1e-9)
 check('C4 2025 four-comparison interval inside planning range',e.loc[e.candidate.eq('C4_2025'),'lo_family_pp'].iat[0]>-2 and e.loc[e.candidate.eq('C4_2025'),'hi_family_pp'].iat[0]<2)
 pdf=pymupdf.open(OUT/'feasibility_memo.pdf');text='\n'.join(p.get_text() for p in pdf)
 check('PDF has six complete pages',len(pdf)==6 and min(len(p.get_text()) for p in pdf)>1000)
 check('No missing-glyph replacement characters','\ufffd' not in text)
 check('Memo contains each reported adjusted point estimate',all(f'{r.effect_pp:+.2f}' in text for _,r in e.iterrows()))
 check('Scope restriction disclosed','supported sample excludes home runs' in text and 'No home runs or sacrifice' in text)
 check('Chronological interpretation disclosed','not an out-of-sample forecast' in text)
 check('Literature access limits disclosed','Direct PDF retrieval returned 404' in text and 'full text restricted' in text)
 check('All page previews exist',all((OUT/'qa'/f'memo_page_{i:02}.png').exists() for i in range(1,7)))
 check('Memo hash matches renderer',sha(OUT/'feasibility_memo.pdf')==m['pdf_sha256'])
 check('Figure hash matches renderer',sha(OUT/'candidate_effects.png')==m['figure_sha256'])
 n=protect();check('2448 previous artifacts unchanged',n==2448)
 check('No protected game outcomes accessed',not v['protected_games_accessed'] and not m['protected_games_accessed'])
 source=json.loads((OUT/'source_manifest.json').read_text());st=Path(source['database']).stat();check('SQLite size and modification time unchanged',st.st_size==source['size'] and st.st_mtime_ns==source['mtime_ns'])
 versions={x:importlib.metadata.version(x) for x in ['numpy','pandas','scipy','matplotlib','reportlab','pymupdf']}
 (OUT/'requirements.txt').write_text('\n'.join(k+'=='+val for k,val in versions.items())+'\n')
 dump('reproducibility_environment.json',dict(python=sys.version,platform=platform.platform(),packages=versions,script_hashes={p.name:sha(p) for p in Path(__file__).parent.glob('*') if p.is_file()},source_cache_hashes={p.name:sha(p) for p in OUT.glob('*.pkl.gz')}))
 save('package_verification_checks',pd.DataFrame(checks))
 report=f'''FINAL FOUR-CANDIDATE FEASIBILITY VERIFICATION

Scientific/source checks: {v['passed']}/{v['checks']} passed.
Package/interval checks: {len(checks)}/{len(checks)} passed.
Visual review: all six final memo pages and the figure inspected; no clipping,
overlap, missing glyphs or unreadable labels observed. Different figure-panel
scales are explicit. Memo table and figure agree with the saved numeric results.

Preservation: {n} pre-existing files unchanged by the preservation snapshot.
SQLite database size and modification time unchanged. All 2026 SQL queries use
the explicit 603+1,339 whitelist. Protected 483 outcomes never accessed.

Methodological disposition:
- One fixed substantive outcome/model per candidate; C4 also fit in 2024.
- C1 coding correction to exact inning follows the frozen protocol and is logged.
- Independent full-design coefficients and clustered SE agree within 0.00001 pp.
- All pointwise and four-headline interval calculations independently checked.
- C2 poor overlap and near-absorbed exposure are disclosed; no rescue models.
- C3 is inconclusive; no crowd or causal venue effect claimed.
- C4 home-run and sacrifice-bunt exclusion is explicit. Recommendation concerns
  supported non-home-run contact and same-pitcher continuations only.
- 2025 is a chronological association comparison, not an external confirmation
  or out-of-sample forecast. All findings remain exploratory.
- Source geometry changes are respected; no historical common-zone assumption.
- Recorded exit velocity can contain estimates; no direct-tracking claim made.
- Literature novelty is bounded and all source access limitations are disclosed.

Decision: proceed with C4 as a concise descriptive null-result paper; C1 is a
backup; reject C3 and C2 as one-week final-paper choices. No four papers built.

Memo SHA-256: {sha(OUT/'feasibility_memo.pdf')}
Figure SHA-256: {sha(OUT/'candidate_effects.png')}
'''
 (OUT/'FINAL_VERIFICATION.txt').write_text(report)
 print(json.dumps(dict(scientific_checks=v['checks'],package_checks=len(checks),earlier_artifacts_preserved=n,pdf_pages=len(pdf))),flush=True)

if __name__=='__main__':main()
