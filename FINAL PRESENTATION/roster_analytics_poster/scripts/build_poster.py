"""Build one editable vector SVG and one print PDF from the same primitives.

Run with analysis/.venv/bin/python. PDF fonts are embedded Arial TrueType.
The SVG contains real editable text and vector chart marks, no rasterized panels.
"""
from pathlib import Path
from xml.sax.saxutils import escape
import hashlib
import json
import math
import re
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
import pymupdf

OUT=Path(__file__).resolve().parents[1]
R=OUT/'results'
B=OUT/'build'
F=OUT/'figures'
for p in [B,F]:p.mkdir(exist_ok=True)
FONT_DIR=Path('/System/Library/Fonts/Supplemental')
for name,file in [('Arial','Arial.ttf'),('Arial-Bold','Arial Bold.ttf'),('Arial-Italic','Arial Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/file)))
INK='#19252D'
ACCENT='#632537'
MUTED='#59656D'
GRAY='#8C969D'
LIGHT='#E7EBED'
RULE='#CCD2D5'
BG='#FFFFFF'

def read(name):return json.loads((R/(name+'.json')).read_text())
summary=read('summary')
board=read('board')
drafted=read('drafted_players')
hist=read('historical_teams')
budgets=read('budgets')
lineup=read('lineup')
pitch_roles=read('pitching_roles')

class Art:
    def __init__(self,path,w,h):
        self.path=path;self.w=w;self.h=h
        self.c=canvas.Canvas(str(path.with_suffix('.pdf')),pagesize=(w,h),pageCompression=1,initialFontName='Arial',initialFontSize=25)
        self.c.setTitle('Building a rotation under a $3M cap')
        self.c.setAuthor('Caleb Rosenfeld and Aryan Moore')
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w/72:g}in" height="{h/72:g}in" viewBox="0 0 {w} {h}" role="img" aria-labelledby="poster-title poster-description">',
                  '<title id="poster-title">Building a rotation under a $3M cap</title>',
                  '<desc id="poster-description">Texas A&amp;M acquired three of its four top-ranked pitchers and completed a 34-player roster under the course NIL cap. Descriptive evidence from a semi-fictional SEC draft.</desc>']
        self.text_records=[]
        self.body_words=[]
        self.rect(0,0,w,h,BG)
    def rect(self,x,y,w,h,fill=None,stroke=None,sw=1):
        self.c.setFillColor(HexColor(fill or BG));self.c.setStrokeColor(HexColor(stroke or fill or BG));self.c.setLineWidth(sw)
        self.c.rect(x,self.h-y-h,w,h,fill=int(bool(fill)),stroke=int(bool(stroke)))
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')
    def line(self,x1,y1,x2,y2,color=RULE,sw=1):
        self.c.setStrokeColor(HexColor(color));self.c.setLineWidth(sw);self.c.line(x1,self.h-y1,x2,self.h-y2)
        self.svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"/>')
    def dot(self,x,y,r,fill,stroke=None,sw=1):
        self.c.setFillColor(HexColor(fill));self.c.setStrokeColor(HexColor(stroke or fill));self.c.setLineWidth(sw)
        self.c.circle(x,self.h-y,r,stroke=int(bool(stroke)),fill=1)
        self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')
    def text(self,x,y,t,size=26,bold=False,color=INK,align='left',italic=False,body=False,knockout=False):
        t=str(t);font='Arial-Bold' if bold else 'Arial-Italic' if italic else 'Arial'
        width=pdfmetrics.stringWidth(t,font,size)
        left=x-width if align=='right' else x-width/2 if align=='center' else x
        assert left>=-0.1 and left+width<=self.w+.1,(t,left,width,self.w)
        assert y>=0 and y+size<=self.h+.1,(t,y,size)
        if knockout:self.rect(left-3,y-2,width+6,size+4,BG)
        self.c.setFillColor(HexColor(color));self.c.setFont(font,size);self.c.drawString(left,self.h-y-size*.81,t)
        self.svg.append(f'<text x="{left}" y="{y+size*.81}" font-family="Arial" font-size="{size}" font-weight="{700 if bold else 400}" font-style="{"italic" if italic else "normal"}" fill="{color}">{escape(t)}</text>')
        self.text_records.append({'text':t,'x':left,'y':y,'width':width,'height':size,'font_size':size})
        if body:self.body_words.extend(t.split())
    def para(self,x,y,t,width,size=26,leading=None,color=INK,bold=False,body=True):
        leading=leading or size*1.3
        words=t.split();line='';lines=[];font='Arial-Bold' if bold else 'Arial'
        for word in words:
            cand=(line+' '+word).strip()
            if pdfmetrics.stringWidth(cand,font,size)>width:
                assert line;lines.append(line);line=word
            else:line=cand
        if line:lines.append(line)
        for line in lines:
            self.text(x,y,line,size,bold,color,body=body);y+=leading
        return y
    def save(self):
        self.c.showPage();self.c.save()
        self.path.with_suffix('.svg').write_text('\n'.join(self.svg+['</svg>']))

