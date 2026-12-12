"""Preserve the six-section composition and existing prose; add factual exhibits.

Author-editable narrative lives in author_review/poster_text.json. New labels are
factual proposals, not a claim that generated wording is student authored.
"""
from pathlib import Path
import ast,json
import numpy as np
import pandas as pd
import pymupdf
from drawing import *

OUT=Path(__file__).resolve().parents[1];R=OUT/'results';F=OUT/'figures';B=OUT/'build'
D=json.loads((R/'chart_data.json').read_text());ACCENT=ORANGE;SECONDARY='#7F8993'
tree=ast.parse((OUT/'sources/foundation_build.py').read_text())
reuse={'signed','ci','outcome','bridge','head','behavior','heat','counts','estimates','sensitivity'}
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in reuse]
assert {n.name for n in nodes}==reuse
exec(compile(ast.Module(body=nodes,type_ignores=[]),'verified foundation figure functions','exec'),globals())
CASES=json.loads((R/'cases.json').read_text());SUP=pd.read_csv(R/'case_support.csv');CP=pd.read_csv(R/'case_plot_pitches.csv');RET=pd.read_csv(R/'coordinated_retention.csv')
DEFAULT={
 'subtitle':'Comparison rules and ABS challenge behavior',
 'prior_work':'Prior work studies conservation [1,2]; we examine successful-challenge coverage under comparison rules.',
 'question':'With one left, failure ends further challenges. Teams may be more selective. How do comparison rules change this association?',
 'context':'Early 0–0 and late 3–2 pitches differ in stakes and opportunities.',
 'mechanics':'Automated Ball-Strike System (ABS): tracking checks calls. Two shared team challenges; overturns preserve them.',
 'data':'1,339 explored 2026 regular-season games, innings 1–9. Batting: 58,503 called strikes; defense: 129,786 called balls. Success = official overturn.',
 'weighting':'Overlap weights give each pitch the modeled probability of the opposite availability level, emphasizing comparable measured situations [3].',
 'groups':'Strict groups: inning, ball-strike count, batter handedness, score-differential band, pitch-location band; ≥5 opportunities from ≥3 games at both levels.',
 'balance':'Full-sample defense: max |feature mean gap| / pooled SD, 0.664→0.016 after weighting.',
 'behavior_takeaway':'Fewer requests outweigh higher success for defense.',
 'batting_caution':'Batting success difference remains uncertain.',
 'identity':'Correction rate = request rate × success fraction; same weights.',
 'rare_geometry':'Only 4.4% of called balls have reconstructed locations favoring overturn. Fine groups often lack enough comparisons.',
 'location_model':'Location stays in the weighting model.',
 'selection':'Pitches are selected without using success.',
 'count_caption':'0–0 retains 37.6% of its successes; its share of retained successes is 91.4% (26.8% before).',
 'magnitude':'92% smaller estimated difference',
 'paired':'Point-estimate magnitude; paired change +4.97 [3.66, 6.28].',
 'target':'Fixed weighting function; different comparison populations.',
 'zero':'CI includes zero; neither zero association nor less bias is established.',
 'conclusion':'High pitch retention can hide lost successful challenges. Audit both before interpreting an estimate.',
 'limits':'Exploratory; availability reflects prior failures. Causal effects unidentified. Eligibility/geometry are proxies; 483 reserved games untouched. 95% CIs: fitted-weight variation, game/player/team cluster candidates, t(29); grouping/preprocessing fixed.',
 'case_title':'Hunter Feduccia: an excluded success',
 'case_caution':'Illustrative cases; no estimate of a player effect.',
}
textfile=OUT/'author_review/poster_text.json'
if not textfile.exists():textfile.write_text(json.dumps(DEFAULT,indent=2,ensure_ascii=False)+'\n')
T=json.loads(textfile.read_text());assert set(DEFAULT)<=set(T)

def coordinated_retention(a,x,y,w,h):
    a.group('figure-2-coordinated-retention')
    a.para(x,y,T['rare_geometry'],w,27)
    for dx,name,col in [(0,'Called balls',NAVY),(285,'Requests',SECONDARY),(540,'Successful challenges',ORANGE)]:
        a.rect(x+dx,y+96,22,16,col);a.text(x+dx+34,y+91,name,24)
    px=x+300;pw=w-430;top=y+158;step=112
    for v in [0,50,100]:
        xx=px+pw*v/100;a.line(xx,top-12,xx,top+3*step+84,GRID,1)
        a.text(xx,top+3*step+105,f'{v}%',23,align='center')
    for i,key in enumerate(['reference','omit_inning','omit_count','omit_geometry']):
        r=RET[RET.rule.eq(key)].iloc[0];yy=top+i*step
        a.para(x,yy+18,{'reference':'Strict comparison','omit_inning':'Combine innings','omit_count':'Combine counts','omit_geometry':'Combine pitch-location bands'}[key],272,26)
        for j,(k,col) in enumerate([('opportunity_pct',NAVY),('request_pct',SECONDARY),('correction_pct',ORANGE)]):
            by=yy+j*28;value=float(r[k]);a.rect(px,by,pw*value/100,16,col)
            a.text(x+w,by-5,f'{value:.1f}%',26,True,ORANGE if j==2 else BLACK,align='right')
    a.text(x,top+3*step+153,'Strict retained / original: 114,908 / 129,786 called balls;',24)
    a.text(x,top+3*step+187,'797 / 3,103 requests; 198 / 1,799 successful challenges.',24)
    a.endgroup()

