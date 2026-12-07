"""Local editable OpenXML poster and vector PDF from the same measured layout.
Artifact/Spaces tooling is unavailable. No python-pptx authoring is used.
"""
from common import *
from xml.sax.saxutils import escape
from zipfile import ZipFile,ZIP_DEFLATED
from io import BytesIO
import math
import fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image

W,H=40,30;EMU=914400;ORANGE='D96613';BLUE='245F78';INK='222222';GREY='555555'
for face,file in [('Arial','Arial.ttf'),('ArialBold','Arial Bold.ttf')]:pdfmetrics.registerFont(TTFont(face,'/System/Library/Fonts/Supplemental/'+file))
items=[];figures=[];overflows=[]
def text(x,y,w,h,size,content,bold=False,color=INK):
 font='ArialBold' if bold else 'Arial';lines=[]
 for paragraph in content.split('\n'):
  line=''
  for word in paragraph.split():
   trial=(line+' '+word).strip()
   if pdfmetrics.stringWidth(trial,font,size)>w*72 and line:lines.append(line);line=word
   else:line=trial
  lines.append(line)
 lineheight=size*1.16;used=len(lines)*lineheight/72
 if used>h+.015:overflows.append(dict(text=content[:70],used=used,height=h))
 items.append(dict(kind='text',x=x,y=y,w=w,h=h,size=size,font=font,bold=bold,color=color,lines=lines,lineheight=lineheight))
def rule(x,y,w,color=ORANGE,width=4):items.append(dict(kind='line',x=x,y=y,w=w,color=color,width=width))
def image(stem,x,y,w,h):figures.append(dict(stem=stem,x=x,y=y,w=w,h=h))

text(.7,.5,38.6,1.3,76,'The Last Challenge',True)
text(.7,1.88,38.6,.8,39,'Why the pitches we compare change the ABS inventory estimate',False)
text(.72,2.78,38.0,.85,25,'[Author name(s)]\n[Affiliation / advisor]',False,color=GREY)
rule(.7,3.82,38.6,width=5)
text(.7,4.25,9.85,.65,32,'Research question',True)
text(.7,4.99,9.85,1.35,24,'How do review frequency, overturn success and actual corrections differ with one versus two challenges left?')
text(.7,6.65,9.85,.65,32,'How ABS works',True)
text(.7,7.37,9.85,1.65,23,'Automated Ball-Strike review lets players dispute a call. Teams start with two challenges. A failure uses one. A success retains it. Offense and defense share the bank.')
text(.7,9.35,9.85,.65,32,'Data and comparison',True)
text(.7,10.08,9.85,3.55,22,'2026 regular season, 1,339 games\n188,289 tracked adverse-call opportunities\nBatting: 58,503. Defense: 129,786.\nCompare 1 versus 2 challenges remaining.\nOverlap weights adjust geometry, count, inning, score and player/team context [4].\n95% clustered confidence intervals.\nAll results exploratory. 483 reserved games excluded.')
text(.7,14.10,9.85,.65,32,'Three key results',True)
text(.7,14.85,9.85,2.5,23,'1. Fewer standardized requests with one remaining in both roles.\n2. Defensive success rises 9.41 points, but corrections fall 5.41 per 1,000.\n3. Restricting the same fitted weights to shared rows gives −0.44 corrections per 1,000.')
text(.7,17.85,9.85,.65,32,'What this adds',True)
text(.7,18.60,9.85,2.35,23,'Prior work already establishes conservation and success–value tradeoffs [1–3].\nWe audit how shared-support selection changes the estimate while holding the fitted weighting function fixed.')
text(.7,21.55,9.85,.65,32,'Limits',True)
text(.7,22.27,9.85,2.35,22,'Prior failure determines bank state.\nCausal scarcity effects remain unidentified.\nEligibility and geometry use proxies.\nUnreviewed errors and optimal strategy remain unknown.')
text(11.30,4.25,28.0,.7,32,'Higher selected success can coexist with fewer corrections',True)
image('02_frequency_success_corrections',11.05,5.15,28.3,8.80)
text(11.35,14.05,27.9,.65,24,'Defense: −5.41 corrections / 1,000 opportunities (95% CI −6.78 to −4.04)',True)
text(11.30,15.10,28.0,.7,32,'Matching removes most observed correction events',True)
image('03_matching_discrepancy',11.00,16.05,14.30,6.60)
image('05_count_composition',25.55,16.05,13.80,6.90)
text(11.35,23.35,27.9,1.20,23,'Shared cells retain 198 of 1,799 defensive corrections. Of those 198, 181 occur at 0–0. The retained target represents a different mix of correction opportunities.')
rule(.7,25.1,38.6,color='BBBBBB',width=1)
text(.7,25.55,38.6,.75,30,'Conclusion: the comparison population changes the answer',True)
text(.7,26.35,38.6,.7,22,'Report the retained opportunities and correction events alongside review success and correction yield. Conceptual novelty is limited.')
text(.7,27.35,19.0,1.05,15,'[1] Lee et al. (2026), §6.3.3. arxiv.org/html/2609.25525v1\n[2] Pipping-Gamón et al. (2026), §§5.2–6. arxiv.org/html/2610.39452')
text(20.15,27.35,19.1,1.05,15,'[3] MLB Baseball Savant. baseballsavant.mlb.com/abs\n[4] Li, Morgan & Zaslavsky (2018), JASA. doi.org/10.1080/01621459.2016.1260466')
text(.7,29.0,38.6,.45,14,'Instructor-review draft. Official overturns are observed outcomes. Reconstructed geometry is not ground truth for unreviewed calls.',color=GREY)
assert not overflows,overflows
dump('logs/poster_layout.json',dict(width_inches=W,height_inches=H,text_and_rules=items,figures=figures,font='Arial',authorship_placeholders=True,overflows=overflows))

