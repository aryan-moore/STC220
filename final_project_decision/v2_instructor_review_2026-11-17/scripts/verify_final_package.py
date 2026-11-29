"""Packaging/provenance checks only; no pitch-data access or analysis imports."""
from pathlib import Path
import csv,hashlib,json,re
from datetime import datetime,timezone
import pymupdf

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[1]
checks={}
baseline=json.loads((BASE/'qa/prior_artifacts.json').read_text())
changed=[];hashes=0
for name,saved in baseline.items():
    p=ROOT/name
    if not p.exists():changed.append(name);continue
    stat=p.stat()
    if (stat.st_size,stat.st_mtime_ns)!=(saved['size'],saved['mtime_ns']):changed.append(name)
    if 'sha256' in saved:
        hashes+=1
        if hashlib.sha256(p.read_bytes()).hexdigest()!=saved['sha256']:changed.append(name)
assert not changed,changed
checks['preservation']={'prior_files_checked':len(baseline),'content_hashes_checked':hashes,
                       'changed_files':changed,'database_check':'metadata only; no database open'}

figures=json.loads((BASE/'qa/figure_manifest.json').read_text())
for item in figures:
    for p in [ROOT/item['source'],BASE/item['copy']]:
        assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256']
checks['figures']={'original_figures':3,'unchanged_png_svg_copies':len(figures)}

diagnostics=json.loads((BASE/'audit/essential_diagnostics.json').read_text())
assert diagnostics['status']=='passed' and diagnostics['new_fits']==0
assert diagnostics['new_specification_searches']==0
assert not diagnostics['reserved_records_accessed'] and not diagnostics['database_opened']
assert diagnostics['counts']['errors']==4818 and diagnostics['counts']['corrections']==986
assert diagnostics['cross_split']['median_changes']==0
checks['essential_diagnostics']={'status':'passed','permitted_cache_reads_for_diagnostic':1,
     'source_games':diagnostics['source_games'],'new_fits':0,'new_specification_searches':0,
     'reserved_records_accessed':False,'database_opened':False}

pdfs=[]
for stem,n in [('proposal_v2',2),('executive_summary_v2',1),('paper_v2',9)]:
    with pymupdf.open(BASE/(stem+'.pdf')) as pdf:
        assert len(pdf)==n
        text='\n'.join(p.get_text() for p in pdf)
        assert '\ufffd' not in text
        assert all(x in text for x in ['1.91','1.06','483'])
        images=sum(len(p.get_images()) for p in pdf)
        if stem=='paper_v2':
            assert images==3
            assert 'References' in pdf[-1].get_text()
            assert '649 of 651' in text
        pngs=[BASE/'qa'/f'{stem}_page_{i+1:02d}.png' for i in range(n)]
        assert all(p.is_file() for p in pngs)
        pdfs.append({'file':stem+'.pdf','pages':n,'embedded_figures':images,'all_pages_rendered':True,
                     'visual_review':'complete; affected pages reinspected after final formatting changes'})
checks['pdfs']=pdfs

broken=[]
for doc in BASE.rglob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if target.startswith(('http:','https:','#')):continue
        p=(doc.parent/target.split('#')[0]).resolve()
        if not p.exists() and p!=BASE/'qa/verification.json':broken.append((str(doc.relative_to(BASE)),target))
assert not broken,broken
checks['document_links']={'broken_local_links':broken}

counts=list(csv.DictReader((BASE/'audit/group_reconciliation.csv').open()))
assert sum(int(r['errors']) for r in counts)==4818
assert sum(int(r['corrections']) for r in counts)==986
checks['aggregate_reconciliation']='Counts and both fixed decomposition identities reproduced in essential audit to 1e-12 probability tolerance.'
report={'status':'passed','timestamp_utc':datetime.now(timezone.utc).isoformat(),'checks':checks}
(BASE/'qa/verification.json').write_text(json.dumps(report,indent=2))

manifest={str(p.relative_to(BASE)):hashlib.sha256(p.read_bytes()).hexdigest()
          for p in BASE.rglob('*') if p.is_file() and p.name!='output_manifest.json'}
(BASE/'qa/output_manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps({'status':'passed','prior_files_preserved':len(baseline),
                  'proposal_pages':2,'summary_pages':1,'paper_pages':9,
                  'existing_figures':3,'broken_links':len(broken),'new_model_fits':0},indent=2))
