"""Refine the audited three-column poster without fitting or changing research.

All figures are redrawn as vectors; SVG uses editable text and grouped marks.
"""
from pathlib import Path
import json,math
import pymupdf
from drawing import *

OUT=Path(__file__).resolve().parents[1];R=OUT/'results';F=OUT/'figures';B=OUT/'build'
D=json.loads((R/'chart_data.json').read_text())
def sg(v,n=2):return f'{v:+.{n}f}'.replace('-','−')
def bracket(r):return f"[{sg(r['ci_low'])}, {sg(r['ci_high'])}]"
def outcome(role,key):return next(r for r in D['baseline'] if r['role']==role and r['outcome']==key)
def bridge(method,key='yield_difference'):return next(r for r in D['bridge'] if r['method']==method and r['outcome']==key)
def section(a,x,y,w,t):
 a.text(x,y,t,35,True,NAVY);a.line(x,y+51,x+w,y+51,NAVY,1.6)

def behavior(a,x,y,w,h):
 a.group('figure-1-three-behavior-graphs')
 # One role encoding for all three graphs; words and values remain black.
 a.point(x+9,y+12,7,NAVY);a.text(x+28,y,'Batting',24)
 a.point(x+171,y+12,7,ORANGE,'diamond');a.text(x+191,y,'Defense',24)
 a.text(x+w,y,'Adjusted; 95% CIs',24,align='right')
 a.text(x,y+43,'Changes below each graph are one minus two.',23)
 specs=[('request','Challenge requests','Per 1,000 opportunities',72,[0,20,40,60]),('success','Challenge success','Official overturns per 100 requests',70,[0,20,40,60]),('yield','Successful challenges','Per 1,000 opportunities',34,[0,10,20,30])]
 for i,(key,title,unit,hi,ticks) in enumerate(specs):
  yy=y+92+i*296;a.text(x,yy,title,29,True,NAVY);a.text(x,yy+37,unit,23)
  px=x+76;py=yy+77;pw=w-114;ph=111
  fy=lambda v:py+ph*(1-v/hi)
  for tick in ticks:
   a.line(px,fy(tick),px+pw,fy(tick),GRID,1)
   a.text(px-15,fy(tick)-10,str(tick),22,align='right')
  xx=[px+pw*.25,px+pw*.75]
  for j,lab in enumerate(['Two left','One left']):a.text(xx[j],yy+203,lab,24,align='center')
  for role,col,shape,dodge,align in [('Batter',NAVY,'circle',-17,'right'),('Defense',ORANGE,'diamond',17,'left')]:
   vals=[outcome(role,key+'_two'),outcome(role,key+'_one')]
   a.line(xx[0]+dodge,fy(vals[0]['estimate']),xx[1]+dodge,fy(vals[1]['estimate']),col,2.8)
   for j,r in enumerate(vals):
    xc=xx[j]+dodge;yl=fy(r['ci_low']);yh=fy(r['ci_high']);yc=fy(r['estimate'])
    a.line(xc,yl,xc,yh,col,3)
    for ycap in [yl,yh]:a.line(xc-9,ycap,xc+9,ycap,col,2.5)
    a.point(xc,yc,5,col,shape)
    lab=f"{r['estimate']:.1f}"+('%' if key=='success' else '')
    label_y=yc+(12 if key=='success' and role=='Batter' and j==1 else -32 if role=='Batter' else 10)
    a.text(xc+(-14 if align=='right' else 14),label_y,lab,24,True,BLACK,align=align)
  for j,role in enumerate(['Batter','Defense']):
   r=outcome(role,key+'_difference');name='Batting' if role=='Batter' else 'Defense';pp=' percentage points' if key=='success' else ''
   a.text(x,yy+242+j*27,f"{name}: {sg(r['estimate'])}{pp} {bracket(r)}",22)
 a.endgroup()

def retention(a,x,y,w,h):
 a.group('figure-2-prominent-event-retention')
 a.text(x,y,'Most pitches remain; most successes do not.',32,True,NAVY)
 py=y+254;ph=180
 for t in [0,50,100]:
  yy=py+ph*(1-t/100);a.line(x+78,yy,x+w,yy,GRID,1);a.text(x+62,yy-11,f'{t}%',23,align='right')
 values=[(114908,129786,['Eligible','called balls'],NAVY),(797,3103,['Challenges','requested'],ORANGE),(198,1799,['Successful','challenges'],RED)]
 for i,(kept,total,labs,col) in enumerate(values):
  pct=100*kept/total;cx=x+(i+.5)*w/3
  a.text(cx,y+70,f'{pct:.1f}%',88,True,col,align='center')
  for j,t in enumerate(labs):a.text(cx,y+172+j*33,t,29,True,BLACK,align='center')
  bh=ph*pct/100;a.rect(cx-98,py+ph-bh,196,bh,col)
  a.text(cx,y+454,f'{kept:,} / {total:,}',25,align='center')
 a.endgroup()