# Vector PDF with embedded fonts. Imported scientific PDFs remain vector objects.
build=OUT/'build';build.mkdir(exist_ok=True);basepdf=build/'poster_text.pdf';c=canvas.Canvas(str(basepdf),pagesize=(W*72,H*72));c.setTitle('The Last Challenge: ABS inventory and comparison populations')
for o in items:
 color=tuple(int(o['color'][j:j+2],16)/255 for j in [0,2,4])
 if o['kind']=='line':c.setStrokeColorRGB(*color);c.setLineWidth(o['width']);c.line(o['x']*72,(H-o['y'])*72,(o['x']+o['w'])*72,(H-o['y'])*72)
 else:
  c.setFillColorRGB(*color);c.setFont(o['font'],o['size'])
  for j,line in enumerate(o['lines']):c.drawString(o['x']*72,H*72-o['y']*72-o['size']-j*o['lineheight'],line)
c.showPage();c.save();doc=fitz.open(basepdf);page=doc[0]
for o in figures:
 src=fitz.open(OUT/'figures'/(o['stem']+'.pdf'));rect=fitz.Rect(o['x']*72,o['y']*72,(o['x']+o['w'])*72,(o['y']+o['h'])*72);page.show_pdf_page(rect,src,0);src.close()
doc.save(OUT/'poster_print.pdf',garbage=4,deflate=True);page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).save(OUT/'poster_preview.png');doc.close()

# Direct OpenXML: native text/layout and three editable scatter charts,plus SVG panels.
PNS='http://schemas.openxmlformats.org/presentationml/2006/main';ANS='http://schemas.openxmlformats.org/drawingml/2006/main';RNS='http://schemas.openxmlformats.org/officeDocument/2006/relationships';CNS='http://schemas.openxmlformats.org/drawingml/2006/chart'
parts={};rels=[];shapeid=1
def put(p,s):parts[p]=s.encode() if isinstance(s,str) else s
def relation(typ,target):
 rid='rId'+str(len(rels)+1);rels.append((rid,RNS+'/'+typ,target));return rid