def smalltitle(a,x,y,t,w):
    a.text(x,y,t,32,True)
    a.line(x,y+48,x+w,y+48,RULE,1.3)

def axes(a,x,y,w,h,xticks,yticks,xmax,ymin,ymax,xlabel,ylabel):
    # Horizontal y-label avoids small rotated print type.
    a.text(x,y-34,ylabel,22,color=MUTED)
    for value,label in yticks:
        yy=y+h-(value-ymin)/(ymax-ymin)*h
        a.line(x,yy,x+w,yy,LIGHT,1)
        a.text(x-16,yy-10,label,21,color=MUTED,align='right')
    for value,label in xticks:
        xx=x+value/xmax*w
        a.line(xx,y+h,xx,y+h+7,RULE,1.2)
        a.text(xx,y+h+17,label,21,color=MUTED,align='center')
    a.line(x,y+h,x+w,y+h,INK,1.1)
    a.text(x+w/2,y+h+53,xlabel,22,color=MUTED,align='center')
    return lambda v:x+v/xmax*w,lambda v:y+h-(v-ymin)/(ymax-ymin)*h

def history(a,x,y,w,h):
    a.text(x,y,'01  Starting point',22,True,color=ACCENT)
    px=x+64;py=y+76;pw=w-95;ph=h-155
    fx,fy=axes(a,px,py,pw,ph,[(0,'$0'),(1e6,'$1M'),(2e6,'$2M'),(3e6,'$3M')],
               [(40,'40%'),(60,'60%'),(80,'80%')],3.15e6,30,90,'2026 roster NIL commitment','All-game winning percentage')
    for r in hist:
        selected=r['team']=='Texas A&M'
        a.dot(fx(r['nil']),fy(r['win_pct']),8 if selected else 5.5,ACCENT if selected else GRAY,INK if selected else None)
    for name,dx,dy in [('Texas A&M',18,-31),('Georgia',-12,-28)]:
        r=next(r for r in hist if r['team']==name)
        a.line(fx(r['nil']),fy(r['win_pct']),fx(r['nil'])+dx*.8,fy(r['win_pct'])+dy+9,ACCENT if name=='Texas A&M' else MUTED,.8)
        a.text(fx(r['nil'])+dx,fy(r['win_pct'])+dy,name,22,name=='Texas A&M',ACCENT if name=='Texas A&M' else MUTED,align='right' if dx<0 else 'left')

