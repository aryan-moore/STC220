"""Package verification after complete page/figure visual inspection."""
from audit import *
import pymupdf,re,sys,importlib.metadata

def main():
 checks=[]
 def ck(name,ok):
  assert ok,name;checks.append(dict(check=name,passed=bool(ok)))
 d=json.loads((OUT/'decision.json').read_text());m=json.loads((OUT/'source_manifest.json').read_text());r=json.loads((OUT/'report_manifest.json').read_text());f=pd.read_csv(OUT/'results_table.csv');a=json.loads((OUT/'forecast_decision.json').read_text())
 source=pd.read_csv(OUT/'verification_checks.csv');forecast=pd.read_csv(OUT/'forecast_verification_checks.csv')
 ck('11 source and29 forecast checks passed',len(source)==11 and source.passed.all() and len(forecast)==29 and forecast.passed.all())
 ck('573061 rows have zero recorded umpire identity',int(f.raw_pitch_events.sum())==573061 and int(f.nonnull_umpire_pitches.sum())==0)
 ck('294063 geometry-classifiable original calls',int(f.valid_original_calls_and_geometry.sum())==294063)
 ck('All1942 games have early and later calls',int(f.games_with_early_and_later_calls.sum())==1942)
 ck('One model specification, six fits and positive game-level estimate',a['model_specifications']==1 and d['forecast_models_fitted']==6 and m['forecast_models_fitted']==6 and d['predictive_effect_tested'] and not d['predictive_effect_zero_claimed'])
 doc=pymupdf.open(OUT/'feasibility_audit.pdf');text=re.sub(r'\s+',' ','\n'.join(x.get_text() for x in doc))
 ck('Four complete report pages',len(doc)==4 and min(len(p.get_text()) for p in doc)>1800)
 ck('No missing glyphs','\ufffd' not in text)
 ck('Missing historical identity distinguished from game-level signal','every authorized umpire ID is missing' in text and 'small game-level forecast association' in text)
 ck('Primary forecast metrics and intervals present',all(s in text for s in ['0.139182','0.138900','0.000282','0.000112','0.000451','0.043106','0.043038']))
 ck('Restricted location coverage and noncausal interpretation explicit','14,715 later calls (11.1%)' in text and 'not a causal effect' in text)
 ck('No novelty priority claim','not proof of priority' in text and 'full-paper link failed to open' in text)
 ck('Both boundary estimates and uncertainty quoted','1.91 pp [0.90, 2.91]' in text and '1.06 pp [-0.26, 2.38]' in text)
 ck('Existing boundary source supports quoted numbers',all(s in (ROOT/'Research/abs/final_paper_v1_2026_11_29/paper.md').read_text() for s in ['1.91','1.06','0.26','2.38']))
 ck('Final PDF and figure hashes match renderer',sha(OUT/'feasibility_audit.pdf')==r['pdf_sha256'] and sha(OUT/'forecast_performance.png')==r['figure_sha256'])
 ck('Final results table includes six rows and conditional intervals',len(pd.read_csv(OUT/'final_results_table.csv'))==6 and 'pointwise' in text and 'no training refit uncertainty' in text)
 ck('Exact protocol unchanged since fitting',sha(HERE/'prediction_protocol.json')==a['protocol_sha256'])
 ck('All saved output images and tables exist',all((OUT/x).exists() for x in ['forecast_performance.png','forecast_performance.svg','forecast_performance.pdf','final_results_table.csv','forecast_results_table.csv','calibration_summary.csv','calibration_bins.csv','references.txt','RUN.txt']))
 ck('Earlier audit-only phase explicitly archived',all((OUT/'development_data_gate_only'/x).exists() for x in ['feasibility_audit.pdf','decision.json','README.txt']))
 n=preserve();ck('2621 earlier artifacts preserved',n==2621)
 st=Path(m['database']).stat();ck('SQLite source unchanged',st.st_size==m['size'] and st.st_mtime_ns==m['mtime_ns'])
 ck('Original authorized cache unchanged',sha(Path(m['cache']))==m['cache_sha256'])
 ck('Protected outcomes not accessed',not m['protected_outcomes_accessed'] and not d['protected_games_accessed'] and not a['protected_games_accessed'])
 ck('No-go and boundary-paper recommendation explicit',not a['go'] and not d['go'] and 'No-go for a new umpire-learning paper' in text)
 save('package_verification_checks',pd.DataFrame(checks));dump('final_verification.json',dict(source_checks=len(source),forecast_checks=len(forecast),package_checks=len(checks),all_passed=True,forecast_model_fits=6,model_specifications=1,go=False,earlier_artifacts_preserved=n,protected_games_accessed=False,visual_review='All four final report pages and the two-panel performance figure inspected; no clipping, overlap or missing glyphs observed.'))
 versions={k:importlib.metadata.version(k) for k in ['numpy','pandas','scipy','scikit-learn','joblib','matplotlib','reportlab','pymupdf']};(OUT/'requirements.txt').write_text('\n'.join(k+'=='+v for k,v in versions.items())+'\n')
 dump('reproducibility.json',dict(python=sys.version,packages=versions,scripts={p.name:sha(p) for p in HERE.glob('*.py')},protocol_sha256=sha(HERE/'prediction_protocol.json'),rng_seed=20261130,bootstrap_seed=20261131,bootstrap_draws=2000))
 (OUT/'FINAL_VERIFICATION.txt').write_text(f'''FINAL VERIFICATION - EARLY-TO-LATE CALLED-STRIKE FORECAST

Source checks:{len(source)}/{len(source)} passed.
Forecast checks:{len(forecast)}/{len(forecast)} passed.
Package checks:{len(checks)}/{len(checks)} passed.
All four final report pages and the two-panel figure visually inspected.

603 training +1,339 exploration games;573,061 raw pitch events.
Umpire values:0; games linked to historical identity:0.
Valid original calls:91,126 training,202,937 exploration.
Exploration early1-3:70,204; evaluation4-9:132,733.
Original-call reconstruction matches the cache and8,414 authorized reviews.
All raw SQL queries explicitly whitelist permitted IDs.

One fixed specification, five out-of-game crossfits +one final baseline fit.
Shrinkage estimated using training early out-of-game residual summaries only.
Exploration offsets fixed through3; no later call updates its own offset.
No whole-game position-player filter, final ruling or game ID is a feature.
Baseline saved predictions independently reproduced from the fitted model.
Loss arithmetic, frozen offsets, gains and paired game intervals reproduced.

Log-loss gain0.0002824087, conditional95% CI[0.0001118758,0.0004507661].
Brier gain0.0000676056; mean absolute prediction change0.3904pp overall,
1.6844pp on baseline0.1-0.9. Spatial common-support retains11.1% of later calls.
Game-level positive association, NOT an identity-adjusted umpire-learning result.
Intervals omit training refits, unknown repeated-umpire clustering and topic
selection uncertainty. No causal effect or baseball action utility validated.

NO-GO: small full-sample gain, historical identity independence untestable,
and narrow originality not firmly established beyond close prior work.
Recommendation: finalize the existing exploratory boundary-composition paper;
coarse/finer components both reported, finer interval crosses zero.

Preserved:{n} earlier artifacts; source database and cache unchanged.
Protected483 games not queried. No external umpire-assignment data acquired.
Initial no-fit audit archived; final report supersedes that phase.

Final report SHA-256:{sha(OUT/'feasibility_audit.pdf')}
Final figure SHA-256:{sha(OUT/'forecast_performance.png')}
''')
 print(json.dumps(dict(source_checks=len(source),forecast_checks=len(forecast),package_checks=len(checks),pages=4,earlier_artifacts_preserved=n,go=False)),flush=True)

if __name__=='__main__':main()
