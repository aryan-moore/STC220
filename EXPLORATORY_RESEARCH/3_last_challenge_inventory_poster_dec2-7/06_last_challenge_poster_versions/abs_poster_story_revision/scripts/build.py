"""Story-first ABS poster and a separate observed-location diagnostic."""
from pathlib import Path
import json
import pandas as pd
import pymupdf
from drawing import *

OUT=Path(__file__).resolve().parents[1];R=OUT/'results';F=OUT/'figures';B=OUT/'build';G=OUT/'diagnostics'
for p in [F,B,G]:p.mkdir(exist_ok=True)
D=json.loads((R/'chart_data.json').read_text())

def signed(x,dec=2):return f'{x:+.{dec}f}'.replace('-','−')
def bracket(r):return f"[{signed(r['ci_low'])}, {signed(r['ci_high'])}]"

def mechanics(a,x,y,w):
    a.group('compact-abs-mechanics')
    a.text(x,y,'Automated Ball-Strike System (ABS)',27,True,NAVY)
    a.text(x,y+39,'Two challenges, shared by batting and defense.',25)
    a.text(x,y+82,'Success',25,True,NAVY)
    a.arrow(x+143,y+96,x+210,y+96,NAVY,2)
    a.text(x+232,y+82,'Correct the call; keep the challenge',25)
    a.text(x,y+127,'Failure',25,True,RED)
    a.arrow(x+143,y+141,x+210,y+141,RED,2)
    a.text(x+232,y+127,'Original call stands; lose one',25)
    a.endgroup()

def outcome(a,role,name):return next(r for r in D['outcomes'] if r['role']==role and r['outcome']==name)
def baseline(a,x,y,w,h):
    a.group('figure-1-availability-and-three-outcomes')
    a.text(x,y,'Fewer reviews and successful challenges',30,True,NAVY)
    a.para(x,y+42,'Adjusted rates: higher defensive success among reviews.',w,25,color=SLATE,body=False)
    two,one=x+323,x+588
    a.text(two,y+97,'Two left',26,True,NAVY,align='center')
    a.text(one,y+97,'One left',26,True,RED,align='center')
    for i,(key,title,unit) in enumerate([('request','Challenge requests','per 1,000 opportunities'),('success','Success rate','% of requested reviews'),('yield','Successful challenges','per 1,000 opportunities')]):
        top=y+149+i*243
        a.text(x,top,title,28,True)
        a.text(x+w,top+3,unit,23,color=SLATE,align='right')
        a.line(x,top+39,x+w,top+39,GRID,1)
        for j,(role,label) in enumerate([('Batter','Batting'),('Defense','Defense')]):
            yy=top+59+j*83
            v2=outcome(a,role,key+'_two')['estimate'];v1=outcome(a,role,key+'_one')['estimate']
            delta=outcome(a,role,key+'_difference')
            a.text(x,yy+3,label,26,role=='Defense')
            suffix='%' if key=='success' else ''
            a.text(two,yy,f'{v2:.1f}{suffix}',35,True,NAVY,align='center')
            a.arrow(x+406,yy+17,x+495,yy+17,SLATE,1.7)
            a.text(one,yy,f'{v1:.1f}{suffix}',35,True,RED,align='center')
            tag=' pp' if key=='success' else ''
            a.text(x+176,yy+42,f'Change {signed(delta["estimate"])}{tag} {bracket(delta)}',24,color=SLATE)
    a.endgroup()

def retained(a,x,y,w,h):
    a.group('figure-2-primary-event-retention')
    a.text(x,y,'Most opportunities survive. Most successes do not.',32,True,NAVY)
    a.text(x,y+47,'Defense: share retained by the reference comparison rule',27,color=SLATE)
    colors=[NAVY,SLATE,RED]
    labels=[['Eligible','opportunities'],['Requests','for review'],['Successful','challenges']]
    py=y+274;ph=172
    for tick in [0,50,100]:
        yy=py+ph-ph*tick/100
        a.text(x+33,yy-11,f'{tick}%',23,color=SLATE,align='right')
        a.line(x+57,yy,x+w,yy,GRID,1)
    for i,(r,color) in enumerate(zip(D['retention'],colors)):
        cx=x+(i+.5)*w/3
        a.text(cx,y+94,f"{r['pct']:.1f}%",82,True,color,align='center')
        for j,t in enumerate(labels[i]):a.text(cx,y+193+j*34,t,29,True,color,align='center')
        bh=ph*r['pct']/100
        a.rect(cx-101,py+ph-bh,202,bh,color)
        a.text(cx,y+470,f"{r['retained']:,} / {r['total']:,}",26,color=SLATE,align='center')
    a.endgroup()

