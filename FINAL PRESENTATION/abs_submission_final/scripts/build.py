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
 a.text(x+w,y,'Adjusted; marginal 95% CIs',22,align='right')
 specs=[('request','Requests','Per 1,000 opportunities',72,[0,20,40,60]),('success','Success rate','Official overturns per 100 requests',70,[0,20,40,60]),('yield','Successful challenges','Per 1,000 opportunities',34,[0,10,20,30])]
 for i,(key,title,unit,hi,ticks) in enumerate(specs):
  yy=y+65+i*267;a.text(x,yy,title,29,True,NAVY);a.text(x,yy+37,unit,23)
  px=x+76;py=yy+80;pw=w-112;ph=135;fy=lambda v:py+ph*(1-v/hi)
  for t in ticks:
   a.line(px,fy(t),px+pw,fy(t),GRID,1);a.text(px-14,fy(t)-11,str(t),22,align='right')
  xx=[px+pw*.25,px+pw*.75]
  for j,t in enumerate(['Two left','One left']):a.text(xx[j],yy+233,t,24,align='center')
  for role,col,shape,shift,align in [('Batter',NAVY,'circle',-17,'right'),('Defense',ACCENT,'diamond',17,'left')]:
   vals=[outcome(role,key+'_two'),outcome(role,key+'_one')]
   a.line(xx[0]+shift,fy(vals[0]['estimate']),xx[1]+shift,fy(vals[1]['estimate']),col,2.8)
   for j,r in enumerate(vals):
    xc=xx[j]+shift;yc=fy(r['estimate']);yl=fy(r['ci_low']);yh=fy(r['ci_high'])
    a.line(xc,yl,xc,yh,col,3)
    for cap in [yl,yh]:a.line(xc-8,cap,xc+8,cap,col,2.4)
    a.point(xc,yc,4,col,shape)
    off=12 if key=='success' and role=='Batter' and j==1 else -33 if role=='Batter' else 11
    a.text(xc+(-14 if align=='right' else 14),yc+off,f"{r['estimate']:.1f}"+('%' if key=='success' else ''),25,True,BLACK,align=align)
 a.endgroup()

def retention(a,x,y,w,h):
 a.group('figure-2-retention')
 a.text(x,y,'Defense; strict comparison',26)
 a.text(x,y+39,'Retained / original',23)
 py=y+160;ph=360;base=py+ph
 for tick in [0,50,100]:
  if tick<100:a.line(x+78,base-ph*tick/100,x+w,base-ph*tick/100,GRID,1)
  a.text(x+61,base-ph*tick/100-12,f'{tick}%',24,align='right')
 for j,(keep,n,lines,col) in enumerate([(114908,129786,['Eligible','called balls'],NAVY),(797,3103,['Challenges','requested'],NAVY),(198,1799,['Successful','challenges'],ACCENT)]):
  pct=100*keep/n;cx=x+78+(j+.5)*(w-78)/3;top=base-ph*pct/100
  a.rect(cx-105,top,210,base-top,col)
  a.text(cx,top-86,f'{pct:.1f}%',78,True,col,align='center')
  for k,t in enumerate(lines):a.text(cx,base+30+k*34,t,28,k==1,BLACK,align='center')
  a.text(cx,base+109,f'{keep:,} / {n:,}',24,align='center')
 a.endgroup()

def restriction(a,x,y,w,h):
 a.group('figure-3-rule-relaxations')
 a.text(x,y,'Successful challenges retained (%)',27)
 a.text(x,y+41,'Relax one grouping requirement',24)
 bx=x+385;bw=w-505
 specs=[('reference','Strict comparison'),('omit_inning','Combine innings'),('omit_count','Combine counts'),('omit_geometry','Combine pitch-location bands')]
 for i,(key,title) in enumerate(specs):
  r=next(z for z in D['relaxations'] if z['rule']==key);yy=y+90+i*113;col=ACCENT if key=='omit_geometry' else NAVY
  a.text(x,yy+16,title,26)
  a.rect(bx,yy+3,bw*r['correction_pct']/100,61,col)
  a.text(x+w,yy+12,f"{r['correction_pct']:.1f}%",36,True,col,align='right')
 a.endgroup()

