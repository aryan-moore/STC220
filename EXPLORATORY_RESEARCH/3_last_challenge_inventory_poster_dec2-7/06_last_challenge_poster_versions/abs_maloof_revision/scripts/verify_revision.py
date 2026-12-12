"""Numerical, provenance, layout and preservation checks for the review copy."""
from pathlib import Path
import hashlib,json,xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import pymupdf
from PIL import Image

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results';NS={'s':'http://www.w3.org/2000/svg'}
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def canon(e):return (e.tag,tuple(sorted(e.attrib.items())),(e.text or '').strip(),tuple(canon(c) for c in e))
def main():
    old=read(R/'prior_files.json');changed=[]
    for n,meta in old.items():
        p=ROOT/n
        if not p.is_file() or [p.stat().st_size,p.stat().st_mtime_ns]!=meta:changed.append(n)
    assert not changed,changed
    posters=read(R/'prior_posters.json');assert all(sha(ROOT/n)==h for n,h in posters.items())
    inputs=read(R/'input_hashes.json');inputs.update(read(R/'revision_inputs.json'))
    assert all(sha(ROOT/n)==h for n,h in inputs.items())
    original=read(ROOT/'FINAL PRESENTATION/abs_hostile_review/logs/inputs.json')
    assert all(original[n]==h for n,h in inputs.items() if n in original)
    audit=read(R/'numerical_audit.json');assert audit['passed'] and not audit['protected_outcomes_read']
    q=read(R/'case_query_ledger.json');assert q['read_only'] and not q['protected_outcomes_read'] and q['database_metadata_unchanged']
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');allowed=set(split.loc[split.split.eq('exploration'),'game_pk']);no=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert set(q['game_ids'])<=allowed and not set(q['game_ids'])&no and len(no)==483
    D=read(R/'chart_data.json');assert D==read(ROOT/'FINAL PRESENTATION/abs_submission_final/results/chart_data.json')
    c=read(R/'cases.json');raw=pd.read_csv(OUT/'sources/case_game_pitches.csv');reviews=pd.read_csv(OUT/'sources/case_game_reviews.csv')
    sup=pd.read_csv(R/'case_support.csv');plot=pd.read_csv(R/'case_plot_pitches.csv')
    for a in c:
        m=np.logical_and.reduce([raw[k].eq(a[k]) for k in ['game_pk','at_bat_number','pitch_number']]);p=raw[m].iloc[0]
        for k,field in [('plate_x','plate_x_ft'),('plate_z','plate_z_ft'),('sz_bot','sz_bot_ft'),('sz_top','sz_top_ft')]:assert abs(float(p[k])-a[field])<1e-12
        r=reviews[np.logical_and.reduce([reviews[k].eq(a[k]) for k in ['game_pk','at_bat_number','pitch_number']])].iloc[0]
        assert r.original_call=='B' and r.final_call=='S' and r.is_overturned==1 and r.challenging_player_name==a['catcher']
        assert a['pitcher']==p.pitcher_name and a['batter_id']==p.batter and a['pitcher_id']==p.pitcher
    assert plot[plot.case_role.eq('Excluded')].inside_plot.sum()==105
    assert len(plot[plot.case_role.eq('Excluded')])==113
    actual=pd.read_pickle(ROOT/'abs_poster_final/logs/audited_rows_Defense.pkl.gz')
    assert set(actual.game_pk)<=allowed and not set(actual.game_pk)&no
    primary=c[0]
    for ca in c:
        same=actual.inning.eq(7)&actual.balls.eq(ca['balls'])&actual.strikes.eq(ca['strikes'])&actual.stand.eq('R')&actual.score.between(-2,2)
        fine=same&actual.margin.gt(0)&actual.margin.le(.5)
        for scope,m in [('Strict',fine),('Location combined',same)]:
            for bank in [1,2]:
                x=actual[m&actual.own_inventory.eq(bank)];v=sup[(sup.case_role==ca['case_role'])&(sup.scope==scope)&(sup.bank==bank)].iloc[0]
                assert len(x)==v.opportunities and x.game_pk.nunique()==v.games
    seq=pd.read_csv(R/'case_sequence.csv').query('case_role=="Excluded"')
    assert seq.challenger.tolist()==['Jonathan Aranda','Hunter Feduccia']
    assert seq.before.tolist()==[2,1] and seq.after.tolist()==[1,1]
    retain=pd.read_csv(R/'coordinated_retention.csv')
    for _,r in retain.iterrows():
        for col,n,name in [('opportunity_pct',129786,'opportunities'),('request_pct',3103,'requests'),('correction_pct',1799,'corrections')]:assert abs(float(r[col])-100*float(r[name])/n)<1e-10
    ess=pd.read_csv(R/'effective_sample_sizes.csv')
    for a in D['ess']:
        v=ess[(ess.role==a['role'])&(ess.bank==a['bank'])&(ess.target==('full' if a['rule']=='full' else 'strict'))].iloc[0]
        assert abs(v.ess-a['ess'])<1e-7 and abs(v.success_ess-a['correction_ess'])<1e-7
    pdf=OUT/'am3125_maloof_revision.pdf';svg=pdf.with_suffix('.svg');doc=pymupdf.open(pdf)
    assert len(doc)==1 and doc[0].rect==pymupdf.Rect(0,0,2880,2160) and not doc[0].get_images(full=True)
    assert all(doc.extract_font(f[0])[3] for f in doc[0].get_fonts())
    tree=ET.parse(svg).getroot();groups={e.attrib['id']:e for e in tree.findall('.//s:g',NS)}
    prev=ET.parse(ROOT/'FINAL PRESENTATION/abs_submission_final/am3125_finalposter.svg').getroot();pg={e.attrib['id']:e for e in prev.findall('.//s:g',NS)}
    reused=['figure-1-behavior','figure-4-count-heatmaps','figure-5-estimate-change','figure-6-specification-sensitivity']
    assert all(canon(groups[n])==canon(pg[n]) for n in reused)
    assert len([n for n in groups if n.startswith('section-')])==6
    T=read(OUT/'author_review/poster_text.json');oldtext=' '.join((OUT/'sources/foundation_poster_text.txt').read_text().split())
    narrative=[k for k in T if k not in ['case_title','case_caution']]
    preserved=[k for k in narrative if ' '.join(T[k].split()) in oldtext]
    changed_prose=[k for k in narrative if k not in preserved]
    rec=read(R/'layout.json')['text'];over=[]
    assert set(a['color'] for a in rec)<={'#111111','#14263D','#A84C00'}
    assert all(a['color']=='#111111' for a in rec if not a['bold']) and min(a['font_size'] for a in rec)>=18
    for i,a in enumerate(rec):
        for b in rec[i+1:]:
            iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x']);ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
            if iw>1 and ih>1:over.append([a['text'],b['text']])
        if 300<a['y']<2045:
            if a['x']<830:assert a['x']+a['width']<=825,a['text']
            elif a['x']<1950:assert a['x']+a['width']<=1945,a['text']
    assert not over,over
    # Check the new exported bar geometry and the physical transformation of the focal pitch.
    rects=groups['figure-2-coordinated-retention'].findall('.//s:rect',NS)
    for i,key in enumerate(['reference','omit_inning','omit_count','omit_geometry']):
        r=retain[retain.rule.eq(key)].iloc[0]
        for j,col in enumerate(['opportunity_pct','request_pct','correction_pct']):
            target=[850+300,383+158+i*112+j*28,(1072-430)*r[col]/100,16]
            assert any(np.allclose([float(z.attrib[k]) for k in ['x','y','width','height']],target,atol=1e-8,rtol=0) for z in rects)
    ellipse=groups['figure-3-individual-case'].find('.//s:ellipse',NS)
    expected=[850+55+405*(primary['plate_x_in']+24)/48,1184+240+348*(1.75-primary['z_normalized'])/2.5]
    assert np.allclose([float(ellipse.attrib[k]) for k in ['cx','cy']],expected,atol=1e-8,rtol=0)
    Image.MAX_IMAGE_PIXELS=120000000
    with Image.open(OUT/'am3125_maloof_revision_preview.png') as im:assert im.size==(12000,9000) and all(abs(v-300)<.01 for v in im.info['dpi'])
    for p in [pdf,*sorted((OUT/'figures').glob('*.pdf')),*[OUT/(n+'.pdf') for n in ['methods_evaluation','case_study_analysis','editorial_review','feedback_response']]]:
        d=pymupdf.open(p)
        for page in d:
            assert all(d.extract_font(f[0])[3] for f in page.get_fonts())
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line.get('spans',[]):
                        b=pymupdf.Rect(span['bbox']);assert 0<=b.x0 and 0<=b.y0 and b.x1<=page.rect.width and b.y1<=page.rect.height,(p.name,span['text'],b)
    words=sum(len(a['text'].split()) for a in rec)
    result=dict(passed=True,prior_file_records=len(old),prior_poster_hashes=len(posters),source_hashes=len(inputs),protected_outcomes_read=False,protected_games=483,case_source_queries=q['game_ids'],case_source_verification=True,case_support_rebuilt=True,cases_post_result_illustrative=True,independent_validation=False,new_model_fits=0,new_hypothesis_tests=0,in_sample_availability_diagnostics_only=True,existing_narrative_blocks_preserved=len(preserved),changed_narrative_keys=changed_prose,author_approved_wording=False,sections=6,body_text_black=True,no_text_overlaps=True,reused_exhibits_identical=reused,vector_geometry_checked=True,page_inches=[40,30],preview_dpi=300,poster_words=words,artifacts={p.name:sha(p) for p in [pdf,svg,OUT/'am3125_maloof_revision_preview.png']})
    (R/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'verification.txt').write_text('VERIFICATION - MALOOF FEEDBACK REVIEW COPY\n\n'+json.dumps(result,indent=2)+'\n\nRemaining limits: post-result support choices; endogenous availability; proxy eligibility/geometry; conditional working CIs; no causal or optimal-strategy identification; no independent validation. Existing prose is preserved for personal authorship review. The four priorities are addressed in feedback_response.pdf. All case sources, selections, masks and diagnostics are reproducible.\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