def heat_color(pct):
    # Fixed 0-40% scale, stated on the figure. The maximum observed cell is 37.55%.
    t=max(0,min(1,pct/40))
    start=[250,250,247];end=[20,38,61]
    return '#'+''.join(f'{round(a+(b-a)*t):02x}' for a,b in zip(start,end))

def counts(a,x,y,w,h):
    a.group('figure-3-count-specific-success-retention')
    a.text(x,y,'First-pitch successes survive far more often',31,True,NAVY)
    a.text(x,y+43,'% retained within each count; kept / original successful challenges',25,color=SLATE)
    gx=x+130;gw=w-145;cw=gw/3;ch=83;gy=y+142
    for strike in range(3):a.text(gx+(strike+.5)*cw,y+101,f'{strike} strike'+('' if strike==1 else 's'),25,True,align='center')
    for ball in range(4):
        a.text(x,gy+ball*ch+27,f'{ball} ball'+('' if ball==1 else 's'),25,True)
        for strike in range(3):
            r=next(z for z in D['counts'] if int(z['balls'])==ball and int(z['strikes'])==strike)
            xx=gx+strike*cw;yy=gy+ball*ch;pct=r['retention_pct']
            a.rect(xx,yy,cw-4,ch-4,heat_color(pct),GRID,.6)
            color='#FFFFFF' if pct>24 else INK
            a.text(xx+cw/2,yy+8,f'{pct:.1f}%',30,True,color,align='center')
            a.text(xx+cw/2,yy+46,f"{int(r['retained'])} / {int(r['total']):,}",23,color=color,align='center')
    by=y+495;barx=gx+115;barw=520
    for i in range(40):a.rect(barx+i*barw/40,by,barw/40+.1,14,heat_color(i+0.5))
    for value in [0,20,40]:a.text(barx+barw*value/40,by+23,f'{value}%',22,color=SLATE,align='center')
    a.text(gx,by+20,'Retained',22,color=SLATE)
    a.endgroup()

def change(a,x,y,w,h):
    a.group('figure-4-change-in-estimated-association')
    a.text(x,y,'Same model, much smaller estimated difference',30,True,NAVY)
    a.para(x,y+43,'Defense, one minus two: successful challenges per 1,000 opportunities. 95% CIs.',w,25,color=SLATE,body=False)
    fx=forest_axes(a,x+270,y+141,w-383,210,-8,1,[-8,-6,-4,-2,0],'',23)
    for i,(method,title,sub,color) in enumerate([('full_overlap','Before restriction','All pitches, weighted',NAVY),('full_fit_matched_target','After restriction','Comparable situations',RED)]):
        r=next(z for z in D['bridge'] if z['method']==method);yy=y+183+i*123
        a.text(x,yy-31,title,27,True,color)
        a.text(x,yy+6,sub,23,color=SLATE)
        interval(a,fx,yy,r,color,'diamond' if i else 'circle')
        a.text(x+w,yy-23,signed(r['estimate']),43,True,color,align='right')
    a.text(x,y+426,f"{D['shrink_pct']:.1f}% smaller estimated gap",40,True,RED)
    p=D['paired_change']
    a.text(x,y+486,f"Paired change +{p['estimate']:.2f} [{p['ci_low']:.2f}, {p['ci_high']:.2f}]",30,True,NAVY)
    a.text(x,y+536,'Original weighting model held fixed',26,True)
    a.endgroup()

LABELS={'F5':'Min 5 / group (reference)','F3':'Min 3 / group','F10':'Min 10 / group','M3':'Wider bins; min 3','M5':'Wider bins; min 5',
        'M10':'Wider bins; min 10','I5':'Innings grouped','S5':'Score bands pooled','IM5':'Bins + innings grouped'}
def sensitive(a,x,y,w,h):
    a.group('figure-5-nine-comparison-rules')
    a.text(x,y,'Nine rules give estimates closer to zero',29,True,NAVY)
    a.text(x,y+42,'Original weighting model; 95% intervals',25,color=SLATE)
    px=x+280;pw=w-354;py=y+128;last=py+8*35
    fx=lambda v:px+(v+7.2)/8.4*pw
    full=next(z for z in D['bridge'] if z['method']=='full_overlap')
    a.rect(fx(full['ci_low']),py-17,fx(full['ci_high'])-fx(full['ci_low']),last-py+36,'#E4E7E9')
    a.line(fx(full['estimate']),py-17,fx(full['estimate']),last+19,SLATE,1.5,[5,4])
    for v in [-6,-4,-2,0]:
        a.line(fx(v),py-17,fx(v),last+19,GRID if v else SLATE,1)
        a.text(fx(v),last+36,str(v).replace('-','−'),22,color=SLATE,align='center')
    for i,key in enumerate(D['rules']):
        r=next(z for z in D['sensitivity'] if z['rule']==key);yy=py+i*35;color=RED if i==0 else NAVY
        a.text(x,yy-11,LABELS[key],22,i==0,color)
        interval(a,fx,yy,dict(estimate=r['contrast'],ci_low=r['ci_low'],ci_high=r['ci_high']),color,'diamond' if i==0 else 'circle')
        a.text(x+w,yy-12,signed(r['contrast']),24,i==0,color,align='right')
    a.rect(x,y+87,19,14,'#E4E7E9');a.text(x+29,y+81,'Gray band: before restriction',22,color=SLATE)
    a.text(px+pw/2,last+74,'Successful challenges / 1,000 opportunities',22,color=SLATE,align='center')
    a.endgroup()