def heat(v):
 t=max(0,min(1,v/100));c0=[250,250,247];c1=[135,160,182]
 return '#'+''.join(f'{round(v+(q-v)*t):02x}' for v,q in zip(c0,c1))
def counts(a,x,y,w,h):
 a.group('figure-4-count-heatmaps')
 a.text(x,y,'Share retained within each ball-strike count',25)
 gap=30;pw=(w-gap)/2;lm=66;cw=(pw-lm)/3;rh=68;gy=y+180
 for j,(key,title,n) in enumerate([('opportunity_pct','Called balls',129786),('correction_pct','Successful challenges',1799)]):
  xx=x+j*(pw+gap)
  a.text(xx+pw/2,y+46,title,26,True,align='center');a.text(xx+pw/2,y+84,f'n = {n:,}',23,align='center')
  a.text(xx+lm+(pw-lm)/2,y+112,'Strikes',21,align='center')
  a.text(xx,y+145,'Balls',21)
  for z in range(3):a.text(xx+lm+(z+.5)*cw,y+145,str(z),21,align='center')
  for b in range(4):
   a.text(xx+32,gy+b*rh+22,str(b),21,align='center')
   for z in range(3):
    r=next(q for q in D['counts'] if int(q['balls'])==b and int(q['strikes'])==z);xc=xx+lm+z*cw;yc=gy+b*rh
    a.rect(xc,yc,cw-4,rh-4,heat(r[key]),GRID,.5);a.text(xc+cw/2,yc+17,f"{r[key]:.1f}%",27,True,BLACK,align='center')
 bx=x+272;by=gy+4*rh+30;bw=w-296
 a.text(x,by,'Shared scale',22)
 for i in range(100):a.rect(bx+i*bw/100,by,bw/100+.1,13,heat(i+.5))
 for v in [0,50,100]:a.text(bx+bw*v/100,by+23,f'{v}%',21,align='center')
 a.endgroup()

def estimates(a,x,y,w,h):
 a.group('figure-5-estimate-change')
 a.text(x,y,'Defense: successful challenges / 1,000 called balls',24)
 a.text(x,y+35,'One remaining minus two remaining',23)
 px=x+270;py=y+90;ph=145;pw=w-310;fx=lambda v:px+(v+8)/9*pw
 for v in [-8,-6,-4,-2,0]:
  a.line(fx(v),py,fx(v),py+ph,GRID if v else BLACK,1)
  a.text(fx(v),py+ph+17,str(v).replace('-','−'),23,align='center')
 for j,(key,title,col) in enumerate([('full_overlap','Before restriction',NAVY),('full_fit_matched_target','Strict comparison',ACCENT)]):
  r=bridge(key);yy=py+25+j*103;a.text(x,yy-14,title,26,True);a.text(x,yy+27,f"{signed(r['estimate'])} {ci(r)}",23)
  interval(a,fx,yy,r,col,'diamond' if j else 'circle')
 a.endgroup()

