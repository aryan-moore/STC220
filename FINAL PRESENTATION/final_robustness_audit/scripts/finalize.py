"""Validate numerical delivery, local slide package and saved print rendering."""
from common import *
from zipfile import ZipFile
import xml.etree.ElementTree as ET
import posixpath, re
import pymupdf
from PIL import Image

def main():
 verify_inputs();pres=preserved()
 required=['matching_sensitivity.md','influence_audit.md','raw_vs_adjusted_explanation.md','claims_and_limitations.md',
           'poster_revision_recommendations.md','presentation_defense.md','final_decision.md']
 assert all((OUT/p).is_file() and (OUT/p).stat().st_size>500 for p in required)
 figures=[p for p in (OUT/'figures').glob('*.png')];assert len(figures)==4
 assert len(list((OUT/'figures').glob('*.pdf')))==4 and len(list((OUT/'figures').glob('*.svg')))==4
 a=pd.read_csv(OUT/'results/matching_sensitivity.csv');assert len(a)==18
 assert set(a.rule)==set(r[0] for r in RULES)
 assert (a.disproportionate_exclusion & a.majority_opportunities & a.majority_corrections_excluded & a.attenuated_magnitude).all()
 assert (a.paired_ci_low>0).all()
 independent=json.loads((OUT/'logs/final_numerical_verification.json').read_text());assert independent['new_models_fit']==0
 layout=json.loads((OUT/'logs/poster_layout.json').read_text());assert not layout['text_overflows']
 with pymupdf.open(OUT/'poster_revised.pdf') as doc:
  assert len(doc)==1;page=doc[0];assert abs(page.rect.width-2880)<.01 and abs(page.rect.height-2160)<.01
  text=page.get_text();assert '\ufffd' not in text
  for val in ['88.5%','11.0%','114,908','129,786','1,799','198','188,289','1,339','483','82.1','96.7','1.8','46.8','4.97','3.66','6.28']:
   assert val in text,val
  assert '[Author' not in text and '[Affiliation' not in text and 'Full population' not in text
  for block in page.get_text('dict')['blocks']:
   if block['type']!=0:continue
   for l in block['lines']:
    x0,y0,x1,y1=l['bbox'];assert x0>=0 and y0>=0 and x1<=2880.1 and y1<=2160.1,l['bbox']
  pix=page.get_pixmap(matrix=pymupdf.Matrix(1,1),alpha=False)
  png=Image.open(OUT/'poster_revised_preview.png').convert('RGB')
  assert png.size==(pix.width,pix.height) and png.tobytes()==pix.samples
  fonts=page.get_fonts(full=True);assert fonts
 with ZipFile(OUT/'poster_revised.pptx') as z:
  names=set(z.namelist());ns={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
  root=ET.fromstring(z.read('ppt/presentation.xml'));sz=root.find('p:sldSz',ns)
  assert int(sz.attrib['cx'])==40*914400 and int(sz.attrib['cy'])==30*914400
  assert len(root.findall('p:sldIdLst/p:sldId',ns))==1
  native=ET.fromstring(z.read('ppt/slides/slide1.xml'));tx=[v.text or '' for v in native.findall('.//a:t',ns)]
  expected=[v for o in layout['text_and_rules'] if o['kind']=='text' for v in o['lines']];assert tx==expected
  assert len(native.findall('.//p:pic',ns))==1
  for name in names:
   if name.endswith(('.xml','.rels')):ET.fromstring(z.read(name))
   if name.endswith('.rels'):
    source='' if name=='_rels/.rels' else name.replace('/_rels/','/').removesuffix('.rels')
    for node in ET.fromstring(z.read(name)):
     if node.attrib.get('TargetMode')=='External':continue
     target=posixpath.normpath(posixpath.join(posixpath.dirname(source),node.attrib['Target']))
     assert target in names,(name,target)
  with ZipFile(ROOT/'FINAL PRESENTATION/poster/poster_editable.pptx') as original:
   assert z.read('ppt/theme/theme1.xml')==original.read('ppt/theme/theme1.xml')
 identity=json.loads((OUT/'poster_identity.json').read_text())
 review_path=OUT/'logs/visual_review.json'
 review=json.loads(review_path.read_text()) if review_path.exists() else {}
 visually_reviewed=review.get('pdf_sha256')==sha(OUT/'poster_revised.pdf') and review.get('preview_sha256')==sha(OUT/'poster_revised_preview.png') and review.get('all_four_figures_checked',False)
 delivery=dict(**pres,all_requested_reports_present=True,all_18_rules_included=True,new_statistical_models_fit=0,
               diagnostic_figures=4,pdf_pages=1,dimensions_inches=[40,30],native_editable_text=True,
               scientific_graphics='vector SVG with PNG fallback, source tables and code',pdf_preview_pixel_match=True,
               original_master_theme_preserved=True,pptx_relationships_and_xml_valid=True,powerpoint_application_render_verified=False,
               identity_confirmation_pending=not identity['additional_authors_and_affiliation_confirmed'],
               poster_visual_review_required=not visually_reviewed,poster_visual_review_complete=visually_reviewed)
 dump('logs/delivery_verification.json',delivery)
 # Fingerprint delivered evidence and code, excluding volatile checks and internal previews.
 files=[p for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.json','.csv','.pdf','.pptx','.png','.svg']
        and 'logs' not in p.relative_to(OUT).parts and '__pycache__' not in p.parts]
 dump('logs/delivery_manifest.json',{str(p.relative_to(OUT)):sha(p) for p in sorted(files)})
 print(json.dumps(delivery,indent=2))

if __name__=='__main__':main()
