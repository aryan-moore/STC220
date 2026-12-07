"""Conference poster: six evidence panels, editable SVG and embedded-font PDF."""
from common import OUT
from drawing import *
import json, pandas as pd, numpy as np
import pymupdf
D=json.loads((OUT/'results/poster_data.json').read_text())
F=OUT/'figures';B=OUT/'build'
def sign(v,n=2):return f'{v:+.{n}f}'.replace('-','−')
def ci(r):return f"[{sign(r['ci_low'])}, {sign(r['ci_high'])}]"
def out(role,key):return next(r for r in D['baseline'] if r['role']==role and r['outcome']==key)
def bridge(method,key='yield_difference'):return next(r for r in D['bridge'] if r['method']==method and r['outcome']==key)
def label(a,x,y,text,w,size=33):
 a.text(x,y,text,size,True,NAVY);a.line(x,y+49,x+w,y+49,NAVY,1.7)

def baseline(a,x,y,w,h):
 a.group('figure-1-frequency-success-corrections')
 a.text(x,y,'Fewer reviews outweigh higher success',31,True,NAVY)
 a.text(x,y+42,'Adjusted defensive rates: two challenges → one',25,color=SLATE)
 for i,(key,title,suffix) in enumerate([('request','Reviews / 1,000 called balls',''),('success','Overturns / 100 reviews','%'),('yield','Corrections / 1,000 called balls','')]):
  yy=y+97+i*130;r2=out('Defense',key+'_two');r1=out('Defense',key+'_one');rd=out('Defense',key+'_difference')
  a.text(x,yy,title,25,True)
  a.text(x+405,yy+34,f"{r2['estimate']:.1f}{suffix}",47,True,NAVY,align='right')
  a.arrow(x+425,yy+58,x+485,yy+58,SLATE,1.8)
  a.text(x+w,yy+34,f"{r1['estimate']:.1f}{suffix}",47,True,RED,align='right')
  pp=' pp' if key=='success' else ''
  a.text(x,yy+91,f"Difference {sign(rd['estimate'])}{pp} {ci(rd)}",24,color=SLATE)
 a.para(x,y+500,'Same pitch weights: correction rate = review rate × success fraction. Example: 18.55 × 0.5882 = 10.91 per 1,000.',w,25,bold=True)
 a.para(x,y+590,'These describe a weighted population of pitches. They do not show that having one left causes better decisions.',w,24,color=SLATE)
 a.text(x,y+647,'Brackets: 95% CIs; pp = percentage points.',21,color=SLATE)
 a.text(x,y+680,'Batting: same accounting, less certain success',25,True,NAVY)
 a.text(x,y+718,'Two → one; difference with 95% interval',23,color=SLATE)
 for i,(key,title,suffix) in enumerate([('request','Reviews / 1,000',''),('success','Success / 100 reviews','%'),('yield','Corrections / 1,000','')]):
  yy=y+757+i*57;r2=out('Batter',key+'_two');r1=out('Batter',key+'_one');rd=out('Batter',key+'_difference')
  a.text(x,yy,title,23)
  a.text(x+w,yy,f"{r2['estimate']:.1f}{suffix} → {r1['estimate']:.1f}{suffix}",27,True,NAVY,align='right')
  pp=' pp' if key=='success' else ''
  a.text(x,yy+30,f"{sign(rd['estimate'])}{pp} {ci(rd)}",23,color=SLATE)
 a.endgroup()

def retention(a,x,y,w,h):
 a.group('figure-2-central-retention')
 a.text(x,y,'The pitch sample survives. The corrections vanish.',31,True,NAVY)
 a.text(x,y+44,'Defense: what the original strict comparison keeps',26,color=SLATE)
 py=y+256;ph=108
 for t in [0,50,100]:
  yy=py+ph*(1-t/100);a.line(x+48,yy,x+w,yy,GRID,1);a.text(x+34,yy-10,f'{t}%',21,color=SLATE,align='right')
 for i,(pct,heads,n,den,c) in enumerate([(88.536514,['Called-ball','opportunities'],114908,129786,NAVY),(25.684821,['Review','requests'],797,3103,SLATE),(11.006115,['Successful','reviews'],198,1799,RED)]):
  cx=x+(i+.5)*w/3;a.text(cx,y+98,f'{pct:.1f}%',78,True,c,align='center')
  for j,line in enumerate(heads):a.text(cx,y+190+j*31,line,27,True,c,align='center')
  bh=ph*pct/100;a.rect(cx-86,py+ph-bh,172,bh,c)
  a.text(cx,y+376,f'{n:,} / {den:,}',24,color=SLATE,align='center')
 a.endgroup()

