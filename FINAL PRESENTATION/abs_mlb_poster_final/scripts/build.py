"""Six aligned research sections; frozen observed results, no statistical refit."""
from pathlib import Path
import json,pymupdf
from drawing import *
OUT=Path(__file__).resolve().parents[1];R=OUT/'results';F=OUT/'figures';B=OUT/'build'
D=json.loads((R/'chart_data.json').read_text())
ACCENT=ORANGE;SECONDARY='#7F8993'
def signed(v,n=2):return f'{v:+.{n}f}'.replace('-','−')
def ci(r):return f"[{signed(r['ci_low'])}, {signed(r['ci_high'])}]"
def outcome(role,key):return next(r for r in D['baseline'] if r['role']==role and r['outcome']==key)
def bridge(method):return next(r for r in D['bridge'] if r['method']==method and r['outcome']=='yield_difference')
def head(a,x,y,n,title,size=34):
 a.text(x,y,f'{n}  {title}',size,True,NAVY)

def behavior(a,x,y,w,h):
 a.group('figure-1-behavior')
 a.point(x+8,y+12,6,NAVY);a.text(x+27,y,'Batting',24)
 a.point(x+172,y+12,6,ACCENT,'diamond');a.text(x+191,y,'Defense',24)
 a.text(x+w,y,'Adjusted; 95% CIs',24,align='right')
 specs=[('request','Requests','Per 1,000 opportunities',72,[0,20,40,60]),('success','Success','Official overturns per 100 requests',70,[0,20,40,60]),('yield','Corrections','Per 1,000 opportunities',34,[0,10,20,30])]
 for i,(key,title,unit,hi,ticks) in enumerate(specs):
  yy=y+65+i*286;a.text(x,yy,title,29,True,NAVY);a.text(x,yy+37,unit,23)
  px=x+76;py=yy+80;pw=w-112;ph=150;fy=lambda v:py+ph*(1-v/hi)
  for t in ticks:
   a.line(px,fy(t),px+pw,fy(t),GRID,1);a.text(px-14,fy(t)-11,str(t),22,align='right')
  xx=[px+pw*.25,px+pw*.75]
  for j,t in enumerate(['Two left','One left']):a.text(xx[j],yy+248,t,24,align='center')
  for role,col,shape,shift,align in [('Batter',NAVY,'circle',-17,'right'),('Defense',ACCENT,'diamond',17,'left')]:
   vals=[outcome(role,key+'_two'),outcome(role,key+'_one')]
   a.line(xx[0]+shift,fy(vals[0]['estimate']),xx[1]+shift,fy(vals[1]['estimate']),col,2.8)
   for j,r in enumerate(vals):
    xc=xx[j]+shift;yc=fy(r['estimate']);yl=fy(r['ci_low']);yh=fy(r['ci_high'])
    a.line(xc,yl,xc,yh,col,3)
    for cap in [yl,yh]:a.line(xc-8,cap,xc+8,cap,col,2.4)
    a.point(xc,yc,5,col,shape)
    off=12 if key=='success' and role=='Batter' and j==1 else -33 if role=='Batter' else 11
    a.text(xc+(-14 if align=='right' else 14),yc+off,f"{r['estimate']:.1f}"+('%' if key=='success' else ''),25,True,BLACK,align=align)
 a.endgroup()

def retention(a,x,y,w,h):
 a.group('figure-2-retention')
 a.text(x,y,'Share retained by the strict comparison',26)
 a.text(x,y+39,'Defense; n is the original denominator',23)
 py=y+160;ph=360;base=py+ph
 for tick in [0,50,100]:
  if tick<100:a.line(x+78,base-ph*tick/100,x+w,base-ph*tick/100,GRID,1)
  a.text(x+61,base-ph*tick/100-12,f'{tick}%',24,align='right')
 for j,(keep,n,lines,col) in enumerate([(114908,129786,['Eligible','called balls'],NAVY),(797,3103,['Challenges','requested'],NAVY),(198,1799,['Successful','challenges'],ACCENT)]):
  pct=100*keep/n;cx=x+78+(j+.5)*(w-78)/3;top=base-ph*pct/100
  a.rect(cx-105,top,210,base-top,col)
  a.text(cx,top-86,f'{pct:.1f}%',78,True,col,align='center')
  for k,t in enumerate(lines):a.text(cx,base+30+k*34,t,28,k==1,BLACK,align='center')
  a.text(cx,base+109,f'n = {n:,}',24,align='center')
 a.endgroup()