def mechanism(a,x,y,w,h):
 a.group('figure-3-individual-rule-relaxations')
 a.text(x,y,'Combining pitch-location groups restores successes.',31,True,NAVY)
 a.para(x,y+44,'Only 4.4% of called balls have estimated locations that favor an overturn. Few of these rare pitches meet the strict group requirements.',w,26)
 a.text(x,y+125,'Successful challenges retained; relax ONE rule at a time',25,True)
 specs=[('reference','Strict comparison'),('omit_inning','Allow different innings'),('omit_count','Allow different ball-strike counts'),('omit_geometry','Allow different pitch-location bands')]
 bx=x+460;bw=w-560
 for i,(key,name) in enumerate(specs):
  r=next(z for z in D['relaxations'] if z['rule']==key);yy=y+176+i*54;col=RED if i==0 else NAVY
  a.text(x,yy+3,name,24,i==0)
  a.rect(bx,yy+3,bw*r['correction_pct']/100,32,col)
  a.text(x+w,yy,f"{r['correction_pct']:.1f}%",31,True,col,align='right')
 a.para(x,y+392,'The fitted weighting model still adjusts for pitch location. Combining location groups retains 1,764 of 1,799 successful challenges.',w,25)
 a.endgroup()

def heat(p):
 # Same scientific color scale in both panels; black cell labels throughout.
 t=max(0,min(1,p/100));start=[250,250,247];end=[135,160,182]
 return '#'+''.join(f'{round(v+(q-v)*t):02x}' for v,q in zip(start,end))

def counts(a,x,y,w,h):
 a.group('figure-4-paired-count-heatmaps')
 a.text(x,y,'The strict comparison concentrates successes at 0–0.',31,True,NAVY)
 gap=36;panelw=(w-gap)/2;left=80;cw=(panelw-left)/3;rh=50;gy=y+166
 for j,(key,title,total) in enumerate([('opportunity_pct','Eligible called balls retained',129786),('correction_pct','Successful challenges retained',1799)]):
  xx=x+j*(panelw+gap)
  a.text(xx+panelw/2,y+50,title,26,True,align='center')
  a.text(xx+panelw/2,y+88,f'n = {total:,} before restriction',23,align='center')
  for z in range(3):a.text(xx+left+(z+.5)*cw,y+127,f'{z} strike'+('' if z==1 else 's'),22,align='center')
  for b in range(4):
   a.text(xx,gy+b*rh+12,f'{b} ball'+('' if b==1 else 's'),22)
   for z in range(3):
    r=next(t for t in D['counts'] if int(t['balls'])==b and int(t['strikes'])==z);xc=xx+left+z*cw;yc=gy+b*rh;pct=r[key]
    a.rect(xc,yc,cw-4,rh-4,heat(pct),GRID,.5)
    a.text(xc+cw/2,yc+9,f'{pct:.1f}%',28,True,BLACK,align='center')
 # Shared 0–100% legend, rather than two different truncated scales.
 bx=x+335;by=y+380;bw=430
 a.text(x,by-2,'Same % scale for both panels',22)
 for i in range(100):a.rect(bx+i*bw/100,by,bw/100+.1,12,heat(i+.5))
 for p in [0,50,100]:a.text(bx+bw*p/100,by+20,f'{p}%',20,align='center')
 a.text(x,y+437,'0–0 share of successes: 26.8% before → 91.4% after (181/198).',25,True)
 a.endgroup()

