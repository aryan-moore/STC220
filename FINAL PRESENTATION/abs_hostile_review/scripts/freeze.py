from common import *
import shutil
inputs=['results/exploratory_directions/game_split.csv','abs_poster_final/logs/audited_rows_Defense.pkl.gz','abs_poster_final/logs/audited_rows_Batter.pkl.gz','abs_inventory_paper/logs/analysis_rows.pkl.gz','abs_inventory_paper/tables/unified_outcomes.csv','abs_inventory_paper/tables/raw_counts_rates.csv','abs_poster_final/tables/bridge_results.csv','abs_methods_extension/results/selection_bridge_changes.csv','FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv','FINAL PRESENTATION/final_robustness_audit/results/effective_sample_sizes.csv','FINAL PRESENTATION/abs_poster_story_revision/poster_abs_story_revision.pdf','FINAL PRESENTATION/abs_poster_story_revision/poster_abs_story_revision.svg','abs_poster_final/logs/course_requirements.json']
for role in ['Batter','Defense']:
 inputs += [f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json',f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz',f'abs_inventory_paper/tables/balance_overlap_geometry_{role}.csv']
manifest={p:sha(ROOT/p) for p in inputs}
manifest['protocol.md']=sha(OUT/'protocol.md')
dump('logs/inputs.json',manifest)
inventory=[];old={}
for base,ds,fs in os.walk(ROOT):
 ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','mplconfig','plot_cache'} and Path(base)/d!=OUT]
 for n in fs:
  if n=='.DS_Store':continue
  p=Path(base)/n;st=p.stat();rel=str(p.relative_to(ROOT));old[rel]=[st.st_size,st.st_mtime_ns]
  inventory.append(dict(path=rel,bytes=st.st_size,extension=p.suffix,abs_relevance=('abs' in rel.lower() or 'poster' in rel.lower() or rel.startswith('Assignments/'))))
dump('logs/prior_files.json',old);save('repository_inventory.csv',pd.DataFrame(inventory))
posters={p:sha(ROOT/p) for p in old if ('poster' in p.lower() and Path(p).suffix.lower() in {'.pdf','.pptx','.svg'})}
dump('logs/poster_hashes.json',posters)
for p in inputs:
 if Path(p).suffix in {'.csv','.json'}:shutil.copyfile(ROOT/p,OUT/'sources'/Path(p).name)
shutil.copyfile('/Users/aryanmoore/.codex/attachments/4aa758e8-af53-4675-b6c8-8bbafcd26c68/Pasted text.txt',OUT/'sources/user_brief.txt')
print('Frozen inputs',len(manifest),'prior files',len(old),'poster artifacts',len(posters))