def restriction(a,x,y,w,h):
 a.group('figure-3-rule-relaxations')
 a.text(x,y,'Successful challenges retained (%)',27)
 a.text(x,y+41,'Relax one comparison requirement at a time',24)
 bx=x+470;bw=w-570
 specs=[('reference','Strict comparison'),('omit_inning','Allow different innings'),('omit_count','Allow different ball-strike counts'),('omit_geometry','Allow different pitch-location bands')]
 for i,(key,title) in enumerate(specs):
  r=next(z for z in D['relaxations'] if z['rule']==key);yy=y+110+i*83;col=ACCENT if key=='omit_geometry' else NAVY
  a.text(x,yy+7,title,26)
  a.rect(bx,yy+3,bw*r['correction_pct']/100,48,col)
  a.text(x+w,yy+1,f"{r['correction_pct']:.1f}%",34,True,col,align='right')
 a.endgroup()

def heat(v):
 t=max(0,min(1,v/100));c0=[250,250,247];c1=[135,160,182]
 return '#'+''.join(f'{round(v+(q-v)*t):02x}' for v,q in zip(c0,c1))
def counts(a,x,y,w,h):
 a.group('figure-4-count-heatmaps')
 a.text(x,y,'Share retained within each ball-strike count',25)
 gap=30;pw=(w-gap)/2;lm=66;cw=(pw-lm)/3;rh=68;gy=y+154
 for j,(key,title,n) in enumerate([('opportunity_pct','Called balls',129786),('correction_pct','Successful challenges',1799)]):
  xx=x+j*(pw+gap)
  a.text(xx+pw/2,y+46,title,26,True,align='center');a.text(xx+pw/2,y+84,f'n = {n:,}',23,align='center')
  for z in range(3):a.text(xx+lm+(z+.5)*cw,y+119,f'{z} strike'+('' if z==1 else 's'),21,align='center')
  for b in range(4):
   a.text(xx,gy+b*rh+22,f'{b} ball'+('' if b==1 else 's'),21)
   for z in range(3):
    r=next(q for q in D['counts'] if int(q['balls'])==b and int(q['strikes'])==z);xc=xx+lm+z*cw;yc=gy+b*rh
    a.rect(xc,yc,cw-4,rh-4,heat(r[key]),GRID,.5);a.text(xc+cw/2,yc+17,f"{r[key]:.1f}%",27,True,BLACK,align='center')
 bx=x+272;by=gy+4*rh+30;bw=w-296
 a.text(x,by,'Same 0–100% scale',22)
 for i in range(100):a.rect(bx+i*bw/100,by,bw/100+.1,13,heat(i+.5))
 for v in [0,50,100]:a.text(bx+bw*v/100,by+23,f'{v}%',21,align='center')
 a.endgroup()

def estimates(a,x,y,w,h):
 a.group('figure-5-estimate-change')
 a.text(x,y,'Corrections / 1,000 called balls; one minus two',25)
 px=x+270;py=y+72;ph=155;pw=w-310;fx=lambda v:px+(v+8)/9*pw
 for v in [-8,-6,-4,-2,0]:
  a.line(fx(v),py,fx(v),py+ph,GRID if v else BLACK,1)
  a.text(fx(v),py+ph+17,str(v).replace('-','−'),23,align='center')
 for j,(key,title,col) in enumerate([('full_overlap','Before restriction',NAVY),('full_fit_matched_target','Strict comparison',ACCENT)]):
  r=bridge(key);yy=py+25+j*103;a.text(x,yy-14,title,26,True);a.text(x,yy+27,f"{signed(r['estimate'])} {ci(r)}",23)
  interval(a,fx,yy,r,col,'diamond' if j else 'circle')
 a.endgroup()