def mechanism(a,x,y,w,h):
 a.group('figure-3-why-corrections-disappear')
 a.text(x,y,'Why? Fine geometry bands split rare calls.',31,True,NAVY)
 a.para(x,y+45,'Only 4.4% of called balls favor an overturn in our zone reconstruction. Just 40 of their 1,416 populated comparison cells pass the rule.',w,25)
 a.text(x,y+130,'Successful reviews retained when ONE partition is pooled',24,True)
 names=[('reference','Original strict rule'),('omit_inning','Pool innings'),('omit_count','Pool counts'),('omit_geometry','Pool geometry bands')]
 bx=x+336;bw=w-423
 for i,(key,title) in enumerate(names):
  r=next(v for v in D['relaxations'] if v['rule']==key);yy=y+180+i*49;col=RED if i==0 else NAVY
  a.text(x,yy+4,title,25,i==0,col);a.rect(bx,yy+5,bw*r['correction_pct']/100,26,col)
  a.text(x+w,yy+1,f"{r['correction_pct']:.1f}%",29,True,col,align='right')
 a.para(x,y+390,'Pooling geometry retains 1,764/1,799 corrections. The original weighting model still adjusts for pitch location. This is a check of grouping, not a preferred replacement estimate.',w,24,color=SLATE)
 a.endgroup()

def heat(p):
 t=max(0,min(1,p/100));start=[247,248,246];end=[20,38,61]
 return '#'+''.join(f'{round(v+(q-v)*t):02x}' for v,q in zip(start,end))
def counts(a,x,y,w,h):
 a.group('figure-4-opportunity-vs-correction-counts')
 a.text(x,y,'Later counts keep pitches, but lose overturns.',30,True,NAVY)
 a.text(x,y+43,'In each count: % retained; successful reviews kept / original',24,color=SLATE)
 gx=x+117;cw=(w-117)/3;ch=107;gy=y+128
 for z in range(3):a.text(gx+(z+.5)*cw,y+91,f'{z} strike'+('' if z==1 else 's'),24,True,align='center')
 for b in range(4):
  a.text(x,gy+b*ch+36,f'{b} ball'+('' if b==1 else 's'),25,True)
  for z in range(3):
   r=next(v for v in D['counts'] if v['balls']==b and v['strikes']==z);xx=gx+z*cw;yy=gy+b*ch
   a.rect(xx,yy,cw-5,ch-5,'#F0F2F0',GRID,.6)
   a.text(xx+13,yy+10,f"Pitches {r['opportunity_pct']:.1f}%",25,True,NAVY)
   a.text(xx+13,yy+44,f"Successes {r['correction_pct']:.1f}%",25,True,RED)
   a.text(xx+13,yy+77,f"{r['retained_corrections']:,} / {r['corrections']:,} corrections",22,color=SLATE)
 a.para(x,y+581,'Nine counts retain no overturn-favoring called balls—and therefore no corrections. At 0–0, 181/482 corrections survive; at all other counts combined, 17/1,317 survive.',w,25,bold=True)
 a.para(x,y+696,'91.4% of retained corrections occur at 0–0. This is a consequence of the selected sample, not evidence that first-pitch reviews work better.',w,24,color=SLATE)
 a.endgroup()