def scoreplot(a,x,y,w,h,metric):
    pitcher=metric=='Mix'
    pool=[r for r in board if r['metric']==metric and r['sample']=='Qualified']
    chosen={r['player'] for r in drafted if r['metric']==metric and r['sample']=='Qualified'}
    a.text(x,y,('02  Pitching acquisitions' if pitcher else '03  Hitting acquisitions'),22,True,color=ACCENT)
    a.text(x+w,y,f'n = {len(pool)} qualified board players',21,color=MUTED,align='right')
    px=x+66;py=y+80;pw=w-105;ph=h-160
    xmax=420000 if pitcher else 780000
    fx,fy=axes(a,px,py,pw,ph,([(0,'$0'),(1e5,'$100K'),(2e5,'$200K'),(3e5,'$300K'),(4e5,'$400K')] if pitcher else
              [(0,'$0'),(2e5,'$200K'),(4e5,'$400K'),(6e5,'$600K')]),
              [(0,'0'),(1,'1'),(2,'2'),(3,'3'),(4,'4')],
              xmax,0,4.65 if pitcher else 4.2,'Player NIL commitment',('Internal Mix score (higher ranks better)' if pitcher else 'Internal Bat score (higher ranks better)'))
    for r in pool:
        if r['player'] not in chosen:a.dot(fx(r['nil']),fy(r['score']),5.3,GRAY)
    for r in pool:
        if r['player'] in chosen:a.dot(fx(r['nil']),fy(r['score']),9,ACCENT,INK,1)
    offsets=({'Kade Anderson':(17,-53),'Gage Jump':(-20,-26),'Zach Root':(20,-5),
              'Chase Shores':(19,-23),'Pico Kohn':(18,-8),'Greg Farone':(18,17),'Riley Quick':(18,14)} if pitcher else
             {'Andrew Fischer':(18,-26),'Gavin Casas':(20,-8),'Wehiwa Aloy':(18,14),'Billy Amick':(18,-37)})
    for name,(dx,dy) in offsets.items():
        r=next(r for r in pool if r['player']==name)
        label=name
        xx=fx(r['nil']); yy=fy(r['score'])
        a.line(xx,yy,xx+dx*.7,yy+dy+11,ACCENT,.9)
        a.text(xx+dx,yy+dy,label,23,True,color=ACCENT,align='right' if dx<0 else 'left',knockout=True)
    # Shape and outline distinguish acquisitions without relying on hue.
    a.dot(x+w-365,y+40,7,ACCENT,INK)
    a.text(x+w-350,y+29,'Texas A&M drafted',20,color=ACCENT)
    a.dot(x+w-112,y+40,4.8,GRAY)
    a.text(x+w-98,y+29,'Others',20,color=MUTED)

def budgetplot(a,x,y,w,h):
    a.text(x,y,'04  Six teams, one $3M cap',22,True,color=ACCENT)
    yy=y+47
    for xx,label,fill in [(x,'Retained',GRAY),(x+180,'Drafted',ACCENT),(x+360,'Unspent',BG)]:
        a.rect(xx,yy,20,18,fill,INK if fill==BG else None)
        a.text(xx+30,yy-2,label,20,color=MUTED)
    labelwidth=200;px=x+labelwidth;pw=w-labelwidth-100;py=y+100
    for i,b in enumerate(sorted(budgets,key=lambda r:r['total'],reverse=True)):
        yy=py+i*47
        tamu=b['team']=='Texas A&M'
        a.text(px-18,yy+3,b['team'],22,tamu,ACCENT if tamu else INK,align='right')
        cursor=px
        for key,fill in [('retained',GRAY),('drafted',ACCENT),('remaining',BG)]:
            ww=b[key]/3000000*pw;a.rect(cursor,yy,ww,28,fill);cursor+=ww
        a.rect(px,yy,pw,28,None,INK if tamu else RULE,1.4 if tamu else .7)
        a.text(px+pw+14,yy+4,f"${b['remaining']/1000:g}K",20,tamu,color=ACCENT if tamu else MUTED)
    for value,label in [(0,'$0'),(1e6,'$1M'),(2e6,'$2M'),(3e6,'$3M')]:
        xx=px+value/3e6*pw
        a.text(xx,py+6*47+2,label,20,color=MUTED,align='center')
    a.text(px+pw+10,py-34,'Left',20,color=MUTED)