def change(a,x,y,w,h):
 a.group('figure-5-estimated-association-before-after')
 a.text(x,y,'5.41 fewer becomes 0.44 fewer.',33,True,NAVY)
 a.para(x,y+48,'Successful defensive challenges per 1,000 eligible called balls: one challenge remaining minus two.',w,26)
 fx=forest_axes(a,x+260,y+157,w-300,166,-8,1,[-8,-6,-4,-2,0],'',23)
 for j,(key,name,col) in enumerate([('full_overlap','Before restriction',NAVY),('full_fit_matched_target','Strict comparison',RED)]):
  r=bridge(key);yy=y+185+j*107
  a.text(x,yy-14,name,26,True)
  a.text(x,yy+27,f"{sg(r['estimate'])} {bracket(r)}",24)
  interval(a,fx,yy,r,col,'diamond' if j else 'circle')
 a.text(x,y+389,'91.9% smaller estimated difference',34,True,RED)
 a.para(x,y+442,'Different pitches; the same fitted weighting function.',w,27,bold=True)
 a.text(x,y+520,'Change: +4.97 [3.66, 6.28]',27,True)
 a.para(x,y+566,'Corrections also become rarer: with two challenges, 16.32 → 2.16 per 1,000. A smaller difference does not establish less bias or a zero association.',w,25)
 a.text(x,y+688,'Refitted: −0.63 [−1.18, −0.08]',24)
 a.text(x,y+721,'Cell weights: −0.69 [−1.24, −0.13]',24)
 a.endgroup()

def scatter(a,x,y,w,h):
 a.group('figure-6-retention-and-estimate-with-pooling')
 a.text(x,y,'Across rules, more successes accompany larger gaps.',29,True,NAVY)
 a.text(x,y+43,'Defense: nine original rules + three individual relaxations; 95% CIs',24)
 a.text(x,y+83,'Difference / 1,000 opportunities (one minus two)',23)
 px=x+82;py=y+132;pw=w-126;ph=300
 fx=lambda v:px+pw*v/105;fy=lambda v:py+ph*(1-v)/9
 for p in [0,25,50,75,100]:a.line(fx(p),py,fx(p),py+ph,GRID,1);a.text(fx(p),py+ph+14,str(p),23,align='center')
 for v in [-8,-6,-4,-2,0]:a.line(px,fy(v),px+pw,fy(v),GRID if v else BLACK,1);a.text(px-14,fy(v)-11,str(v).replace('-','−'),23,align='right')
 offsets={'1':(14,8),'2':(-29,25),'3':(12,-30),'4':(-31,28),'5':(-16,-54),'6':(0,-42),'7':(58,-56),'8':(18,-38),'9':(15,-3),'A':(-35,-57),'B':(-29,41),'C':(-49,-56)}
 for r in D['scatter']:
  xc=fx(r['retention_pct']);yc=fy(r['estimate']);key=r['label'];col=RED if key=='1' else ORANGE if key in 'ABC' else NAVY
  a.line(xc,fy(r['ci_low']),xc,fy(r['ci_high']),col,2.4)
  for yy in [fy(r['ci_low']),fy(r['ci_high'])]:a.line(xc-5,yy,xc+5,yy,col,2)
  a.point(xc,yc,8,col,'diamond' if key=='1' or key in 'ABC' else 'circle')
  dx,dy=offsets[key]
  if key in ['5','7','A','B','C']:a.line(xc+(-6 if dx<0 else 6),yc+(-6 if dy<0 else 6),xc+dx+8,yc+dy+18,BLACK,1)
  a.text(xc+dx,yc+dy,key,24,True)
 full=bridge('full_overlap');xx=fx(100);yy=fy(full['estimate']);a.line(xx,fy(full['ci_low']),xx,fy(full['ci_high']),BLACK,2.4);a.point(xx,yy,8,BLACK,open=True)
 a.text(xx-5,yy+51,'Before',25,True,align='right')
 a.text(px+pw/2,y+488,'Successful challenges retained (%)',25,align='center')
 lines=['1 Strict comparison  ·  2 / 3: minimum 3 / 10 pitches',
        '4–6 Wider location bands; minimum 3 / 5 / 10 pitches',
        '7 Grouped innings  ·  8 Allow different scores',
        '9 Wider location bands + grouped innings',
        'A Allow different innings  ·  B Different counts',
        'C Allow different pitch-location bands']
 for i,line in enumerate(lines):a.text(x,y+545+i*30,line,23)
 a.para(x,y+746,'All use the original fitted weights; ≥3 games per group. These related comparisons do not identify a causal relationship.',w,24)
 a.endgroup()

