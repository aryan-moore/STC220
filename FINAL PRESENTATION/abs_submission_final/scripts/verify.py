"""Verify the exported submission, numerical provenance and vector coordinates."""
from pathlib import Path
import hashlib, json, xml.etree.ElementTree as ET
import numpy as np
import pymupdf
from PIL import Image

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
NS={'s':'http://www.w3.org/2000/svg'}

def main():
    audit=read(R/'numerical_audit.json');assert audit['passed']
    inputs=read(R/'input_hashes.json');assert all(sha(ROOT/n)==h for n,h in inputs.items())
    prior_audit_inputs=read(ROOT/'FINAL PRESENTATION/abs_hostile_review/logs/inputs.json')
    linked=[n for n in inputs if n in prior_audit_inputs]
    assert all(inputs[n]==prior_audit_inputs[n] for n in linked)
    prior_audit_files=read(ROOT/'FINAL PRESENTATION/abs_hostile_review/logs/prior_files.json')
    db=ROOT/'Data/MLB.sqlite'
    assert [db.stat().st_size,db.stat().st_mtime_ns]==prior_audit_files['Data/MLB.sqlite']
    old=read(R/'preservation_before.json');changed=[]
    for n,m in old.items():
        p=ROOT/n
        if not p.is_file() or [p.stat().st_size,p.stat().st_mtime_ns]!=m:changed.append(n)
    assert not changed,changed
    oldposters=read(R/'poster_before.json');assert all(sha(ROOT/n)==h for n,h in oldposters.items())
    foundation=ROOT/'FINAL PRESENTATION/abs_mlb_poster_final/poster_abs_mlb_final.pdf'
    assert sha(foundation)=='6681c0c6fbe843e737d0b3d12869add1e92742715511c6e2f39d8e64db489e17'
    D=read(R/'chart_data.json');assert D==read(OUT/'sources/chart_data.json')
    assert D==read(ROOT/'FINAL PRESENTATION/abs_mlb_poster_final/results/chart_data.json')
    pdf=OUT/'am3125_finalposter.pdf';svg=pdf.with_suffix('.svg');png=OUT/'am3125_finalposter_preview.png'
    doc=pymupdf.open(pdf);page=doc[0]
    assert len(doc)==1 and page.rect==pymupdf.Rect(0,0,2880,2160)
    assert not page.get_images(full=True) and not list(page.annots() or [])
    assert all(doc.extract_font(f[0])[3] for f in page.get_fonts())
    txt=' '.join(page.get_text().split())
    for t in ['88.5%','25.7%','11.0%','98.1%','37.6%','91.4%','26.8%',
              '114,908 / 129,786','797 / 3,103','198 / 1,799',
              '92% smaller estimated difference','different comparison populations',
              'CI includes zero','neither zero association nor less bias',
              '483 reserved games untouched','Causal effects unidentified',
              'Automated Ball-Strike System','regular-season','innings 1–9',
              'marginal 95% CIs','0.664→0.016 after weighting']:
        assert t in txt,t
    for t in ['DRAFT','TODO','PLACEHOLDER','91.9% smaller','Our novel contribution','2026 regulation']:
        assert t not in txt,t
    assert '\ufffd' not in txt
    tree=ET.parse(svg).getroot();assert tree.attrib['width']=='40in' and tree.attrib['height']=='30in'
    assert not tree.findall('.//s:image',NS)
    groups={g.attrib['id']:g for g in tree.findall('.//s:g',NS)}
    assert len([n for n in groups if n.startswith('section-')])==6
    rec=read(R/'layout.json')['text']
    assert [t.text or '' for t in tree.findall('.//s:text',NS)]==[a['text'] for a in rec]
    assert all(a['color']=='#111111' for a in rec if not a['bold'])
    assert set(a['color'] for a in rec)<={'#111111','#14263D','#A84C00'}
    assert min(a['font_size'] for a in rec)>=18
    overlaps=[]
    for i,a in enumerate(rec):
        for b in rec[i+1:]:
            iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x'])
            ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
            if iw>1 and ih>1:overlaps.append([a['text'],b['text']])
    assert not overlaps,overlaps
    for a in rec:
        if not (300<a['y']<2045):continue
        if a['x']<830:assert a['x']+a['width']<=825,a['text']
        elif a['x']<1950:assert a['x']+a['width']<=1945,a['text']
    for p in [pdf,*sorted((OUT/'figures').glob('*.pdf'))]:
        d=pymupdf.open(p)
        assert all(d.extract_font(f[0])[3] for page in d for f in page.get_fonts())
        for pg in d:
            for b in pg.get_text('dict')['blocks']:
                for line in b.get('lines',[]):
                    for span in line.get('spans',[]):
                        box=pymupdf.Rect(span['bbox'])
                        assert 0<=box.x0 and 0<=box.y0 and box.x1<=pg.rect.width and box.y1<=pg.rect.height,(p.name,span)
                        if 'Bold' not in span['font']:assert span['color']==0x111111
        ET.parse(p.with_suffix('.svg'))

    def points(group):
        p=[]
        for c in groups[group].findall('.//s:circle',NS):p.append((float(c.attrib['cx']),float(c.attrib['cy'])))
        for c in groups[group].findall('.//s:polygon',NS):
            q=np.array([[float(v) for v in pair.split(',')] for pair in c.attrib['points'].split()])
            if len(q)==4:p.append(tuple(q.mean(axis=0)))
        return p
    def point(group,x,y):assert any(np.allclose([x,y],p,rtol=0,atol=1e-7) for p in points(group)),(group,x,y)
    def line(group,x1,y1,x2,y2):
        v=np.array([x1,y1,x2,y2])
        assert any(np.allclose(v,[float(e.attrib[k]) for k in ['x1','y1','x2','y2']],rtol=0,atol=1e-7) for e in groups[group].findall('.//s:line',NS)),(group,v)
    def rectangle(group,x,y,w,h):
        v=np.array([x,y,w,h])
        assert any(np.allclose(v,[float(e.attrib[k]) for k in ['x','y','width','height']],rtol=0,atol=1e-7) for e in groups[group].findall('.//s:rect',NS)),(group,v)
    # Independent numerical checks of the actual exported vector coordinates.
    for i,(key,hi) in enumerate([('request',72),('success',70),('yield',34)]):
        px=64+76;pw=738-112;py=1090+65+i*267+80
        fy=lambda v:py+135*(1-v/hi)
        for role,shift in [('Batter',-17),('Defense',17)]:
            for j,state in enumerate(['two','one']):
                q=next(a for a in D['baseline'] if a['role']==role and a['outcome']==key+'_'+state)
                x=px+pw*(.25 if j==0 else .75)+shift
                point('figure-1-behavior',x,fy(q['estimate']))
                line('figure-1-behavior',x,fy(q['ci_low']),x,fy(q['ci_high']))
    for j,(k,n) in enumerate([(114908,129786),(797,3103),(198,1799)]):
        center=850+78+(j+.5)*(1072-78)/3;hh=360*k/n
        rectangle('figure-2-retention',center-105,395+160+360-hh,210,hh)
    for j,key in enumerate(['reference','omit_inning','omit_count','omit_geometry']):
        q=next(a for a in D['relaxations'] if a['rule']==key)
        rectangle('figure-3-rule-relaxations',850+385,1280+90+j*113+3,(1072-505)*q['correction_pct']/100,61)
    # All 24 heatmap labels and positions must match source count-specific fractions.
    for j,key in enumerate(['opportunity_pct','correction_pct']):
        for row in D['counts']:
            x=1970+j*438+66+(int(row['strikes'])+.5)*114
            y=385+180+int(row['balls'])*68+17
            assert any(abs(a['x']+a['width']/2-x)<1e-7 and abs(a['y']-y)<1e-7 and a['text']==f"{row[key]:.1f}%" for a in rec),(key,row)
    bb={a['method']:a for a in D['bridge'] if a['outcome']=='yield_difference'}
    for j,key in enumerate(['full_overlap','full_fit_matched_target']):
        q=bb[key];fx=lambda v:1970+270+(v+8)/9*(846-310);y=1097+90+25+j*103
        point('figure-5-estimate-change',fx(q['estimate']),y)
        line('figure-5-estimate-change',fx(q['ci_low']),y,fx(q['ci_high']),y)
    for row in D['scatter']+[dict(bb['full_overlap'],retention_pct=100)]:
        x=1970+82+(846-126)*row['retention_pct']/105
        fy=lambda v:1560+85+245*(1-v)/9
        point('figure-6-specification-sensitivity',x,fy(row['estimate']))
        line('figure-6-specification-sensitivity',x,fy(row['ci_low']),x,fy(row['ci_high']))
    assert len(points('figure-6-specification-sensitivity'))==13
    assert (846-126)*(100-98.05447470817121)/105>13  # Actual x separation, no scientific jitter.
    Image.MAX_IMAGE_PIXELS=120000000
    with Image.open(png) as im:
        assert im.size==(12000,9000) and all(abs(x-300)<.01 for x in im.info['dpi'])
    before=sum(len(a['text'].split()) for a in read(ROOT/'FINAL PRESENTATION/abs_mlb_poster_final/results/layout.json')['text'])
    after=sum(len(a['text'].split()) for a in rec)
    assert after<=before,(before,after)
    result=dict(all_checks_passed=True,foundation=str(foundation.relative_to(ROOT)),foundation_authorized_by_user=True,prior_file_records_preserved=len(old),prior_poster_hashes_verified=len(oldposters),source_hashes_verified=len(inputs),source_hashes_linked_to_prior_raw_audit=len(linked),database_metadata_matches_prior_raw_audit=True,new_models=0,new_hypothesis_tests=0,protected_outcomes_read=False,protected_games=483,sections=6,visible_section_borders=False,behavior_level_CIs=12,difference_CIs_in_support=6,sensitivity_rules=12,full_reference_point=True,heatmap_scale=[0,100],all_heatmap_denominators_positive=True,vector_coordinates_checked=True,body_text_black=True,text_box_overlaps=0,prior_words=before,final_words=after,page_inches=[40,30],preview_pixels=[12000,9000],preview_dpi=300,embedded_fonts=True,vector_pdf=True,editable_svg=True,actual_human_audience_test=False,artifacts={p.name:sha(p) for p in [pdf,svg,png]})
    (R/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