def case_figure(a,x,y,w,h):
    a.group('figure-3-individual-case')
    c=next(z for z in CASES if z['case_role']=='Excluded');b=next(z for z in CASES if z['case_role']=='Retained')
    a.text(x,y,'TB vs TEX  |  July 30, 2026  |  Top 7  |  Tied 2–2',27,True,NAVY)
    a.text(x,y+41,f"{c['pitcher']} to {c['batter']}  |  3–2  |  One challenge left",25)
    a.text(x,y+80,'Ball 4 → strike 3 (official overturn)',25)
    a.text(x,y+121,'Cell: inning 7; 3–2; R batter; score ±2; margin (0, 0.5] inches',24)
    leftw=480;rx=x+535;rw=w-535;px=x+55;py=y+240;pw=405;ph=348
    a.text(x,y+179,'Location groups combined: n = 113',24,True)
    a.text(x,y+211,'Height: 0 = zone bottom, 1 = top',20)
    fx=lambda v:px+pw*(v+24)/48
    fy=lambda v:py+ph*(1.75-v)/2.5
    for v in [-24,-12,0,12,24]:
        a.line(fx(v),py,fx(v),py+ph,GRID,1);a.text(fx(v),py+ph+14,str(v).replace('-','−'),20,align='center')
    for v in [-.5,0,.5,1,1.5]:
        a.line(px,fy(v),px+pw,fy(v),GRID,1);a.text(px-12,fy(v)-10,f'{v:g}',20,align='right')
    # This rectangle is reconstructed, not an official ruling on unreviewed pitches.
    a.rect(fx(-8.5),fy(1),fx(8.5)-fx(-8.5),fy(0)-fy(1),None,BLACK,1.8)
    p=CP[CP.case_role.eq('Excluded')];shown=p[p.inside_plot]
    for _,q in shown.iterrows():
        if all(int(q[k])==c[k] for k in ['game_pk','at_bat_number','pitch_number']):continue
        a.point(fx(q.x_in),fy(q.z_normalized),2.7,SECONDARY,open=q.own_inventory==1)
    xc=fx(c['plate_x_in']);yc=fy(c['z_normalized']);height=12*(c['sz_top_ft']-c['sz_bot_ft'])
    xr=pw*1.45/48;yr=ph*(1.45/height)/2.5
    a.c.setStrokeColor(HexColor(ORANGE));a.c.setLineWidth(2.2);a.c.ellipse(xc-xr,a.h-yc-yr,xc+xr,a.h-yc+yr,fill=0,stroke=1)
    a.svg.append(f'<ellipse cx="{xc}" cy="{yc}" rx="{xr}" ry="{yr}" fill="none" stroke="{ORANGE}" stroke-width="2.2"/>')
    a.point(xc,yc,6,ORANGE,'diamond')
    a.text(x,y+639,'Horizontal location (inches from plate center)',20)
    for dx,label,open_ in [(0,'One left',True),(155,'Two left',False)]:
        a.point(x+9+dx,y+682,4,SECONDARY,open=open_);a.text(x+25+dx,y+670,label,21)
    a.point(x+325,y+682,6,ORANGE,'diamond');a.text(x+343,y+670,'Case',21)
    a.text(x,y+711,f"{len(shown)}/{len(p)} pitches shown; height scaled by batter's zone.",20)
    a.text(x,y+739,'Reconstructed zone; case outcome official.',18)
    a.text(rx,y+178,'Opportunities (distinct games)',25,True,NAVY)
    a.text(rx+rw-140,y+219,'One left',22,align='right');a.text(rx+rw,y+219,'Two left',22,align='right')
    for i,scope in enumerate(['Strict','Location combined']):
        yy=y+260+i*100;a.text(rx,yy,scope+(': excluded' if i==0 else ': included'),24,True)
        for bank,xx in [(1,rx+rw-140),(2,rx+rw)]:
            q=SUP[(SUP.case_role=='Excluded')&(SUP.scope==scope)&(SUP.bank==bank)].iloc[0]
            a.text(xx,yy+40,f'{int(q.opportunities)} ({int(q.games)})',29,True,ORANGE if scope=='Strict' else NAVY,align='right')
    a.text(rx,y+469,T['location_model'],22)
    a.text(rx,y+503,T['selection'],22)
    a.text(rx,y+555,'Retained illustration: Tyler Heineman',23,True,NAVY)
    a.text(rx,y+590,'TOR at MIL; Apr 16; bottom 7; tied 1–1',22)
    a.text(rx,y+623,'0–0; two left; ball → strike (official)',22)
    a.text(rx,y+656,'Strict cell: 12 pitches in 12 games at each level.',22)
    a.text(rx,y+680,'Same other grouping variables; count differs.',22)
    a.text(rx,y+713,f"Feduccia: x = {c['plate_x_ft']:+.3f} ft; z = {c['plate_z_ft']:.3f} ft",22)
    a.text(rx,y+746,f"Feduccia proxy margin: {c['reconstructed_margin_in']:+.3f} inches",22)
    a.text(x,y+783,'Aranda, bottom 5: failed batting request, 2 → 1. Feduccia, top 7: success, 1 → 1.',23)
    a.text(x,y+820,T['case_caution'],23)
    a.endgroup()

