"""Compact paginated companion; complete text and full-width tables are in HTML/CSV."""
from pathlib import Path
import json,html
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image,KeepTogether
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
OUT=Path(__file__).resolve().parents[1];R=OUT/'results'
def main():
 font=Path('/System/Library/Fonts/Supplemental/Arial.ttf');bold=Path('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
 if font.exists():pdfmetrics.registerFont(TTFont('Audit',str(font)));pdfmetrics.registerFont(TTFont('AuditBold',str(bold)))
 else:
  import matplotlib.font_manager as fm
  pdfmetrics.registerFont(TTFont('Audit',fm.findfont('DejaVu Sans')));pdfmetrics.registerFont(TTFont('AuditBold',fm.findfont('DejaVu Sans:bold')))
 styles=getSampleStyleSheet();styles.add(ParagraphStyle('AuditBody',fontName='Audit',fontSize=9.4,leading=13,spaceAfter=8,textColor=colors.HexColor('#203047')));styles.add(ParagraphStyle('AuditTitle',fontName='AuditBold',fontSize=19,leading=23,spaceAfter=14,textColor=colors.HexColor('#203047')));styles.add(ParagraphStyle('AuditSmall',fontName='Audit',fontSize=7.5,leading=10,spaceAfter=6));styles.add(ParagraphStyle('AuditCell',fontName='Audit',fontSize=7.3,leading=9.8,wordWrap='CJK'))
 story=[];sections=json.loads((R/'report_sections.json').read_text());W=A4[0]-80
 def p(s,style='AuditBody'):return Paragraph(html.escape(str(s)).replace('\n','<br/>'),styles[style])
 def para(s):
  for block in s.split('\n\n'):story.append(p(block))
 def title(s):story.append(p(s,'AuditTitle'))
 def tbl(rows,widths=None):
  if not rows:return
  cols=list(rows[0]);values=[[p(c,'AuditCell') for c in cols]]+[[p(r.get(c,''),'AuditCell') for c in cols] for r in rows]
  t=Table(values,colWidths=widths or [W/len(cols)]*len(cols),repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eaf1f6')),('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#c8d4de')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]));story.append(t);story.append(Spacer(1,12))
 def fig(name):
  from PIL import Image as PI
  f=OUT/'figures'/name;im=PI.open(f);h=W*im.height/im.width;story.append(Image(str(f),width=W,height=h));story.append(Spacer(1,10))
 title('ABS research: final scientific audit')
 para('December 8, 2026 | Exploratory analysis | 483 reserved games remain closed')
 para((OUT/'01_scientific_assessment.txt').read_text());para('The complete methods, evidence table, literature comparison and sensitivity ledgers are in audit_report.html and results/. This PDF is the concise presentation companion.')
 story.append(PageBreak());title('The simplest defensible baseline')
 for v in sections[1]['paragraphs'][:4]:para(v)
 tbl(sections[0]['table'],[65,205,W-270]);para(sections[1]['paragraphs'][4]);para('All differences are one minus two remaining. Pointwise working intervals do not account for the full exploratory research history.')
 story.append(PageBreak());title('Spatial selectivity is unresolved')
 for v in sections[2]['paragraphs'][:2]:para(v)
 fig('02_spatial_selectivity.png')
 para('The older horizontal/vertical edge contrasts and adjusted region probabilities are supplied as sensitivity tables. Neither different regional risk differences nor a nonzero large-block Wald diagnostic establishes a stable change in a player\'s private confidence threshold.')
 story.append(PageBreak());title('Demote common support to sensitivity')
 for v in sections[3]['paragraphs'][:4]:para(v)
 fig('03_support_sensitivity.png')
 story.append(PageBreak());title('Potential value is not proven bad strategy')
 for v in sections[4]['paragraphs'][:4]:para(v)
 tbl(sections[4]['table'],[55,35,55,100,100,W-345]);para(sections[4]['paragraphs'][4]);para(sections[4]['paragraphs'][5])
 story.append(PageBreak());title('Originality and scope')
 para('Both requested arXiv references were verified using primary full text. They are preprints. The table records the boundary of our contribution; source URLs are clickable in the full HTML literature table.')
 # Keep the literature table compact in this companion PDF.
 import pandas as pd
 rows=[{'Source':r['Reference'],'What already exists':r['Prior methods/findings'],'Our limited addition':r['We extend']} for r in pd.read_csv(R/'literature_comparison.csv').to_dict('records')]
 tbl(rows,[120,215,W-335])
 para('The credible gap is a transparent same-cohort model and event-coverage audit. No new optimal-policy theory, new conservation mechanism, or verified first-in-literature claim is established.')
 para(sections[6]['paragraphs'][0]);para(sections[6]['paragraphs'][1]);para(sections[6]['paragraphs'][5])
 story.append(PageBreak());title('What belongs on the poster')
 para('Anchor the presentation in how availability relates to request frequency and realized correction yield. Show raw and simple adjusted estimates. Present higher selected defensive success together with fewer official corrections, using compatible denominators and an explicit target. Keep the strict-support result as a small sensitivity box. Do not force spatial selectivity or policy optimization into the headline.')
 para('Remove causal scarcity, superior same-pitch judgment, a new first-pitch strategy, proven altered spatial preference, verified unreviewed errors, excessive conservatism, individual catcher grading, new optimal-policy theory, and actual wins gained. A restricted CI crossing zero is not equivalence.')
 para((OUT/'baseball_operations_takeaway.txt').read_text())
 para('Reproducibility: protocol.txt was hashed before new baseline fits. The same game folds are used for every new model. Results include calibration, coefficients, target labels, support counts, potential-value assumptions and original propensity-model grouped diagnostics. Scripts write only this new audit folder. All prior files are checked against the pre-run inventory. See verification.json for the final check results.')
 para('This is an exploratory undergraduate replication and audit with modest conceptual novelty. That conclusion is a research result, not a reason to manufacture a stronger discovery.')
 def footer(canvas,doc):
  canvas.saveState();canvas.setFont('Audit',7);canvas.setFillColor(colors.HexColor('#657588'));canvas.drawString(40,24,'STC220 | Final scientific audit | December 8, 2026');canvas.drawRightString(A4[0]-40,24,str(doc.page));canvas.restoreState()
 doc=SimpleDocTemplate(str(OUT/'final_scientific_audit.pdf'),pagesize=A4,rightMargin=40,leftMargin=40,topMargin=38,bottomMargin=40,title='ABS final scientific audit',author='STC220 research audit')
 doc.build(story,onFirstPage=footer,onLaterPages=footer)
 print('PDF created.',flush=True)
if __name__=='__main__':main()
