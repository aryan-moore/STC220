"""Build PDF, HTML and text from one report source; preserve all analysis inputs."""
from pathlib import Path
import os,sys,json,hashlib,html,re,platform
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent
os.environ['MPLCONFIGDIR']=str(OUT/'build/mplconfig')
sys.path.insert(0,str(Path(__file__).resolve().parent))
from content import build_content
from reportlab.platypus import BaseDocTemplate,PageTemplate,Frame,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether,Flowable
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def register():
 base=Path('/System/Library/Fonts/Supplemental')
 if (base/'Arial.ttf').exists():
  for n,f in [('Body','Arial.ttf'),('BodyBold','Arial Bold.ttf'),('BodyItalic','Arial Italic.ttf')]:pdfmetrics.registerFont(TTFont(n,str(base/f)))
 else:
  import matplotlib.font_manager as fm
  for n,f in [('Body','DejaVu Sans'),('BodyBold','DejaVu Sans:bold'),('BodyItalic','DejaVu Sans:italic')]:pdfmetrics.registerFont(TTFont(n,fm.findfont(f)))
 pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBold')

class Pipeline(Flowable):
 def __init__(self,width):Flowable.__init__(self);self.width=width;self.height=212
 def draw(self):
  c=self.canv;labels=[('Permitted source caches','603 training / 1,339 exploration; reserved outcomes closed'),('Reconstruct the decision','Original adverse call, pre-pitch inventory, official review result'),('Define the population and outcomes','Eligible-opportunity proxy; request, success and correction yield'),('Fit and compare declared models','Simple regression; original weights; separately labeled extensions'),('Audit support, uncertainty and prediction','Target changes, clustered intervals, game folds and calibration')]
  for i,(title,detail) in enumerate(labels):
   y=self.height-36-i*43
   c.setFillColor(colors.HexColor('#eef4f8'));c.setStrokeColor(colors.HexColor('#c3d1dc'));c.roundRect(0,y,self.width,34,5,fill=1,stroke=1)
   c.setFillColor(colors.HexColor('#20364c'));c.setFont('BodyBold',9);c.drawString(12,y+20,title);c.setFont('Body',8.1);c.drawString(12,y+8,detail)
   if i<4:
    c.setStrokeColor(colors.HexColor('#8c9dad'));x=self.width/2;c.line(x,y-2,x,y-8);c.line(x,y-8,x-3,y-5);c.line(x,y-8,x+3,y-5)

class Doc(BaseDocTemplate):
 def __init__(self,path,**kw):
  BaseDocTemplate.__init__(self,path,**kw);self.heading_positions=[]
 def afterFlowable(self,flow):
  if isinstance(flow,Paragraph) and flow.style.name=='Section':
   txt=flow.getPlainText();key='sec'+str(re.match(r'\d+',txt).group(0));self.canv.bookmarkPage(key);self.canv.addOutlineEntry(txt,key,0,False);self.notify('TOCEntry',(0,txt,self.page,key));self.heading_positions.append((txt,self.page))

