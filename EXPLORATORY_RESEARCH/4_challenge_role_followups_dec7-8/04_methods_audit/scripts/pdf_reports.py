"""Conventional readable reports; editable text and rendered page checks."""
from pathlib import Path
import html,json,re
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
import pymupdf
for name,file in [('AuditTimes','Times New Roman.ttf'),('AuditTimesBold','Times New Roman Bold.ttf')]:
 if name not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont(name,'/System/Library/Fonts/Supplemental/'+file))
styles={
 'title':ParagraphStyle('title',fontName='AuditTimesBold',fontSize=18,leading=21,spaceAfter=13),
 'heading':ParagraphStyle('heading',fontName='AuditTimesBold',fontSize=13.5,leading=16,spaceBefore=10,spaceAfter=7,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='AuditTimes',fontSize=12,leading=14.5,spaceAfter=8),
 'small':ParagraphStyle('small',fontName='AuditTimes',fontSize=10,leading=12,spaceAfter=5),
 'table':ParagraphStyle('table',fontName='AuditTimes',fontSize=10.2,leading=12.2,spaceAfter=0)}
def prose(value):
 # Mechanical spacing, preserving URLs and code/file identifiers.
 value=str(value).replace('SourceA','Source A').replace('SourceE','Source E')
 parts=re.split(r'(https?://\S+|[A-Za-z0-9_./-]+\.(?:csv|json|py|pkl|pdf)(?:\.gz)?)',value)
 for i in range(0,len(parts),2):
  s=parts[i];s=re.sub(r'\b([A-Za-z]{2,})([+-]?\d)',r'\1 \2',s);s=re.sub(r'(\d)([A-Za-z]{2,})\b',r'\1 \2',s);s=re.sub(r',(?=[A-Za-z])',', ',s);s=re.sub(r';(?=\S)','; ',s);parts[i]=s
 return ''.join(parts)
def build(folder,name,pages,label):
 folder=Path(folder);text=[];story=[]
 for k,blocks in enumerate(pages):
  if k:story.append(PageBreak());text.append('\n--- PAGE BREAK ---\n')
  for kind,value in blocks:
   if kind=='table':
    head,rows,width=value;data=[[Paragraph(html.escape(str(s)),styles['table']) for s in r] for r in [head]+rows];t=Table(data,colWidths=width,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),HexColor('#E9ECEF')),('LINEBELOW',(0,0),(-1,0),.6,HexColor('#555555')),('LINEBELOW',(0,1),(-1,-1),.3,HexColor('#D4D9DD')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]));story.extend([t,Spacer(1,8)]);text.append('\n'.join('\t'.join(str(s) for s in r) for r in [head]+rows))
   else:value=prose(value);story.append(Paragraph(html.escape(value),styles[kind]));text.append(value)
 def footer(c,doc):
  c.saveState();c.setFont('AuditTimes',9);c.drawString(72,37,label);c.drawRightString(540,37,str(doc.page));c.restoreState()
 def maker(*a,**kw):kw.update(initialFontName='AuditTimes',initialFontSize=12,invariant=1);return canvas.Canvas(*a,**kw)
 path=folder/(name+'.pdf');SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=72,rightMargin=72,topMargin=62,bottomMargin=64,title=name.replace('_',' ')).build(story,onFirstPage=footer,onLaterPages=footer,canvasmaker=maker);(folder/(name+'.txt')).write_text('\n\n'.join(text)+'\n');d=pymupdf.open(path);preview=folder/'build'/name;preview.mkdir(parents=True,exist_ok=True)
 for j,p in enumerate(d):p.get_pixmap(dpi=110).save(preview/f'page_{j+1:02d}.png')
 return dict(file=path.name,pages=len(d),planned_pages=len(pages),words=sum(len(x.split()) for x in text))
