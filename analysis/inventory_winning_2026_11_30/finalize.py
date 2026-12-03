"""Final package audit, after all final PDF pages have been inspected."""
from common import *
import sys,platform,importlib.metadata,re
import pymupdf

def main():
 checks=[]
 def ck(name,x):
  assert x,name;checks.append(dict(check=name,passed=bool(x)))
 v=json.loads((OUT/'verification_summary.json').read_text());m=json.loads((OUT/'report_manifest.json').read_text());recommend=json.loads((OUT/'final_recommendation.json').read_text())
 ck('133 scientific/source checks passed',v['checks']==133 and v['passed']==133)
 ck('No-go recommendation matches failed numerical gate',recommend['go'] is False and json.loads((OUT/'primary_prediction_gate.json').read_text())['numerical_go'] is False)
 ck('No full paper created',not (OUT/'paper.pdf').exists() and not (OUT/'paper.md').exists())
 doc=pymupdf.open(OUT/'feasibility_report.pdf');text=re.sub(r'\s+',' ','\n'.join(p.get_text() for p in doc))
 ck('Seven complete report pages',len(doc)==7 and min(len(p.get_text()) for p in doc)>1500)
 ck('Final previews exist',all((OUT/'qa/final'/f'report_page_{i:02}.png').exists() for i in range(1,8)))
 ck('No replacement glyphs','\ufffd' not in text)
 ck('Main primary model values present',all(n in text for n in ['0.37585','0.37722','0.11947','0.11988','-0.00136','-0.01223','+0.00169']))
 ck('Both uncertainty definitions disclosed','conditional 95%' in text and 'training/test-refit 95%' in text)
 ck('No future-onset classification disclosed','later exhaustion is blank' in text)
 ck('Game outcome limitation disclosed','no claim of independent official-final-status verification' in text)
 ck('Relative-inventory model limitation disclosed','equal-and-opposite inventory log-odds' in text)
 ck('Secondary timing result included','B-minus-C loss' in text)
 ck('Mechanism run units qualified','32.64 actual runs lost' in text and 'potential run-expectancy units' in text)
 ck('Stopped pitcher extension disclosed','training maximum is six failures' in text)
 ck('Final PDF hash matches renderer',sha(OUT/'feasibility_report.pdf')==m['pdf_sha256'])
 ck('Final figure hash matches renderer',sha(OUT/'win_probability_inventory.png')==m['figure_sha256'])
 ck('All final figure formats exist',all((OUT/('win_probability_inventory.'+e)).exists() for e in ['png','svg','pdf']))
 grid=pd.read_csv(OUT/'final_figure_points.csv');ck('Nine supported reference points',int(grid.figure_supported.sum())==9)
 pred=pd.read_csv(OUT/'prediction_metrics.csv');cp=pd.read_csv(OUT/'paired_prediction_comparisons.csv');rows=[]
 for inning in [5,7,9]:
  a=pred[pred.landmark.eq(inning)&pred.model.eq('A')].iloc[0];b=pred[pred.landmark.eq(inning)&pred.model.eq('B')].iloc[0];row=dict(landmark=inning,primary=inning==7,training_games=int(a.training_games),exploration_games=int(a.exploration_games),A_log_loss=a.log_loss,B_log_loss=b.log_loss,A_brier=a.brier,B_brier=b.brier)
  for metric in ['log_loss','brier']:
   c=cp[cp.landmark.eq(inning)&cp.comparison.eq('A minus B')&cp.metric.eq(metric)].iloc[0]
   for key in ['improvement','conditional_lo95','conditional_hi95','fit_aware_lo95','fit_aware_hi95']:row[metric+'_'+key]=c[key]
  rows.append(row)
 save('summary_prediction_table',pd.DataFrame(rows))
 prior=preserve();ck('2508 earlier artifacts unchanged',prior==2508)
 source=json.loads((OUT/'source_manifest.json').read_text());st=Path(source['database']).stat();ck('SQLite size andmtime unchanged',st.st_size==source['size'] and st.st_mtime_ns==source['mtime_ns'])
 ck('Original authorized cache unchanged',sha(Path(source['cache_source']))==source['cache_source_sha256'])
 ck('Protocol unchanged',sha(HERE/'protocol.json')==source['protocol_sha256'])
 ck('Protected database outcomes not queried',source['protected_outcomes_accessed'] is False and v['protected_outcomes_accessed'] is False)
 ck('No pitcher ability model fitted',json.loads((OUT/'pitcher_gate.json').read_text())['pitcher_ability_model_fitted'] is False)
 versions={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','matplotlib','reportlab','pymupdf']};(OUT/'requirements.txt').write_text('\n'.join(k+'=='+v for k,v in versions.items())+'\n')
 dump('reproducibility_environment.json',dict(python=sys.version,platform=platform.platform(),packages=versions,script_hashes={p.name:sha(p) for p in HERE.iterdir() if p.is_file()},authorized_cache_sha256=sha(OUT/'authorized_pitches.pkl.gz')))
 save('package_verification_checks',pd.DataFrame(checks))
 dump('final_verification_summary.json',dict(scientific_checks=133,package_checks=len(checks),all_passed=True,prior_artifacts_preserved=prior,protected_database_outcomes_accessed=False,pdf_pages=len(doc),visual_review='All seven final page PNGs and the main figure inspected; no clipping, overlap or missing glyphs observed.'))
 (OUT/'FINAL_VERIFICATION.txt').write_text(f'''FINAL VERIFICATION - INVENTORY AND WINNING

Scientific/source checks:133/133 passed.
Package checks:{len(checks)}/{len(checks)} passed.
Visual quality: all seven final report pages and the main figure inspected.
No clipping, overlapping content or missing glyphs observed. Data tables and
figure labels agree with the saved statistical outputs. Final page PNGs are in
qa/final; older layout previews in qa are development artifacts only.

Primary result: start of top7,602 training games,1,337 exploration games.
Baseline log loss0.3758549321; inventory0.3772174594.
Paired improvement A-minus-B:-0.0013625273.
Conditional95% interval:[-0.0029350198,+0.0002788683].
Training/test-refit95% interval:[-0.0122288391,+0.0016863025].
Brier scores:0.1194686431 versus0.1198794429 (inventory worse).
Timing addition does not improve the held-out point scores.

Mechanism:251 estimated errors after7 for teams already at zero, all uncorrected.
Incoming estimated-error rate difference is inconclusive. Uncorrected-error rate
difference is descriptive and is not a causal loss-of-challenge effect. The32.64
run-expectancy units are gross potential call-flip stakes, not actual runs or wins.

Pitcher extension: gate failed. Training maximum6 failed batter challenges;
zero pitchers meet the predeclared dual-split support rule. No ability model fit.

Scope: all estimates exploratory, game-disjoint rather than prospective
chronological validation; no future-onset predictors. Relative-inventory feature
form and sparse reference contexts are explicit limitations. Outcome completion
is internally audited; three uncertain2026 endings are quarantined, not declared
officially incomplete. Eight other endings rely on stored terminal endpoints.

Preserved:{prior} earlier artifacts. SQLite size/mtime unchanged. Every2026 query
has an explicit authorized-game whitelist. Protected483 outcomes not queried.

Decision:NO-GO for a new winning-prediction paper. Feasibility report only.

Final report SHA-256:{sha(OUT/'feasibility_report.pdf')}
Main figure SHA-256:{sha(OUT/'win_probability_inventory.png')}
''')
 print(json.dumps(dict(scientific_checks=133,package_checks=len(checks),prior_artifacts_preserved=prior,pdf_pages=len(doc),go=False)),flush=True)

if __name__=='__main__':main()
