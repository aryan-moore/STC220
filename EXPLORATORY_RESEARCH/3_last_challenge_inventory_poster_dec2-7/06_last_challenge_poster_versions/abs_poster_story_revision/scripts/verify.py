"""Final checks on numerical provenance, graphical contracts and preservation."""
from pathlib import Path
import hashlib,json,importlib.metadata
import xml.etree.ElementTree as ET
import pandas as pd
import numpy as np
import pymupdf
from PIL import Image

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text())
old=read(R/'original_hashes.json')
assert all(sha(ROOT/name)==value for name,value in old.items())
D=read(R/'chart_data.json');layout=read(R/'layout.json')
source=pd.read_csv(OUT/'sources/unified_outcomes.csv')
for r in D['outcomes']:
    z=source[(source.method=='overlap_geometry')&(source.role==r['role'])&(source.outcome==r['outcome'])].iloc[0]
    for key in ['estimate','ci_low','ci_high']:assert abs(r[key]-z[key])<1e-11
    assert r['ci_low']<=r['estimate']<=r['ci_high']
assert len(D['outcomes'])==18

rows=pd.read_csv(R/'correction_locations.csv')
split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
protected=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
explored=set(split.loc[split.split.eq('exploration'),'game_pk'])
assert len(protected)==483 and not set(rows.game_pk)&protected
assert set(rows.game_pk)<=explored
assert len(rows)==1799 and rows.retained.sum()==198
assert not rows[['game_pk','at_bat_number','pitch_number']].duplicated().any()
assert np.allclose(rows.z_norm,(rows.plate_z-rows.sz_bot)/(rows.sz_top-rows.sz_bot),rtol=0,atol=1e-12)
counts=rows.groupby(['balls','strikes']).retained.agg(['size','sum'])
assert len(counts)==12 and counts['size'].sum()==1799 and counts['sum'].sum()==198
for r in D['counts']:
    z=counts.loc[(r['balls'],r['strikes'])]
    assert z['size']==r['total'] and z['sum']==r['retained']
    assert abs(r['retention_pct']-100*z['sum']/z['size'])<1e-10
assert round(D['first_count']['retention_pct'],1)==37.6
assert D['other_counts']['retained']==17 and D['other_counts']['total']==1317
assert round(D['other_counts']['retention_pct'],1)==1.3
assert round(D['composition']['before'],1)==26.8 and round(D['composition']['after'],1)==91.4
assert int((rows.margin>3).sum())==100 and not rows.loc[rows.margin>3,'retained'].any()
ret={r['label']:r for r in D['retention']}
assert round(ret['Opportunities']['pct'],1)==88.5
assert round(ret['Review requests']['pct'],1)==25.7
assert round(ret['Successful challenges']['pct'],1)==11.0
for r in D['retention']:assert abs(r['pct']-100*r['retained']/r['total'])<1e-12
bridge={r['method']:r for r in D['bridge']}
before=bridge['full_overlap']['estimate'];after=bridge['full_fit_matched_target']['estimate']
assert abs(D['shrink_pct']-100*(1-abs(after)/abs(before)))<1e-12
assert round(D['shrink_pct'],1)==91.9
assert abs(D['paired_change']['estimate']-(after-before))<1e-10
assert len(D['sensitivity'])==9 and all(abs(r['contrast'])<abs(before) for r in D['sensitivity'])
assert all(-7.2<r['ci_low']<r['ci_high']<1.2 for r in D['sensitivity'])

pdf=OUT/'poster_abs_story_revision.pdf';svg=OUT/'poster_abs_story_revision.svg';png=OUT/'poster_abs_story_revision_preview.png'
doc=pymupdf.open(pdf);page=doc[0]
assert len(doc)==1 and page.rect==pymupdf.Rect(0,0,2880,2160)
assert not page.get_images(full=True)
text=page.get_text()
for label in ['The Last Challenge','88.5%','25.7%','11.0%','37.6%','1.3%','91.9% smaller estimated gap',
              '+4.97 [3.66, 6.28]','Two left','One left','483 games reserved for validation remain excluded']:
    assert label in text,label
assert 'F5' not in text and 'Shared rows' not in text and 'bank' not in text.lower()
assert 'Full population' not in text and '\ufffd' not in text and '[Author' not in text
assert 'success changes use percentage points' in text.lower()
fonts=[]
for font in page.get_fonts():
    assert doc.extract_font(font[0])[3]
    fonts.append(font[3])

ns={'s':'http://www.w3.org/2000/svg'};root=ET.parse(svg).getroot()
assert root.attrib['width']=='40in' and root.attrib['height']=='30in' and root.attrib['viewBox']=='0 0 2880 2160'
assert not root.findall('.//s:image',ns)
svg_lines=[t.text or '' for t in root.findall('.//s:text',ns)]
assert svg_lines==[r['text'] for r in layout['text']]
groups={g.attrib.get('id') for g in root.findall('.//s:g',ns)}
assert {'question-1-read-down','question-2-primary-read-down','question-3-read-down'}<=groups
assert len([g for g in groups if g and g.startswith('figure-')])==5
overlaps=[]
for i,a in enumerate(layout['text']):
    for b in layout['text'][i+1:]:
        iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x'])
        ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
        if iw>1 and ih>1:overlaps.append([a['text'],b['text']])
assert not overlaps,overlaps
with Image.open(png) as im:assert im.size==(8000,6000)

figures=sorted((OUT/'figures').glob('*.pdf'))
diagnostics=sorted((OUT/'diagnostics').glob('*.pdf'))
assert len(figures)==5 and len(diagnostics)==1
for p in [pdf,*figures,*diagnostics]:
    d=pymupdf.open(p);assert len(d)==1 and not d[0].get_images(full=True)
    for block in d[0].get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            for span in line.get('spans',[]):
                r=pymupdf.Rect(span['bbox'])
                assert r.x0>=0 and r.y0>=0 and r.x1<=d[0].rect.width and r.y1<=d[0].rect.height,(p.name,span['text'],r)
    assert p.with_suffix('.svg').exists()

result={'dimensions_inches':[40,30],'pages':1,'preview_pixels':[8000,6000],'preview_dpi':200,
 'embedded_fonts':fonts,'editable_text_objects':len(svg_lines),'main_numerical_figures':5,'compact_mechanics_diagram':True,
 'geometry_diagnostic_events':1799,'count_cells':12,'text_intersections':0,'original_file_hashes_verified':len(old),
 'protected_games_accessed':False,'new_models_or_statistical_tests':0,
 'count_retention_00':D['first_count']['retention_pct'],'count_retention_other':D['other_counts']['retention_pct'],
 'point_magnitude_reduction_pct':D['shrink_pct'],'absolute_rates_shown':12,'difference_intervals_shown':6,
 'native_design_application_tested':False,
 'artifacts':{p.name:sha(p) for p in [pdf,svg,png]}}
(R/'export_verification.json').write_text(json.dumps(result,indent=2)+'\n')
(R/'environment.json').write_text(json.dumps({p:importlib.metadata.version(p) for p in ['pandas','numpy','reportlab','PyMuPDF','Pillow']},indent=2)+'\n')
print(json.dumps(result,indent=2))