def geometry():
    """Optional actual-location comparison, outside the poster's main reading path."""
    q=pd.read_csv(R/'correction_locations.csv')
    a=Art(G/'correction_locations_retained_excluded',1800,1010)
    a.text(50,35,'Where did the defensive successful challenges occur?',40,True,NAVY)
    a.para(50,103,'Saved tracked pitch centers. Each panel shows every successful challenge in that group, with the same axes and no jitter.',1700,27)
    for j,(flag,label,color) in enumerate([(True,'Retained',RED),(False,'Excluded',SLATE)]):
        s=q[q.retained.eq(flag)];x=115+j*850;y=235;w=690;h=570
        a.text(x,y-59,f'{label}: n = {len(s):,}',32,True,color)
        fx=lambda v:x+(v+12)/24*w
        fy=lambda v:y+h-(v+.15)/1.3*h
        for v in [-12,-6,0,6,12]:
            a.line(fx(v),y,fx(v),y+h,GRID,1);a.text(fx(v),y+h+17,str(v).replace('-','−'),23,color=SLATE,align='center')
        for v in [0,.5,1]:
            a.line(x,fy(v),x+w,fy(v),GRID,1);a.text(x-15,fy(v)-10,f'{v:g}',23,color=SLATE,align='right')
        a.rect(fx(-8.5),fy(1),fx(8.5)-fx(-8.5),fy(0)-fy(1),None,NAVY,2)
        for r in s.itertuples():a.point(fx(r.plate_x*12),fy(r.z_norm),2,color)
        a.text(x+w/2,y+h+60,'Horizontal pitch location (in, original tracking sign)',24,color=SLATE,align='center')
    a.para(50,914,'Y = (pitch height − recorded zone bottom) / recorded zone height. Rectangle: 17-inch plate width, normalized bottom/top 0/1. The reconstruction also uses a 1.45-inch ball radius; rectangle alone is not an official ABS verdict boundary.',1700,25,color=SLATE)
    a.save();d=pymupdf.open(G/'correction_locations_retained_excluded.pdf');d[0].get_pixmap(matrix=pymupdf.Matrix(1,1)).save(G/'correction_locations_retained_excluded.png')

