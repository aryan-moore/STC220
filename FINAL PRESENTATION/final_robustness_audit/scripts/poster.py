"""Revised local poster copy using original theme, editable text and vector panels.
Spaces and Artifact Tool are unavailable. Original poster files are read only.
"""
from common import *
from zipfile import ZipFile, ZIP_DEFLATED
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

W,H,EMU=40,30,914400
BLUE,ORANGE,INK,GREY='245F78','D96613','222222','555555'
for face,file in [('Arial','Arial.ttf'),('ArialBold','Arial Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(face,'/System/Library/Fonts/Supplemental/'+file))
items=[];pictures=[];overflows=[]
def text(x,y,w,h,size,content,bold=False,color=INK):
 font='ArialBold' if bold else 'Arial';lines=[]
 for para in content.split('\n'):
  line=''
  for word in para.split():
   test=(line+' '+word).strip()
   if line and pdfmetrics.stringWidth(test,font,size)>w*72:lines.append(line);line=word
   else:line=test
  lines.append(line)
 leading=size*1.17;used=len(lines)*leading/72
 if used>h+.02:overflows.append(dict(text=content[:90],used=used,allowed=h))
 assert x>=0 and y>=0 and x+w<=40.01 and y+h<=30.01
 items.append(dict(kind='text',x=x,y=y,w=w,h=h,size=size,content=content,font=font,bold=bold,color=color,lines=lines,leading=leading))
def line(x,y,w,color='BBBBBB',width=1):items.append(dict(kind='line',x=x,y=y,w=w,h=0,color=color,width=width))
def graphic(stem,x,y,w):
 p=OUT/'figures'/(stem+'.pdf')
 with pymupdf.open(p) as d:r=d[0].rect;h=w*r.height/r.width
 pictures.append(dict(stem=stem,x=x,y=y,w=w,h=h))

identity=json.loads((OUT/'poster_identity.json').read_text())
text(.75,.45,38.5,1.3,76,'The Last Challenge',True)
text(.75,1.85,38.5,.8,39,'Shared support retains most opportunities but excludes most corrections')
author=identity['author']+', '+identity['affiliation']
if identity.get('advisor'):author+='   '+identity['advisor']
text(.77,2.78,38.4,.45,24,author,color=GREY)
line(.75,3.45,38.5,ORANGE,5)

text(.75,4.00,9.35,.6,31,'Research question',True)
text(.75,4.72,9.35,1.25,24,'How much does shared support change the one-versus-two ABS correction comparison?')
text(.75,6.20,9.35,.6,31,'How ABS works',True)
text(.75,6.93,9.35,1.60,23,'Automated Ball-Strike review lets players dispute a call. Teams start regulation with two challenges. Failure uses one, an overturn retains it. Batting and defense share the bank.')
text(.75,8.85,9.35,.6,31,'Data and outcomes',True)
text(.75,9.58,9.35,2.55,22,'2026 regulation, 1,339 explored games.\n188,289 tracked adverse-call opportunities.\n58,503 batting and 129,786 defense.\n5,707 requests, 3,093 official corrections.\n483 protected games excluded.\nYield uses opportunities. Success uses requests.\nMLB pitch tracking and review records [3].')
text(.75,12.45,9.35,.6,31,'Reference shared-cell rule',True)
text(.75,13.18,9.35,2.55,22,'Same inning, count/stance, margin bin and score band. Each cell needs at least 5 opportunities and 3 games per bank.\nMargin is signed distance from the reconstructed zone.\nMargin cutpoints (in): −3, −1, −0.5, 0, 0.5, 1, 3.\nScore bands: below −2, −2 to +2, above +2.')
text(.75,16.05,9.35,.6,30,'What weighting represents',True)
text(.75,16.78,9.35,2.08,22,'Overlap weights compare measured situations represented in both bank states [4].\nThis target differs from the unweighted league population. We weight actual requests and official corrections.')
text(.75,19.20,9.35,.6,31,'Why events disappear',True)
text(.75,19.93,9.35,2.32,23,'Corrections occur on rare overturn-favoring geometry. Fine cells often lack enough opposite-bank counterparts.\nOf 198 retained defensive corrections, 181 occur at 0–0. Geometry is reconstructed, not an official unreviewed verdict.')
text(.75,22.70,9.35,.6,31,'Limits and contribution',True)
text(.75,23.43,9.35,2.80,22,'Prior failure determines bank one.\nNo causal scarcity or strategy result.\nGeometry and eligibility use proxies.\nIntervals condition on support and preprocessing.\nAll results reuse explored data.\nConservation is prior work [1–3]. Our contribution is the event-coverage audit.')

text(11.1,4.00,28.1,.65,32,'Reference rule F5: row coverage hides correction-event loss',True)
text(12.0,4.85,12.5,1.60,90,'88.5%',True,GREY)
text(26.0,4.85,12.5,1.60,90,'11.0%',True,ORANGE)
text(12.0,6.38,12.5,.60,27,'defensive opportunities retained')
text(26.0,6.38,12.5,.60,27,'official corrections retained')
text(12.0,7.02,12.5,.50,24,'114,908 / 129,786')
text(26.0,7.02,12.5,.50,24,'198 / 1,799')
graphic('01_matching_sensitivity',11.0,7.90,28.2)
text(11.2,21.35,27.7,1.25,27,'Across nine predefined rules: 82.1–96.7% of defensive opportunities survive, versus 1.8–46.8% of corrections. Restricted contrasts range from −2.75 to +0.02 per 1,000. The exact magnitude depends on the rule.',True)

text(11.2,23.10,13.5,.60,31,'Same fitted function, different target',True)
text(11.2,23.85,13.5,.65,36,'−5.41 to −0.44 per 1,000',True,ORANGE)
text(11.2,24.64,13.5,.52,25,'Paired change +4.97 [3.66, 6.28]',True)
text(11.2,25.29,13.5,1.08,21,'95% working clustered interval. All-row overlap versus F5 shared rows. The restricted CI [−1.07, +0.19] does not establish zero. Original F5 refit: −0.63 per 1,000.')

text(25.6,23.10,13.4,.60,31,'Raw and overlap contrasts',True)
text(33.45,23.86,2.30,.45,23,'Raw',True,GREY)
text(36.10,23.86,2.9,.45,23,'Overlap',True,BLUE)
line(25.6,24.40,13.4,'BBBBBB',1)
for y,label,raw,adj in [(24.63,'Batting requests / 1,000','+1.48','−15.87'),
                         (25.23,'Defense success, pp','+0.44','+9.41'),
                         (25.83,'Defense corrections / 1,000','−3.10','−5.41')]:
 text(25.6,y,7.70,.45,21,label)
 text(33.45,y,2.30,.45,24,raw,color=GREY)
 text(36.10,y,2.9,.45,24,adj,color=BLUE)
text(25.6,26.43,13.4,.40,18,'One minus two remaining. Different targets, not causal effects.')

line(.75,27.0,38.5,'BBBBBB',1)
text(.75,27.28,38.5,.65,30,'Report retained correction events and target populations alongside retained opportunities.',True)
text(.75,28.18,19.0,.78,17,'[1] Lee et al. (2026), §6.3.3. arxiv.org/html/2609.25525v1\n[2] Pipping-Gamón et al. (2026), §5.2. arxiv.org/html/2610.39452')
text(20.20,28.18,19.0,.78,17,'[3] MLB Baseball Savant. baseballsavant.mlb.com/abs-metrics-documentation\n[4] Li, Morgan & Zaslavsky (2018), JASA. doi.org/10.1080/01621459.2016.1260466')
text(.75,29.33,38.5,.35,16,'Exploratory observed-data audit. Prior literature establishes conservation and success–value tradeoffs. No new statistical method or causal strategy claim.',color=GREY)
assert not overflows,overflows

# Compose the print PDF from exactly the same measured elements as the PPTX.
temp=OUT/'logs/poster_text_revised.pdf';c=canvas.Canvas(str(temp),pagesize=(W*72,H*72))
c.setTitle('The Last Challenge: final robustness revision')
for o in items:
 color=tuple(int(o['color'][k:k+2],16)/255 for k in [0,2,4])
 if o['kind']=='line':
  c.setStrokeColorRGB(*color);c.setLineWidth(o['width']);c.line(o['x']*72,(H-o['y'])*72,(o['x']+o['w'])*72,(H-o['y'])*72)
 else:
  c.setFillColorRGB(*color);c.setFont(o['font'],o['size'])
  for j,txt in enumerate(o['lines']):c.drawString(o['x']*72,H*72-o['y']*72-o['size']-j*o['leading'],txt)
c.showPage();c.save();doc=pymupdf.open(temp);page=doc[0]
for o in pictures:
 with pymupdf.open(OUT/'figures'/(o['stem']+'.pdf')) as source:
  page.show_pdf_page(pymupdf.Rect(o['x']*72,o['y']*72,(o['x']+o['w'])*72,(o['y']+o['h'])*72),source,0)
doc.save(OUT/'poster_revised.pdf',garbage=4,deflate=True)
page.get_pixmap(matrix=pymupdf.Matrix(1,1),alpha=False).save(OUT/'poster_revised_preview.png');doc.close()

# Retain the original master, layout and theme. Replace slide content only.
original=ROOT/'FINAL PRESENTATION/poster/poster_editable.pptx'
with ZipFile(original) as z:
 parts={n:z.read(n) for n in z.namelist() if not n.startswith(('ppt/slides/','ppt/charts/','ppt/embeddings/','ppt/media/'))}
PNS='http://schemas.openxmlformats.org/presentationml/2006/main';ANS='http://schemas.openxmlformats.org/drawingml/2006/main'
RNS='http://schemas.openxmlformats.org/officeDocument/2006/relationships';PKG='http://schemas.openxmlformats.org/package/2006/relationships'
def xf(o):return f'<a:xfrm><a:off x="{round(o["x"]*EMU)}" y="{round(o["y"]*EMU)}"/><a:ext cx="{round(o["w"]*EMU)}" cy="{round(o["h"]*EMU)}"/></a:xfrm>'
elements=[];rels=[('rId1','slideLayout','../slideLayouts/slideLayout1.xml')];sid=1
for o in items:
 sid+=1
 if o['kind']=='line':
  elements.append(f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{sid}" name="Rule {sid}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>{xf(o)}<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{round(o["width"]*12700)}"><a:solidFill><a:srgbClr val="{o["color"]}"/></a:solidFill></a:ln></p:spPr></p:cxnSp>')
  continue
 paras=[]
 for txt in o['lines']:
  paras.append(f'<a:p><a:pPr><a:lnSpc><a:spcPts val="{round(o["leading"]*100)}"/></a:lnSpc></a:pPr><a:r><a:rPr lang="en-US" sz="{round(o["size"]*100)}" b="{int(o["bold"])}"><a:solidFill><a:srgbClr val="{o["color"]}"/></a:solidFill><a:latin typeface="Arial"/></a:rPr><a:t xml:space="preserve">{escape(txt)}</a:t></a:r><a:endParaRPr sz="{round(o["size"]*100)}"/></a:p>')
 elements.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Text {sid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{xf(o)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0"><a:noAutofit/></a:bodyPr><a:lstStyle/>{"".join(paras)}</p:txBody></p:sp>')
for o in pictures:
 sid+=1;rp='rId'+str(len(rels)+1);rels.append((rp,'image','../media/'+o['stem']+'.png'))
 rs='rId'+str(len(rels)+1);rels.append((rs,'image','../media/'+o['stem']+'.svg'))
 for ext in ['png','svg']:parts['ppt/media/'+o['stem']+'.'+ext]=(OUT/'figures'/(o['stem']+'.'+ext)).read_bytes()
 elements.append(f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{o["stem"]} scientific graphic" descr="Nine predefined support rules with descriptive retention and conditional same-fit confidence intervals"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{rp}"><a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}"><asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{rs}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xf(o)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')
grp='<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
parts['ppt/slides/slide1.xml']=(f'<p:sld xmlns:p="{PNS}" xmlns:a="{ANS}" xmlns:r="{RNS}"><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree>{grp}{"".join(elements)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>').encode()
parts['ppt/slides/_rels/slide1.xml.rels']=('<Relationships xmlns="'+PKG+'">'+''.join(f'<Relationship Id="{rid}" Type="{RNS}/{typ}" Target="{target}"/>' for rid,typ,target in rels)+'</Relationships>').encode()
ct=ET.fromstring(parts['[Content_Types].xml']);ctns='http://schemas.openxmlformats.org/package/2006/content-types'
for node in list(ct):
 if node.tag.endswith('Override') and node.attrib['PartName'].lstrip('/') not in parts:ct.remove(node)
 if node.tag.endswith('Default') and node.attrib.get('Extension')=='xlsx':ct.remove(node)
for ext,typ in [('png','image/png'),('svg','image/svg+xml')]:
 if not any(n.attrib.get('Extension')==ext for n in ct):ET.SubElement(ct,'{'+ctns+'}Default',Extension=ext,ContentType=typ)
if not any(n.attrib.get('PartName')=='/ppt/slides/slide1.xml' for n in ct):ET.SubElement(ct,'{'+ctns+'}Override',PartName='/ppt/slides/slide1.xml',ContentType='application/vnd.openxmlformats-officedocument.presentationml.slide+xml')
parts['[Content_Types].xml']=ET.tostring(ct,encoding='utf-8',xml_declaration=True)
for name,content in parts.items():
 if name.endswith(('.xml','.rels')):ET.fromstring(content)
with ZipFile(OUT/'poster_revised.pptx','w',ZIP_DEFLATED) as z:
 for name,content in parts.items():z.writestr(name,content)
dump('logs/poster_layout.json',dict(dimensions_inches=[W,H],text_and_rules=items,figures=pictures,text_overflows=overflows,
                                  original_theme_preserved=True,native_text=True,scientific_graphics='SVG with PNG fallback; code and numeric sources supplied',
                                  identity=identity,powerpoint_gui_render_verified=False))
(OUT/'poster_revised_content.md').write_text('# Revised poster copy\n\n'+'\n\n'.join(o['content'] for o in items if o['kind']=='text')+'\n')
print('Created separate 40 by 30 inch revised PDF, editable-text PPTX and preview.')
