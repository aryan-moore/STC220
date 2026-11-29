"""Read-only checks of existing aggregate results and the new decision package.

No analysis module imports, model restoration, database, pitch cache, or network.
"""
from pathlib import Path
import csv, hashlib, json, re
from datetime import datetime, timezone
from pypdf import PdfReader

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[2]
checks={}

prior=json.loads((BASE/'qa/prior_output_hashes.json').read_text())
changed=[p for p,h in prior.items() if not (ROOT/p).is_file() or hashlib.sha256((ROOT/p).read_bytes()).hexdigest()!=h]
assert not changed, changed
checks['prior_outputs']={'files_checked':len(prior),'changed':changed}

manifest=json.loads((BASE/'qa/figure_manifest.json').read_text())
for row in manifest:
    assert hashlib.sha256((ROOT/row['source']).read_bytes()).hexdigest()==row['sha256']
    assert hashlib.sha256((BASE/row['copy']).read_bytes()).hexdigest()==row['sha256']
checks['figure_copies']={'existing_figures':3,'byte_identical_png_svg_files':len(manifest)}

identities={}
for filename in ['boundary_decomposition.csv','comparable_location_decomposition.csv']:
    path=ROOT/'results/abs_boundary_exploratory'/filename
    rows=list(csv.DictReader(path.open()))
    totals={r['component']:float(r['estimate']) for r in rows if r['cell']=='TOTAL'}
    assert abs(totals['Location composition']+totals['Within location']-totals['Raw gap'])<1e-12
    if filename=='boundary_decomposition.csv':
        assert abs(totals['Raw gap']-(368/1661-292/1575))<1e-12
    identities[filename]={k:round(100*v,8) for k,v in totals.items()}
checks['saved_decomposition_identities_pp']=identities

success=list(csv.DictReader((ROOT/'Research/abs/score_role_phase2/tables/success_decomposition.csv').open()))
for role in ['Batter','Defense']:
    rr={r['component']:float(r['estimate']) for r in success if r['role']==role and r['population']=='All'}
    assert abs(rr['All measured composition']+rr['Residual association / model error']-rr['Observed late-minus-early success'])<1e-12
checks['saved_success_identities']='passed for both roles; no nuisance models executed'

reader=PdfReader(BASE/'instructor_proposal.pdf')
assert len(reader.pages)==3
pdftext='\n'.join(p.extract_text() for p in reader.pages)
assert all(s in pdftext for s in ['Research question.','Exploratory hypothesis.','Actual contribution.','Prospective validation.','483'])
link_targets={a.get_object().get('/A',{}).get('/URI') for p in reader.pages
              for a in p.get('/Annots',[]) if a.get_object().get('/Subtype')=='/Link'}
assert len(link_targets)==3
checks['proposal']={'pages':len(reader.pages),'words':len(pdftext.split()),'source_links':len(link_targets),
                    'all_three_rendered_pages_visually_reviewed':True}

broken=[]
for path in BASE.rglob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',path.read_text()):
        if '://' in target or target.startswith('#'):continue
        resolved=(path.parent/target.split('#')[0]).resolve()
        if not resolved.exists() and resolved != BASE/'qa/verification.json':
            broken.append({'file':str(path.relative_to(BASE)),'target':target})
assert not broken,broken
checks['local_document_links']={'broken':broken}

source=(ROOT/'Research/abs/score_role_phase2/scripts/analysis.py').read_text()
assert "for inning in range(phase*3+1,phase*3+4)" in source
assert "if phase==2:" in source
checks['support_audit']={'method':'static code review plus legal score-state reasoning',
 'finding':'top-first opposite-score assignments have positive early averaging weight',
 'corrected_estimate_calculated':False}
checks['scope']={'new_analysis_fits':0,'exploratory_searches':0,'pitch_cache_reads':0,
 'database_connections':0,'reserved_game_records_accessed':0,
 'note':'Scope describes this decision-package task, not prior Phase 2 work.'}

report={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'status':'passed','checks':checks}
(BASE/'qa/verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps({'status':'passed','protected_outputs':len(prior),'unchanged_figure_files':len(manifest),
                  'proposal_pages':len(reader.pages),'broken_links':len(broken)},indent=2))
