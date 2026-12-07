"""Final artifact consistency checks; uses saved audits, never the database."""
from pathlib import Path
import sys,re,json,hashlib,csv,importlib.util
import numpy as np
import pandas as pd
import pymupdf
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parents[2]
sys.path.insert(0,str(Path(__file__).parent))
from validate_science import preservation
checks=[]
def ck(value,label):
 assert bool(value),label
 checks.append(label)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 preserved=preservation();sci=json.loads((BASE/'audit/scientific_verification.json').read_text())
 ck(sci['passed'] and sci['new_model_fits']==0 and sci['new_hypothesis_searches']==0,'Scientific validation passes without model/specification search')
 ck(not sci['protected_records_accessed'] and not sci['database_opened'] and sci['protected_games_excluded']==483,'No database opening or protected records')
 md=(BASE/'paper.md').read_text();summary=(BASE/'instructor_summary.md').read_text()
 sections=['Abstract','Introduction and motivation','Existing literature and research contribution','Research question and exploratory hypotheses','Data and sample construction','Methods and statistical decomposition','Results','Robustness and common-support analysis','Practical baseball applications','Limitations','Conclusion','References']
 for title in sections:ck(title in md,'Complete paper section: '+title)
 groups=pd.read_csv(BASE/'audit/group_counts_recomputed.csv').set_index('height_group')
 for g in ['Small','Middle','Large']:
  r=groups.loc[g];n=int(r.classifiable_calls);e=int(r.estimated_errors);inv=int(r.inventory_supported_errors);c=int(r.corrections)
  row=f'| {g} | {n:,} | {e:,} | {inv:,} | {c:,} | {100*c/e:.2f}% | {100*c/inv:.2f}% |'
  ck(row in md,'Table 1 exact counts and rates: '+g)
 n,e,inv,c=map(int,[groups.classifiable_calls.sum(),groups.estimated_errors.sum(),groups.inventory_supported_errors.sum(),groups.corrections.sum()])
 ck(f'| Total | {n:,} | {e:,} | {inv:,} | {c:,} | {100*c/e:.2f}% | {100*c/inv:.2f}% |' in md,'Table 1 totals and rates')
 bc=pd.read_csv(BASE/'audit/boundary_counts_recomputed.csv')
 for boundary in ['Upper','Lower','Inside','Outside','Corner']:
  q=bc[bc.boundary.eq(boundary)].set_index('height_group');parts=[f'| {boundary}']
  for g in ['Small','Middle','Large']:
   err=int(q.loc[g,'errors']);parts.append(f'{err:,}; {100*err/groups.loc[g,"estimated_errors"]:.1f}%')
  correct=int(q.corrections.sum());err=int(q.errors.sum());parts.append(f'{correct:,} / {err:,} = {100*correct/err:.2f}% |')
  ck(' | '.join(parts) in md,'Table 2 exact boundary counts, mix and correction rates: '+boundary)
 dec=pd.read_csv(BASE/'audit/decompositions_and_uncertainty_recomputed.csv')
 for r in dec.itertuples():
  text=f'{100*r.estimate:+.2f} [{100*r.ci_low:.2f}, {100*r.ci_high:.2f}]'
  ck(text in md,'Table 3 verified estimate/interval: '+r.target+'/'+r.component)
  ck(text in summary,'Instructor summary matches: '+r.target+'/'+r.component)
 ck('2,843 / 3,236 (87.9%)' in md,'Retained and full populations remain explicit')
 ck('649 of 651' in md and '626 batters' in md and 'no errors to the focal' in md,'Within-batter stability and exception impact disclosed')
 for phrase in ['18.798654856','19.294225720','633 training batters','107 lack','10,567 calls','357 after challenge exhaustion','4,461 errors']:
  ck(phrase in md,'Construction claim retained: '+phrase)
 caveats=['not an official declaration','not complete legal eligibility','does not establish exhaustive publication priority','not prospectively registered','not an intervention','interval includes zero','not independently validate physical stature','does not validate causal explanations','does not use the exploration sample as independent confirmation']
 for phrase in caveats:ck(phrase in md,'Interpretive safeguard: '+phrase)
 # All numerically identical source copies retain hash provenance.
 for item in json.loads((BASE/'audit/asset_provenance.json').read_text()):
  ck(sha(ROOT/item['source'])==item['sha256']==sha(BASE/item['output']),'Unchanged source copy: '+item['output'])
 for number,stem in enumerate(['01_correction_shares','02_boundary_mix','03_gap_decomposition','04_geometry_composition'],1):
  for ext in ['png','svg','pdf','_data.csv']:
   p=BASE/'figures'/(stem+ext if ext.startswith('_') else stem+'.'+ext)
   ck(p.is_file() and p.stat().st_size>100,'Final figure asset: '+p.name)
  ck(f'Figure {number}.' in md and 'figures/'+stem+'.png' in md,'Figure is included and captioned: '+stem)
 # Figure value files are checked against the saved results that define them.
 figure1=pd.read_csv(BASE/'figures/01_correction_shares_data.csv')
 saved=pd.read_csv(ROOT/'results/abs_equity_feasibility/group_rates.csv');saved=saved[saved.group_variable.eq('height_group')&saved.metric.isin(['realized_correction','inventory_correction'])]
 ck(np.allclose(figure1[['estimate','ci_low','ci_high']],saved[['estimate','ci_low','ci_high']]),'Figure 1 values and intervals match source')
 f3=pd.read_csv(BASE/'figures/03_gap_decomposition_data.csv')
 for target,filename in [('Five boundaries; all 3,236 errors','boundary_decomposition.csv'),('23 shared cells; 2,843 errors','comparable_location_decomposition.csv')]:
  q=f3[f3.target.eq(target)].set_index('component');old=pd.read_csv(ROOT/'results/abs_boundary_exploratory'/filename).query("cell=='TOTAL'").set_index('component')
  ck(np.allclose(q.loc[old.index,['estimate','ci_low','ci_high']],old[['estimate','ci_low','ci_high']]),'Figure 3 values/intervals match '+filename)
 ck((BASE/'references.bib').read_text().count('@')==9,'Nine complete BibTeX records')
 for author in ['Kitagawa','Lee','Major League Baseball','Merry','Pathak','Pipping-Gamón']:
  ck(author in (BASE/'bibliography.md').read_text(),'Verified bibliography author: '+author)
 refnotes=(BASE/'sources/reference_verification.md').read_text();ck('403' in refnotes and 'preprint' in refnotes,'Reference access/publication limits disclosed')
 req=(BASE/'requirements_and_readiness.md').read_text()
 ck('not located' in req and '30 inches tall by 40 inches wide' in req and 'December 7' in req and 'December 14' in req,'Requirements distinguish available poster evidence and missing paper rubric')
 required=['paper.md','paper.pdf','instructor_summary.md','instructor_summary.pdf','bibliography.md','references.bib','reproducibility.md','requirements_and_readiness.md','README.md']
 for name in required:ck((BASE/name).is_file(),'Required deliverable: '+name)
 # Layout and text extraction supplement manual rendering inspection. Image
 # bounds explicitly catch lazy-image scaling failures, even if body text fits.
 layout=[]
 for stem,expected in [('paper',14),('instructor_summary',1)]:
  pdf=pymupdf.open(BASE/(stem+'.pdf'));ck(len(pdf)==expected,'Final PDF page count: '+stem)
  alltext='\n'.join(p.get_text() for p in pdf)
  ck('\ufffd' not in alltext and '\x00' not in alltext,'No missing-glyph replacement in '+stem)
  ck('1.91' in alltext and '1.06' in alltext,'Headline estimates survive PDF rendering: '+stem)
  for i,page in enumerate(pdf):
   words=page.get_text('words');ck(len(words)>=75,stem+' has no nearly blank/orphan page '+str(i+1))
   for block in page.get_text('blocks'):
    ck(block[0]>=45 and block[2]<=566 and block[1]>=35 and block[3]<=770,stem+' text remains in page bounds '+str(i+1))
   for image_ in page.get_images():
    for r in page.get_image_rects(image_[0]):ck(r.x0>=55 and r.x1<=557 and r.y0>=46 and r.y1<=745,stem+' figure fits page '+str(i+1))
   layout.append(dict(file=stem+'.pdf',page=i+1,words=len(words),images=len(page.get_images())))
  if stem=='paper':ck(alltext.count('Σ')>=3,'Kitagawa summation glyphs render and extract correctly')
  pdf.close()
 # Local Markdown links exist. No web refetching or source-record access here.
 for path in BASE.rglob('*.md'):
  if 'sources' in path.parts or 'audit' in path.parts:continue
  for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
   if not link.startswith(('https:','http:','#')):ck((path.parent/link.split('#')[0]).exists(),'Local link exists: '+str(path.relative_to(BASE))+' -> '+link)
 ck(preservation()==preserved,'Earlier artifact metadata/hashes unchanged after final checks')
 visual=json.loads((BASE/'qa/visual_review.json').read_text())
 ck(visual['all_final_pages_reviewed'] and visual['figures_legible'] and visual['no_overlap_or_clipping'] and visual['summary_one_page'],'Manual final visual review completed')
 result=dict(passed=True,package_checks=len(checks),scientific_checks=sci['checks'],checks=checks,prior_files_preserved=preserved,
  protected_records_accessed=False,database_opened=False,new_model_fits=0,new_hypothesis_searches=0,independent_confirmation=False,
  paper_pages=14,summary_pages=1,final_figures=4,main_tables=3,bibliography_entries=9,full_course_compliance_certified=False,
  unavailable_requirements=['written-paper rubric','paper page/word limit','paper deadline','required paper filename/citation style','Canvas-specific submission instructions'],
  course_poster_created=False,submitted=False)
 (BASE/'audit/final_verification.json').write_text(json.dumps(result,indent=2)+'\n')
 (BASE/'qa/layout_checks.json').write_text(json.dumps(layout,indent=2)+'\n')
 report=f'''# Final verification report

**Status: passed for the completed paper package and available requirements.**

- Scientific checks: {sci['checks']} fixed-definition checks passed, including independent decomposition estimates and game/batter-clustered intervals.
- Package checks: {len(checks)} passed, covering manuscript arithmetic, denominator labels, source copies, figures, references, local links, PDFs, and preservation.
- Deliverables: complete 14-page paper, one-page instructor summary, four figures, three main tables, supporting statistical CSVs, nine bibliography records, and reproduction notes.
- Prior files preserved: {preserved:,}; source files were not modified.
- Protected games: all 483 excluded; no protected records accessed and no database opened.
- New model fits, hypothesis searches, or confirmatory tests: zero.

## Scientific correctness and interpretation

The audit independently reproduces 192,370 classifiable calls, 4,818 estimated adverse errors, 4,461 inventory-supported errors, 357 exhausted errors, and 986 official corrections. It verifies original-call definitions, five batter-relative boundaries, equal-batter training cutoffs, near-constant profiles, and the two exceptional batters' lack of focal errors. Both five-boundary and 23-cell decompositions reproduce exact observed gaps and saved clustered uncertainty. The fixed detailed geometry grid is independently reproduced, without selecting a preferred variant.

The manuscript presents +1.91 pp [0.90, 2.91] and +1.06 pp [-0.26, 2.38] together, with separate populations and raw gaps. The detailed estimate is explicitly less conclusive. It distinguishes estimated unreviewed errors from official overturns, inventory support from full legal eligibility, and exploratory descriptive accounting from causality or independent confirmation. It attributes upper/lower asymmetry to existing literature. No physical-height effect, discrimination, causal mediation, precise percentage explained, proven player-skill metric, or validated development intervention is claimed.

## Presentation review

Every final paper page and the one-page summary were rendered with PyMuPDF and visually inspected. Final figures have readable labels, legends outside the plotted intervals, correct aspect ratios, and complete captions. Tables retain titles and notes; headline counts and estimates agree across Markdown, PDF, figure-value CSVs and summary. Automated text/image boundary checks supplement visual review. The earlier draft render defects were fixed inside this new directory before delivery.

## Requirements and remaining submission work

No written-paper rubric, length limit or paper deadline was found in the inspected local, connected course and public sources. The paper follows all sections explicitly requested by the user; citation style and layout are editorial choices. The available course schedule specifies a separate 30-by-40-inch poster, with draft/final dates. Accordingly, full course compliance is not certified. Checking the current Canvas assignment, preparing the separate poster if still needed, uploading files and presenting remain outside this completed paper task. The limitations of annotated-proposal access are recorded in the requirements review.

No scientific defect was found that requires adding a specification or searching for a more significant result. See `audit/scientific_verification.json`, `audit/final_verification.json`, `qa/layout_checks.json`, and `requirements_and_readiness.md` for the full record.
'''
 (BASE/'final_verification_report.md').write_text(report)
 manifest={str(p.relative_to(BASE)):sha(p) for p in BASE.rglob('*') if p.is_file() and '.mplconfig' not in p.parts and '__pycache__' not in p.parts and p.name!='package_manifest.json'}
 (BASE/'package_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='checks'},indent=2))

if __name__=='__main__':main()