def depth(a,x,y,w,h):
    a.text(x,y,'05  Submitted lineup and pitching roles',22,True,color=ACCENT)
    a.text(x,y+42,'Position / role',21,color=MUTED)
    a.text(x+225,y+42,'Player',21,color=MUTED)
    a.text(x+w-8,y+42,'R / D',21,color=MUTED,align='right')
    rows=[(r['position'],r['starter'],r['acquisition']) for r in lineup]
    rotation=[r for r in pitch_roles if r['role'] in ['Friday starter','Saturday starter','Sunday starter','Midweek starter']]
    rows += [(r['role'].replace(' starter',''),r['player'],'Drafted') for r in rotation]
    rows += [('Closer','Clayton Freshcorn','Retained')]
    yy=y+80
    for i,(pos,name,acq) in enumerate(rows):
        if i==9:yy+=17
        a.line(x,yy-6,x+w,yy-6,RULE,.6)
        a.text(x,yy,pos,24,color=MUTED)
        a.text(x+225,yy,name,25,acq=='Drafted',ACCENT if acq=='Drafted' else INK)
        a.text(x+w-12,yy,'D' if acq=='Drafted' else 'R',23,color=MUTED,align='right')
        yy+=36
    a.text(x,yy+5,'R = retained. D = drafted. Lineup shown vs right-handers.',21,color=MUTED)
    a.text(x,yy+34,'Platoon and backup assignments remain in the source chart.',21,color=MUTED)

def standalone(name,w,h,func,*args):
    a=Art(F/name,w,h);func(a,24,24,w-48,h-48,*args);a.save()
    d=pymupdf.open(F/(name+'.pdf'))
    d[0].get_pixmap(matrix=pymupdf.Matrix(2,2)).save(F/(name+'.png'))

