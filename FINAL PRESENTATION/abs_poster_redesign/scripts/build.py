"""A three-column ABS poster, read DOWN each column then across.

Existing audited numerical results only. Six editable vector figures.
"""
from pathlib import Path
import json
import pymupdf
from drawing import *

OUT=Path(__file__).resolve().parents[1]
R=OUT/'results';F=OUT/'figures';B=OUT/'build'
for p in [F,B]:p.mkdir(exist_ok=True)
D=json.loads((R/'chart_data.json').read_text())

def paneltitle(a,x,y,t):a.text(x,y,t,30,True,NAVY)

def bank(a,x,y,w,h):
    a.group('figure-1-shared-bank')
    a.text(x,y,'Automated Ball-Strike System (ABS)',29,True)
    a.text(x,y+43,'Teams start with two, shared by batting and defense.',27)
    xx=x+83;yy=y+136
    a.point(xx,yy,41,NAVY,open=True);a.text(xx,yy-27,'2',56,True,NAVY,align='center')
    a.point(x+w-83,yy,41,RED,open=True);a.text(x+w-83,yy-27,'1',56,True,RED,align='center')
    a.arrow(xx+62,yy,x+w-145,yy,RED,3)
    a.text(x+w/2,yy-45,'Failed review',27,True,RED,align='center')
    a.text(x+w/2,yy+19,'uses one',26,color=RED,align='center')
    a.text(x,y+210,'An overturn preserves the current balance.',27)
    a.endgroup()

def outcomes(a,x,y,w,h):
    a.group('figure-2-three-outcomes')
    a.text(x,y,'One remaining minus two remaining',29,True)
    a.text(x,y+43,'Overlap-weighted differences, 95% intervals',26,color=SLATE)
    panels=[('request','Challenge requests',(-23,3),[-20,-10,0],'Requests per 1,000 opportunities'),
            ('success','Success among requests',(-5,17),[0,5,10,15],'Percentage points'),
            ('yield','Successful corrections',(-10,2),[-8,-4,0],'Corrections per 1,000 opportunities')]
    for j,(outcome,title,(lo,hi),ticks,unit) in enumerate(panels):
        top=y+111+j*251
        a.text(x,top,title,29,True)
        fx=forest_axes(a,x+155,top+51,w-284,112,lo,hi,ticks,unit,23)
        for k,(role,label,color,shape) in enumerate([('Batter','Batting',NAVY,'circle'),('Defense','Defense',RED,'diamond')]):
            row=next(r for r in D['primary'] if r['role']==role and r['outcome']==outcome+'_difference')
            yy=top+74+k*61
            a.text(x,yy-13,label,27,k==1,color)
            interval(a,fx,yy,row,color,shape)
            a.text(x+w,yy-16,f"{row['estimate']:+.2f}".replace('-','−'),29,True,color,align='right')
    a.endgroup()

def retention(a,x,y,w,h):
    a.group('figure-3-event-retention')
    a.text(x,y,'The reference rule retains pitches, loses events',30,True,NAVY)
    px=x+255;pw=w-407
    for i,(key,label,color) in enumerate([('opportunities','Opportunities',SLATE),('requests','Review requests',NAVY),('corrections','Corrections',RED)]):
        row=D['retention'][key];pct=100*row['kept']/row['total'];yy=y+90+i*122
        a.text(x,yy+1,label,27,True,color)
        a.rect(px,yy,pw,38,'#E6E8E8')
        a.rect(px,yy,pw*pct/100,38,color)
        a.text(x+w,yy-10,f'{pct:.1f}%',50,True,color,align='right')
        a.text(px,yy+50,f"{row['kept']:,} / {row['total']:,}",25,color=SLATE)
    for tick in [0,50,100]:
        xx=px+pw*tick/100
        a.text(xx,y+411,f'{tick}%',23,color=SLATE,align='center')
    a.text(px+pw/2,y+448,'Share of each original total retained',24,color=SLATE,align='center')
    a.endgroup()

def bridge(a,x,y,w,h):
    a.group('figure-4-fixed-fit-bridge')
    a.text(x,y,'The estimate changes before refitting',30,True,NAVY)
    a.text(x,y+44,'Defensive correction yield: one minus two',26,color=SLATE)
    fx=forest_axes(a,x+290,y+101,w-408,330,-8,1,[-8,-6,-4,-2,0],'Corrections per 1,000 opportunities',24)
    config=[('full_overlap',['All rows','overlap weights'],NAVY,'circle',False),
            ('full_fit_matched_target',['Shared rows','same fitted function'],RED,'diamond',False),
            ('matched_refit_overlap',['Shared rows','refitted overlap'],SLATE,'circle',True),
            ('strict_cell_weighting',['Shared rows','cell weights'],SLATE,'circle',True)]
    for i,(method,labels,color,shape,op) in enumerate(config):
        row=next(r for r in D['bridge'] if r['method']==method);yy=y+136+i*84
        for j,line in enumerate(labels):a.text(x,yy-28+j*31,line,25,i==1,color)
        interval(a,fx,yy,row,color,shape,op)
        a.text(x+w,yy-16,f"{row['estimate']:+.2f}".replace('-','−'),30,True,color,align='right')
    a.endgroup()