def standalone(name,w,h,func):
    a=Art(F/name,w,h);func(a,26,26,w-52,h-52);a.save()
    d=pymupdf.open(F/(name+'.pdf'));d[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(F/(name+'.png'))

def poster():
    a=Art(OUT/'poster_abs_story_revision',2880,2160)
    lx,mx,rx=64,872,2000;lw,mw,rw=760,1080,816
    a.group('header-and-main-takeaway')
    a.text(lx,38,'The Last Challenge',76,True,NAVY)
    a.text(2816,70,'Aryan Moore   Princeton University   STC 220',28,color=SLATE,align='right')
    a.text(lx,141,'How challenge availability and comparable situations change the ABS comparison',32)
    a.text(lx,213,'Comparable situations retain 88.5% of defensive opportunities, but only 11.0% of successful challenges.',37,True,RED,body=True)
    a.line(64,296,2816,296,NAVY,2)
    a.endgroup()

    a.group('question-1-read-down')
    heading(a,lx,340,'1  What changes with one left?',lw)
    mechanics(a,lx,419,lw)
    a.para(lx,594,'Hypothesis: teams may become more selective with only one challenge remaining.',lw,27,bold=True)
    a.text(lx,692,'2026 regulation: 1,339 explored games',27,True,NAVY)
    a.text(lx,736,'188,289 eligible tracked called pitches',30,True,NAVY)
    a.text(lx,779,'58,503 batting; 129,786 defense',25,color=SLATE)
    baseline(a,lx,844,lw,850)
    a.para(lx,1713,'Adjusted rates are point estimates. Changes are one minus two with 95% clustered intervals. Success changes use percentage points. Batting success remains uncertain.',lw,25,color=SLATE)
    a.para(lx,1848,'Opportunity: eligible tracked called strike (batting) or called ball (defense). Success: official overturn. Overlap weights emphasize situations represented in both groups [4].',lw,25)
    a.para(lx,1980,'483 games reserved for validation remain excluded.',lw,25,bold=True)
    a.endgroup()

    a.group('question-2-primary-read-down')
    heading(a,mx,340,'2  Which situations remain comparable?',mw)
    a.para(mx,423,'To compare similar situations, pitches must share inning, count and batter stance, with similar score differences and distances from the estimated strike zone. A situation stays only if both challenge groups have at least 5 opportunities from at least 3 games.',mw,27)
    retained(a,mx,601,mw,510)
    a.para(mx,1156,'A large retained pitch sample can contain very few of the successful challenges.',mw,30,bold=True)
    counts(a,mx,1272,mw,540)
    a.para(mx,1841,'0–0: 181/482 successes retained (37.6%). All other counts: 17/1,317 retained (1.3%).',mw,28,bold=True)
    a.para(mx,1950,'The 0–0 share of successes rises from 26.8% before restriction to 91.4% after. This is a change in event composition.',mw,25,color=SLATE)
    a.endgroup()

    a.group('question-3-read-down')
    heading(a,rx,340,'3  How does the estimate change?',rw)
    change(a,rx,423,rw,578)
    a.text(rx,1030,'Supporting weights on comparable pitches',25,True)
    for i,(key,label) in enumerate([('matched_refit_overlap','Refitted model'),('strict_cell_weighting','Cell weights')]):
        r=next(z for z in D['bridge'] if z['method']==key)
        a.text(rx,1072+i*34,f'{label}: {signed(r["estimate"])} {bracket(r)}',24,color=SLATE)
    sensitive(a,rx,1182,rw,510)
    a.para(rx,1696,'Minimums are pitches per situation in each group; all require ≥3 games. Wider bins merge half-inch bands. Innings group 1–3, 4–6, 7–9. Score pooling ignores score bands.',rw,22,color=SLATE)
    a.para(rx,1818,'All nine point estimates are closer to zero. A zero association is not established.',rw,26,bold=True)
    a.para(rx,1914,'Each estimate describes a different comparison population. Restriction changes the question; it does not automatically invalidate either estimate.',rw,25)
    a.endgroup()

    a.group('scientific-limits-and-references')
    a.line(64,2032,2816,2032,NAVY,1.4)
    a.text(64,2051,'Exploratory associations. Prior failures determine challenges remaining; causal scarcity effects are unidentified. Eligibility and geometry use proxies. CIs condition on support and preprocessing.',20,color=SLATE)
    a.text(64,2083,'[1] Prior conservation: Lee et al. (2026), §6.3.3. arxiv.org/html/2609.25525v1',17,color=SLATE)
    a.text(64,2107,'[2] Challenge policy: Pipping-Gamón et al. (2026), §5.2. arxiv.org/html/2610.39452',17,color=SLATE)
    a.text(1510,2083,'[3] MLB Baseball Savant. baseballsavant.mlb.com/abs-metrics-documentation',17,color=SLATE)
    a.text(1510,2107,'[4] Li, Morgan & Zaslavsky (2018), JASA. doi.org/10.1080/01621459.2016.1260466',17,color=SLATE)
    a.endgroup();a.save()
    (R/'layout.json').write_text(json.dumps({'dimensions_inches':[40,30],'font':'Arial','text':a.text_records,'body_words':len(a.body),'primary_visual':'retention of opportunities, requests and successful challenges','reading_order':'down question 1, down question 2, down question 3'},indent=2)+'\n')
    (OUT/'poster_content.txt').write_text('\n'.join(z['text'] for z in a.text_records)+'\n')
    d=pymupdf.open(OUT/'poster_abs_story_revision.pdf')
    d[0].get_pixmap(matrix=pymupdf.Matrix(200/72,200/72)).save(OUT/'poster_abs_story_revision_preview.png')
    d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
    for name,rect in [('left',pymupdf.Rect(44,326,840,2025)),('center',pymupdf.Rect(824,326,1970,2025)),('right',pymupdf.Rect(1980,326,2835,2025))]:
        d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
    print('Built story revision, five primary figures, compact mechanics and separate location diagnostic.')

if __name__=='__main__':
    standalone('01_absolute_rates_and_changes',812,925,baseline)
    standalone('02_primary_event_retention',1132,573,retained)
    standalone('03_count_specific_retention',1132,620,counts)
    standalone('04_before_after_association',868,660,change)
    standalone('05_nine_comparison_rules',868,590,sensitive)
    geometry()
    poster()