def sensitivity(a,x,y,w,h):
 a.group('figure-6-specification-sensitivity')
 a.text(x,y,'Comparison-rule sensitivity',29,True,NAVY)
 a.text(x,y+39,'Defense: successes / 1,000 called balls; one minus two',23)
 px=x+82;py=y+85;pw=w-126;ph=245
 fx=lambda v:px+pw*v/105;fy=lambda v:py+ph*(1-v)/9
 for v in [0,25,50,75,100]:a.line(fx(v),py,fx(v),py+ph,GRID,1);a.text(fx(v),py+ph+13,str(v),22,align='center')
 for v in [-8,-6,-4,-2,0]:a.line(px,fy(v),px+pw,fy(v),GRID if v else BLACK,1);a.text(px-14,fy(v)-11,str(v).replace('-','−'),22,align='right')
 for r in D['scatter']:
  key=r['label'];xc=fx(r['retention_pct']);yc=fy(r['estimate']);primary=key in ['1','C'];extra=key in 'ABC'
  col=ACCENT if primary else NAVY if extra else SECONDARY;sw=2.8 if primary or extra else 1.5
  a.line(xc,fy(r['ci_low']),xc,fy(r['ci_high']),col,sw)
  for cap in [fy(r['ci_low']),fy(r['ci_high'])]:a.line(xc-5,cap,xc+5,cap,col,sw)
  a.point(xc,yc,6 if primary or extra else 4,col,'diamond' if primary or extra else 'circle')
  if key in ['1','A','B','C']:
   name,dx,dy={'1':('Strict',-27,37),'A':('Combine innings',-165,-52),'B':('Combine counts',-162,37),'C':('Combine location',-157,-83)}[key]
   labelx,labely=xc+dx,yc+dy
   tw=pdfmetrics.stringWidth(name,'Arial-Bold' if primary else 'Arial',23)
   anchorx=max(labelx+5,min(xc-(24 if dy>0 else 40),labelx+tw-5))
   anchory=labely-4 if dy>0 else labely+27
   a.line(xc-6,yc+(-6 if dy<0 else 6),anchorx,anchory,BLACK,1)
   a.text(labelx,labely,name,23,primary)
 full=bridge('full_overlap');xx=fx(100);yy=fy(full['estimate']);a.line(xx,fy(full['ci_low']),xx,fy(full['ci_high']),NAVY,2.5);a.point(xx,yy,7,NAVY,open=True);a.text(xx-5,yy+43,'Before',24,True,align='right')
 a.text(px+pw/2,y+392,'Successful challenges retained (%)',24,align='center')
 a.text(x,y+448,'Related comparisons, not independent experiments.',23)
 a.endgroup()