def countmix(a,x,y,w,h):
    a.group('figure-5-count-composition')
    a.text(x,y,'Retained corrections cluster at 0–0',30,True,NAVY)
    px=x+235;pw=w-255
    for i,r in enumerate(D['count_composition']):
        yy=y+91+i*128;pct=100*r['first_pitch']/r['total']
        lab=['All defensive','corrections'] if i==0 else ['Retained','corrections']
        for j,t in enumerate(lab):a.text(x,yy-7+j*32,t,27,i==1)
        a.rect(px,yy,pw*pct/100,55,RED)
        a.rect(px+pw*pct/100,yy,pw*(1-pct/100),55,NAVY)
        a.text(px+pw*pct/200,yy+9,f'{pct:.1f}%',31,True,'#FFFFFF',align='center')
        a.text(px,yy+68,f"0–0 count: {r['first_pitch']:,} / {r['total']:,}",25,color=SLATE)
    a.rect(x+236,y+341,22,18,RED);a.text(x+270,y+335,'0–0 count',25)
    a.rect(x+490,y+341,22,18,NAVY);a.text(x+524,y+335,'Other counts',25)
    a.endgroup()

RULE_LABELS={'F5':'Original F5','F3':'Minimum 3','F10':'Minimum 10','M3':'Wider bins, n=3','M5':'Wider bins, n=5',
             'M10':'Wider bins, n=10','I5':'Inning bands','S5':'Score pooled','IM5':'Bins + inning bands'}
def sensitivity(a,x,y,w,h):
    a.group('figure-6-support-sensitivity')
    a.text(x,y,'Attenuation persists across nine rules',30,True,NAVY)
    a.text(x,y+43,'Same fitted function; restricted defensive targets',25,color=SLATE)
    px=x+265;pw=w-365;py=y+144;ph=421
    fx=lambda v:px+(v+7.2)/8.4*pw
    full=next(r for r in D['bridge'] if r['method']=='full_overlap')
    a.rect(fx(full['ci_low']),py-18,fx(full['ci_high'])-fx(full['ci_low']),ph+29,'#E5E7E8')
    a.line(fx(full['estimate']),py-18,fx(full['estimate']),py+ph+11,SLATE,1.7,[6,5])
    for v in [-6,-4,-2,0]:
        xx=fx(v);a.line(xx,py-18,xx,py+ph+11,GRID if v else SLATE,1.2)
        a.text(xx,py+ph+28,str(v).replace('-','−'),24,color=SLATE,align='center')
    for i,key in enumerate(D['rules']):
        row=next(r for r in D['sensitivity'] if r['rule']==key);yy=py+i*50
        color=RED if key=='F5' else NAVY
        a.text(x,yy-12,RULE_LABELS[key],25,key=='F5',color)
        interval(a,fx,yy,{'estimate':row['contrast'],'ci_low':row['ci_low'],'ci_high':row['ci_high']},color,'diamond' if key=='F5' else 'circle')
        a.text(x+w,yy-13,f"{row['contrast']:+.2f}".replace('-','−'),26,key=='F5',color,align='right')
    a.text(px+pw/2,py+ph+68,'Corrections per 1,000 opportunities',24,color=SLATE,align='center')
    a.rect(x,y+99,22,18,'#E5E7E8');a.text(x+34,y+94,'Original overlap 95% CI',23,color=SLATE)
    a.text(x+w,y+94,'All rules: ≥3 games per bank',23,color=SLATE,align='right')
    a.endgroup()

