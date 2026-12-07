"""Readable printable oral defense; Markdown remains the editable report source."""
from common import *
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from drawing import FONT_DIR
import pymupdf

def create(source,target):
 styles=getSampleStyleSheet()
 for name in ['Normal','BodyText','Title','Heading1','Heading2','Heading3']:
  styles[name].fontName='Arial';styles[name].textColor=HexColor('#20252B')
 styles['Normal'].fontSize=11;styles['Normal'].leading=15;styles['Normal'].spaceAfter=9
 styles['Title'].fontName='Arial-Bold';styles['Title'].fontSize=23;styles['Title'].leading=28;styles['Title'].spaceAfter=18
 styles['Heading2'].fontName='Arial-Bold';styles['Heading2'].fontSize=15;styles['Heading2'].leading=19;styles['Heading2'].spaceBefore=14;styles['Heading2'].spaceAfter=8
 styles['Heading3'].fontName='Arial-Bold';styles['Heading3'].fontSize=12;styles['Heading3'].leading=16;styles['Heading3'].spaceBefore=12;styles['Heading3'].spaceAfter=7
 for name in ['Title','Heading2','Heading3']:styles[name].keepWithNext=True
 story=[];block=[]
 def flush():
  if block:story.append(Paragraph(escape(' '.join(block)),styles['Normal']));block.clear()
 for line in (OUT/source).read_text().splitlines():
  if line.startswith('#'):
   flush();n=len(line)-len(line.lstrip('#'));name='Title' if n==1 else 'Heading2' if n==2 else 'Heading3';story.append(Paragraph(escape(line.lstrip('# ').strip()),styles[name]))
  elif not line.strip():flush()
  elif line.startswith('- '):flush();story.append(Paragraph('• '+escape(line[2:]),styles['Normal']))
  else:block.append(line.strip())
 flush()
 def footer(c,doc):
  c.setFont('Arial',9);c.setFillColor(HexColor('#64748B'));c.drawString(45,27,'The Last Challenge | Exploratory research | December 6, 2026');c.drawRightString(567,27,str(doc.page))
 doc=SimpleDocTemplate(str(OUT/target),pagesize=(612,792),rightMargin=45,leftMargin=45,topMargin=43,bottomMargin=45,title='The Last Challenge: Oral presentation and hostile defense',author='Aryan Moore')
 doc.build(story,onFirstPage=footer,onLaterPages=footer)
 d=pymupdf.open(OUT/target)
 for i,page in enumerate(d):page.get_pixmap(matrix=pymupdf.Matrix(1.2,1.2)).save(OUT/'build'/f'oral_page_{i+1}.png')
 print('Rendered oral defense pages',len(d))
if __name__=='__main__':create('oral_defense.md','oral_defense.pdf')