def poster():
    a=Art(OUT/'am3125_maloof_revision',2880,2160);lx,cx,rx=64,850,1970;lw,cw,rw=738,1072,846
    a.group('header');a.text(lx,36,'The Last Challenge',100,True,NAVY)
    a.text(2816,78,'Aryan Moore  |  Princeton University  |  STC 220',26,align='right')
    a.text(lx,170,T['subtitle'],40);a.text(lx,238,T['prior_work'],27);a.endgroup()
    a.group('section-1-question-methods');head(a,lx,320,1,'Question and comparison')
    yy=383
    for key in ['question','context','mechanics','data','weighting','groups','balance']:yy=a.para(lx,yy,T[key],lw,24,leading=29)+13
    assert yy<=940,yy
    a.text(lx,946,'Ridge logistic model; effective n = (Σw)² / Σw²',22)
    a.text(lx,979,'Defense, 1 / 2 left: 32,082 / 52,721; strict 29,247 / 47,193',22)
    a.endgroup()
    a.group('section-2-challenge-behavior');head(a,lx,1030,2,'Fewer requests with one left')
    behavior(a,lx,1090,lw,860)
    for yy,key,size in [(1960,'behavior_takeaway',23),(1989,'batting_caution',23),(2018,'identity',22)]:a.text(lx,yy,T[key],size)
    a.endgroup()
    a.group('section-3-event-retention');head(a,cx,320,3,'Unequal retention')
    coordinated_retention(a,cx,383,cw,790);a.endgroup()
    a.group('section-4-individual-case');head(a,cx,1122,4,T['case_title'],33)
    case_figure(a,cx,1184,cw,860);a.endgroup()
    a.group('section-5-count-composition');head(a,rx,320,5,'Count-specific retention',33)
    counts(a,rx,385,rw,530);a.para(rx,934,T['count_caption'],rw,25);a.endgroup()
    a.group('section-6-estimate-and-sensitivity');head(a,rx,1042,6,'The estimated association changes',32)
    estimates(a,rx,1097,rw,300)
    a.text(rx,1395,T['magnitude'],29,True,NAVY)
    for yy,key,size in [(1438,'paired',24),(1476,'target',24),(1514,'zero',23)]:a.text(rx,yy,T[key],size)
    sensitivity(a,rx,1560,rw,480);a.endgroup()
    a.group('conclusion-and-source-note');a.text(64,2050,T['conclusion'],32,True,NAVY)
    a.text(64,2092,T['limits'],18)
    a.text(64,2120,'[1] Lee et al. (2026), §6.3.3, arXiv:2609.25525.  [2] Pipping-Gamón et al. (2026), §5.2, arXiv:2610.39452.  [3] Li et al. (2018), JASA, doi:10.1080/01621459.2016.1260466.  [4] MLB, ABS Metrics Documentation, Baseball Savant.',18)
    a.endgroup();a.save()
    (R/'layout.json').write_text(json.dumps(dict(text=a.text_records,sections=6,reading_order='Down left, down center, down right',visible_section_borders=False),indent=2)+'\n')
    (OUT/'poster_content.txt').write_text('\n'.join(r['text'] for r in a.text_records)+'\n')
    d=pymupdf.open(OUT/'am3125_maloof_revision.pdf');d[0].get_pixmap(dpi=300).save(OUT/'am3125_maloof_revision_preview.png');d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
    for name,rect in [('left',pymupdf.Rect(44,300,825,2045)),('center',pymupdf.Rect(830,300,1945,2045)),('right',pymupdf.Rect(1950,300,2835,2045))]:d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
    print('Built Maloof revision; narrative defaults preserved for author review.')

if __name__=='__main__':
    for name,w,h,fn in [('01_behavior',790,915,behavior),('02_coordinated_retention',1124,770,coordinated_retention),('03_individual_case',1124,900,case_figure),('04_count_heatmaps',898,585,counts),('05_estimate_change',898,355,estimates),('06_sensitivity',898,525,sensitivity)]:
        a=Art(F/name,w,h);fn(a,26,26,w-52,h-52);a.save();d=pymupdf.open(F/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(F/(name+'.png'))
    poster()
