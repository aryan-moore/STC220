"""Inventory relevant prior research and extract all prior main poster texts."""
from common import *
import pymupdf
def main():
 dirs=['abs_inventory_paper','abs_poster_final','abs_methods_extension','FINAL PRESENTATION/final_robustness_audit','FINAL PRESENTATION/abs_poster_redesign','FINAL PRESENTATION/abs_poster_story_revision','analysis/abs_inventory_discovery_2026_12_01','analysis/abs_inventory_pitch_behavior_2026_12_01','results/abs_inventory_discovery_2026_12_01','abs_causal_feasibility','abs_causal_phase2','FINAL PRESENTATION/reports']
 rows=[];issues=[]
 for dd in dirs:
  for p in sorted((ROOT/dd).rglob('*')):
   if not p.is_file() or '__pycache__' in p.parts:continue
   if p.suffix not in {'.md','.py','.csv','.json','.txt'}:continue
   raw=p.read_text(errors='replace');entry=dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p),lines=len(raw.splitlines()),review_type='programmatic text/table inventory; core implementation and scientific reports additionally inspected in task')
   if p.suffix=='.csv':
    try:
     a=pd.read_csv(p);entry.update(rows=len(a),columns=';'.join(a.columns))
    except Exception as exc:entry['parse_issue']=str(exc)
   if p.suffix in {'.md','.txt'}:
    entry['headings']=' | '.join(l.strip('# ') for l in raw.splitlines() if l.startswith('#'))[:1500]
   rows.append(entry)
   for i,line in enumerate(raw.splitlines()):
    if p.suffix in {'.md','.py'} and any(term in line.lower() for term in ['bootstrap','unidentified','missing','eligibility','protected','pre-register','preregister','screen','novelty','causal']):
     issues.append(dict(path=str(p.relative_to(ROOT)),line=i+1,context=line[:1500]))
 save('reviewed_materials.csv',pd.DataFrame(rows));save('prior_caveat_index.csv',pd.DataFrame(issues))
 posters=['FINAL PRESENTATION/poster/poster_print.pdf','FINAL PRESENTATION/final_robustness_audit/poster_revised.pdf','FINAL PRESENTATION/abs_poster_redesign/poster_abs_redesigned.pdf','FINAL PRESENTATION/abs_poster_story_revision/poster_abs_story_revision.pdf']
 comparisons=[]
 for j,p in enumerate(posters):
  path=ROOT/p
  if not path.exists():continue
  doc=pymupdf.open(path);text='\n'.join(page.get_text() for page in doc);(OUT/'sources'/f'previous_poster_{j+1}_text.txt').write_text(text)
  comparisons.append(dict(path=p,pages=len(doc),width_inches=doc[0].rect.width/72,height_inches=doc[0].rect.height/72,words=len(text.split()),sha256=sha(path),contains_reference_retention=('88.5' in text and '11.0' in text),contains_count_retention='37.6' in text))
 save('previous_poster_comparison.csv',pd.DataFrame(comparisons))
 (OUT/'review_scope.md').write_text(f'''# Review scope and assignment check

The preservation inventory covers all {len(json.loads((OUT/'logs/prior_files.json').read_text())):,} pre-existing noncache project files and content-hashes 84 poster/figure artifacts. This is a preservation and discovery inventory, not a claim to have manually read every unrelated baseball or STC221 file. Protected game outcomes are deliberately outside the review.

`reviewed_materials.csv` inventories {len(rows)} relevant ABS source/report/table files, with hashes, headings and table schemas; `prior_caveat_index.csv` indexes existing cautions. The core original-call and inventory reconstruction, opportunity preparation, propensity feature construction/fitting, exact cells, influence derivatives, multiway covariance, prior selection bridge, nine-rule audit, denominator/literature assessments, and current poster source/text were inspected directly. All actual outcomes analyzed here come from the original exploration cohort; the raw read-only query independently reproduces that cohort.

Four prior main ABS poster texts and page metadata are retained for version comparison. The separate roster/NIL poster is unrelated and is preserved, not substituted into this ABS review. Duplicate research copies under FINAL PRESENTATION/research were not treated as independent evidence.

Course dimensions come from `abs_poster_final/logs/course_requirements.json`, which records a directly read schedule: “Your poster must be 30 inches tall by 40 inches wide.” Its source is the [STC220 second-half schedule](https://docs.google.com/document/d/1nofbQcEgG3dUAgcXChtksByg3r5pEIynlSRHsEcBIIA/edit). The cached source records draft/final dates, but the current Canvas assignment and a detailed grading rubric were not independently available. No made-up requirement or guaranteed grade is attributed to Princeton.

The [Princeton poster design guide](https://libguides.princeton.edu/posters), checked December 6, 2026, was used for visual hierarchy, logical reading flow, contrast and low word count. It does not validate the science. The revised main figure set contains six complementary exhibits, with additional requested diagnostics in supporting files.

This review uses actual code and complete relevant numerical tables, not a presumption that the previous analysis was correct. Limits that cannot be resolved locally—external measurement authentication, causal identification, new-sample confirmation and real reader testing—remain explicit.
''')
 print('Indexed',len(rows),'relevant source/report/table files and',len(comparisons),'prior main posters.')
if __name__=='__main__':main()
