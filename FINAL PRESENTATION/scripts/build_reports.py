"""Build print reports from editable Markdown; never touch analysis outputs."""
from pathlib import Path
import hashlib, json, re
from html import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
import pymupdf

OUT = Path(__file__).resolve().parents[1]
FONTS = Path('/System/Library/Fonts/Supplemental')
pdfmetrics.registerFont(TTFont('ReportSerif', str(FONTS / 'Times New Roman.ttf')))
pdfmetrics.registerFont(TTFont('ReportSerifBold', str(FONTS / 'Times New Roman Bold.ttf')))
pdfmetrics.registerFontFamily('ReportSerif', normal='ReportSerif', bold='ReportSerifBold', italic='ReportSerif', boldItalic='ReportSerifBold')

def inline(text):
    # Times supports the report characters; ordinary dashes improve portability.
    text = text.replace('−', '-').replace('–', '-').replace('≤', '<=')
    text = escape(text)
    text = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<link href="\2" color="#000000"><u>\1</u></link>', text)
    text = re.sub(r'`([^`]+)`', r'\1', text)
    return text

def build(stem, expected):
    src = OUT / 'reports' / (stem + '.md')
    target = src.with_suffix('.pdf')
    styles = {
        'title': ParagraphStyle('Title', fontName='ReportSerifBold', fontSize=18, leading=21, textColor=colors.black, spaceAfter=12),
        'body': ParagraphStyle('Body', fontName='ReportSerif', fontSize=10.7, leading=13.1, textColor=colors.black, spaceAfter=7),
        'h2': ParagraphStyle('Heading', fontName='ReportSerifBold', fontSize=11.2, leading=13.5, textColor=colors.black, spaceBefore=6, spaceAfter=5, keepWithNext=True),
        'ref': ParagraphStyle('Reference', fontName='ReportSerif', fontSize=9.2, leading=10.8, textColor=colors.black, spaceAfter=4),
    }
    doc = SimpleDocTemplate(str(target), pagesize=letter, leftMargin=51, rightMargin=51, topMargin=43, bottomMargin=43,
                            title=src.read_text().splitlines()[0][2:], author='', subject='STC 220 ABS final presentation')
    story = []
    refs = False
    for block in src.read_text().strip().split('\n\n'):
        if block == '[[PAGEBREAK]]':
            story.append(PageBreak())
            refs = False
        elif block.startswith('# '):
            story.append(Paragraph(inline(block[2:]), styles['title']))
        elif block.startswith('## '):
            refs = 'References' in block or 'references' in block
            story.append(Paragraph(inline(block[3:]), styles['h2']))
        else:
            story.append(Paragraph(inline(block.replace('\n', ' ')), styles['ref' if refs or block.startswith('Source tables:') else 'body']))
    def footer(canvas, doc):
        canvas.setFont('ReportSerif', 8)
        canvas.drawString(51, 26, 'STC 220  |  Exploratory ABS inventory research')
        canvas.drawRightString(letter[0]-51, 26, str(doc.page))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    pdf = pymupdf.open(target)
    assert len(pdf) == expected, (stem, len(pdf), expected)
    qa = OUT / 'verification' / 'report_previews' / stem
    qa.mkdir(parents=True, exist_ok=True)
    pages = []
    for i, page in enumerate(pdf):
        page.get_pixmap(matrix=pymupdf.Matrix(1.6, 1.6)).save(qa / f'page-{i+1}.png')
        text = page.get_text()
        assert '\ufffd' not in text
        pages.append(dict(page=i+1, words=len(text.split())))
    return dict(file=str(target.relative_to(OUT)), pages=pages, sha256=hashlib.sha256(target.read_bytes()).hexdigest(), source_sha256=hashlib.sha256(src.read_bytes()).hexdigest())

if __name__ == '__main__':
    records = [build('previous_literature', 1), build('our_contribution', 1), build('statistical_methods', 3)]
    (OUT / 'verification' / 'report_build.json').write_text(json.dumps(records, indent=2) + '\n')
    print(json.dumps(records, indent=2))