def standalone(name,w,h,fn):
 a=Art(F/name,w,h);fn(a,26,26,w-52,h-52);a.save()
 d=pymupdf.open(F/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(F/(name+'.png'))

def poster():
 a=Art(OUT/'poster_abs_refined',2880,2160)
 lx,cx,rx=64,850,1970;lw,cw,rw=738,1072,846
 a.group('header-and-empirical-contribution')
 a.text(lx,28,'The Last Challenge',100,True,NAVY)
 a.text(2816,73,'Aryan Moore  |  Princeton University  |  STC 220',27,align='right')
 a.text(lx,157,'Keeping most pitches can hide the loss of successful ABS challenges',40)
 a.text(lx,228,'Our empirical contribution: explain why a strict comparison keeps 88.5% of eligible called balls but only 11.0% of successes.',39,True,RED)
 a.line(64,298,2816,298,NAVY,2);a.endgroup()
 a.group('column-1-observed-context')
 section(a,lx,335,lw,'1  One left: fewer reviews')
 a.para(lx,413,'The Automated Ball-Strike System (ABS) reviews called pitches using tracking. Teams start with two shared challenges.',lw,26)
 a.text(lx,531,'Overturned call: keep it. Upheld call: lose one.',26,True)
 a.text(lx,577,'Prior work: teams may conserve the last challenge [1,2].',24)
 behavior(a,lx,630,lw,1010)
 a.para(lx,1640,'Corrections per opportunity = request frequency × success fraction, using the same pitch weights.',lw,25,bold=True)
 a.text(lx,1720,'Example: 18.55 × 0.5882 = 10.91 per 1,000.',25)
 a.para(lx,1770,'1,339 explored games; 188,289 opportunities: 58,503 batting and 129,786 defense.',lw,25,bold=True)
 a.text(lx,1857,'How we compare',27,True,NAVY)
 a.para(lx,1900,'One pitch = one opportunity: called balls for defense, called strikes for batting. Overlap weights balance measured game, player and location characteristics [3].',lw,24)
 a.text(lx,2002,'Defense imbalance: 0.664 → 0.016 (0 = balanced).',22)
 a.endgroup()
 a.group('column-2-empirical-discovery')
 section(a,cx,335,cw,'2  Our ABS finding: unequal retention')
 a.para(cx,413,'We compare groups with the same inning, ball-strike count and batter handedness, plus similar score and pitch location. Each group needs ≥5 pitches from ≥3 games at BOTH challenge levels.',cw,26)
 retention(a,cx,540,cw,490)
 mechanism(a,cx,1070,cw,460)
 counts(a,cx,1540,cw,470)
 a.endgroup()
 a.group('column-3-why-it-matters')
 section(a,rx,335,rw,'3  The sample changes the estimate')
 change(a,rx,413,rw,760)
 scatter(a,rx,1190,rw,815)
 a.endgroup()
 a.group('conclusion-limits-and-sources')
 a.line(64,2037,2816,2037,NAVY,1.5)
 a.text(64,2050,'Keeping most pitches does not mean keeping most successful challenges.',34,True,NAVY)
 a.text(1535,2058,'Empirical ABS audit; population-change principle is established [3].',24)
 a.text(64,2093,'Exploratory; prior failures determine availability, so causal scarcity effects are unidentified. Success = official overturn. Eligibility/zone are proxies. 483 validation games excluded. 95% working CIs: fitted weights + max game/player/team cluster candidates, t(29); grouping/preprocessing fixed.',18)
 a.text(64,2122,'[1] Lee et al. (2026), §6.3.3, arXiv:2609.25525.  [2] Pipping-Gamón et al. (2026), §5.2, arXiv:2610.39452.  [3] Li et al. (2018), JASA, doi:10.1080/01621459.2016.1260466.  [4] MLB, ABS Metrics Documentation, Baseball Savant.',18)
 a.endgroup();a.save()
 (R/'layout.json').write_text(json.dumps(dict(dimensions_inches=[40,30],text=a.text_records,main_exhibits=6,small_multiple_graphs=3,paired_heatmaps=2,scatter_rules=12),indent=2)+'\n')
 (OUT/'poster_content.txt').write_text('\n'.join(r['text'] for r in a.text_records)+'\n')
 d=pymupdf.open(OUT/'poster_abs_refined.pdf')
 d[0].get_pixmap(dpi=300).save(OUT/'poster_abs_refined_preview.png')
 d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
 for name,rect in [('left',pymupdf.Rect(44,315,825,2030)),('center',pymupdf.Rect(830,315,1945,2030)),('right',pymupdf.Rect(1950,315,2835,2030))]:d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
 print('Built three behavior graphs, larger bars, paired heatmaps, expanded sensitivity and 300-dpi preview.')

def main():
 standalone('01_behavior_small_multiples',790,1060,behavior)
 standalone('02_event_retention',1124,550,retention)
 standalone('03_individual_relaxations',1124,525,mechanism)
 standalone('04_paired_count_heatmaps',1124,535,counts)
 standalone('05_estimated_difference',898,825,change)
 standalone('06_sensitivity_with_pooling',898,875,scatter)
 poster()
if __name__=='__main__':main()