def sensitivity(a,x,y,w,h):
 a.group('figure-6-specification-sensitivity')
 a.text(x,y,'Sensitivity across comparison rules',29,True,NAVY)
 a.text(x,y+39,'Same units; vertical bars show 95% intervals',23)
 px=x+82;py=y+85;pw=w-126;ph=245
 fx=lambda v:px+pw*v/105;fy=lambda v:py+ph*(1-v)/9
 for v in [0,25,50,75,100]:a.line(fx(v),py,fx(v),py+ph,GRID,1);a.text(fx(v),py+ph+13,str(v),22,align='center')
 for v in [-8,-6,-4,-2,0]:a.line(px,fy(v),px+pw,fy(v),GRID if v else BLACK,1);a.text(px-14,fy(v)-11,str(v).replace('-','−'),22,align='right')
 for r in D['scatter']:
  key=r['label'];xc=fx(r['retention_pct']);yc=fy(r['estimate']);primary=key in ['1','C'];extra=key in 'ABC'
  col=ACCENT if primary else NAVY if extra else SECONDARY;sw=2.8 if primary or extra else 1.5
  a.line(xc,fy(r['ci_low']),xc,fy(r['ci_high']),col,sw)
  for cap in [fy(r['ci_low']),fy(r['ci_high'])]:a.line(xc-5,cap,xc+5,cap,col,sw)
  a.point(xc,yc,7 if primary or extra else 4,col,'diamond' if primary or extra else 'circle')
  if key in ['1','A','B','C']:
   name,dx,dy={'1':('Strict',-27,37),'A':('Allow innings',-115,-52),'B':('Allow counts',-138,37),'C':('Combine location',-157,-83)}[key]
   labelx,labely=xc+dx,yc+dy
   tw=pdfmetrics.stringWidth(name,'Arial-Bold' if primary else 'Arial',23)
   anchorx=max(labelx+5,min(xc-(24 if dy>0 else 40),labelx+tw-5))
   anchory=labely-4 if dy>0 else labely+27
   a.line(xc-6,yc+(-6 if dy<0 else 6),anchorx,anchory,BLACK,1)
   a.text(labelx,labely,name,23,primary)
 full=bridge('full_overlap');xx=fx(100);yy=fy(full['estimate']);a.line(xx,fy(full['ci_low']),xx,fy(full['ci_high']),NAVY,2.5);a.point(xx,yy,8,NAVY,open=True);a.text(xx-5,yy+43,'Before',24,True,align='right')
 a.text(px+pw/2,y+392,'Successful challenges retained (%)',24,align='center')
 a.point(x+8,y+450,5,SECONDARY);a.text(x+25,y+438,'Other original rules',22)
 a.point(x+339,y+450,6,NAVY,'diamond');a.text(x+357,y+438,'Individual relaxations',22)
 a.text(x,y+480,'Related specifications from the same data and fitted weights.',23)
 a.endgroup()

