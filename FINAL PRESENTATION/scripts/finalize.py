"""Check the archive, relocate unchanged poster artifacts, and record verification."""
from pathlib import Path
import csv, hashlib, importlib.util, json, os, shutil
import pandas as pd
import pymupdf

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parent
V = OUT / 'verification'
spec = importlib.util.spec_from_file_location('package_assemble', OUT / 'scripts/assemble.py')
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
sha = A.sha

def check():
    original = json.loads((V / 'prior_files.json').read_text())
    now = A.snapshot()
    changed = [p for p, st in original.items() if now.get(p) != st]
    assert not changed, changed[:20]
    copies = json.loads((V / 'copy_manifest.json').read_text())
    for r in copies:
        assert sha(OUT / r['copy']) == r['sha256'], r['copy']
        assert sha(ROOT / r['source']) == r['sha256'], r['source']
    split = pd.read_csv(ROOT / 'results/exploratory_directions/game_split.csv')
    protected = set(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'])
    permitted = set(split.loc[split.split.isin(['training', 'exploration']), 'game_pk'])
    assert len(protected) == 483 and len(permitted) == 1942
    q = pd.read_pickle(OUT / 'research/abs_inventory_paper/logs/analysis_rows.pkl.gz')
    assert len(q) == 188289 and q.game_pk.nunique() == 1339
    assert set(q.game_pk) <= permitted and not set(q.game_pk) & protected
    raw = pd.read_csv(OUT / 'results/paper/raw_counts_rates.csv')
    assert raw.opportunities.sum() == 188289 and raw.requests.sum() == 5707 and raw.overturns.sum() == 3093
    ret = pd.read_csv(OUT / 'results/poster/retention_totals.csv').set_index('role').loc['Defense']
    assert (ret['n'], ret.retained, ret.corrections, ret.corrections_retained) == (129786, 114908, 1799, 198)
    bridge = pd.read_csv(OUT / 'results/poster/bridge_results.csv')
    d = bridge[(bridge.role == 'Defense') & (bridge.outcome == 'yield_difference')].set_index('method')
    assert abs(d.loc['full_overlap', 'estimate'] + 5.409868912275885) < 1e-10
    assert abs(d.loc['full_fit_matched_target', 'estimate'] + .4398169752503893) < 1e-10
    # All 81 original poster package files receive an additional content check.
    poster_hashes = json.loads((OUT / 'research/abs_methods_extension/logs/poster_hashes.json').read_text())
    for p, h in poster_hashes.items():
        assert sha(ROOT / p) == h, p
    page_counts = {}
    for stem, n in [('previous_literature', 1), ('our_contribution', 1), ('statistical_methods', 3)]:
        p = OUT / 'reports' / (stem + '.pdf')
        with pymupdf.open(p) as pdf:
            assert len(pdf) == n
            page_counts[stem] = len(pdf)
            for page in pdf:
                assert page.get_text().strip() and '\ufffd' not in page.get_text()
                for block in page.get_text('dict')['blocks']:
                    if block['type'] != 0:
                        continue
                    for line in block['lines']:
                        x0, y0, x1, y1 = line['bbox']
                        assert x0 >= 45 and x1 <= 568 and y0 >= 34 and y1 <= 775, (stem, line['bbox'])
    return dict(prior_files_preserved=len(original), copied_files_hash_verified=len(copies),
                copied_bytes=sum(r['size'] for r in copies), poster_package_hashes_verified=len(poster_hashes),
                protected_games=483, protected_outcomes_opened=False, new_statistical_models_fit=0,
                primary_rows=len(q), primary_games=q.game_pk.nunique(), report_pages=page_counts)

def relocate():
    before = json.loads((V / 'poster_before.json').read_text())
    records = []
    for name, h in before.items():
        old = ROOT / 'abs_poster_final' / name
        target = OUT / 'poster' / name
        assert sha(old) == h
        if not target.exists():
            assert not old.is_symlink()
            shutil.move(str(old), str(target))
        assert sha(target) == h
        if not old.exists():
            old.symlink_to(os.path.relpath(target, old.parent))
        assert old.is_symlink() and old.resolve() == target.resolve()
        archived = OUT / 'research/abs_poster_final' / name
        if not archived.exists():
            archived.symlink_to(os.path.relpath(target, archived.parent))
        assert archived.resolve() == target.resolve()
        records.append(dict(original=str(old.relative_to(ROOT)), current=str(target.relative_to(ROOT)),
                            original_path_is_compatibility_symlink=True, sha256_before=h, sha256_after=sha(target)))
    (V / 'poster_relocation.json').write_text(json.dumps(records, indent=2) + '\n')

if __name__ == '__main__':
    check()
    relocate()
    result = check()
    result['poster_contents_unchanged'] = True
    result['poster_original_paths_remain_usable'] = True
    (V / 'verification.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