def change(a,x,y,w,h):
 a.group('figure-5-fixed-fit-before-after')
 a.text(x,y,'5.41 fewer becomes 0.44 fewer.',32,True,NAVY)
 a.para(x,y+47,'Successful defensive reviews per 1,000 called-ball opportunities: one challenge minus two.',w,25)
 fx=forest_axes(a,x+262,y+153,w-300,172,-8,1,[-8,-6,-4,-2,0],'',22)
 for j,(key,title,col) in enumerate([('full_overlap','Before restriction',NAVY),('full_fit_matched_target','Strict comparison',RED)]):
  r=bridge(key);yy=y+183+j*107;a.text(x,yy-15,title,25,True,col);interval(a,fx,yy,r,col,'diamond' if j else 'circle')
  a.text(x,yy+27,f"{sign(r['estimate'])} {ci(r)}",23,color=col)
 a.text(x,y+401,'91.9% smaller absolute point gap',33,True,RED)
 a.para(x,y+453,'We changed the pitches studied, keeping the original fitted weighting function fixed.',w,26,bold=True)
 a.text(x,y+536,'Paired shift +4.97 [3.66, 6.28]',26,True,NAVY)
 a.para(x,y+578,'Corrections also become much rarer: adjusted two-challenge rates fall from 16.32 to 2.16 per 1,000. A smaller absolute gap is not proof of less bias.',w,24,color=SLATE)
 a.para(x,y+696,'The restricted interval includes zero. It does not establish zero association. Refitted weights: −0.63 [−1.18, −0.08]; cell weights: −0.69 [−1.24, −0.13].',w,23,color=SLATE)
 a.endgroup()

def sensitivity(a,x,y,w,h):
 a.group('figure-6-retention-versus-association')
 a.text(x,y,'More corrections retained, larger gaps.',30,True,NAVY)
 a.text(x,y+42,'All nine existing rules; same fitted function, 95% intervals',24,color=SLATE)
 px=x+92;py=y+113;pw=w-138;ph=350
 fx=lambda v:px+v/105*pw;fy=lambda v:py+(1-v)/9*ph
 for v in [0,25,50,75,100]:a.line(fx(v),py,fx(v),py+ph,GRID,1);a.text(fx(v),py+ph+13,str(v),23,color=SLATE,align='center')
 for v in [-8,-6,-4,-2,0]:a.line(px,fy(v),px+pw,fy(v),GRID if v else SLATE,1);a.text(px-15,fy(v)-10,str(v).replace('-','−'),23,color=SLATE,align='right')
 rows=D['sensitivity'];full=bridge('full_overlap')
 # IDs label all rules and are decoded immediately below the graph.
 offsets={'F5':(15,7),'F3':(-23,25),'F10':(12,-28),'M3':(-32,30),'M5':(-15,-52),'M10':(0,-40),'I5':(55,-55),'S5':(14,-38),'IM5':(15,-3)}
 for i,r in enumerate(rows):
  xx=fx(100*r['correction_retention']);yy=fy(r['contrast']);col=RED if r['rule']=='F5' else NAVY
  a.line(xx,fy(r['ci_low']),xx,fy(r['ci_high']),col,2)
  for yy2 in [fy(r['ci_low']),fy(r['ci_high'])]:a.line(xx-5,yy2,xx+5,yy2,col,1.5)
  a.point(xx,yy,7,col,'diamond' if r['rule']=='F5' else 'circle')
  dx,dy=offsets[r['rule']]
  if r['rule'] in ['I5','M5']:a.line(xx+7,yy-7,xx+dx-4,yy+dy+18,SLATE,1)
  a.text(xx+dx,yy+dy,str(i+1),23,True,col)
 xx=fx(100);yy=fy(full['estimate']);a.line(xx,fy(full['ci_low']),xx,fy(full['ci_high']),SLATE,2.4);a.point(xx,yy,8,SLATE,open=True)
 a.text(xx-14,yy-41,'Before',24,True,SLATE,align='right')
 a.text(px+pw/2,py+ph+51,'Successful defensive reviews retained (%)',24,color=SLATE,align='center')
 a.text(x,y+551,'Y: one minus two corrections / 1,000 opportunities',23,color=SLATE)
 a.text(x,y+591,'1 Reference (red)  ·  2 Min 3  ·  3 Min 10',22)
 a.text(x,y+623,'4–6 Wider bands: min 3, 5, 10  ·  7 Inning groups',22)
 a.text(x,y+655,'8 Pool score  ·  9 Wider bands + inning groups',22)
 a.para(x,y+699,'All require ≥3 games per group. Min = opportunities per group; wider bands merge half-inch intervals. Rules reuse the same data. This relationship is not causal.',w,22,color=SLATE)
 a.endgroup()

