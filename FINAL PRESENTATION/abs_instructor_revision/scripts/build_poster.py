"""Six-section revision of the actually annotated poster.

All data and interval endpoints are frozen prior outputs. No model is fitted.
Proposed factual text is explicitly editable; student approval is not assumed.
PDF and editable SVG share the same text and vector coordinates.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import pymupdf
from drawing import *

OUT=Path(__file__).resolve().parents[1]
R=OUT/'results'; F=OUT/'figures'; B=OUT/'build'; S=OUT/'sources'
D=json.loads((S/'chart_data.json').read_text())
CASE=json.loads((S/'cases.json').read_text())[0]
SUP=pd.read_csv(S/'case_support.csv')
SECONDARY='#7F8993'

DEFAULT={
 'subtitle':'ABS review decisions and coverage of successful challenges',
 'header_scope':'2026 MLB | 1,339 explored games | 188,289 eligible calls | Exploratory observational study',
 'baseball_question':'Baseball question. With one team challenge remaining rather than two, how often do teams request a review, and how often is a call overturned?',
 'methods_question':'Methods question. If we require enough similar pitches at both availability levels, which successful reviews remain, and how do the adjusted estimates change?',
 'baseball_relevance':'Why it matters. Saving the last challenge may change review decisions. A baseball analyst also needs to know which situations a comparison actually represents.',
 'mechanics':'Automated Ball-Strike System (ABS). Each team starts regulation with two shared challenges. A review uses tracking: an overturned call preserves the challenge; an upheld call uses one [4].',
 'methods_covariates':'Model inputs: count, inning, score, bases/outs, pitch location/type/speed, workload, and player/team identities. Full specification in the methods supplement.',
 'methods_balance':'Defense: largest feature mean gap in pooled standard-deviation units, 0.664 before weighting → 0.016 after. Unmeasured differences can remain.',
 'methods_scope':'Opportunities: called strikes for batting, called balls for defense. Success = official overturn. Use the original call before review.',
 'behavior_scope':'Adjusted rates before the comparison-group restriction [3]',
 'behavior_denominator':'Batting: 58,503 called strikes. Defense: 129,786 called balls.',
 'identity_intro':'Same weights and population: request rate × success fraction = correction yield.',
 'worked_two':'Defense, two left: 33.0 × 0.494 = 16.3 overturns / 1,000 called balls.',
 'worked_one':'Defense, one left: 18.5 × 0.588 = 10.9 overturns / 1,000 called balls.',
 'restriction_counts':'Strict rule: 114,908 / 129,786 called balls; 797 / 3,103 requests;',
 'restriction_events':'198 / 1,799 official overturns retained: 88.5%, 25.7%, 11.0%, respectively.',
 'restriction_direction':'Difference = yield with one challenge remaining minus yield with two.',
 'restriction_negative':'Negative = fewer overturns with one left, per 1,000 called balls.',
 'restriction_change':'Paired full-to-strict change: +4.97 [3.66, 6.28]; 95% working CIs.',
 'restriction_key':'Grouped rows: ≥3 games at each level; ≥5 pitches unless specified.',
 'restriction_wide':'Wider bands remove ±0.5-inch cuts; inning bands = 1–3 / 4–6 / 7–9.',
 'case_title':'Hunter Feduccia: an excluded successful review',
 'case_context':'TEX at TB | July 30, 2026 | Top 7 | Tied 2–2',
 'case_pitch':'Steven Matz to Wyatt Langford | 3–2 | One challenge left',
 'case_ruling':'Feduccia challenged ball four; ABS changed it to strike three.',
 'case_history':"Aranda's failed batting review in the fifth left TB with one challenge (2 → 1).",
 'case_group':'Group: inning 7; 3–2; R batter; score ±2; signed margin (0, 0.5] in. Positive margin means the reconstructed location favors overturn.',
 'case_pool':'Pitch location remains in the fitted weighting model; only the comparison groups change. This case illustrates exclusion, not a player effect.',
 'heat_caption':'Strict rule: raw retained / original within each count',
 'heat_composition':'At 0–0: 181 / 482 successes retained (37.6%). Those 181 are 91.4% of all 198 retained successes; before restriction, 26.8%.',
 'conclusion_behavior':'Challenge use. With one left, teams request fewer reviews. Defense has higher success among requests but fewer overturns per opportunity. Batting success difference remains uncertain. This agrees with prior conservation research [1,2].',
 'conclusion_contribution':'Added evidence. We trace disproportionate exclusion of official overturns to sparse groups of rare pitch locations. Only 4.4% of called balls have reconstructed locations favoring overturn.',
 'conclusion_targets':'Different populations. With the original weighting function fixed, the defensive gap changes from −5.41 to −0.44 overturns per 1,000 calls. A different population does not establish less bias.',
 'conclusion_use':'Baseball use and limits. Check coverage of both pitches and successful reviews. These data do not identify an effect of saving a challenge, an optimal policy, or all umpire errors. An interval crossing zero does not establish no association.',
 'inference_note':'95% working CIs: fitted-weight and empirical-ratio influences; largest candidate game/player/team clustered variance; t(29). Grouping/preprocessing fixed. Not simultaneous bands. Eligibility/geometry are proxies; availability reflects prior failures. All 483 reserved games untouched.',
 'sources_note':'[1] Lee et al. (2026), §6.3.3, arXiv:2609.25525. [2] Pipping-Gamón et al. (2026), §5.2, arXiv:2610.39452. [3] Li et al. (2018), JASA, doi:10.1080/01621459.2016.1260466. [4] MLB, ABS Metrics Documentation.',
}
tp=OUT/'author_review/poster_text.json'
if not tp.exists():tp.write_text(json.dumps(DEFAULT,ensure_ascii=False,indent=2)+'\n')
T=json.loads(tp.read_text())
assert set(DEFAULT)<=set(T)

def outcome(role,key):return next(r for r in D['baseline'] if r['role']==role and r['outcome']==key)
def bridge(key):return next(r for r in D['bridge'] if r['role']=='Defense' and r['method']==key and r['outcome']=='yield_difference')

RULES=[
 ('full','All eligible calls'),('F5','Strict: ≥5 pitches / level'),
 ('F3','Strict: ≥3 pitches / level'),('F10','Strict: ≥10 pitches / level'),
 ('M3','Wider location, ≥3 pitches'),('M5','Wider location, ≥5 pitches'),
 ('M10','Wider location, ≥10 pitches'),('I5','Three-inning bands'),
 ('S5','Score bands combined'),('IM5','Wider location + inning bands'),
 ('omit_inning','All innings combined'),('omit_count','All counts combined'),
 ('omit_geometry','All location bands combined'),
]

def data_rows():
 rows=[]
 for key,label in RULES:
  if key=='full':
   est=bridge('full_overlap');n,req,corr=129786,3103,1799
  elif key.startswith('omit_'):
   est=next(z for z in D['scatter'] if z['rule']==key)
   src=next(z for z in D['relaxations'] if z['role']=='Defense' and z['rule']==key)
   n,req,corr=src['opportunities'],src['requests'],src['corrections']
  else:
   src=next(z for z in D['sensitivity'] if z['role']=='Defense' and z['rule']==key)
   n,req,corr=src['retained_n'],src['retained_requests'],src['retained_corrections']
   est=dict(estimate=src['contrast'],ci_low=src['ci_low'],ci_high=src['ci_high'])
  rows.append(dict(rule=key,label=label,opportunities=int(n),requests=int(req),corrections=int(corr),
   opportunity_pct=100*n/129786,request_pct=100*req/3103,correction_pct=100*corr/1799,
   estimate=est['estimate'],ci_low=est['ci_low'],ci_high=est['ci_high']))
 return rows
ROWS=data_rows()

def head(a,x,y,n,title,w):
 a.text(x,y,f'{n}  {title}',34,True,NAVY)
 a.line(x,y+51,x+w,y+51,NAVY,1.6)

def down(a,x,y,yy):
 a.line(x,y,x,yy,NAVY,1.7)
 a.polygon([(x,yy),(x-6,yy-10),(x+6,yy-10)],NAVY)

def node(a,x,y,w,h,lines,title=False):
 a.rect(x,y,w,h,'#F0F3F5',GRID,1)
 yy=y+12
 for i,line in enumerate(lines):
  a.text(x+14,yy,line,24,title and i==0,NAVY if title and i==0 else BLACK);yy+=29
 assert yy-29+24<=y+h-5,(lines,yy,y+h)

def methods(a,x,y,w,h):
 a.group('figure-methods-flowchart')
 mid=x+w/2
 node(a,x,y,w,74,['1,339 explored games: 395,843 source pitch/event rows','Combine original pitch records and official ABS review logs.'])
 down(a,mid,y+74,y+94)
 node(a,x,y+94,w,74,["Reconstruct the team's allowance before each pitch.",'Start at two; subtract a failed review AFTER its pitch.'])
 down(a,mid,y+168,y+188)
 node(a,x,y+188,w,103,['Eligible ordinary calls; innings 1–9; one or two remaining.','58,503 batting opportunities; 129,786 defensive opportunities.','Exclude swings, automatic calls and missing geometry.'])
 down(a,mid,y+291,y+311)
 node(a,x,y+311,w,132,['Fit a ridge logistic availability model ONCE, separately by role.','e = modeled probability of one challenge remaining.','Overlap weight: 1 − e with one remaining; e with two.','Emphasize measured situations represented at both levels.'])
 yy=a.para(x,y+459,T['methods_covariates'],w,24,leading=29)
 yy=a.para(x,yy+13,T['methods_balance'],w,24,leading=29)
 assert yy<=y+630,yy-(y+630)
 by=y+648; lw=319;gap=28;rx=x+lw+gap;rw=w-lw-gap
 # Branching explicitly separates the original weighted population from the
 # additional empirical support restriction. Neither branch refits the model.
 a.line(mid,yy+8,mid,by-15,NAVY,1.7)
 a.line(x+lw/2,by-15,rx+rw/2,by-15,NAVY,1.7)
 down(a,x+lw/2,by-15,by);down(a,rx+rw/2,by-15,by)
 node(a,x,by,lw,161,['All eligible calls','No extra support','restriction; keep the','original overlap weights.'],True)
 node(a,rx,by,rw,161,['Supported groups only','Same inning, count, batter hand,','score band and signed location band.','≥5 pitches from ≥3 games at EACH','availability level (one and two).'],True)
 ey=by+185
 a.line(x+lw/2,by+161,x+lw/2,ey-12,NAVY,1.7)
 a.line(rx+rw/2,by+161,rx+rw/2,ey-12,NAVY,1.7)
 a.line(x+lw/2,ey-12,rx+rw/2,ey-12,NAVY,1.7);down(a,mid,ey-12,ey)
 node(a,x,ey,w,74,['Estimate request rate, review success and correction yield.','Renormalize ORIGINAL fitted weights in each population.'])
 down(a,mid,ey+74,ey+94)
 node(a,x,ey+94,w,74,['Sensitivity: vary support floors or combine grouping fields.','Keep the same weighting function; report every specified rule.'])
 end=ey+168
 end=a.para(x,end+22,T['methods_scope'],w,24,leading=29)
 a.endgroup();return end

def behavior(a,x,y,w,h):
 a.group('figure-adjusted-challenge-behavior')
 a.text(x,y,T['behavior_scope'],26,True,NAVY)
 a.text(x,y+38,T['behavior_denominator'],24)
 a.point(x+7,y+91,5,NAVY);a.text(x+25,y+78,'Batting',24)
 a.point(x+188,y+91,6,ORANGE,'diamond');a.text(x+208,y+78,'Defense',24)
 a.text(x+w,y+78,'Bars: marginal 95% CIs',23,align='right')
 specs=[('request','Review requests','Requests / 1,000 eligible calls',72,[0,20,40,60]),
 ('success','Success among requested reviews','Official overturns / 100 weighted requests',70,[0,20,40,60]),
 ('yield','Correction yield','Official overturns / 1,000 eligible calls',34,[0,10,20,30])]
 for i,(key,title,unit,hi,ticks) in enumerate(specs):
  yy=y+128+i*195
  a.text(x,yy,title,28,True,NAVY);a.text(x,yy+35,unit,23)
  px=x+69;py=yy+70;pw=w-108;ph=81
  fy=lambda v:py+ph*(1-v/hi)
  for v in ticks:
   a.line(px,fy(v),px+pw,fy(v),GRID,1);a.text(px-13,fy(v)-10,str(v),22,align='right')
  xx=[px+pw*.24,px+pw*.76]
  for j,label in enumerate(['Two remaining','One remaining']):a.text(xx[j],yy+164,label,24,align='center')
  for role,col,shape,dx in [('Batter',NAVY,'circle',-14),('Defense',ORANGE,'diamond',14)]:
   r=[outcome(role,key+'_two'),outcome(role,key+'_one')]
   a.line(xx[0]+dx,fy(r[0]['estimate']),xx[1]+dx,fy(r[1]['estimate']),col,2.5)
   for j,q in enumerate(r):
    xc=xx[j]+dx;yc=fy(q['estimate'])
    a.line(xc,fy(q['ci_low']),xc,fy(q['ci_high']),col,2.8)
    for v in [q['ci_low'],q['ci_high']]:a.line(xc-7,fy(v),xc+7,fy(v),col,2)
    a.point(xc,yc,4.5,col,shape)
    # Split labels across opposite sides of the marks to preserve legibility.
    off=-22 if role=='Batter' and key=='request' else -29 if role=='Batter' else 9
    if key=='success':off=12 if role=='Batter' else -31
    label=f"{q['estimate']:.1f}"+('%' if key=='success' else '')
    a.text(xc+(-15 if role=='Batter' else 15),yc+off,label,25,True,BLACK,align='right' if role=='Batter' else 'left')
 a.text(x+w/2,y+719,'Team challenges remaining BEFORE the pitch',24,align='center')
 a.endgroup()

def coordinated(a,x,y,w,h):
 a.group('figure-coverage-and-sensitivity')
 a.text(x,y,T['restriction_counts'],24)
 a.text(x,y+31,T['restriction_events'],24)
 # Shared rows combine three raw retention outcomes and a weighted estimate.
 for dx,label,col in [(0,'Called balls',NAVY),(235,'Requests',SECONDARY),(439,'Official overturns',ORANGE)]:
  a.point(x+dx+7,y+87,5,col);a.text(x+dx+23,y+75,label,23)
 a.text(x+w,y+75,'Defense; bars: 95% CIs',23,align='right')
 lp=327;rp=565;retx=x+lp;retw=181;ex=x+rp;ew=w-rp-13
 a.text(retx+retw/2,y+116,'Retained (%)',23,True,NAVY,align='center')
 a.text(ex+ew/2,y+116,'Adjusted yield difference',23,True,NAVY,align='center')
 top=y+155;step=29;bottom=top+12*step
 fr=lambda v:retx+retw*v/100
 fe=lambda v:ex+ew*(v+7.5)/8.5
 for v in [0,50,100]:
  a.line(fr(v),top-17,fr(v),bottom+18,GRID,1);a.text(fr(v),bottom+29,f'{v}',22,align='center')
 for v in [-6,-3,0]:
  a.line(fe(v),top-17,fe(v),bottom+18,GRID if v else BLACK,1.3)
  a.text(fe(v),bottom+29,str(v).replace('-','−'),22,align='center')
 for i,r in enumerate(ROWS):
  yy=top+i*step;key=r['rule'];bold=key in ['full','F5']
  a.text(x,yy-12,r['label'],24,bold,NAVY if bold else BLACK)
  for j,(k,col) in enumerate([('opportunity_pct',NAVY),('request_pct',SECONDARY),('correction_pct',ORANGE)]):
   a.point(fr(r[k]),yy+(j-1)*8,3.6,col)
  interval(a,fe,yy,r,ORANGE if key=='F5' else NAVY if key=='full' else SECONDARY,'diamond' if bold else 'circle')
 # Exact values and full interval endpoints are in the accompanying CSV/report.
 yy=bottom+68
 a.text(x,yy,T['restriction_direction'],23)
 a.text(x,yy+29,T['restriction_negative'],23)
 a.text(x,yy+58,T['restriction_change'],24,True,NAVY)
 a.text(x,yy+92,T['restriction_key'],22)
 a.text(x,yy+116,T['restriction_wide'],22)
 a.endgroup();return yy+140

def heat_color(v):
 t=max(0,min(1,v/100));lo=[250,250,247];hi=[135,160,182]
 return '#'+''.join(f'{round(a+(b-a)*t):02x}' for a,b in zip(lo,hi))

def heatmaps(a,x,y,w,h):
 a.group('figure-count-specific-retention')
 a.text(x,y,T['heat_caption'],25,True,NAVY)
 gap=29;pw=(w-gap)/2;lm=62;cw=(pw-lm)/3;rh=43;gy=y+123
 for j,(key,title,total) in enumerate([('opportunity_pct','Called balls',129786),('correction_pct','Official overturns',1799)]):
  xx=x+j*(pw+gap)
  a.text(xx+pw/2,y+39,f'{title} (n = {total:,})',24,True,align='center')
  a.text(xx+lm+(pw-lm)/2,y+75,'Strikes',21,align='center')
  a.text(xx,y+98,'Balls',21)
  for z in range(3):a.text(xx+lm+(z+.5)*cw,y+98,str(z),21,align='center')
  for b in range(4):
   a.text(xx+25,gy+b*rh+10,str(b),21,align='center')
   for z in range(3):
    r=next(q for q in D['counts'] if int(q['balls'])==b and int(q['strikes'])==z)
    xc=xx+lm+z*cw;yc=gy+b*rh
    a.rect(xc,yc,cw-4,rh-3,heat_color(r[key]),GRID,.5)
    a.text(xc+cw/2,yc+7,f"{r[key]:.1f}%",27,True,align='center')
 bx=x+244;by=gy+4*rh+17;bw=w-268
 a.text(x,by-2,'Same color scale',22)
 for i in range(100):a.rect(bx+i*bw/100,by,bw/100+.1,11,heat_color(i+.5))
 for v in [0,50,100]:a.text(bx+bw*v/100,by+17,f'{v}%',21,align='right' if v==100 else 'center')
 end=a.para(x,by+52,T['heat_composition'],w,24,leading=29)
 a.endgroup();return end

def case(a,x,y,w,h):
 a.group('figure-actual-excluded-challenge')
 a.text(x,y,T['case_title'],28,True,NAVY)
 a.text(x,y+42,T['case_context'],25)
 a.text(x,y+80,T['case_pitch'],24)
 a.text(x,y+118,T['case_ruling'],24)
 a.text(x,y+156,T['case_history'],24)
 y+=33
 # Physical pitch coordinates, with a batter-specific reconstructed zone.
 px=x+49;py=y+199;pw=293;ph=190
 fx=lambda v:px+pw*(v+1.5)/3
 fy=lambda v:py+ph*(4-v)/2.8
 a.text(x,y+164,'Height (feet above ground)',22)
 for v in [1.5,2.5,3.5]:
  a.line(px,fy(v),px+pw,fy(v),GRID,1);a.text(px-9,fy(v)-11,f'{v:.1f}',21,align='right')
 for v in [-1.5,0,1.5]:
  a.line(fx(v),py,fx(v),py+ph,GRID,1);a.text(fx(v),py+ph+12,f'{v:g}',21,align='center')
 a.rect(fx(-8.5/12),fy(CASE['sz_top_ft']),fx(8.5/12)-fx(-8.5/12),fy(CASE['sz_bot_ft'])-fy(CASE['sz_top_ft']),None,BLACK,2)
 xc=fx(CASE['plate_x_ft']);yc=fy(CASE['plate_z_ft']);xr=pw*(1.45/12)/3;yr=ph*(1.45/12)/2.8
 a.c.setStrokeColor(HexColor(ORANGE));a.c.setLineWidth(2.5);a.c.ellipse(xc-xr,a.h-yc-yr,xc+xr,a.h-yc+yr,fill=0,stroke=1)
 a.svg.append(f'<ellipse cx="{xc}" cy="{yc}" rx="{xr}" ry="{yr}" fill="none" stroke="{ORANGE}" stroke-width="2.5"/>')
 a.point(xc,yc,4,ORANGE,'diamond')
 a.text(x,y+433,'x: feet from plate center',22)
 a.text(x,y+465,'Reconstructed zone; ball radius ≈1.45 in.',20)
 tx=x+388;tw=w-388
 a.text(tx,y+165,'Comparison support: calls (games)',24,True,NAVY)
 a.text(tx+tw-151,y+209,'One left',23,align='right');a.text(tx+tw,y+209,'Two left',23,align='right')
 for i,(scope,title) in enumerate([('Strict','Strict group: excluded'),('Location combined','Location bands combined')]):
  yy=y+239+i*90
  a.text(tx,yy,title,24,True)
  for bank,xx in [(1,tx+tw-151),(2,tx+tw)]:
   r=SUP[(SUP.case_role=='Excluded')&(SUP.scope==scope)&(SUP.bank==bank)].iloc[0]
   a.text(xx,yy+38,f'{int(r.opportunities)} ({int(r.games)})',29,True,ORANGE if i==0 else NAVY,align='right')
 a.text(tx,y+421,'Actual center: x = +0.809 ft; z = 3.258 ft',22)
 a.text(tx,y+453,'Proxy signed margin = +0.035 inches',22)
 yy=a.para(x,y+488,T['case_group'],w,24,leading=29)
 yy=a.para(x,yy+11,T['case_pool'],w,24,leading=29)
 a.endgroup();return yy

def poster():
 a=Art(OUT/'am3125_instructor_revision',2880,2160)
 lx,cx,rx=64,1000,1976;lw,cw,rw=880,920,840
 a.group('header')
 a.text(lx,36,'The Last Challenge',100,True,NAVY)
 a.text(2816,78,'Aryan Moore | Princeton University | STC 220',26,align='right')
 a.text(lx,169,T['subtitle'],40)
 a.text(lx,239,T['header_scope'],27)
 a.endgroup()
 a.group('section-1-research-questions')
 head(a,lx,320,1,'Two research questions',lw)
 yy=398
 for key in ['baseball_question','methods_question','baseball_relevance','mechanics']:
  yy=a.para(lx,yy,T[key],lw,26,leading=32)+17
 assert yy<=863,yy
 a.endgroup()
 a.group('section-2-methods')
 head(a,lx,884,2,'Data and methods',lw)
 end=methods(a,lx,957,lw,1090)
 assert end<=2043,end
 a.endgroup()
 a.group('section-3-population-behavior')
 head(a,cx,320,3,'Challenge behavior before restriction',cw)
 behavior(a,cx,399,cw,741)
 for i,key in enumerate(['identity_intro','worked_two','worked_one']):
  a.text(cx,1145+i*33,T[key],24)
 a.endgroup()
 a.group('section-4-coverage-and-estimates')
 head(a,cx,1260,4,'Coverage and estimate sensitivity',cw)
 end=coordinated(a,cx,1331,cw,712)
 assert end<=2044,end
 a.endgroup()
 a.group('section-5-baseball-case-and-counts')
 head(a,rx,320,5,'Which successes remain?',rw)
 end=case(a,rx,399,rw,630)
 assert end<=1070,end
 end=heatmaps(a,rx,1074,rw,424)
 assert end<=1498,end
 a.endgroup()
 a.group('section-6-conclusions')
 head(a,rx,1530,6,'Conclusions',rw)
 yy=1603
 for key in ['conclusion_behavior','conclusion_contribution','conclusion_targets','conclusion_use']:
  yy=a.para(rx,yy,T[key],rw,24,leading=29)+8
 assert yy<=2045,yy
 a.endgroup()
 a.group('inference-and-references')
 a.para(64,2076,T['inference_note'],2752,18,leading=21)
 a.para(64,2121,T['sources_note'],2752,18,leading=21)
 a.endgroup();a.save()
 (R/'layout.json').write_text(json.dumps(dict(text=a.text_records,sections=6,reading_order='Down left, down center, down right',columns=[[64,944],[1000,1920],[1976,2816]],author_approved_wording=False),indent=2)+'\n')
 (OUT/'poster_content.txt').write_text('\n'.join(t['text'] for t in a.text_records)+'\n')
 d=pymupdf.open(OUT/'am3125_instructor_revision.pdf')
 d[0].get_pixmap(dpi=300).save(OUT/'am3125_instructor_revision_preview.png')
 d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
 for name,rect in [('left',(42,302,961,2050)),('center',(982,302,1939,2050)),('right',(1958,302,2834,2050))]:
  d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=pymupdf.Rect(rect)).save(B/(name+'.png'))
 print('Built six-section 40 x 30 inch PDF, editable SVG and 300-dpi preview.')

def main():
 pd.DataFrame(ROWS).to_csv(R/'plotted_coverage_and_estimates.csv',index=False)
 pd.DataFrame(D['baseline']).to_csv(R/'plotted_adjusted_behavior.csv',index=False)
 for name,w,h,fn in [('01_methods_flowchart',932,1140,methods),('02_adjusted_behavior',972,795,behavior),('03_coverage_sensitivity',972,776,coordinated),('04_actual_case',892,690,case),('05_count_retention',892,447,heatmaps)]:
  a=Art(F/name,w,h);fn(a,26,26,w-52,h-52);a.save()
  d=pymupdf.open(F/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(1.1,1.1)).save(F/(name+'.png'))
 poster()

if __name__=='__main__':main()
