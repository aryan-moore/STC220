"""Render the three new documents only; no statistical analysis or data access."""
from pathlib import Path
import re,json
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate,Paragraph,Spacer,PageBreak,
                               Table,TableStyle,Image,KeepTogether)
import pymupdf

BASE=Path(__file__).resolve().parents[1]
FONT=Path('/System/Library/Fonts/Supplemental')
for label,file in [('Body','Times New Roman.ttf'),('BodyBold','Times New Roman Bold.ttf'),
                   ('BodyItalic','Times New Roman Italic.ttf'),('BodyBoldItalic','Times New Roman Bold Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(label,str(FONT/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBoldItalic')
NAVY=colors.HexColor('#193b55');GRAY=colors.HexColor('#52616b')
WIDTH=510

def markup(text):
    for old in ['\u2013','\u2014','\u2212','\u2011','\u2010']:
        text=text.replace(old,'-')
    text=escape(text)
    text=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:
       '<link href="'+m[2]+'" color="#245775">'+m[1]+'</link>' if m[2].startswith('http') else m[1],text)
    text=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',text)
    text=re.sub(r'`([^`]+)`',r'\1',text)
    text=text.replace('Σ_b','Σ<sub>b</sub>')
    return text

def render(stem,kind,expected=None):
    compact=kind=='summary'
    size=10.6 if compact else 11.2
    leading=13.0 if compact else 14.2
    styles={
      'title':ParagraphStyle('title',fontName='BodyBold',fontSize=20 if compact else 22,
            leading=23 if compact else 25,textColor=NAVY,spaceAfter=10),
      'meta':ParagraphStyle('meta',fontName='Helvetica',fontSize=8.7,leading=11,textColor=GRAY,spaceAfter=16),
      'h2':ParagraphStyle('h2',fontName='BodyBold',fontSize=13.5,leading=16,
            textColor=NAVY,spaceBefore=12,spaceAfter=8,keepWithNext=True),
      'h3':ParagraphStyle('h3',fontName='BodyBold',fontSize=11.6,leading=14,
            spaceBefore=9,spaceAfter=6,keepWithNext=True),
      'body':ParagraphStyle('body',fontName='Body',fontSize=size,leading=leading,spaceAfter=8.5,
            alignment=TA_LEFT,allowWidows=0,allowOrphans=0),
      'caption':ParagraphStyle('caption',fontName='BodyItalic',fontSize=9.6,leading=12,
            textColor=GRAY,spaceBefore=6,spaceAfter=8),
      'table':ParagraphStyle('table',fontName='Body',fontSize=9.8 if compact else 10.1,leading=12.2),
      'thead':ParagraphStyle('thead',fontName='BodyBold',fontSize=9.7,leading=11.8,textColor=NAVY),
      'reference':ParagraphStyle('reference',fontName='Body',fontSize=9.6,leading=12,
            leftIndent=9,firstLineIndent=-9,spaceAfter=6),
    }
    def P(text,style='body'):return Paragraph(markup(text),styles[style])
    def footer(c,doc):
        c.saveState();c.setStrokeColor(colors.HexColor('#b8c5cf'));c.line(51,46,561,46)
        c.setFont('Helvetica',8);c.setFillColor(GRAY)
        c.drawString(51,32,'STC 220 | '+{'paper':'Draft paper','proposal':'Research proposal','summary':'Executive summary'}[kind]+' | November 17, 2026')
        c.drawRightString(561,32,str(doc.page))
        if doc.page>1:
            c.setFont('Helvetica',8);c.drawString(51,763,'BOUNDARY MIX AND ABS CORRECTION GAPS')
        c.restoreState()
    blocks=re.split(r'\n\s*\n',(BASE/(stem+'.md')).read_text().strip())
    story=[];i=0
    while i<len(blocks):
        block=blocks[i].strip();i+=1
        if block.startswith('<!-- PAGEBREAK'):
            story.append(PageBreak());continue
        if block.startswith('# '):story.append(P(block[2:],'title'));continue
        if block.startswith('Aryan Moore |'):story.append(P(block,'meta'));continue
        if block.startswith('## '):story.append(P(block[3:],'h2'));continue
        if block.startswith('### '):story.append(P(block[4:],'h3'));continue
        if block.startswith('|'):
            lines=block.splitlines();rows=[]
            for j,line in enumerate(lines):
                if j==1:continue
                cells=[x.strip() for x in line.strip().strip('|').split('|')]
                rows.append([P(x,'thead' if j==0 else 'table') for x in cells])
            cols=len(rows[0])
            widths=[43,70,74,67,112,144] if cols==6 else ([160,175,175] if cols==3 else [WIDTH/cols]*cols)
            t=Table(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8eff4')),
                ('LINEBELOW',(0,0),(-1,0),.6,colors.HexColor('#8ca2b3')),
                ('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#b8c5cf')),
                ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
                ('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
            story.extend([t,Spacer(1,10)]);continue
        if block.startswith('!['):
            m=re.match(r'!\[([^\]]*)\]\(([^)]+)\)',block)
            im=Image(str(BASE/m[2]));ratio=im.imageHeight/im.imageWidth
            im.drawWidth=WIDTH;im.drawHeight=WIDTH*ratio
            items=[Spacer(1,8),im]
            if i<len(blocks) and blocks[i].strip().startswith('*Figure '):
                items.append(P(blocks[i].strip().strip('*'),'caption'));i+=1
            story.append(KeepTogether(items));continue
        if block.startswith('- '):
            for line in block.splitlines():story.append(P(line[2:],'reference'))
            continue
        story.append(P(block.replace('\n',' ')))
    path=BASE/(stem+'.pdf')
    doc=SimpleDocTemplate(str(path),pagesize=letter,leftMargin=51,rightMargin=51,
        topMargin=49 if compact else 51,bottomMargin=60,
        title=(BASE/(stem+'.md')).read_text().splitlines()[0][2:],author='Aryan Moore',
        subject='STC 220 Project A, version 2 instructor review')
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    with pymupdf.open(path) as pdf:
        if expected is not None:assert len(pdf)==expected,(stem,len(pdf),expected)
        if kind=='paper':assert 5<=len(pdf)<=14
        (BASE/'qa'/f'{stem}_text.txt').write_text('\n\n'.join(p.get_text() for p in pdf))
        for j,page in enumerate(pdf):
            page.get_pixmap(matrix=pymupdf.Matrix(1.25,1.25)).save(BASE/'qa'/f'{stem}_page_{j+1:02d}.png')
        result={'file':path.name,'pages':len(pdf),'words':sum(len(p.get_text().split()) for p in pdf)}
    return result

results=[]
for args in [('proposal_v2','proposal',2),('executive_summary_v2','summary',1),('paper_v2','paper',None)]:
    result=render(*args);results.append(result);print(result)
(BASE/'qa/render_manifest.json').write_text(json.dumps(results,indent=2))
