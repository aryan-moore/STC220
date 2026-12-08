"""Shared vector drawing primitives. PDF and editable SVG use identical geometry."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

FONT_DIR=Path('/System/Library/Fonts/Supplemental')
for name,file in [('Arial','Arial.ttf'),('Arial-Bold','Arial Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/file)))
NAVY='#14263D';BG='#FAFAF7';BLACK='#111111';SLATE=BLACK;RED='#B33A3A';ORANGE='#A84C00';INK=BLACK;GRID='#DCE0E3'

class Art:
    def __init__(self,path,w,h):
        self.path=path;self.w=w;self.h=h;self.text_records=[];self.body=[]
        self.c=canvas.Canvas(str(path.with_suffix('.pdf')),pagesize=(w,h),pageCompression=1,initialFontName='Arial',initialFontSize=28,invariant=1)
        self.c.setTitle('The Last Challenge: ABS review decisions and coverage of successful challenges')
        self.c.setAuthor('Aryan Moore')
        self.svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w/72:g}in" height="{h/72:g}in" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title description">',
                  '<title id="title">The Last Challenge</title>',
                  '<desc id="description">Six sections read down each of three columns: research questions, methods flowchart, adjusted challenge behavior, coverage and sensitivity, an actual challenge and count-specific coverage, and conclusions. Exploratory observational results.</desc>']
        self.rect(0,0,w,h,BG)
    def rect(self,x,y,w,h,fill=None,stroke=None,sw=1):
        self.c.setFillColor(HexColor(fill or BG));self.c.setStrokeColor(HexColor(stroke or fill or BG));self.c.setLineWidth(sw)
        self.c.rect(x,self.h-y-h,w,h,fill=int(bool(fill)),stroke=int(bool(stroke)))
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')
    def line(self,x,y,xx,yy,color=GRID,sw=1,dash=None):
        self.c.setStrokeColor(HexColor(color));self.c.setLineWidth(sw)
        self.c.setDash(dash or [])
        self.c.line(x,self.h-y,xx,self.h-yy)
        self.c.setDash([])
        dd=f' stroke-dasharray="{",".join(map(str,dash))}"' if dash else ''
        self.svg.append(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{color}" stroke-width="{sw}"{dd}/>')
    def polygon(self,pts,fill,stroke=None,sw=1):
        p=self.c.beginPath();p.moveTo(pts[0][0],self.h-pts[0][1])
        for x,y in pts[1:]:p.lineTo(x,self.h-y)
        p.close();self.c.setFillColor(HexColor(fill));self.c.setStrokeColor(HexColor(stroke or fill));self.c.setLineWidth(sw)
        self.c.drawPath(p,fill=1,stroke=int(bool(stroke)))
        self.svg.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in pts)}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')
    def point(self,x,y,r=8,color=NAVY,shape='circle',open=False):
        fill=BG if open else color
        if shape=='diamond':self.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill,color,2)
        else:
            self.c.setFillColor(HexColor(fill));self.c.setStrokeColor(HexColor(color));self.c.setLineWidth(2)
            self.c.circle(x,self.h-y,r,fill=1,stroke=1)
            self.svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="2"/>')
    def arrow(self,x,y,xx,yy,color=NAVY,sw=2):
        self.line(x,y,xx,yy,color,sw)
        # All arrows in this poster run horizontally.
        self.polygon([(xx,yy),(xx-12,yy-7),(xx-12,yy+7)],color)
    def text(self,x,y,t,size=28,bold=False,color=INK,align='left',body=False):
        t=str(t);font='Arial-Bold' if bold else 'Arial'
        width=pdfmetrics.stringWidth(t,font,size)
        left=x-width if align=='right' else x-width/2 if align=='center' else x
        assert left>=-.1 and left+width<=self.w+.1,(t,left,width,self.w)
        assert y>=0 and y+size<=self.h+.1,(t,y,size,self.h)
        self.c.setFillColor(HexColor(color));self.c.setFont(font,size);self.c.drawString(left,self.h-y-size*.81,t)
        self.svg.append(f'<text x="{left}" y="{y+size*.81}" font-family="Arial" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(t)}</text>')
        self.text_records.append(dict(text=t,x=left,y=y,width=width,height=size,font_size=size,color=color,bold=bold))
        if body:self.body.extend(t.split())
    def para(self,x,y,t,width,size=28,leading=None,color=INK,bold=False,body=True):
        leading=leading or size*1.26;lines=[];line='';font='Arial-Bold' if bold else 'Arial'
        for word in t.split():
            cand=(line+' '+word).strip()
            if pdfmetrics.stringWidth(cand,font,size)>width:
                assert line;lines.append(line);line=word
            else:line=cand
        if line:lines.append(line)
        for line in lines:self.text(x,y,line,size,bold,color,body=body);y+=leading
        return y
    def group(self,name):self.svg.append(f'<g id="{name}">')
    def endgroup(self):self.svg.append('</g>')
    def save(self):
        self.c.showPage();self.c.save()
        self.path.with_suffix('.svg').write_text('\n'.join(self.svg+['</svg>']))

def heading(a,x,y,t,w):
    a.text(x,y,t,34,True,NAVY)
    a.line(x,y+51,x+w,y+51,NAVY,1.7)

def forest_axes(a,x,y,w,h,lo,hi,ticks,unit,size=24):
    fx=lambda v:x+(v-lo)/(hi-lo)*w
    for value in ticks:
        xx=fx(value)
        a.line(xx,y,xx,y+h,GRID,1)
        a.text(xx,y+h+16,str(value).replace('-','−'),size,color=SLATE,align='center')
    if lo<0<hi:a.line(fx(0),y,fx(0),y+h,SLATE,1.6)
    a.text(x+w/2,y+h+55,unit,size,color=SLATE,align='center')
    return fx

def interval(a,fx,y,row,color=NAVY,shape='circle',open=False):
    lo,hi=fx(row['ci_low']),fx(row['ci_high'])
    a.line(lo,y,hi,y,color,3.2)
    for xx in [lo,hi]:a.line(xx,y-7,xx,y+7,color,2.3)
    a.point(fx(row['estimate']),y,9,color,shape,open)