def poster():
 a=Art(OUT/'poster_abs_mlb_final',2880,2160);lx,cx,rx=64,850,1970;lw,cw,rw=738,1072,846
 a.group('header')
 a.text(lx,36,'The Last Challenge',100,True,NAVY)
 a.text(2816,78,'Aryan Moore  |  Princeton University  |  STC 220',26,align='right')
 a.text(lx,170,'How comparison rules change estimates of ABS challenge behavior',40)
 a.endgroup()

 a.group('section-1-question-methods')
 head(a,lx,320,1,'Question and comparison')
 a.para(lx,383,'How does challenge availability relate to requests, success and corrections—and how does restricting comparable pitches change that relationship?',lw,27)
 a.text(lx,518,'Automated Ball-Strike System (ABS)',26)
 a.text(lx,559,'Two shared team challenges; tracking checks the call.',26)
 a.text(lx,600,'Overturn: keep it. Upheld call: lose one.',26)
 a.text(lx,669,'2026 regulation  ·  1,339 explored games',26)
 a.text(lx,711,'58,503 batting; 129,786 defensive opportunities',25)
 a.para(lx,770,'Compare one vs two left. Overlap weights balance measured game, player and pitch characteristics. Strict groups require ≥5 pitches in ≥3 games at both levels.',lw,25)
 a.para(lx,880,'Opportunities: called strikes for batting, called balls for defense. Success = official overturn.',lw,23)
 a.endgroup()

 a.group('section-2-challenge-behavior')
 head(a,lx,985,2,'Fewer requests with one left',34)
 behavior(a,lx,1045,lw,920)
 a.para(lx,1980,'Same opportunity weights: corrections = requests × success fraction. Conservation is established prior work [1,2].',lw,23)
 a.endgroup()

 a.group('section-3-event-retention')
 head(a,cx,320,3,'The comparison retains few successes')
 retention(a,cx,395,cw,640)
 a.endgroup()

 a.group('section-4-mechanism')
 head(a,cx,1100,4,'Why successful challenges disappear')
 a.para(cx,1163,'Only 4.4% of called balls have estimated locations favoring an overturn. Fine groups split these rare calls by inning, count, handedness and score.',cw,27)
 restriction(a,cx,1280,cw,480)
 a.para(cx,1767,'Pitch location remains in the fitted weighting model; only the comparison groups change.',cw,27)
 a.para(cx,1864,'Support requirements apply to all opportunities. Successful challenges are not filtered separately.',cw,25)
 a.endgroup()

 a.group('section-5-count-composition')
 head(a,rx,320,5,'Count-specific retention',33)
 counts(a,rx,385,rw,530)
 a.para(rx,921,'The 0–0 share of successes rises from 26.8% to 91.4% (181/198 retained).',rw,25)
 a.endgroup()

 a.group('section-6-estimate-and-sensitivity')
 head(a,rx,1033,6,'The estimated association changes',32)
 estimates(a,rx,1097,rw,300)
 a.text(rx,1391,'91.9% smaller estimated magnitude',29,True,NAVY)
 a.text(rx,1438,'Change +4.97 [3.66, 6.28]; fitted weights held fixed.',24)
 a.text(rx,1476,'A different population does not establish less bias.',24)
 sensitivity(a,rx,1530,rw,505)
 a.endgroup()

 a.group('conclusion-and-source-note')
 a.text(64,2050,'Fine location groups can exclude rare correction opportunities and change the estimated association.',32,True,NAVY)
 a.text(64,2092,'Exploratory associations; causal scarcity effects are unidentified. Prior failures determine availability. Eligibility/zone are proxies. 483 validation games excluded. 95% working CIs use fitted-weight variation and game/player/team cluster candidates, t(29); grouping/preprocessing fixed.',18)
 a.text(64,2120,'[1] Lee et al. (2026), §6.3.3, arXiv:2609.25525.  [2] Pipping-Gamón et al. (2026), §5.2, arXiv:2610.39452.  [3] Li et al. (2018), JASA, doi:10.1080/01621459.2016.1260466.  [4] MLB, ABS Metrics Documentation, Baseball Savant.',18)
 a.endgroup();a.save()
 (R/'layout.json').write_text(json.dumps(dict(text=a.text_records,sections=6,reading_order='Down left column, down center column, down right column',visible_section_borders=False,visual_groups=6),indent=2)+'\n')
 (OUT/'poster_content.txt').write_text('\n'.join(r['text'] for r in a.text_records)+'\n')
 d=pymupdf.open(OUT/'poster_abs_mlb_final.pdf');d[0].get_pixmap(dpi=300).save(OUT/'poster_abs_mlb_final_preview.png');d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
 for name,rect in [('left',pymupdf.Rect(44,300,825,2037)),('center',pymupdf.Rect(830,300,1945,2037)),('right',pymupdf.Rect(1950,300,2835,2037))]:d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
 print('Built six-section MLB poster and 300-dpi preview.')

if __name__=='__main__':
 for name,w,h,fn in [('01_behavior',790,955,behavior),('02_retention',1124,695,retention),('03_relaxations',1124,490,restriction),('04_count_heatmaps',898,555,counts),('05_estimate_change',898,340,estimates),('06_sensitivity',898,565,sensitivity)]:
  a=Art(F/name,w,h);fn(a,26,26,w-52,h-52);a.save();d=pymupdf.open(F/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(F/(name+'.png'))
 poster()