def poster():
    a=Art(OUT/'poster_roster_analytics',2880,2160)
    lx,cx,rx=72,828,1968
    lw,cw,rw=696,1080,840
    a.rect(72,55,12,39,ACCENT)
    a.text(104,61,'PRINCETON UNIVERSITY   STC 220',24,True,color=ACCENT)
    a.text(72,119,'Building a rotation under a $3M cap',88,True)
    a.text(76,229,'Quantitative player evaluation and NIL allocation in a semi-fictional SEC draft',33,color=MUTED)
    a.text(76,287,'Caleb Rosenfeld and Aryan Moore',31,True)
    a.line(72,347,2808,347,INK,2)
    a.text(76,374,'Texas A&M acquired three of our four top-ranked pitchers',43,True,color=ACCENT,body=True)
    a.text(76,431,'and completed a 34-player roster $25K under budget.',43,True,color=ACCENT,body=True)

    smalltitle(a,lx,538,'Choose a flexible starting point',lw)
    yy=a.para(lx,606,'Could an affordable core fund an elite rotation? We screened 16 SEC rosters and chose Texas A&M first. The draft required 34 players under a $3M name, image and likeness (NIL) cap.',lw,26)
    history(a,lx,yy+35,lw,425)
    yy=a.para(lx,yy+465,'Texas A&M started at 41-16 with $775K committed. That combination supported our choice. Spending and wins are descriptive, with no causal interpretation. Records include all games, not only SEC play.',lw,25)
    smalltitle(a,lx,yy+44,'Evaluate talent, then price',lw)
    yy+=112
    for heading,body in [
        ('Initial screen','Early scores used OPS, power, ERA, WHIP and K/BB. Qualification required 100 AB for hitters or 30 IP for pitchers.'),
        ('Draft-day rankings','Bat blended expected total bases per PA (xTB/PA) and HR/PA at 82/18. Mix blended a pitch-based estimate with xTB/PA at 68/32.'),
        ('Pitch context and reliability','Group pitches by type, speed and location, then shrink using n/(n + 150). The final board flags qualified samples at 80 PA or 15 IP.'),
        ('Decision rule','Prioritize two elite starters early, then catching and outfield talent. Fielding served as a tiebreaker. Internal rankings are not projected wins.')]:
        a.text(lx,yy,heading,27,True);yy=a.para(lx,yy+40,body,lw,25)+17
    assert yy<2040,yy

    smalltitle(a,cx,538,'Buy pitching across the price range',cw)
    yy=a.para(cx,606,'Anderson, Jump and Root cost $730K combined. Four other drafted pitchers cost $170K. Seven pitching additions used $900K of the $2.555M draft spend.',cw,27)
    scoreplot(a,cx,yy+29,cw,530,'Mix')
    yy+=590
    a.para(cx,yy,'The direct draft log records pitchers in three of our first four selections. Scores and prices guided choices, while opponent selections and positional needs constrained availability.',cw,25)
    scoreplot(a,cx,yy+143,cw,445,'Bat')
    yy+=615
    a.para(cx,yy,'Nine drafted hitters cost $1.655M. Gavin Casas supplied a qualified bat at $0 NIL. Hunter Ensley had no board score, so he remains in the roster and payroll but is absent from this plot.',cw,25)

    smalltitle(a,rx,538,'Spend to complete the roster',rw)
    budgetplot(a,rx,606,rw,435)
    yy=a.para(rx,1042,'We retained 18 players at $420K and added 16 at $2.555M. The completed roster uses 99.2% of the cap. Only $25K remains for later adjustments.',rw,25)
    depth(a,rx,yy+30,rw,685)
    yy+=715
    a.text(rx,yy,'What this establishes',29,True)
    a.para(rx,yy+43,'We executed the pitching priority and filled every starting position. Competitive success awaits simulation. Scores omit some players and do not prove future value. One backup-reliever slot remains unnamed.',rw,25)

    a.line(72,2050,2808,2050,INK,1.2)
    a.text(72,2072,'Sources: FictionalSEC2026 course workbook; Team Proposal; Nov. 30 Draft Plan; internal Big Board and official STC220 Depth Charts, Dec. 6 snapshot.',18,color=MUTED)
    a.text(72,2107,'Scope: 16 historical teams, 789 draft-board entries and six final 34-player rosters. Prices and rosters belong to a semi-fictional teaching exercise.',18,color=MUTED)
    a.save()
    (R/'poster_layout.json').write_text(json.dumps({'dimensions_inches':[40,30],'body_word_count':len(a.body_words),
       'text':a.text_records,'figures':5,'all_vector':True,'editable_svg_text':True,'font':'Arial'},indent=2)+'\n')
    (OUT/'poster_content.txt').write_text('\n'.join(t['text'] for t in a.text_records)+'\n')
    d=pymupdf.open(OUT/'poster_roster_analytics.pdf')
    d[0].get_pixmap(matrix=pymupdf.Matrix(200/72,200/72)).save(OUT/'poster_roster_analytics_preview.png')
    d[0].get_pixmap(matrix=pymupdf.Matrix(.55,.55)).save(B/'poster_overview.png')
    for name,rect in [('left',pymupdf.Rect(55,515,795,2040)),('center',pymupdf.Rect(810,515,1925,2040)),('right',pymupdf.Rect(1945,515,2825,2040))]:
        d[0].get_pixmap(matrix=pymupdf.Matrix(1,1),clip=rect).save(B/(name+'_closeup.png'))

if __name__=='__main__':
    standalone('01_historical_spending',744,485,history)
    standalone('02_pitcher_acquisitions',1128,618,scoreplot,'Mix')
    standalone('03_hitter_acquisitions',1128,493,scoreplot,'Bat')
    standalone('04_budget_comparison',888,483,budgetplot)
    standalone('05_submitted_depth_chart',888,745,depth)
    poster()
    print('Built five vector figures, editable SVG, embedded-font PDF and 200 dpi preview.')
