from common import *
import importlib.metadata as metadata
checks=[]
def ck(name,b,detail=''):
 checks.append(dict(check=name,passed=bool(b),detail=str(detail)))
 if not b:raise AssertionError((name,detail))
av=json.loads((OUT/'logs/analysis_verification.json').read_text());ck('Independent analysis verification passed',av['status']=='PASS' and av['checks']==457)
manifest=json.loads((OUT/'logs/input_manifest.json').read_text());ck('Frozen protocol preserved',sha(OUT/'logs/protocol.json')==manifest['protocol_sha256'])
for p,h in manifest['inputs'].items():ck('Input preserved '+p,sha(ROOT/p)==h)
gate=json.loads((OUT/'logs/paper_gate.json').read_text());ck('Explicit GO gate before paper',gate['decision']=='GO' and gate['recorded_before_full_draft'] and (OUT/'logs/paper_gate.json').stat().st_mtime_ns<(OUT/'paper_draft.md').stat().st_mtime_ns)
build=json.loads((OUT/'logs/manuscript_build.json').read_text());ck('Final paper matches generated artifact',build['paper_sha256']==sha(OUT/'paper_draft.md') and build['paper_written_after_gate'])
required=['README.md','decision_report.md','research_contribution.md','paper_draft.md','data_denominator_audit.md','methods.md','literature_comparison.md','figure_captions.md','reproduction.md','tables/unified_three_outcomes.md','tables/robustness.md']
for p in required:ck('Requested artifact present '+p,(OUT/p).is_file() and (OUT/p).stat().st_size>400)
paper=(OUT/'paper_draft.md').read_text()
for term in ['Abstract','Introduction','Related work','Data and outcome','Statistical methods','Results','Discussion','Limitations','Conclusion','References']:
 ck('Manuscript section '+term,term in paper)
ck('Manuscript substantive length',len(paper.split())>2500)
for term in ['exploratory','483','not a','Strict','correction yield','uncertainty']:
 ck('Required qualification '+term,term.lower() in paper.lower())
coverage=pd.read_csv(OUT/'tables/review_coverage.csv').set_index('role');ck('One excluded batting win disclosed',coverage.loc['Batter','excluded_reviews']==1 and coverage.loc['Batter','excluded_invalid_geometry']==1 and coverage.loc['Batter','excluded_official_overturns']==1)
ck('All defensive reviews accounted',coverage.loc['Defense','all_exploration_regulation_reviews']==3103 and coverage.loc['Defense','excluded_reviews']==0)
q=pd.read_pickle(OUT/'logs/analysis_rows.pkl.gz');_,yes,no=auth(q);ck('483 reserved games excluded',len(no)==483 and not set(q.game_pk)&no)
table=pd.read_csv(OUT/'tables/unified_three_outcomes.csv');ck('Raw+primary unified outcome coverage',len(table[table.method.isin(['raw','overlap_geometry'])])==12)
primary=pd.read_csv(OUT/'tables/primary_six_contrasts.csv');ck('Primary numeric manuscript anchors',abs(primary.loc[primary.role.eq('Defense')&primary.outcome.eq('yield_difference'),'estimate'].iloc[0]+5.409868912275882)<1e-10 and abs(primary.loc[primary.role.eq('Defense')&primary.outcome.eq('success_difference'),'estimate'].iloc[0]-9.414616743581622)<1e-10)
ret=pd.read_csv(OUT/'tables/common_support_retention.csv').set_index('role');ck('Event-retention conclusion supported',ret.loc['Defense','opportunity_fraction']>.88 and ret.loc['Defense','correction_fraction']<.111)
for stem in ['01_three_outcomes','02_target_sensitivity','03_yield_accounting','04_selection_and_support']:
 for ext in ['png','svg']:ck('Scientific figure '+stem+ext,(OUT/'figures'/(stem+'.'+ext)).stat().st_size>10000)
# Internal Markdown paths must resolve;external links were manually verified in the focused source review.
for p in OUT.rglob('*.md'):
 for target in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if not target.startswith(('https://','http://','#')):ck('Local link '+str(p.relative_to(OUT))+target,(p.parent/target.split('#')[0]).exists())
ck('All earlier files preserved',preserve()==manifest['prior_files'])
save('logs/final_verification_checks.csv',pd.DataFrame(checks));files={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and p.suffix in ['.md','.py','.csv','.png','.svg'] and '__pycache__' not in p.parts}
versions={n:metadata.version(n) for n in ['numpy','pandas','scipy','scikit-learn','statsmodels','patsy','matplotlib']}
dump('logs/final_verification.json',dict(status='PASS',analysis_checks=av['checks'],final_checks=len(checks),decision='GO',scope='Exploratory STC220 replication-and-extension',paper_words=len(paper.split()),prior_files_preserved=manifest['prior_files'],protected_games=483,protected_outcomes_accessed=False,source_hashes_match=True,versions=versions,artifact_sha256=files))
print('PASS;',av['checks'],'analysis checks;',len(checks),'final checks; complete paper;',preserve(),'prior files preserved')