def compose():
 # All six full-size exhibits are exported independently; poster uses scaled
 # versions of central count/mechanism figures only after measured typography.
 for name,w,h,fun in [('01_frequency_success',790,1090,baseline),('02_retention',1124,505,retention),('03_mechanism',1124,520,mechanism),('04_counts',1124,830,counts),('05_before_after',898,850,change),('06_retention_association',898,850,sensitivity)]:
  a=Art(F/name,w,h);fun(a,26,26,w-52,h-52);a.save();doc=pymupdf.open(F/(name+'.pdf'));doc[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(F/(name+'.png'))
 # Poster drawing is implemented separately below to retain real vector text.
 return final_poster()

def final_poster():
 a=Art(OUT/'poster_abs_final_review',2880,2160)
 lx,cx,rx=64,850,1970;lw,cw,rw=738,1072,846
 a.group('header')
 a.text(lx,37,'The Last Challenge',79,True,NAVY)
 a.text(2816,63,'Aryan Moore  |  Princeton University  |  STC 220',27,color=SLATE,align='right')
 a.text(lx,142,'Do teams save their last ABS challenge? Which pitches we compare changes the answer.',34)
 a.text(lx,215,'A strict comparison kept 88.5% of eligible called balls—but only 11.0% of successful reviews.',39,True,RED)
 a.line(lx,292,2816,292,NAVY,2);a.endgroup()
 a.group('left-read-down')
 label(a,lx,329,'1  The baseball question',lw)
 a.para(lx,406,'The Automated Ball-Strike System (ABS) reviews called pitches using tracking. Each team starts with two challenges, shared across batting and defense.',lw,26)
 a.text(lx,535,'Overturned → keep it. Upheld → lose one.',28,True,NAVY)
 a.para(lx,589,'Would a catcher be more reluctant to review a borderline ball with only one challenge left? That is our hypothesis, not a causal finding.',lw,26,bold=True)
 baseline(a,lx,744,lw,1050)
 a.para(lx,1701,'One observation = one tracked called pitch. Defense uses eligible called balls; batting uses called strikes. Success means an official overturn, not every umpire error.',lw,23)
 a.para(lx,1817,'2026 regulation: 1,339 explored games; 188,289 opportunities (129,786 defense; 58,503 batting).',lw,23,bold=True)
 a.para(lx,1884,'Overlap weights downweight pitches rarely seen at the other challenge level. A ridge model uses context, location, pitch type/speed, workload and player/team identities [3].',lw,22,color=SLATE)
 a.text(lx,1987,'Max measured imbalance: 0.664 → 0.016 (defense).',22,color=SLATE)
 a.text(lx,702,'Conservation is known [1,2]; we audit the comparison.',23,color=SLATE)
 a.endgroup()
 a.group('center-read-down-main-finding')
 label(a,cx,329,'2  What does “similar” remove?',cw)
 a.para(cx,406,'An early 0–0 pitch with two challenges is not the same situation as a late 3–2 pitch with one. Comparing them can mix availability with game context.',cw,26)
 a.para(cx,510,'We form groups by inning, count, stance, score band and zone-distance band. Keep a group only with ≥5 pitches from ≥3 games at BOTH challenge levels.',cw,25,bold=True)
 retention(a,cx,637,cw,450)
 # Compact explanatory mechanism, placed ahead of count evidence.
 a.group('figure-3-why-corrections-disappear')
 a.text(cx,1070,'Why? Fine groups split rare overturn-favoring calls.',30,True,NAVY)
 a.para(cx,1113,'Only 4.4% of called balls favor an overturn in the zone reconstruction. Just 40 of their 1,416 populated groups survive.',cw,25)
 a.text(cx,1193,'Successful reviews retained after pooling ONE dimension:',24,True)
 for i,(key,title) in enumerate([('reference','Original rule'),('omit_inning','Pool innings'),('omit_count','Pool counts'),('omit_geometry','Pool geometry')]):
  r=next(v for v in D['relaxations'] if v['rule']==key);yy=1244+i*43;col=RED if i==0 else NAVY
  a.text(cx,yy,title,25,i==0,col);a.rect(cx+278,yy+3,(cw-385)*r['correction_pct']/100,24,col);a.text(cx+cw,yy-2,f"{r['correction_pct']:.1f}%",29,True,col,align='right')
 a.para(cx,1429,'Pooling geometry keeps 1,764/1,799 corrections; the weighting model still adjusts for location. The striking loss depends on how finely we group pitches.',cw,24,color=SLATE)
 a.endgroup()
 a.group('figure-4-opportunity-vs-correction-counts')
 a.text(cx,1532,'Later counts keep pitches, but lose corrections.',30,True,NAVY)
 a.text(cx,1574,'% kept: pitches / successful reviews (kept / original corrections)',24,color=SLATE)
 gx=cx+118;cellw=(cw-118)/3;ch=69;gy=1656
 for z in range(3):a.text(gx+(z+.5)*cellw,1618,f'{z} strike'+('' if z==1 else 's'),23,True,align='center')
 for b in range(4):
  a.text(cx,gy+b*ch+17,f'{b} ball'+('' if b==1 else 's'),24,True)
  for z in range(3):
   r=next(v for v in D['counts'] if v['balls']==b and v['strikes']==z);xx=gx+z*cellw;yy=gy+b*ch
   a.rect(xx,yy,cellw-5,ch-5,heat(r['correction_pct']*2.5),GRID,.7)
   fg='#FFFFFF' if r['correction_pct']>20 else NAVY
   a.text(xx+cellw/2,yy+7,f"{r['opportunity_pct']:.1f}% / {r['correction_pct']:.1f}%",26,True,fg,align='center')
   a.text(xx+cellw/2,yy+39,f"{r['retained_corrections']} / {r['corrections']} corrections",22,color=fg,align='center')
 a.text(cx,1928,'Shading: successful reviews retained (0–40%).',19,color=SLATE)
 a.para(cx,1961,'Nine counts keep no overturn-favoring pitches. 91.4% of retained corrections are at 0–0; this does not show first-pitch reviews work better.',cw,23,bold=True)
 a.endgroup()
 a.endgroup()
 a.group('right-read-down')
 label(a,rx,329,'3  A different population, a different gap',rw,31)
 change(a,rx,406,rw,810)
 sensitivity(a,rx,1225,rw,780)
 a.endgroup()
 a.group('conclusion-methods-and-references')
 a.line(64,2032,2816,2032,NAVY,1.5)
 a.text(64,2047,'High pitch coverage can hide poor correction coverage. Audit both before interpreting challenge scarcity.',29,True,NAVY)
 a.text(64,2088,'Exploratory associations: prior failures determine availability. 483 validation games excluded. Eligibility/zone are proxies. 95% working CIs: fitted-weight variation, maximum game/player/team cluster candidates, t(29); support/preprocessing fixed.',18,color=SLATE)
 a.text(64,2118,'[1] Lee et al. (2026), §6.3.3, arXiv:2609.25525.  [2] Pipping-Gamón et al. (2026), §5.2, arXiv:2610.39452.  [3] Li et al. (2018), JASA, doi:10.1080/01621459.2016.1260466.  [4] MLB, ABS Metrics Documentation (Baseball Savant).',17,color=SLATE)
 a.endgroup();a.save()
 dump={'dimensions_inches':[40,30],'text':a.text_records,'body_words':len(a.body),'main_numerical_figures':6,'reading_order':'down left, down center, down right'}
 (OUT/'results/layout.json').write_text(json.dumps(dump,indent=2)+'\n');(OUT/'poster_content.txt').write_text('\n'.join(z['text'] for z in a.text_records)+'\n')
 d=pymupdf.open(OUT/'poster_abs_final_review.pdf');d[0].get_pixmap(matrix=pymupdf.Matrix(200/72,200/72)).save(OUT/'poster_abs_final_review_preview.png');d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
 for name,rect in [('left',pymupdf.Rect(44,315,820,2070)),('center',pymupdf.Rect(832,315,1945,2070)),('right',pymupdf.Rect(1950,315,2836,2070))]:d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
 print('Built six main figures, revised poster and source. Run verify.py and inspect renders.')
if __name__=='__main__':compose()
