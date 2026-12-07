"""Copy the final ABS evidence without running or changing earlier analyses."""
from pathlib import Path
import hashlib, json, os, shutil

OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parent
V = OUT / 'verification'
POSTERS = ['poster_print.pdf', 'poster_editable.pptx', 'poster_preview.png']
EXCLUDE = {'.git', '.venv', '__pycache__', '.mplconfig', 'mplconfig', 'plot_cache', '.DS_Store'}

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1048576), b''):
            h.update(b)
    return h.hexdigest()

def snapshot():
    ans = {}
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in EXCLUDE and Path(base) / d != OUT]
        for name in files:
            p = Path(base) / name
            if name in EXCLUDE:
                continue
            st = p.stat()
            ans[str(p.relative_to(ROOT))] = dict(size=st.st_size, mtime_ns=st.st_mtime_ns)
    return ans

def main():
    V.mkdir(parents=True, exist_ok=True)
    frozen = V / 'prior_files.json'
    if frozen.exists():
        raise SystemExit('Already assembled; refusing to replace frozen copies.')
    frozen.write_text(json.dumps(snapshot(), indent=2) + '\n')
    records = []
    def cp(src, dst):
        src, dst = ROOT / src, OUT / dst
        if src.is_dir():
            for base, dirs, files in os.walk(src):
                dirs[:] = [d for d in dirs if d not in EXCLUDE]
                for name in sorted(files):
                    p = Path(base) / name
                    if name in EXCLUDE or (src.name == 'abs_poster_final' and p.parent == src and name in POSTERS):
                        continue
                    cp(p.relative_to(ROOT), (dst / p.relative_to(src)).relative_to(OUT))
            return
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists():
            raise FileExistsError(dst)
        shutil.copy2(src, dst)
        a, b = sha(src), sha(dst)
        assert a == b
        records.append(dict(source=str(src.relative_to(ROOT)), copy=str(dst.relative_to(OUT)), size=dst.stat().st_size, sha256=a))
    packages = ['abs_poster_final', 'abs_inventory_paper', 'abs_methods_extension',
                'abs_causal_feasibility', 'abs_causal_phase2', 'abs_research_100_ideas']
    for package in packages:
        cp(package, 'research/' + package)
    cp('Research/abs', 'research/Research/abs')
    for name in ['abs_inventory_discovery_2026_12_01', 'abs_inventory_pitch_behavior_2026_12_01']:
        cp('analysis/' + name, 'research/analysis/' + name)
        cp('results/' + name, 'research/results/' + name)
    cp('finalist_validation/scripts', 'research/finalist_validation/scripts')
    cp('results/exploratory_directions/game_split.csv', 'research/results/exploratory_directions/game_split.csv')
    cp('results/four_new_candidates_2026_11_29/authorized_2026.pkl.gz', 'research/results/four_new_candidates_2026_11_29/authorized_2026.pkl.gz')
    for package, label, table_dir in [('abs_poster_final', 'poster', 'tables'),
                                       ('abs_inventory_paper', 'paper', 'tables'),
                                       ('abs_methods_extension', 'methods_extension', 'results'),
                                       ('abs_causal_feasibility', 'causal_feasibility', 'tables'),
                                       ('abs_causal_phase2', 'causal_phase2', 'results')]:
        if (ROOT / package / 'figures').exists():
            cp(package + '/figures', 'figures/' + label)
        if (ROOT / package / table_dir).exists():
            cp(package + '/' + table_dir, 'results/' + label)
    cp('abs_poster_final/figure_source_data.csv', 'figures/poster/figure_source_data.csv')
    (V / 'copy_manifest.json').write_text(json.dumps(records, indent=2) + '\n')
    (V / 'poster_before.json').write_text(json.dumps({n: sha(ROOT / 'abs_poster_final' / n) for n in POSTERS}, indent=2) + '\n')
    print(json.dumps(dict(copied_files=len(records), copied_bytes=sum(r['size'] for r in records), prior_files=len(json.loads(frozen.read_text())))))

if __name__ == '__main__':
    main()
