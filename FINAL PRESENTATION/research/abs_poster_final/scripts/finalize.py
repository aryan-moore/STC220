"""Refresh delivery checks after visual-only revisions; do not repeat model fits."""
from common import *
from zipfile import ZipFile
from io import BytesIO
from xml.etree import ElementTree as ET
from PIL import Image
import subprocess
import fitz

previous=json.loads((OUT/'logs/final_verification.json').read_text())
assert previous['status']=='PASS' and previous['checks']==448
checked=pd.read_csv(OUT/'logs/verification_checks.csv')
assert len(checked)==448 and checked.passed.all()
assert sha(OUT/'logs/verification_checks.csv')==previous['artifact_sha256']['logs/verification_checks.csv']
# Reuse the completed numerical verification only while its source code, tables,
# and plotted values are unchanged. Layout/export/report code is checked below.
numerical=['scripts/common.py','scripts/matching_audit.py','scripts/diagnostics.py',
           'scripts/annotate_bridge.py','scripts/verify.py','figure_source_data.csv']
numerical += [p for p in previous['artifact_sha256'] if p.startswith('tables/')]
for p in numerical:
 assert sha(OUT/p)==previous['artifact_sha256'][p],p
mf=json.loads((OUT/'logs/input_manifest.json').read_text())
assert sha(OUT/'logs/protocol.json')==mf['protocol_sha256']
for p,h in mf['inputs'].items():assert sha(ROOT/p)==h,p
old=json.loads((PAPER/'logs/final_verification.json').read_text())
for p,h in old['artifact_sha256'].items():assert sha(PAPER/p)==h,p
assert preserve()==3162

checks=[]
def ck(name,yes,detail=''):
 checks.append(dict(check=name,passed=bool(yes),detail=str(detail)))
 assert yes,(name,detail)
primary=pd.read_csv(PAPER/'tables/unified_outcomes.csv')
# Execute the export-only checks from the verified script, not its numerical
# computations. This checks the final native-chart workbooks and all exports.
source=(OUT/'scripts/verify.py').read_text()
export_checks=source[source.index("ns={'p':"):source.index("ck('All older files preserved'")]
exec(compile(export_checks,str(OUT/'scripts/verify.py')+':export_checks','exec'))

skill=Path('/Users/aryanmoore/.codex/plugins/cache/openai-primary-runtime/presentations/26.1119.11507/skills/presentations/container_tools')
commands={
 'package_integrity':['inspect_presentation_package_integrity.py',str(OUT/'poster_editable.pptx'),'--fail-on-findings'],
 'layout_geometry':['inspect_presentation_layout_geometry.py',str(OUT/'poster_editable.pptx'),
  '--expected-slide-size-emu','36576000,27432000','--expected-slide-count','1',
  '--validate-heading-fit','--cover-role','none','--approved-font-family','Arial','--fail-on-findings']}
for name,args in commands.items():
 result=subprocess.run([sys.executable,str(skill/args[0]),*args[1:]],capture_output=True,text=True)
 dump('logs/'+name+'.json',dict(returncode=result.returncode,stdout=result.stdout,stderr=result.stderr))
 ck(name,result.returncode==0,result.stdout[-600:])

qa=json.loads((OUT/'logs/visual_review.json').read_text())
for p,h in qa['reviewed_artifact_sha256'].items():ck('Visual review current '+p,sha(OUT/p)==h)
ck('Human-readable visual assessment recorded',qa['status']=='PASS' and qa['native_powerpoint_render_verified'] is False)
with fitz.open(OUT/'poster_print.pdf') as doc:
 pix=doc[0].get_pixmap(matrix=fitz.Matrix(1,1),alpha=False)
 expected=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
 with Image.open(OUT/'poster_preview.png') as actual:
  ck('Preview pixels reproduce final PDF',actual.convert('RGB').tobytes()==expected.tobytes())
export=json.loads((OUT/'logs/poster_export.json').read_text())
export['pdf_and_png_render_verified']=True
export['powerpoint_gui_render_verified']=False
dump('logs/poster_export.json',export)
save('logs/delivery_checks.csv',pd.DataFrame(checks))
write('verification_report.md',f'''# Verification report

**PASS: 448 completed numerical/source checks, plus {len(checks)} final export and delivery checks.** Numerical tables, their source code, and figure values remain identical to the completed numerical verification. Visual-only revisions did not trigger new statistical fits.

- Independent cell-mask reconstruction, bridge estimates, cluster intervals, restricted-fit influences and numerical derivatives passed. Primary rates and all four bridge estimates match reproducible tables.
- Only two new models were fit, one matched-population model per role. No full model was refit and no broad hypothesis search was added.
- All five figures have SVG, PDF and 300 dpi PNG exports. Their numerical values and intervals are supplied in `figure_source_data.csv`.
- The final editable PowerPoint has one 40×30-inch slide, native text and three data charts with confidence intervals and embedded workbooks; two comparison graphics are replaceable SVGs with sources. The final package and layout validators report no findings. Native chart/workbook values match the original tables.
- The print PDF is 40×30 inches with vector scientific graphics. Its final preview pixels exactly reproduce the PDF render. Final visual review checked wrapping, label/interval collisions, legends, axes and physical-size legibility. See `logs/visual_review.json`.
- All 3,162 older snapshot files remain unchanged; frozen scientific inputs and earlier paper artifact hashes match. All 483 reserved games remain excluded; their outcomes were not accessed.

PowerPoint structure and geometry checks do not establish native application rendering. Microsoft PowerPoint and Artifact rendering are unavailable here. The PDF is the visually inspected print artifact; check the editable deck in PowerPoint before exporting or printing from that application. Author/affiliation fields intentionally remain placeholders. No submission or message was sent.

The contribution remains an exploratory replication and population-selection audit. Conceptual novelty is limited, and priority for the exact empirical diagnostic remains unverified. Selected support, fixed preprocessing, ridge bias, earlier hypothesis selection and observational endogeneity limit interpretation. The analysis does not identify causal scarcity effects, unreviewed errors or optimal strategy.
''')
assert preserve()==3162
dump('logs/final_verification.json',dict(status='PASS',checks=448,final_delivery_checks=len(checks),
 numerical_checks_reused_without_refitting=True,prior_files_preserved=3162,protected_games=483,
 protected_outcomes_accessed=False,new_model_fits=2,full_model_refits=0,
 pptx_structural_and_chart_data_verified=True,pptx_native_application_render_verified=False,
 pdf_vector_and_dimensions_verified=True,pdf_visual_review_verified=True,
 artifact_sha256={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file()
  and p.suffix in ['.md','.py','.csv','.pptx','.pdf','.svg','.png']
  and 'build' not in p.parts and '__pycache__' not in p.parts}))
print(f'PASS: 448 numerical checks retained; {len(checks)} final delivery checks; 3162 prior files preserved.')
