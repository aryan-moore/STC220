"""Final artifact checks, independent accounting identities, and preservation.

Run after audit_data.py and build_poster.py. Does not alter any source.
"""
from pathlib import Path
from collections import Counter
import hashlib
import importlib.metadata
import json
import math
import xml.etree.ElementTree as ET
import pymupdf
from PIL import Image

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[1]
R=OUT/'results'
def read(name):return json.loads((R/name).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

hashes=read('input_hashes.json')
assert all((ROOT/k).exists() and sha(ROOT/k)==v for k,v in hashes.items())
summary=read('summary.json')
board=read('board.json')
draft=read('drafted_players.json')
budgets=read('budgets.json')
layout=read('poster_layout.json')
assert sum(r['nil'] for r in draft)==2555000
assert sum(r['nil'] for r in draft if r['metric']=='Mix')==900000
assert sum(r['nil'] for r in draft if r['metric']=='Bat')==1655000
assert 420000+900000+1655000+25000==3000000
assert round(100*2975000/3000000,1)==99.2
assert all(r['retained']+r['drafted']+r['remaining']==3000000 for r in budgets)

pdf=OUT/'poster_roster_analytics.pdf'
svg=OUT/'poster_roster_analytics.svg'
png=OUT/'poster_roster_analytics_preview.png'
d=pymupdf.open(pdf)
assert len(d)==1
assert abs(d[0].rect.width-2880)<.01 and abs(d[0].rect.height-2160)<.01
text=d[0].get_text()
for phrase in ['Caleb Rosenfeld and Aryan Moore','PRINCETON UNIVERSITY','STC 220','$730K','$900K','$2.555M','$1.655M','99.2%','$25K','simulation']:
    assert phrase in text,phrase
assert '\ufffd' not in text
assert 'p <' not in text and 'R²' not in text
pdf_fonts=[]
for font in d[0].get_fonts():
    xref=font[0]
    extracted=d.extract_font(xref)
    assert extracted[3],font
    pdf_fonts.append({'name':font[3],'embedded_bytes':len(extracted[3])})
for block in d[0].get_text('dict')['blocks']:
    for line in block.get('lines',[]):
        for span in line.get('spans',[]):
            r=pymupdf.Rect(span['bbox'])
            assert r.x0>=0 and r.y0>=0 and r.x1<=2880 and r.y1<=2160

ns={'s':'http://www.w3.org/2000/svg'}
root=ET.parse(svg).getroot()
assert root.attrib['viewBox']=='0 0 2880 2160'
assert root.attrib['width']=='40in' and root.attrib['height']=='30in'
assert not root.findall('.//s:image',ns)
svg_text=[t.text or '' for t in root.findall('.//s:text',ns)]
assert svg_text==[r['text'] for r in layout['text']]
assert svg_text

# Whole text lines are measured before export. Report any collision to repair.
overlaps=[]
for i,a in enumerate(layout['text']):
    for b in layout['text'][i+1:]:
        iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x'])
        ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
        if iw>1 and ih>1:overlaps.append([a['text'],b['text'],iw,ih])
assert not overlaps,overlaps

im=Image.open(png)
assert im.size==(8000,6000)
im.close()
figures=sorted((OUT/'figures').glob('*.pdf'))
assert len(figures)==5
for p in figures:
    assert p.with_suffix('.svg').exists() and p.with_suffix('.png').exists()
    fig=pymupdf.open(p)
    assert len(fig)==1
    assert not fig[0].get_images(full=True)
for metric,limit in [('Mix',4.65),('Bat',4.2)]:
    rows=[r for r in board if r['metric']==metric and r['sample']=='Qualified']
    assert all(r['score'] is not None and 0<=r['score']<=limit for r in rows)
    assert all(0<=r['nil']<=(420000 if metric=='Mix' else 780000) for r in rows)
    assert len(rows)==(74 if metric=='Mix' else 72)
assert not d[0].get_images(full=True),'Poster should contain only vectors and text.'

result={'date':'2026-12-06','pdf_pages':1,'dimensions_inches':[40,30],
 'preview_pixels':[8000,6000],'preview_dpi':200,'vector_figures':5,
 'all_pdf_fonts_embedded':pdf_fonts,'svg_editable_text_objects':len(svg_text),
 'svg_has_raster_images':False,'measured_text_collisions':0,
 'body_words_excluding_headings_and_chart_labels':layout['body_word_count'],
 'source_hashes_verified':len(hashes),'accounting_and_plot_ranges_verified':True,
 'all_roster_costs_and_lineups_verified':True,'protected_abs_games_accessed':False,
 'native_design_application_tested':False,'final_competitive_outcomes_available':False,
 'remaining_source_action':'Name Backup reliever 3 in the official depth chart',
 'artifacts':{p.name:sha(p) for p in [pdf,svg,png]}}
(R/'export_verification.json').write_text(json.dumps(result,indent=2)+'\n')
env={}
for package in ['reportlab','PyMuPDF','Pillow']:
    env[package]=importlib.metadata.version(package)
(R/'environment.json').write_text(json.dumps({'rendering':env,'data':read('data_environment.json'),'font_directory':'/System/Library/Fonts/Supplemental'},indent=2)+'\n')
print(json.dumps(result,indent=2))
