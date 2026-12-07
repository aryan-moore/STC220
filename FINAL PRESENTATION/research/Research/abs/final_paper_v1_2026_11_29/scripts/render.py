"""Render complete Markdown sources; read no data and write only this version."""
from pathlib import Path
import re,json,html,hashlib
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,Image,KeepTogether
import pymupdf
BASE=Path(__file__).resolve().parents[1]
FONT=Path('/System/Library/Fonts/Supplemental')
for label,file in [('Body','Times New Roman.ttf'),('BodyBold','Times New Roman Bold.ttf'),('BodyItalic','Times New Roman Italic.ttf'),('BodyBoldItalic','Times New Roman Bold Italic.ttf')]:
 pdfmetrics.registerFont(TTFont(label,str(FONT/file)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBoldItalic')
NAVY=colors.HexColor('#213e50');GRAY=colors.HexColor('#53616a');WIDTH=500

def markup(s):
 s=s.replace('\u2013','-').replace('\u2014','-').replace('\u2212','-').replace('\u2011','-')
 s=escape(s)
 s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',lambda m:'<link href="'+m[2]+'" color="#245775">'+m[1]+'</link>' if m[2].startswith('http') else m[1],s)
 s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
 s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',s)
 s=re.sub(r'`([^`]+)`',r'<font name="Courier" size="9">\1</font>',s)
 s=s.replace('Σ_k','Σ<sub>k</sub>')
 return s

def render(stem,summary=False):
 body_size=10.2 if summary else 11.25;leading=12.4 if summary else 14.3
 styles={
 'title':ParagraphStyle('title',fontName='BodyBold',fontSize=19 if summary else 23,leading=22 if summary else 26,textColor=NAVY,spaceAfter=9),
 'meta':ParagraphStyle('meta',fontName='Helvetica',fontSize=8.3,leading=11,textColor=GRAY,spaceAfter=11 if summary else 16),
 'h2':ParagraphStyle('h2',fontName='BodyBold',fontSize=13,leading=16,textColor=NAVY,spaceBefore=13,spaceAfter=8,keepWithNext=True),
 'h3':ParagraphStyle('h3',fontName='BodyBold',fontSize=11.5,leading=14.3,textColor=NAVY,spaceBefore=9,spaceAfter=6,keepWithNext=True),
 'body':ParagraphStyle('body',fontName='Body',fontSize=body_size,leading=leading,spaceAfter=6 if summary else 9,allowWidows=0,allowOrphans=0),
 'caption':ParagraphStyle('caption',fontName='BodyItalic',fontSize=9.1,leading=11.4,textColor=GRAY,spaceBefore=5,spaceAfter=10),
 'table':ParagraphStyle('table',fontName='Body',fontSize=9.0 if summary else 9.4,leading=11.1),
 'thead':ParagraphStyle('thead',fontName='BodyBold',fontSize=9,leading=10.8,textColor=NAVY),
 'reference':ParagraphStyle('reference',fontName='Body',fontSize=10.1,leading=13.2,leftIndent=11,firstLineIndent=-11,spaceAfter=8),
 }
 def P(s,style='body'):return Paragraph(markup(s),styles[style])
 def footer(c,doc):
  c.saveState();c.setFillColor(GRAY);c.setFont('Helvetica',8)
  c.drawString(56,29,'STC 220 | '+('Instructor summary' if summary else 'Boundary mix and ABS correction gaps')+' | Exploratory study')
  c.drawRightString(556,29,str(doc.page));c.restoreState()
 blocks=re.split(r'\n\s*\n',(BASE/(stem+'.md')).read_text().strip());story=[];i=0;in_refs=False;table_count=0;pending_table_title=None
 while i<len(blocks):
  b=blocks[i].strip();i+=1
  if b.startswith('<!-- PAGEBREAK'):story.append(PageBreak());continue
  if b.startswith('# '):story.append(P(b[2:],'title'));continue
  if b.startswith('Aryan Moore |'):story.append(P(b,'meta'));continue
  if b.startswith('## '):
   if b=='## References':in_refs=True;story.append(PageBreak())
   elif b=='## Reproducibility statement':in_refs=False
   story.append(P(b[3:],'h2'));continue
  if b.startswith('### '):story.append(P(b[4:],'h3'));continue
  if b.startswith('**Table '):
   pending_table_title=P(b);continue
  if b.startswith('|'):
   lines=b.splitlines();data=[]
   for j,line in enumerate(lines):
    if j==1:continue
    data.append([P(x.strip(),'thead' if j==0 else 'table') for x in line.strip('|').split('|')])
   n=len(data[0]);table_count+=1
   widths=([43,74,70,85,65,81,82] if n==7 else [61,106,106,106,121] if n==5 else [160,170,170] if n==3 else [WIDTH/n]*n)
   assert sum(widths)==WIDTH
   t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
   t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eaf0f3')),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#90a8b7')),('LINEBELOW',(0,-1),(-1,-1),.6,colors.HexColor('#bccbd3')),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
   items=([pending_table_title] if pending_table_title is not None else [])+[t,Spacer(1,6)];pending_table_title=None
   if i<len(blocks) and blocks[i].strip().startswith('*Table '):items.append(P(blocks[i].strip().strip('*'),'caption'));i+=1
   story.append(KeepTogether(items));continue
  if b.startswith('!['):
   m=re.match(r'!\[([^\]]+)\]\(([^)]+)\)',b);im=Image(str(BASE/m[2]));ratio=im.imageHeight/im.imageWidth;im.drawWidth=WIDTH;im.drawHeight=WIDTH*ratio
   items=[Spacer(1,5),im]
   if i<len(blocks) and blocks[i].strip().startswith('*Figure '):items.append(P(blocks[i].strip().strip('*'),'caption'));i+=1
   story.append(KeepTogether(items));continue
  style='caption' if b.startswith('*Table ') else 'reference' if in_refs else 'body'
  p=P(b.replace('\n',' '),style)
  # A presentation table label stays with its table; equations stay together in
  # their three separate display paragraphs through ordinary keep-with-next.
  if b.startswith('**Table '):p.keepWithNext=True
  story.append(p)
 path=BASE/(stem+'.pdf')
 doc=SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=56,rightMargin=56,topMargin=43 if summary else 47,bottomMargin=44 if summary else 48,
 title=(BASE/(stem+'.md')).read_text().splitlines()[0][2:],author='Aryan Moore',subject='STC 220 final exploratory research paper, version 1')
 doc.build(story,onFirstPage=footer,onLaterPages=footer)
 with pymupdf.open(path) as pdf:
  if summary:assert len(pdf)==1,('Summary must be one page',len(pdf))
  text='\n\n'.join(p.get_text() for p in pdf);(BASE/'qa'/(stem+'_text.txt')).write_text(text)
  for old in (BASE/'qa').glob(stem+'_page_*.png'):old.unlink()
  for j,page in enumerate(pdf):page.get_pixmap(matrix=pymupdf.Matrix(1.25,1.25)).save(BASE/'qa'/f'{stem}_page_{j+1:02d}.png')
  result=dict(file=path.name,pages=len(pdf),words=len(text.split()),tables=table_count)
 return result

results=[render('paper'),render('instructor_summary',True)]
(BASE/'qa/render_manifest.json').write_text(json.dumps(results,indent=2)+'\n')
# HTML fallback generated from the same exact Markdown; no alternate manuscript.
try:
 import markdown
 for stem in ['paper','instructor_summary']:
  body=markdown.markdown((BASE/(stem+'.md')).read_text(),extensions=['tables'])
  css='body{font:17px/1.55 Georgia,serif;max-width:1000px;margin:40px auto;padding:0 20px;color:#20333f}h1,h2,h3{color:#213e50}img{display:block;max-width:100%;margin:24px auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{border-bottom:1px solid #ddd;padding:9px;text-align:left}th{background:#eaf0f3}a{color:#245775}code{font-size:13px}'
  (BASE/(stem+'.html')).write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>'+html.escape(stem)+'</title><style>'+css+'</style>'+body+'</html>')
except ImportError:pass
print(json.dumps(results,indent=2))
