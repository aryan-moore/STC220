from common import *
if (OUT/'logs/input_manifest.json').exists():raise SystemExit('Frozen already; refusing overwrite')
inputs=['results/exploratory_directions/game_split.csv','abs_inventory_paper/logs/analysis_rows.pkl.gz',
        'analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py','analysis/abs_inventory_discovery_2026_12_01/methods.py',
        'finalist_validation/scripts/models.py','abs_inventory_paper/scripts/methods.py','abs_poster_final/tables/bridge_results.csv',
        'abs_methods_extension/results/selection_bridge_changes.csv','abs_poster_final/tables/weighted_target_accounting.csv',
        'abs_inventory_paper/tables/unified_outcomes.csv']
for role in ['Batter','Defense']:
 inputs += [f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json',f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz',
            f'abs_poster_final/logs/audited_rows_{role}.pkl.gz',f'abs_poster_final/logs/bridge_influence_full_fit_matched_target_{role}.pkl.gz']
dump('logs/prior_files.json',snapshot())
dump('logs/poster_before.json',{str(p.relative_to(ROOT)):sha(p) for p in (ROOT/'FINAL PRESENTATION/poster').glob('*') if p.is_file()})
dump('logs/input_manifest.json',dict(protocol_sha256=sha(OUT/'protocol.md'),inputs={p:sha(ROOT/p) for p in inputs},rules=RULES,
        protected_games=483,protected_outcomes_opened=False,alternative_outcomes_computed=False))
print('Frozen protocol and inputs before alternative-rule outcomes.')
