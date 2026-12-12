"""Verify final ABS exports, chart contracts and unchanged original sources."""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import xml.etree.ElementTree as ET
import pymupdf
from PIL import Image

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs=read(R/'preserved_inputs.json')
assert all(sha(ROOT/k)==v for k,v in inputs.items())
data=read(R/'chart_data.json');layout=read(R/'layout.json')
assert len(data['primary'])==6 and len(data['bridge'])==4 and len(data['sensitivity'])==9
assert data['cohort']['batting']+data['cohort']['defense']==data['cohort']['opportunities']==188289
for r in data['primary']+data['bridge']:
    assert r['ci_low']<=r['estimate']<=r['ci_high']
for r in data['sensitivity']:
    assert r['ci_low']<=r['contrast']<=r['ci_high']
    assert r['majority_opportunities'] and r['majority_corrections_excluded'] and r['attenuated_magnitude']
    assert -7.2<r['ci_low']<r['ci_high']<1.2
for key,v in data['retention'].items():assert 0<v['kept']<v['total']
assert round(100*114908/129786,1)==88.5
assert round(100*797/3103,1)==25.7
assert round(100*198/1799,1)==11.0
assert round(100*482/1799,1)==26.8 and round(100*181/198,1)==91.4
bridge={r['method']:r for r in data['bridge']}
assert abs(bridge['full_fit_matched_target']['estimate']-bridge['full_overlap']['estimate']-data['paired_change']['estimate'])<1e-10
assert round(data['paired_change']['ci_low'],2)==3.66 and round(data['paired_change']['ci_high'],2)==6.28

pdf=OUT/'poster_abs_redesigned.pdf';svg=OUT/'poster_abs_redesigned.svg';png=OUT/'poster_abs_redesigned_preview.png'
d=pymupdf.open(pdf)
assert len(d)==1 and d[0].rect==pymupdf.Rect(0,0,2880,2160)
assert not d[0].get_images(full=True)
text=d[0].get_text()
for expected in ['The Last Challenge','Aryan Moore','Princeton University','STC 220','88.5%','11.0%','25.7%','26.8%','91.4%',
                 '114,908 / 129,786','198 / 1,799','482 / 1,799','181 / 198','+4.97 [3.66, 6.28]','483 protected']:
    assert expected in text,expected
assert '[Author' not in text and '\ufffd' not in text and 'Full population' not in text
fonts=[]
for f in d[0].get_fonts():
    assert d.extract_font(f[0])[3],f
    fonts.append(f[3])
for block in d[0].get_text('dict')['blocks']:
    for line in block.get('lines',[]):
        for s in line.get('spans',[]):
            rect=pymupdf.Rect(s['bbox'])
            assert rect.x0>=0 and rect.y0>=0 and rect.x1<=2880 and rect.y1<=2160

ns={'s':'http://www.w3.org/2000/svg'};root=ET.parse(svg).getroot()
assert root.attrib['viewBox']=='0 0 2880 2160' and root.attrib['width']=='40in' and root.attrib['height']=='30in'
assert not root.findall('.//s:image',ns)
svg_lines=[r.text or '' for r in root.findall('.//s:text',ns)]
assert svg_lines==[r['text'] for r in layout['text']]
groups={g.attrib.get('id') for g in root.findall('.//s:g',ns)}
assert {f'column-{i}-read-top-to-bottom' for i in [1,2,3]}<=groups
assert len([g for g in groups if g and g.startswith('figure-')])==6
intersections=[]
for i,a in enumerate(layout['text']):
    for b in layout['text'][i+1:]:
        iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x'])
        ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
        if iw>1 and ih>1:intersections.append([a['text'],b['text']])
assert not intersections,intersections
with Image.open(png) as im:assert im.size==(8000,6000)
figs=sorted((OUT/'figures').glob('*.pdf'));assert len(figs)==6
for p in figs:
    doc=pymupdf.open(p)
    assert len(doc)==1 and not doc[0].get_images(full=True)
    assert p.with_suffix('.svg').exists() and p.with_suffix('.png').exists()

result={'dimensions_inches':[40,30],'pages':1,'preview_pixels':[8000,6000],'preview_dpi':200,
        'editable_svg_text_objects':len(svg_lines),'vector_figures':6,'embedded_pdf_fonts':fonts,
        'text_intersections':0,'original_sources_preserved':len(inputs),'raw_game_data_accessed':False,
        'protected_games_accessed':False,'new_models_or_tests':0,'primary_contrasts':6,'sensitivity_rules':9,
        'reading_order':layout['reading_order'],'native_design_app_render_tested':False,
        'artifacts':{p.name:sha(p) for p in [pdf,svg,png]}}
(R/'export_verification.json').write_text(json.dumps(result,indent=2)+'\n')
(R/'environment.json').write_text(json.dumps({m:importlib.metadata.version(m) for m in ['reportlab','PyMuPDF','Pillow','pandas']},indent=2)+'\n')
print(json.dumps(result,indent=2))