def poster():
 a=Art(OUT/'am3125_finalposter',2880,2160);lx,cx,rx=64,850,1970;lw,cw,rw=738,1072,846
 a.group('header')
 a.text(lx,36,'The Last Challenge',100,True,NAVY)
 a.text(2816,78,'Aryan Moore  |  Princeton University  |  STC 220',26,align='right')
 a.text(lx,170,'Comparison rules and ABS challenge behavior',40)
 a.text(lx,238,'Prior work studies conservation [1,2]; we examine successful-challenge coverage under comparison rules.',27)
 a.endgroup()

 a.group('section-1-question-methods')
 head(a,lx,320,1,'Question and comparison')
 yy=383
 for text in [
  'With one left, failure ends further challenges. Teams may be more selective. How do comparison rules change this association?',
  'Early 0–0 and late 3–2 pitches differ in stakes and opportunities.',
  'Automated Ball-Strike System (ABS): tracking checks calls. Two shared team challenges; overturns preserve them.',
  '1,339 explored 2026 regular-season games, innings 1–9. Batting: 58,503 called strikes; defense: 129,786 called balls. Success = official overturn.',
  'Overlap weights give each pitch the modeled probability of the opposite availability level, emphasizing comparable measured situations [3].',
  'Strict groups: inning, ball-strike count, batter handedness, score-differential band, pitch-location band; ≥5 opportunities from ≥3 games at both levels.',
  'Full-sample defense: max |feature mean gap| / pooled SD, 0.664→0.016 after weighting.'
 ]:yy=a.para(lx,yy,text,lw,24,leading=29)+13
 assert yy<=1000,yy
 a.endgroup()

 a.group('section-2-challenge-behavior')
 head(a,lx,1030,2,'Fewer requests with one left',34)
 behavior(a,lx,1090,lw,860)
 a.text(lx,1960,'Fewer requests outweigh higher success for defense.',23)
 a.text(lx,1989,'Batting success difference remains uncertain.',23)
 a.text(lx,2018,'Correction rate = request rate × success fraction; same weights.',22)
 a.endgroup()

 a.group('section-3-event-retention')
 head(a,cx,320,3,'Unequal retention')
 retention(a,cx,395,cw,640)
 a.endgroup()

 a.group('section-4-mechanism')
 head(a,cx,1100,4,'Why successful challenges are excluded')
 a.para(cx,1163,'Only 4.4% of called balls have reconstructed locations favoring overturn. Fine groups often lack enough comparisons.',cw,27)
 restriction(a,cx,1280,cw,510)
 a.text(cx,1820,'Location stays in the weighting model.',27)
 a.text(cx,1885,'Pitches are selected without using success.',27)
 a.endgroup()

 a.group('section-5-count-composition')
 head(a,rx,320,5,'Count-specific retention',33)
 counts(a,rx,385,rw,530)
 a.para(rx,934,'0–0 retains 37.6% of its successes; its share of retained successes is 91.4% (26.8% before).',rw,25)
 a.endgroup()

 a.group('section-6-estimate-and-sensitivity')
 head(a,rx,1042,6,'The estimated association changes',32)
 estimates(a,rx,1097,rw,300)
 a.text(rx,1395,'92% smaller estimated difference',29,True,NAVY)
 a.text(rx,1438,'Point-estimate magnitude; paired change +4.97 [3.66, 6.28].',24)
 a.text(rx,1476,'Fixed weighting function; different comparison populations.',24)
 a.text(rx,1514,'CI includes zero; neither zero association nor less bias is established.',23)
 sensitivity(a,rx,1560,rw,480)
 a.endgroup()

 a.group('conclusion-and-source-note')
 a.text(64,2050,'High pitch retention can hide lost successful challenges. Audit both before interpreting an estimate.',32,True,NAVY)
 a.text(64,2092,'Exploratory; availability reflects prior failures. Causal effects unidentified. Eligibility/geometry are proxies; 483 reserved games untouched. 95% CIs: fitted-weight variation, game/player/team cluster candidates, t(29); grouping/preprocessing fixed.',18)
 a.text(64,2120,'[1] Lee et al. (2026), §6.3.3, arXiv:2609.25525.  [2] Pipping-Gamón et al. (2026), §5.2, arXiv:2610.39452.  [3] Li et al. (2018), JASA, doi:10.1080/01621459.2016.1260466.  [4] MLB, ABS Metrics Documentation, Baseball Savant.',18)
 a.endgroup();a.save()
 (R/'layout.json').write_text(json.dumps(dict(text=a.text_records,sections=6,reading_order='Down left column, down center column, down right column',visible_section_borders=False,visual_groups=6),indent=2)+'\n')
 (OUT/'poster_content.txt').write_text('\n'.join(r['text'] for r in a.text_records)+'\n')
 d=pymupdf.open(OUT/'am3125_finalposter.pdf');d[0].get_pixmap(dpi=300).save(OUT/'am3125_finalposter_preview.png');d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
 for name,rect in [('left',pymupdf.Rect(44,300,825,2037)),('center',pymupdf.Rect(830,300,1945,2037)),('right',pymupdf.Rect(1950,300,2835,2037))]:d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
 print('Built six-section MLB poster and 300-dpi preview.')

if __name__=='__main__':
 for name,w,h,fn in [('01_behavior',790,915,behavior),('02_retention',1124,695,retention),('03_relaxations',1124,555,restriction),('04_count_heatmaps',898,585,counts),('05_estimate_change',898,355,estimates),('06_sensitivity',898,525,sensitivity)]:
  a=Art(F/name,w,h);fn(a,26,26,w-52,h-52);a.save();d=pymupdf.open(F/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(F/(name+'.png'))
 poster()
