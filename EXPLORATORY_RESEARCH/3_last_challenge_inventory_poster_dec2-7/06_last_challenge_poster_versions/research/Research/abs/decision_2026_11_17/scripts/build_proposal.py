"""Render only the new proposal; never read pitch data or fit an analysis."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
import pymupdf

BASE = Path(__file__).resolve().parents[1]
fontdir = Path('/System/Library/Fonts/Supplemental')
for name, filename in [('Body','Times New Roman.ttf'), ('BodyBold','Times New Roman Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(fontdir / filename)))
pdfmetrics.registerFontFamily('Body', normal='Body', bold='BodyBold')
navy = colors.HexColor('#193b55')
styles = {
 'title': ParagraphStyle('Title', fontName='BodyBold', fontSize=22, leading=25,
                         textColor=navy, spaceAfter=12),
 'meta': ParagraphStyle('Meta', fontName='Helvetica', fontSize=9, leading=12,
                       textColor=colors.HexColor('#536471'), spaceAfter=19),
 'h2': ParagraphStyle('H2', fontName='BodyBold', fontSize=14, leading=17,
                     textColor=navy, spaceAfter=13),
 'body': ParagraphStyle('Body', fontName='Body', fontSize=11.4, leading=14.5,
                       alignment=TA_LEFT, spaceAfter=10),
}

def markup(s):
    s=s.replace('\u2013','-').replace('\u2014','-').replace('\u2212','-')
    s=escape(s)
    s=re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)',
             r'<link href="\2" color="#1c587f">\1</link>', s)
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    return s

def frame(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#b7c5cf'))
    canvas.line(51, 48, 561, 48)
    canvas.setFont('Helvetica',8)
    canvas.setFillColor(colors.HexColor('#536471'))
    canvas.drawString(51,34,'STC 220 | Exploratory research proposal | November 17, 2026')
    canvas.drawRightString(561,34,f'{doc.page} / 3')
    if doc.page>1:
        canvas.drawString(51,760,'BOUNDARY MIX AND ABS CORRECTION GAPS')
    canvas.restoreState()

text=(BASE/'instructor_proposal.md').read_text()
blocks=re.split(r'\n\s*\n',text.strip())
story=[]
for block in blocks:
    if block.startswith('<!-- PAGEBREAK'):
        story.append(PageBreak());continue
    if block.startswith('# '):
        story.append(Paragraph(markup(block[2:]),styles['title']));continue
    if block.startswith('## '):
        story.append(Paragraph(markup(block[3:]),styles['h2']));continue
    style=styles['meta'] if block.startswith('Aryan Moore |') else styles['body']
    story.append(Paragraph(markup(block.replace('\n',' ')),style))

pdf=BASE/'instructor_proposal.pdf'
doc=SimpleDocTemplate(str(pdf),pagesize=letter,leftMargin=51,rightMargin=51,
                      topMargin=52,bottomMargin=61,
                      title='Boundary mix and apparent ABS correction gaps across strike-zone profiles',
                      author='Aryan Moore',subject='STC 220 independent research proposal')
doc.build(story,onFirstPage=frame,onLaterPages=frame)
with pymupdf.open(pdf) as rendered:
    assert len(rendered)==3, f'Expected 3 pages, found {len(rendered)}'
    for i,page in enumerate(rendered):
        page.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(BASE/'qa'/f'proposal_page_{i+1}.png')
    (BASE/'qa/proposal_extracted_text.txt').write_text('\n\n'.join(p.get_text() for p in rendered))
print('Created and rendered a three-page proposal.')
