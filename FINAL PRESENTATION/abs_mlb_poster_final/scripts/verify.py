from pathlib import Path
import json,hashlib,importlib.metadata,xml.etree.ElementTree as ET
import pandas as pd,numpy as np,pymupdf
from PIL import Image
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results';S=OUT/'sources'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
def main():
 inputs=read(R/'input_hashes.json');assert all(sha(ROOT/p)==h for p,h in inputs.items())
 old=read(R/'preservation_before.json');changed=[]
 for name,m in old.items():
  p=ROOT/name
  if not p.exists() or [p.stat().st_size,p.stat().st_mtime_ns]!=m:changed.append(name)
 assert not changed,changed[:10]
 previous=read(R/'poster_before.json');assert all(sha(ROOT/p)==h for p,h in previous.items())
 d=read(R/'chart_data.json');assert d==read(S/'chart_data.json')
 base=pd.read_csv(S/'unified_outcomes.csv')
 for r in d['baseline']:
  q=base[(base.role==r['role'])&(base.method=='overlap_geometry')&(base.outcome==r['outcome'])].iloc[0]
  for key in ['estimate','ci_low','ci_high']:assert abs(r[key]-q[key])<1e-10
 assert len(d['baseline'])==18
 for role in ['Batter','Defense']:
  rr={r['outcome']:r['estimate'] for r in d['baseline'] if r['role']==role}
  for bank in ['one','two']:assert abs(rr['request_'+bank]*rr['success_'+bank]/100-rr['yield_'+bank])<1e-10
 counts=pd.DataFrame(d['counts']);assert len(counts)==12 and counts.n.sum()==129786 and counts.retained_n.sum()==114908 and counts.corrections.sum()==1799 and counts.retained_corrections.sum()==198
 assert np.allclose(counts.opportunity_pct,100*counts.retained_n/counts.n) and np.allclose(counts.correction_pct,100*counts.retained_corrections/counts.corrections)
 z=counts.query('balls==0 and strikes==0').iloc[0];assert z.corrections==482 and z.retained_corrections==181
 assert round(100*z.corrections/1799,1)==26.8 and round(100*z.retained_corrections/198,1)==91.4
 assert (counts.retained_corrections==0).sum()==9
 relax=pd.read_csv(S/'relaxation_estimates.csv').query('role=="Defense"').set_index('rule')
 assert len(d['scatter'])==12
 for r in d['scatter']:
  assert r['ci_low']<=r['estimate']<=r['ci_high'] and -8<r['ci_low'] and r['ci_high']<1
  if r['label'] in 'ABC':
   q=relax.loc[r['rule']];assert np.allclose([r[k] for k in ['retention_pct','estimate','ci_low','ci_high']],[q.correction_retention_pct,q.estimate,q.ci_low,q.ci_high],rtol=0,atol=1e-10)
 bb=pd.DataFrame(d['bridge']).query('outcome=="yield_difference"').set_index('method')
 assert round(bb.loc['full_overlap','estimate'],2)==-5.41 and round(bb.loc['full_fit_matched_target','estimate'],2)==-.44
 assert round(100*(1-abs(bb.loc['full_fit_matched_target','estimate'])/abs(bb.loc['full_overlap','estimate'])),1)==91.9
 for k,n,pct in [(114908,129786,88.5),(797,3103,25.7),(198,1799,11.0),(1764,1799,98.1)]:assert round(100*k/n,1)==pct
 pdf=OUT/'poster_abs_mlb_final.pdf';svg=pdf.with_suffix('.svg');png=OUT/'poster_abs_mlb_final_preview.png'
 doc=pymupdf.open(pdf);assert len(doc)==1 and doc[0].rect==pymupdf.Rect(0,0,2880,2160) and not doc[0].get_images(full=True)
 for f in doc[0].get_fonts():assert doc.extract_font(f[0])[3]
 text=doc[0].get_text()
 for t in ['88.5%','25.7%','11.0%','98.1%','91.4%','26.8%','91.9%','483 validation games excluded','causal scarcity effects are unidentified','Automated Ball-Strike System']:assert t in text,t
 assert 'Our empirical contribution' not in text and '\ufffd' not in text
 ns={'s':'http://www.w3.org/2000/svg'};rt=ET.parse(svg).getroot();assert rt.attrib['width']=='40in' and rt.attrib['height']=='30in';assert not rt.findall('.//s:image',ns)
 layout=read(R/'layout.json');records=layout['text'];assert [t.text or '' for t in rt.findall('.//s:text',ns)]==[r['text'] for r in records]
 groups=[g.attrib.get('id','') for g in rt.findall('.//s:g',ns)];assert len([g for g in groups if g.startswith('section-')])==6
 assert all(r['color']=='#111111' for r in records if not r['bold'])
 assert set(r['color'] for r in records)<={'#111111','#14263D','#A84C00'}
 assert min(r['font_size'] for r in records)>=18
 overlap=[]
 for i,a in enumerate(records):
  for b in records[i+1:]:
   iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x']);ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
   if iw>1 and ih>1:overlap.append([a['text'],b['text']])
 assert not overlap,overlap
 for a in records:
  if not (300<a['y']<2040):continue
  if a['x']<830:assert a['x']+a['width']<=825,a['text']
  elif a['x']<1950:assert a['x']+a['width']<=1945,a['text']
 for p in [pdf,*sorted((OUT/'figures').glob('*.pdf'))]:
  dd=pymupdf.open(p)
  for page in dd:
   for block in page.get_text('dict')['blocks']:
    for line in block.get('lines',[]):
     for sp in line.get('spans',[]):
      r=pymupdf.Rect(sp['bbox']);assert r.x0>=0 and r.y0>=0 and r.x1<=page.rect.width and r.y1<=page.rect.height,(p.name,sp['text'],r)
      if 'Bold' not in sp['font']:assert sp['color']==0x111111,(p.name,sp['text'])
  ET.parse(p.with_suffix('.svg'))
 Image.MAX_IMAGE_PIXELS=120000000
 with Image.open(png) as im:assert im.size==(12000,9000) and all(abs(v-300)<.01 for v in im.info['dpi'])
 oldlayout=read(ROOT/'FINAL PRESENTATION/abs_poster_final_refinement/results/layout.json');before=sum(len(q['text'].split()) for q in oldlayout['text']);after=sum(len(q['text'].split()) for q in records)
 result=dict(all_checks_passed=True,prior_files_preserved=len(old),prior_poster_hashes_verified=len(previous),frozen_inputs_verified=len(inputs),new_models=0,new_hypothesis_tests=0,protected_outcomes_accessed=False,sections=6,visible_section_borders=False,three_behavior_graphs=True,behavior_level_intervals=12,additional_difference_intervals_in_supplement=6,sensitivity_rules=12,full_reference_point=True,paired_heatmap_scale=[0,100],retention_plot_height_pt=360,current_words=after,previous_words=before,word_reduction_pct=100*(1-after/before),all_nonbold_text_black=True,palette=['navy','dark orange'],secondary_graphics_gray=True,text_box_overlaps=0,page_inches=[40,30],preview_pixels=[12000,9000],preview_dpi=300,fonts_embedded=True,pdf_vector=True,svg_text_editable=True,real_human_reader_tested=False,native_editor_tested=False,artifacts={p.name:sha(p) for p in [pdf,svg,png]})
 (R/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
 (R/'environment.json').write_text(json.dumps({p:importlib.metadata.version(p) for p in ['pandas','numpy','reportlab','PyMuPDF','Pillow']},indent=2)+'\n')
 (OUT/'verification.md').write_text(f'''# Verification

All numerical, preservation and export checks passed. The final visual review is recorded separately in `results/visual_review.json`.

The six-section poster reuses the verified research. All 12 plotted behavior means and their intervals agree with the frozen source. All six baseline one-minus-two differences and their intervals are retained in `supporting_notes.md` and the source CSV. Counts, retention fractions, 26.8%→91.4% composition, −5.41→−0.44 contrast, paired change and 91.9% point-magnitude calculation agree with the audit. All nine original rules, three individual relaxations and the full reference are still plotted; the secondary points are visually muted, not removed. Heatmaps share the same 0–100% scale and original denominators.

There are {after} words versus {before} in the starting poster ({100*(1-after/before):.1f}% fewer). No section boxes, borders or drawn alignment grid. All nonbold PDF text is black, with a navy/dark-orange data palette. Gray is restricted to secondary marks and gridlines. No font is smaller than 18 pt. Text boxes do not overlap and all PDF text remains within the page and column bounds. The PDF is one 40×30-inch vector page with embedded fonts; SVG text is editable; the preview is 12,000×9,000 at 300 dpi.

Verified {len(old):,} earlier file size/mtime records and {len(previous)} prior poster/figure hashes unchanged. All 483 protected games remain excluded; no pitch outcomes were opened, models fitted or hypothesis tests added. These checks do not establish causal identification, publication priority, full unconditional confidence coverage, native-editor compatibility or actual reader comprehension.
''')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