def xfrm(o):return f'<a:xfrm><a:off x="{round(o["x"]*EMU)}" y="{round(o["y"]*EMU)}"/><a:ext cx="{round(o["w"]*EMU)}" cy="{round(o["h"]*EMU)}"/></a:xfrm>'
elements=[]
for o in items:
 shapeid+=1
 if o['kind']=='line':
  oo={**o,'h':0};elements.append(f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{shapeid}" name="Section rule {shapeid}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr>{xfrm(oo)}<a:prstGeom prst="line"><a:avLst/></a:prstGeom><a:ln w="{round(o["width"]*12700)}"><a:solidFill><a:srgbClr val="{o["color"]}"/></a:solidFill></a:ln></p:spPr></p:cxnSp>');continue
 paragraphs=[]
 for line in o['lines']:
  paragraphs.append(f'<a:p><a:pPr><a:lnSpc><a:spcPts val="{round(o["lineheight"]*100)}"/></a:lnSpc></a:pPr><a:r><a:rPr lang="en-US" sz="{round(o["size"]*100)}" b="{1 if o["bold"] else 0}"><a:solidFill><a:srgbClr val="{o["color"]}"/></a:solidFill><a:latin typeface="Arial"/></a:rPr><a:t xml:space="preserve">{escape(line)}</a:t></a:r><a:endParaRPr lang="en-US" sz="{round(o["size"]*100)}"/></a:p>')
 elements.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{shapeid}" name="{escape(o["lines"][0][:60],{chr(34):"&quot;"})}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{xfrm(o)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:noAutofit/></a:bodyPr><a:lstStyle/>{"".join(paragraphs)}</p:txBody></p:sp>')

def workbook(rows):
 b=BytesIO()
 with ZipFile(b,'w',ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
  z.writestr('_rels/.rels',f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{RNS}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
  z.writestr('xl/workbook.xml',f'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="{RNS}"><sheets><sheet name="Values" sheetId="1" r:id="rId1"/></sheets></workbook>')
  z.writestr('xl/_rels/workbook.xml.rels',f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{RNS}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>')
  xml=[]
  for i,row in enumerate(rows,1):
   cells=[]
   for j,val in enumerate(row):
    addr=chr(65+j)+str(i)
    cells.append(f'<c r="{addr}" t="inlineStr"><is><t>{escape(val)}</t></is></c>' if isinstance(val,str) else f'<c r="{addr}"><v>{val:.16g}</v></c>')
   xml.append(f'<row r="{i}">{"".join(cells)}</row>')
  z.writestr('xl/worksheets/sheet1.xml','<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+''.join(xml)+'</sheetData></worksheet>')
 return b.getvalue()
def rich(s,size=2400):return f'<c:rich><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{size}"><a:latin typeface="Arial"/></a:defRPr></a:pPr><a:r><a:rPr sz="{size}"/><a:t>{escape(s)}</a:t></a:r></a:p></c:rich>'
def numref(col,values):return f'<c:numRef><c:f>Values!${col}$2:${col}$3</c:f><c:numCache><c:formatCode>0.00</c:formatCode><c:ptCount val="2"/>'+''.join(f'<c:pt idx="{i}"><c:v>{v:.16g}</c:v></c:pt>' for i,v in enumerate(values))+'</c:numCache></c:numRef>'
def txpr(size=2200):return f'<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{size}"><a:latin typeface="Arial"/></a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr>'
data=pd.read_csv(PAPER/'tables/unified_outcomes.csv');data=data[data.method.eq('overlap_geometry')]
chartmeta=[]
for k,(metric,title,ytitle,maximum) in enumerate([('request','Challenge requests','per 1,000 opportunities',70),('success','Conditional success','overturns per 100 challenges',75),('yield','Successful corrections','per 1,000 opportunities',33)],1):
 vals={}
 for role in ['Batter','Defense']:
  rr=[data[data.role.eq(role)&data.outcome.eq(metric+'_'+x)].iloc[0] for x in ['one','two']];vals[role]=dict(y=[r.estimate for r in rr],plus=[r.ci_high-r.estimate for r in rr],minus=[r.estimate-r.ci_low for r in rr])
 rows=[['Remaining','Batting','Defense','Batting plus','Batting minus','Defense plus','Defense minus']]
 for i in range(2):rows.append([i+1,vals['Batter']['y'][i],vals['Defense']['y'][i],vals['Batter']['plus'][i],vals['Batter']['minus'][i],vals['Defense']['plus'][i],vals['Defense']['minus'][i]])
 put(f'ppt/embeddings/chart{k}.xlsx',workbook(rows));series=[]
 for j,(role,color,col,plus,minus) in enumerate([('Batter',BLUE,'B','D','E'),('Defense',ORANGE,'C','F','G')]):
  v=vals[role];series.append(f'<c:ser><c:idx val="{j}"/><c:order val="{j}"/><c:tx><c:v>{role}</c:v></c:tx><c:spPr><a:ln w="28575"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:ln></c:spPr><c:marker><c:symbol val="circle"/><c:size val="8"/><c:spPr><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:ln><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:ln></c:spPr></c:marker><c:errBars><c:errDir val="y"/><c:errBarType val="both"/><c:errValType val="cust"/><c:noEndCap val="0"/><c:plus>{numref(plus,v["plus"])}</c:plus><c:minus>{numref(minus,v["minus"])}</c:minus><c:spPr><a:ln w="19050"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:ln></c:spPr></c:errBars><c:xVal>{numref("A",[1,2])}</c:xVal><c:yVal>{numref(col,v["y"])}</c:yVal><c:smooth val="0"/></c:ser>')
 xid=100+k*2;yid=xid+1
 def axis(aid,cross,which,low,high,unit,title):
  return f'<c:valAx><c:axId val="{aid}"/><c:scaling><c:orientation val="minMax"/><c:max val="{high}"/><c:min val="{low}"/></c:scaling><c:delete val="0"/><c:axPos val="{which}"/>'+('<c:majorGridlines><c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="DDDDDD"/></a:solidFill></a:ln></c:spPr></c:majorGridlines>' if which=='l' else '')+f'<c:title><c:tx>{rich(title,2100)}</c:tx><c:overlay val="0"/></c:title><c:numFmt formatCode="0" sourceLinked="0"/><c:majorTickMark val="none"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>{txpr()}<c:crossAx val="{cross}"/><c:crosses val="min"/><c:crossBetween val="midCat"/><c:majorUnit val="{unit}"/></c:valAx>'
 series_xml=''.join(series).replace('c:xVal','c:cat').replace('c:yVal','c:val')
 category_axis=f'<c:catAx><c:axId val="{xid}"/><c:scaling><c:orientation val="minMax"/></c:scaling><c:delete val="0"/><c:axPos val="b"/><c:title><c:tx>{rich("Remaining challenges",2100)}</c:tx></c:title><c:numFmt formatCode="0" sourceLinked="0"/><c:majorTickMark val="none"/><c:tickLblPos val="nextTo"/>{txpr()}<c:crossAx val="{yid}"/><c:crosses val="min"/><c:auto val="1"/><c:lblAlgn val="ctr"/><c:lblOffset val="100"/></c:catAx>'
 chart=f'<c:chartSpace xmlns:c="{CNS}" xmlns:a="{ANS}" xmlns:r="{RNS}"><c:lang val="en-US"/><c:chart><c:title><c:tx>{rich(title,3000)}</c:tx><c:overlay val="0"/></c:title><c:autoTitleDeleted val="0"/><c:plotArea><c:layout/><c:lineChart><c:grouping val="standard"/><c:varyColors val="0"/>{series_xml}<c:axId val="{xid}"/><c:axId val="{yid}"/></c:lineChart>{category_axis}{axis(yid,xid,"l",0,maximum,10,ytitle)}</c:plotArea><c:legend><c:legendPos val="b"/>{txpr(2000)}<c:overlay val="0"/></c:legend><c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart><c:externalData r:id="rIdData"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>'
 put(f'ppt/charts/chart{k}.xml',chart);put(f'ppt/charts/_rels/chart{k}.xml.rels',f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdData" Type="{RNS}/package" Target="../embeddings/chart{k}.xlsx"/></Relationships>')
 rid=relation('chart',f'../charts/chart{k}.xml');shapeid+=1;o=dict(x=11.1+(k-1)*9.45,y=5.25,w=9.20,h=7.9)
 elements.append(f'<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="{shapeid}" name="Editable {metric} chart"/><p:cNvGraphicFramePr/><p:nvPr/></p:nvGraphicFramePr><p:xfrm><a:off x="{round(o["x"]*EMU)}" y="{round(o["y"]*EMU)}"/><a:ext cx="{round(o["w"]*EMU)}" cy="{round(o["h"]*EMU)}"/></p:xfrm><a:graphic><a:graphicData uri="{CNS}"><c:chart xmlns:c="{CNS}" r:id="{rid}"/></a:graphicData></a:graphic></p:graphicFrame>')
 chartmeta.append(dict(metric=metric,roles=vals,x=[1,2]))
# Match the scientific figure's denominator note with native editable text.
note=dict(kind='text',x=11.4,y=13.2,w=27.7,h=.5,size=17,font='Arial',bold=False,color=GREY,lines=['Same opportunity weights. Selected success = weighted corrections / weighted reviews. 95% clustered intervals.'],lineheight=20)
shapeid+=1;elements.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{shapeid}" name="Chart denominator note"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr>{xfrm(note)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr><p:txBody><a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0"/><a:lstStyle/><a:p><a:r><a:rPr sz="1700"><a:latin typeface="Arial"/></a:rPr><a:t>{escape(note["lines"][0])}</a:t></a:r></a:p></p:txBody></p:sp>')
for o in figures:
 if o['stem'].startswith('02_'):continue
 png=OUT/'figures'/(o['stem']+'.png');svg=OUT/'figures'/(o['stem']+'.svg');put('ppt/media/'+png.name,png.read_bytes());put('ppt/media/'+svg.name,svg.read_bytes());rp=relation('image','../media/'+png.name);rs=relation('image','../media/'+svg.name);shapeid+=1
 elements.append(f'<p:pic><p:nvPicPr><p:cNvPr id="{shapeid}" name="{o["stem"]} vector graphic"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{rp}"><a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}"><asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{rs}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr>{xfrm(o)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')
layoutid=relation('slideLayout','../slideLayouts/slideLayout1.xml')
put('ppt/slides/slide1.xml',f'<p:sld xmlns:p="{PNS}" xmlns:a="{ANS}" xmlns:r="{RNS}"><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:effectLst/></p:bgPr></p:bg><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>{"".join(elements)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')
put('ppt/slides/_rels/slide1.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="{r}" Type="{t}" Target="{u}"/>' for r,t,u in rels)+'</Relationships>')
empty='<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree>'
put('ppt/presentation.xml',f'<p:presentation xmlns:p="{PNS}" xmlns:a="{ANS}" xmlns:r="{RNS}"><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId2"/></p:sldMasterIdLst><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst><p:sldSz cx="{W*EMU}" cy="{H*EMU}" type="custom"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
def relxml(values):return '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="{a}" Type="{RNS}/{b}" Target="{c}"/>' for a,b,c in values)+'</Relationships>'
put('ppt/_rels/presentation.xml.rels',relxml([('rId1','slide','slides/slide1.xml'),('rId2','slideMaster','slideMasters/slideMaster1.xml')]))
put('ppt/slideMasters/slideMaster1.xml',f'<p:sldMaster xmlns:p="{PNS}" xmlns:a="{ANS}" xmlns:r="{RNS}"><p:cSld>{empty}</p:cSld><p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/><p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>')
put('ppt/slideMasters/_rels/slideMaster1.xml.rels',relxml([('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','theme','../theme/theme1.xml')]))
put('ppt/slideLayouts/slideLayout1.xml',f'<p:sldLayout xmlns:p="{PNS}" xmlns:a="{ANS}" type="blank" preserve="1"><p:cSld>{empty}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
put('ppt/slideLayouts/_rels/slideLayout1.xml.rels',relxml([('rId1','slideMaster','../slideMasters/slideMaster1.xml')]))
colors={'dk1':'222222','lt1':'FFFFFF','dk2':'555555','lt2':'F5F5F5','accent1':ORANGE,'accent2':BLUE,'accent3':'888888','accent4':'999999','accent5':'AAAAAA','accent6':'BBBBBB','hlink':'245F78','folHlink':'555555'}
put('ppt/theme/theme1.xml',f'<a:theme xmlns:a="{ANS}" name="Research"><a:themeElements><a:clrScheme name="Restrained orange">'+''.join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k,v in colors.items())+'</a:clrScheme><a:fontScheme name="Arial"><a:majorFont><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme><a:fmtScheme name="Simple"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst><a:lnStyleLst><a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst><a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst><a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>')
import re
theme=parts['ppt/theme/theme1.xml'].decode()
for tag in ['fillStyleLst','lnStyleLst','effectStyleLst','bgFillStyleLst']:
 theme=re.sub(f'<a:{tag}>(.*?)</a:{tag}>',lambda m:f'<a:{tag}>'+m.group(1)*3+f'</a:{tag}>',theme)
put('ppt/theme/theme1.xml',theme)
put('_rels/.rels',relxml([('rId1','officeDocument','ppt/presentation.xml')]))
overrides={'ppt/presentation.xml':'presentationml.presentation.main','ppt/slides/slide1.xml':'presentationml.slide','ppt/slideMasters/slideMaster1.xml':'presentationml.slideMaster','ppt/slideLayouts/slideLayout1.xml':'presentationml.slideLayout','ppt/theme/theme1.xml':'theme'}
types='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="svg" ContentType="image/svg+xml"/><Default Extension="xlsx" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"/>'
for part,kind in overrides.items():types+=f'<Override PartName="/{part}" ContentType="application/vnd.openxmlformats-officedocument.{kind}+xml"/>'
for i in range(1,4):types+=f'<Override PartName="/ppt/charts/chart{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.drawingml.chart+xml"/>'
put('[Content_Types].xml',types+'</Types>')
with ZipFile(OUT/'poster_editable.pptx','w',ZIP_DEFLATED) as z:
 for name,content in parts.items():z.writestr(name,content)
dump('logs/powerpoint_chart_data.json',chartmeta)
dump('logs/poster_export.json',dict(dimensions_inches=[W,H],editable_text=True,native_charts=3,embedded_workbooks=3,vector_comparison_panels=2,comparison_panels_editing='Replaceable SVG graphics;source CSV/scripts supplied',pdf_vector=True,powerpoint_gui_render_verified=False,pdf_and_png_render_verified=False,authorship_placeholders=True,prior_files_preserved=preserve()))
print('Created editable PowerPoint, vector40×30 PDF and preview;layout has no text overflow')