def standalone(name,w,h,func):
    a=Art(F/name,w,h);func(a,26,26,w-52,h-52);a.save()
    p=pymupdf.open(F/(name+'.pdf'))
    p[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(F/(name+'.png'))

def poster():
    a=Art(OUT/'poster_abs_redesigned',2880,2160)
    lx,mx,rx=64,938,1932;lw,mw,rw=820,940,884
    a.group('header')
    a.text(lx,45,'The Last Challenge',74,True,NAVY)
    a.text(lx,139,'Review success, correction yield and the pitches we compare',35,color=INK)
    a.text(lx,204,'Aryan Moore',28,True)
    a.text(2816,205,'Princeton University   STC 220',27,color=SLATE,align='right')
    a.line(64,262,2816,262,NAVY,2.3)
    a.endgroup()

    # Reading order is deliberately columnwise, not rowwise.
    a.group('column-1-read-top-to-bottom')
    heading(a,lx,304,'1  Compare one versus two left',lw)
    a.para(lx,383,'How do request frequency, review success and actual corrections differ with one versus two challenges remaining?',lw,29)
    bank(a,lx,505,lw,250)
    a.text(lx,786,'1,339 games. 188,289 opportunities.',34,True,NAVY)
    a.text(lx,833,'58,503 batting. 129,786 defense.',28,color=SLATE)
    a.para(lx,880,'2026 regulation. Batting opportunities are adverse called strikes; defensive opportunities are called balls. Corrections count official overturns.',lw,27)
    outcomes(a,lx,1020,lw,865)
    a.text(lx,1900,'Within each bank: yield = frequency × success',29,True,NAVY)
    a.para(lx,1949,'Overlap weights reweight measured geometry and game/player context [4]. These estimates describe an overlap target.',lw,26)
    a.endgroup()

    a.group('column-2-read-top-to-bottom')
    heading(a,mx,304,'2  Audit the pitches we retain',mw)
    a.text(mx,383,'Reference shared-cell rule (F5), defense',28,color=SLATE)
    retention(a,mx,438,mw,490)
    yy=a.para(mx,970,'Cells share inning, count/stance, zone-margin bin and score band. Require at least 5 opportunities and 3 games in each bank. The rule uses support, not review outcomes.',mw,27)
    a.para(mx,yy+12,'Margin cutpoints (in): −3, −1, −0.5, 0, 0.5, 1, 3. Score bands: below −2, −2 to +2, above +2.',mw,23,color=SLATE)
    bridge(a,mx,1190,mw,540)
    p=D['paired_change']
    a.text(mx,1770,f"Paired change +{p['estimate']:.2f} [{p['ci_low']:.2f}, {p['ci_high']:.2f}]",39,True,RED,body=True)
    a.para(mx,1833,'Corrections per 1,000 opportunities. Restriction changes the target before refitting the weighting function.',mw,28)
    a.para(mx,1930,'95% working clustered intervals. The restricted CI [−1.07, +0.19] does not establish a zero association.',mw,26,color=SLATE)
    a.endgroup()

    a.group('column-3-read-top-to-bottom')
    heading(a,rx,304,'3  Explain and test the change',rw)
    countmix(a,rx,405,rw,395)
    a.para(rx,809,'This shift describes which correction events survive the restriction, not a newly established change in player behavior.',rw,27)
    sensitivity(a,rx,968,rw,675)
    a.para(rx,1644,'Across all nine rules, 82.1–96.7% of defensive opportunities survive versus 1.8–46.8% of corrections. The exact near-zero result depends on the rule.',rw,28,bold=True)
    a.text(rx,1821,'Report pitches and correction events retained',31,True,NAVY)
    a.para(rx,1876,'Exploratory associations. Prior failures determine inventory, so causal scarcity effects remain unidentified. Geometry and eligibility use proxies. All 483 protected games remain excluded.',rw,26)
    a.endgroup()

    a.group('references')
    a.line(64,2030,2816,2030,NAVY,1.4)
    a.text(64,2049,'Prior work covers conservation [1,2]. Our contribution is the event-coverage audit. Intervals condition on support and preprocessing.',20,color=SLATE)
    a.text(64,2083,'[1] Lee et al. (2026), §6.3.3. arxiv.org/html/2609.25525v1',17,color=SLATE)
    a.text(64,2107,'[2] Pipping-Gamón et al. (2026), §5.2. arxiv.org/html/2610.39452',17,color=SLATE)
    a.text(1510,2083,'[3] MLB Baseball Savant. baseballsavant.mlb.com/abs-metrics-documentation',17,color=SLATE)
    a.text(1510,2107,'[4] Li, Morgan & Zaslavsky (2018), JASA. doi.org/10.1080/01621459.2016.1260466',17,color=SLATE)
    a.endgroup()
    a.save()
    (R/'layout.json').write_text(json.dumps({'dimensions_inches':[40,30],'font':'Arial','text':a.text_records,'body_words':len(a.body),
          'reading_order':'top left to bottom left, top middle to bottom middle, top right to bottom right','figures':6},indent=2)+'\n')
    (OUT/'poster_content.txt').write_text('\n'.join(r['text'] for r in a.text_records)+'\n')
    d=pymupdf.open(OUT/'poster_abs_redesigned.pdf')
    d[0].get_pixmap(matrix=pymupdf.Matrix(200/72,200/72)).save(OUT/'poster_abs_redesigned_preview.png')
    d[0].get_pixmap(matrix=pymupdf.Matrix(.58,.58)).save(B/'overview.png')
    for name,rect in [('left',pymupdf.Rect(45,290,900,2040)),('middle',pymupdf.Rect(920,290,1895,2040)),('right',pymupdf.Rect(1912,290,2836,2040))]:
        d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'.png'))
    print('Rendered redesigned 40 × 30-inch poster, six vector figures and 200 dpi preview.')

if __name__=='__main__':
    for args in [('01_shared_bank',872,307,bank),('02_three_outcomes',872,939,outcomes),('03_event_retention',992,553,retention),
                 ('04_fixed_fit_bridge',992,592,bridge),('05_count_composition',936,448,countmix),('06_support_sensitivity',936,740,sensitivity)]:
        standalone(*args)
    poster()