def build():
 register();sections,sources=build_content();before={p:sha(f) for p,f in sources.items()}
 for p in [OUT/'build',OUT/'sources',OUT/'output/pdf']:p.mkdir(parents=True,exist_ok=True)
 W=A4[0]-90
 styles={
 'Body':ParagraphStyle('Body',fontName='Body',fontSize=10,leading=14,spaceAfter=9,textColor=colors.HexColor('#23374a')),
 'Section':ParagraphStyle('Section',fontName='BodyBold',fontSize=18,leading=22,spaceAfter=15,textColor=colors.HexColor('#173b56'),keepWithNext=True),
 'Sub':ParagraphStyle('Sub',fontName='BodyBold',fontSize=11.3,leading=15,spaceBefore=7,spaceAfter=7,textColor=colors.HexColor('#215f91'),keepWithNext=True),
 'Eq':ParagraphStyle('Eq',fontName='Courier',fontSize=9,leading=13,spaceBefore=2,spaceAfter=10,backColor=colors.HexColor('#f0f5f8'),borderPadding=8,leftIndent=8,rightIndent=8),
 'Note':ParagraphStyle('Note',fontName='BodyItalic',fontSize=9.1,leading=12.5,spaceBefore=2,spaceAfter=10,backColor=colors.HexColor('#f0f4f6'),borderPadding=7,leftIndent=7,rightIndent=7),
 'Source':ParagraphStyle('Source',fontName='Body',fontSize=7.7,leading=10,spaceBefore=7,spaceAfter=4,textColor=colors.HexColor('#627486'),wordWrap='CJK'),
 'Cell':ParagraphStyle('Cell',fontName='Body',fontSize=8.4,leading=11,wordWrap='CJK'),
 'Header':ParagraphStyle('Header',fontName='BodyBold',fontSize=8.3,leading=10.7,wordWrap='CJK'),
 'Cover':ParagraphStyle('Cover',fontName='BodyBold',fontSize=30,leading=35,textColor=colors.HexColor('#173b56'),spaceAfter=18),
 'Deck':ParagraphStyle('Deck',fontName='Body',fontSize=14,leading=20,textColor=colors.HexColor('#536c80'),spaceAfter=16),
 }
 def para(s,style='Body'):return Paragraph(html.escape(str(s)).replace('\n','<br/>'),styles[style])
 def table(b):
  widths=b.get('widths') or [1/len(b['headers'])]*len(b['headers']);widths=[v*W for v in widths]
  data=[[para(x,'Header') for x in b['headers']]]+[[para(x,'Cell') for x in row] for row in b['rows']]
  t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e5eff5')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f7f9fb')]),('LINEBELOW',(0,0),(-1,-1),.35,colors.HexColor('#cfdae2')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]));return t
 story=[Spacer(1,28),para('ABS Challenge Availability','Cover'),para('Statistical Methodology and Reproducibility Report','Deck'),para('Princeton STC220 final project | December 8, 2026'),Spacer(1,10),para('A detailed account of the data construction, estimands, logistic models, overlap weights, common-support diagnostics, clustered inference, spatial analyses, potential value calculations and focused extensions completed for this project.'),Spacer(1,12),Pipeline(W),Spacer(1,18),para('Scope: completed local research through the five focused investigations. All analyses remain exploratory; 483 reserved games are closed. This document introduces no new statistical fit or hypothesis test.','Note'),para('Prepared from versioned project scripts, protocols and saved result tables. Numerical examples are tied to their own target population and uncertainty procedure. The poster and all analysis files are read-only inputs.','Source'),PageBreak(),para('Contents','Section')]
 # Contents has no numeric heading and must not be registered as a section.
 story[-1]=Paragraph('Contents',ParagraphStyle('ContentsTitle',parent=styles['Section']))
 toc=TableOfContents();toc.levelStyles=[ParagraphStyle('TOC',fontName='Body',fontSize=9.4,leading=13,leftIndent=0,firstLineIndent=0,spaceBefore=4,textColor=colors.HexColor('#23374a'))];story.append(toc)
 htmlparts=['<!doctype html><html><head><meta charset="utf-8"><title>ABS Statistical Methodology</title><style>body{font:16px/1.65 system-ui,sans-serif;color:#23374a;max-width:1100px;margin:40px auto;padding:0 25px}h1,h2,h3{line-height:1.25}h2{border-top:2px solid #d8e2ea;padding-top:24px;margin-top:48px;color:#173b56}h3{color:#215f91}.eq{font:14px/1.6 monospace;background:#f0f5f8;padding:14px;white-space:pre-wrap}.note{background:#f0f4f6;padding:14px}.table{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px;line-height:1.4}td,th{padding:10px;border-bottom:1px solid #d1dce5;text-align:left;vertical-align:top}th{background:#e5eff5}.source{font-size:12px;color:#627486;overflow-wrap:anywhere}a{color:#215f91}</style></head><body><h1>ABS Challenge Availability</h1><p>Statistical Methodology and Reproducibility Report | STC220 | December 8, 2026</p><p class="note">Completed analyses only. No new model fitting. All 483 reserved games remain closed.</p><h2>Contents</h2><ol>']
 txt=['ABS CHALLENGE AVAILABILITY','Statistical Methodology and Reproducibility Report','Princeton STC220 | December 8, 2026','Completed analyses only; all findings exploratory; 483 reserved games closed.','']
 for i,s in enumerate(sections):htmlparts.append(f'<li><a href="#s{i+1}">{html.escape(s["title"])}</a></li>')
 htmlparts.append('</ol>')
 for i,s in enumerate(sections):
  story += [PageBreak(),para(s['title'],'Section')];htmlparts.append(f'<h2 id="s{i+1}">{html.escape(s["title"])}</h2>');txt += ['\n'+s['title'],'='*len(s['title'])]
  for b in s['blocks']:
   kind=b['kind']
   if kind in ['paragraph','subheading','equation','note','source']:
    style={'paragraph':'Body','subheading':'Sub','equation':'Eq','note':'Note','source':'Source'}[kind];story.append(para(b['text'],style));txt.append(b['text']+'\n');tag='h3' if kind=='subheading' else ('pre' if kind=='equation' else 'p');cls={'equation':'eq','note':'note','source':'source'}.get(kind,'');htmlparts.append(f'<{tag} class="{cls}">{html.escape(b["text"])}</{tag}>')
   elif kind=='table':
    story += [table(b),Spacer(1,11)];txt += [' | '.join(map(str,b['headers']))]+[' | '.join(map(str,row)) for row in b['rows']]+[''];htmlparts.append('<div class="table"><table><thead><tr>'+''.join('<th>'+html.escape(str(v))+'</th>' for v in b['headers'])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row)+'</tr>' for row in b['rows'])+'</tbody></table></div>')
   elif kind=='reference':
    story.append(Paragraph(html.escape(b['text'])+'<br/><link href="'+html.escape(b['url'],quote=True)+'" color="#215f91">'+html.escape(b['url'])+'</link>',styles['Source']));htmlparts.append('<p class="source">'+html.escape(b['text'])+'<br/><a href="'+b['url']+'">'+b['url']+'</a></p>');txt.append(b['text']+'\n'+b['url']+'\n')
 def footer(c,doc):
  c.saveState();c.setStrokeColor(colors.HexColor('#d5e0e8'));c.line(45,36,A4[0]-45,36);c.setFont('Body',7.5);c.setFillColor(colors.HexColor('#627486'));c.drawString(45,24,'STC220 | ABS statistical methodology | Exploratory research');c.drawRightString(A4[0]-45,24,str(doc.page));c.restoreState()
 pdf=OUT/'output/pdf/Statistical_Methodology_Report.pdf';doc=Doc(str(pdf),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=42,bottomMargin=47,title='ABS Challenge Availability: Statistical Methodology',author='STC220 research project')
 doc.addPageTemplates(PageTemplate(id='normal',frames=[Frame(45,47,W,A4[1]-89,id='body',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=footer));doc.multiBuild(story)
 htmlparts.append('</body></html>');(OUT/'Statistical_Methodology_Report.html').write_text('\n'.join(htmlparts));(OUT/'Statistical_Methodology_Report.txt').write_text('\n'.join(txt));(OUT/'sources/report_content.json').write_text(json.dumps(sections,indent=2))
 after={p:sha(f) for p,f in sources.items()};assert before==after,'A report source changed during build'
 manifest={'date':'2026-12-08','source_count':len(before),'sources_unchanged':True,'sources':before,'report_only':True,'new_models_fitted':0,'protected_outcomes_read':False};(OUT/'sources/source_manifest.json').write_text(json.dumps(manifest,indent=2))
 from pypdf import PdfReader
 n=len(PdfReader(pdf).pages);(OUT/'build/build_summary.json').write_text(json.dumps({'pdf_pages':n,'sections':len(sections),'sources':len(before),'new_model_fits':0},indent=2));print(json.dumps({'pdf':str(pdf),'pages':n,'sections':len(sections),'sources':len(before)}))
 (OUT/'README.txt').write_text('ABS statistical methodology report - December 8, 2026\n\nStart with output/pdf/Statistical_Methodology_Report.pdf.\nEditable reading versions: Statistical_Methodology_Report.html and .txt.\nThe main sections and appendix explain the completed core study and focused analyses.\nNo models were fitted or data populations changed to write this report.\n\nSources/source_manifest.json records unchanged input hashes for this build.\nScripts/content.py is the authored report; scripts/build_report.py renders all formats.\nRun from the repository root:\nPYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_STATISTICAL_METHODOLOGY_2026_12_08/scripts/build_report.py\n\nOriginal analysis packages and poster are read-only dependencies.\nThe 483 reserved games remain closed; all findings remain exploratory.\n')
if __name__=='__main__':build()
