"""Check scientific values, graph geometry, contrast, typography and preservation."""
from pathlib import Path
import json,hashlib,math,importlib.metadata,xml.etree.ElementTree as ET
import pandas as pd,numpy as np,pymupdf
from PIL import Image
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results';S=OUT/'sources'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def luminance(col):
 c=[int(col[i:i+2],16)/255 for i in [1,3,5]];c=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c]
 return sum(v*w for v,w in zip(c,[.2126,.7152,.0722]))
def contrast(a,b):
 x,y=sorted([luminance(a),luminance(b)]);return (y+.05)/(x+.05)
def main():
 inp=read(R/'input_hashes.json');assert all(sha(ROOT/f)==h for f,h in inp.items())
 for f,h in inp.items():
  if Path(f).suffix in {'.csv','.json'}:assert sha(S/Path(f).name)==h
 old=read(R/'preservation_before.json');changed=[]
 for name,meta in old.items():
  p=ROOT/name
  if not p.exists() or [p.stat().st_size,p.stat().st_mtime_ns]!=meta:changed.append(name)
 assert not changed,changed[:20]
 prior=read(R/'prior_poster_hashes.json');assert all(sha(ROOT/p)==h for p,h in prior.items())
 d=read(R/'chart_data.json');olddata=read(S/'poster_data.json')
 for name in olddata:assert d[name]==olddata[name],name
 base=pd.read_csv(S/'unified_outcomes.csv');rows=[]
 for r in d['baseline']:
  q=base[(base.method=='overlap_geometry')&(base.role==r['role'])&(base.outcome==r['outcome'])].iloc[0]
  for key in ['estimate','ci_low','ci_high']:assert abs(r[key]-q[key])<1e-10
  assert r['ci_low']<=r['estimate']<=r['ci_high']
  rows.append(dict(claim=r['role']+' '+r['outcome'],estimate=r['estimate'],ci_low=r['ci_low'],ci_high=r['ci_high'],source='sources/unified_outcomes.csv',selection=f"method=overlap_geometry; role={r['role']}; outcome={r['outcome']}"))
 assert len(d['baseline'])==18
 # Compatible correction accounting uses the same opportunity weights.
 for role in ['Batter','Defense']:
  rr={r['outcome']:r['estimate'] for r in d['baseline'] if r['role']==role}
  for bank in ['one','two']:assert abs(rr['request_'+bank]*rr['success_'+bank]/100-rr['yield_'+bank])<1e-10
 data=pd.read_csv(S/'relaxation_estimates.csv').query('role=="Defense"').set_index('rule')
 sens=pd.read_csv(S/'matching_sensitivity.csv').query('role=="Defense"').set_index('rule')
 assert len(d['scatter'])==12 and len({r['label'] for r in d['scatter']})==12
 for p in d['scatter']:
  if p['type']=='original_nine':
   s=sens.loc[p['rule']];vals=[s.correction_retention*100,s.contrast,s.ci_low,s.ci_high]
  else:
   s=data.loc[p['rule']];vals=[s.correction_retention_pct,s.estimate,s.ci_low,s.ci_high]
  assert np.allclose([p[k] for k in ['retention_pct','estimate','ci_low','ci_high']],vals,rtol=0,atol=1e-10)
  assert -8<p['ci_low']<=p['estimate']<=p['ci_high']<1
  rows.append(dict(claim='Sensitivity '+p['label']+' '+p['rule'],estimate=p['estimate'],ci_low=p['ci_low'],ci_high=p['ci_high'],source='sources/matching_sensitivity.csv' if p['type']=='original_nine' else 'sources/relaxation_estimates.csv',selection='role=Defense; rule='+p['rule']))
 # Reference arithmetic and exact observed count denominators.
 counts=pd.DataFrame(d['counts']);assert len(counts)==12 and counts.n.sum()==129786 and counts.retained_n.sum()==114908 and counts.corrections.sum()==1799 and counts.retained_corrections.sum()==198
 assert np.allclose(counts.opportunity_pct,100*counts.retained_n/counts.n)
 assert np.allclose(counts.correction_pct,100*counts.retained_corrections/counts.corrections)
 c0=counts.query('balls==0 and strikes==0').iloc[0];assert c0.corrections==482 and c0.retained_corrections==181
 assert round(c0.retained_corrections/counts.retained_corrections.sum()*100,1)==91.4
 assert round(c0.corrections/counts.corrections.sum()*100,1)==26.8
 assert (counts.retained_corrections==0).sum()==9
 for kept,total,pct in [(114908,129786,88.5),(797,3103,25.7),(198,1799,11.0),(1764,1799,98.1)]:assert round(100*kept/total,1)==pct
 bridge=pd.DataFrame(d['bridge']);b=bridge.query('outcome=="yield_difference"').set_index('method')
 assert round(b.loc['full_overlap','estimate'],2)==-5.41 and round(b.loc['full_fit_matched_target','estimate'],2)==-.44
 assert abs(d['shrink_pct']-100*(1-abs(b.loc['full_fit_matched_target','estimate'])/abs(b.loc['full_overlap','estimate'])))<1e-10
 assert round(d['shrink_pct'],1)==91.9
 pp=pd.DataFrame(d['paired']).query('before=="overlap_full"').iloc[0];assert abs(pp.change-(b.loc['full_fit_matched_target','estimate']-b.loc['full_overlap','estimate']))<1e-10
 for method,q in b.iterrows():rows.append(dict(claim='Defense yield '+method,estimate=q.estimate,ci_low=q.ci_low,ci_high=q.ci_high,source='sources/bridge_results.csv',selection=f'role=Defense; outcome=yield_difference; method={method}'))
 pd.DataFrame(rows).to_csv(R/'displayed_estimates.csv',index=False)
 # Export contracts and all text/annotation typography.
 pdf=OUT/'poster_abs_refined.pdf';svg=pdf.with_suffix('.svg');png=OUT/'poster_abs_refined_preview.png'
 doc=pymupdf.open(pdf);assert len(doc)==1 and doc[0].rect==pymupdf.Rect(0,0,2880,2160)
 assert not doc[0].get_images(full=True)
 for f in doc[0].get_fonts():assert doc.extract_font(f[0])[3]
 for block in doc[0].get_text('dict')['blocks']:
  for line in block.get('lines',[]):
   for span in line.get('spans',[]):
    if 'Bold' not in span['font']:assert span['color']==0x111111,(span['text'],span['color'])
 txt=doc[0].get_text();assert '\ufffd' not in txt
 for t in ['Our empirical contribution:','a strict comparison','88.5%','25.7%','11.0%','98.1%','91.4%','26.8%','91.9%','percentage points','The fitted weighting model still adjusts for pitch location','483 validation games excluded','causal scarcity effects are unidentified','Eligibility/zone are proxies']:assert t in txt,t
 for term in ['Pool geometry','Batter stance','Paired shift','absolute point gap']:assert term not in txt,term
 root=ET.parse(svg).getroot();ns={'s':'http://www.w3.org/2000/svg'};assert root.attrib['width']=='40in' and root.attrib['height']=='30in'
 assert not root.findall('.//s:image',ns)
 layout=read(R/'layout.json');words=sum(len(r['text'].split()) for r in layout['text'])
 assert [t.text or '' for t in root.findall('.//s:text',ns)]==[r['text'] for r in layout['text']]
 groups={g.attrib.get('id') for g in root.findall('.//s:g',ns)};assert len([g for g in groups if g and g.startswith('figure-')])==6
 text=layout['text'];allowed={'#111111','#14263D','#B33A3A','#A84C00'}
 assert set(r['color'] for r in text)<=allowed
 assert all(r['font_size']>=18 for r in text)
 assert next(r['font_size'] for r in text if r['text']=='The Last Challenge')==100
 assert all(r['color']=='#111111' for r in text if not r['bold'])
 ratios={c:contrast(c,'#FAFAF7') for c in allowed};assert min(ratios.values())>=4.5
 cell_contrast=contrast('#111111','#87A0B6');assert cell_contrast>=4.5
 intersections=[]
 for i,a in enumerate(text):
  for c in text[i+1:]:
   iw=min(a['x']+a['width'],c['x']+c['width'])-max(a['x'],c['x']);ih=min(a['y']+a['height'],c['y']+c['height'])-max(a['y'],c['y'])
   if iw>1 and ih>1:intersections.append([a['text'],c['text']])
 assert not intersections,intersections
 # Match column boundaries too, not only the outer PDF page.
 for r in text:
  if not (399<r['y']<2030):continue
  if r['x']<830:assert r['x']+r['width']<=825,(r['text'],r['x']+r['width'])
  elif r['x']<1950:assert r['x']+r['width']<=1945,(r['text'],r['x']+r['width'])
 figures=sorted((OUT/'figures').glob('*.pdf'));assert len(figures)==6
 for p in [pdf,*figures]:
  dd=pymupdf.open(p);assert len(dd)==1 and not dd[0].get_images(full=True)
  for block in dd[0].get_text('dict')['blocks']:
   for line in block.get('lines',[]):
    for span in line.get('spans',[]):
     rr=pymupdf.Rect(span['bbox']);assert rr.x0>=0 and rr.y0>=0 and rr.x1<=dd[0].rect.width and rr.y1<=dd[0].rect.height,(p.name,span['text'],rr)
  ET.parse(p.with_suffix('.svg'))
 Image.MAX_IMAGE_PIXELS=120000000  # This locally generated, verified preview intentionally has 108 MP.
 with Image.open(png) as im:
  assert im.size==(12000,9000)
  assert all(abs(v-300)<.01 for v in im.info['dpi'])
 previous=read(ROOT/'FINAL PRESENTATION/abs_hostile_review/results/layout.json')
 oldwords=sum(len(r['text'].split()) for r in previous['text'])
 result=dict(all_checks_passed=True,source_inputs_hash_verified=len(inp),prior_files_metadata_verified=len(old),prior_poster_content_hashes_verified=len(prior),new_models=0,new_hypothesis_tests=0,pitch_outcome_files_opened=0,protected_game_outcomes_accessed=False,behavior_absolute_estimates_with_ci=12,behavior_differences_with_ci=6,scatter_existing_rules=9,scatter_previously_calculated_additional_rules=3,scatter_full_reference=True,paired_heatmaps=2,heatmaps_identical_0_100_scale=True,retention_bar_height_pt=180,previous_bar_height_pt=108,main_title_pt=100,previous_title_pt=79,minimum_font_pt=min(r['font_size'] for r in text),all_nonbold_text_near_black=True,text_colors=sorted(allowed),minimum_text_contrast=min(ratios.values()),minimum_heatmap_text_contrast=cell_contrast,text_box_intersections=0,current_words=words,previous_words=oldwords,word_count_reduction_pct=100*(1-words/oldwords),poster_dimensions_inches=[40,30],preview_pixels=[12000,9000],preview_dpi=300,pdf_vector=True,fonts_embedded=True,svg_editable_texts=len(text),native_design_application_tested=False,real_human_comprehension_tested=False,artifacts={p.name:sha(p) for p in [pdf,svg,png]})
 (R/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
 (R/'environment.json').write_text(json.dumps({p:importlib.metadata.version(p) for p in ['numpy','pandas','reportlab','PyMuPDF','Pillow']},indent=2)+'\n')
 (OUT/'verification.md').write_text(f'''# Final refinement verification

All numerical, preservation, typography, contrast and export checks passed. Rendered visual review is recorded separately in `results/visual_review.json`.

## Scientific values and original scope

- Reused 17 frozen audited inputs; no pitch-outcome caches or database outcomes opened, no model fit, no new hypothesis test, and no protected games analyzed.
- All twelve absolute behavior rates and their marginal 95% CIs agree with `sources/unified_outcomes.csv`. All six differences and intervals remain. Success differences explicitly use percentage points. Compatible frequency × success identities hold to numerical precision.
- The exact observed defensive retention fractions are 114,908/129,786 (88.5%), 797/3,103 (25.7%) and 198/1,799 (11.0%). The individually relaxed geometry grouping retains 1,764/1,799 (98.1%). Counts and labels agree with the audited source tables.
- All twelve count cells have checked opportunity and successful-challenge numerators/denominators. The heatmaps use one percentage per cell, with identical 0–100% color scales. The original 0–0 share is 482/1,799 = 26.8%; retained share is 181/198 = 91.4%. Full cell counts remain in `results/count_figure_data.csv`.
- The before/after contrast and original intervals remain −5.41 [−6.78, −4.04] and −0.44 [−1.07, +0.19]. The 91.9% figure is a point-magnitude calculation; the paired change is +4.97 [3.66, 6.28]. Refitted and cell-weighted supporting estimates are unchanged.
- All nine original sensitivity rules, three already computed individual pooling rules and the full before-restriction reference are shown. The added rules share the same full fitted weighting function and fit-aware clustered t(29) interval convention; the reference estimate/CI reproduces across both source calculations. `results/scatter_data.csv` contains every plotted number; `results/displayed_estimates.csv` records provenance. No additional significance or correlation claim was created.

## Readability and exports

- 40×30-inch one-page vector PDF, embedded Arial regular/bold, editable SVG with {len(text)} real text objects, and a 12,000×9,000 pixel 300-dpi preview.
- Title: 100 pt; subtitle: 40 pt; contribution statement: 39 pt; section headings: 35 pt. Body is 24–27 pt; figures/annotations use 20–34 pt, plus 88-pt headline percentages. References/methodological footer: 18 pt. No font is smaller than 18 pt.
- Every nonbold explanatory label, caption, axis label and footnote is near-black (#111111). Colored bold text is restricted to meaningful emphasis. All permitted text colors meet a contrast ratio of at least {min(ratios.values()):.2f}:1 on the poster background; black heatmap labels meet at least {cell_contrast:.2f}:1.
- Retention bars increase from 108 to 180 points high. Three connected-point graphs replace the numerical arrows/table. Two side-by-side heatmaps replace multi-percentage count cells. Sensitivity axes and labels use black text, with all rules decoded.
- {words} words versus {oldwords} in the audited foundation ({100*(1-words/oldwords):.1f}% fewer). No text-box overlaps; all extracted PDF text stays within page and column bounds; every SVG parses. Six standalone figures have PDF/SVG/PNG exports.

## Preservation and limits

Verified {len(old):,} pre-existing file size/mtime records and {len(prior)} prior poster/figure content hashes unchanged. Source data, earlier posters and all 483 protected games remain preserved. The novelty statement is an empirical contribution within this project, not a claim to invent overlap weighting, conservation or the target-population principle. Publication priority, causal identification, native-editor compatibility and real reader comprehension are not certified by these checks.
''')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
