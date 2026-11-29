"""Read only the hash-validated permitted cache; never connect to MLB.sqlite."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT/'results/abs_boundary_exploratory'
PRIOR = ROOT/'results/abs_equity_feasibility'
sys.path.insert(0, str(ROOT/'analysis/abs_equity'))
from common import classify, allowed
from boundary_methods import *


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def json_save(name, value):
    (OUT/(name+'.json')).write_text(json.dumps(value, indent=2, allow_nan=False,
        default=lambda v: v.item() if hasattr(v, 'item') else str(v))+'\n')


def save(name, frame):
    frame.to_csv(OUT/(name+'.csv'), index=False)


def preservation(initialize=False):
    path = OUT/'preservation_manifest.json'
    if initialize and not path.exists():
        records = {}
        # No all-season data artifacts are opened; record metadata only for those.
        for folder in ['analysis', 'results', 'figures', 'reports/proposals/trajectory_revision', 'reports']:
            for p in (ROOT/folder).rglob('*'):
                if not p.is_file() or any(x in p.parts for x in ['.venv', '__pycache__', '.mplconfig', '.matplotlib_cache']):
                    continue
                if OUT in p.parents or HERE in p.parents:
                    continue
                st = p.stat(); value = dict(size=st.st_size, mtime_ns=st.st_mtime_ns)
                if p.suffix in ['.py', '.md', '.json', '.txt']:
                    value['sha256'] = sha(p)
                records[str(p.relative_to(ROOT))] = value
        st = (ROOT/'Data/MLB.sqlite').stat()
        records['Data/MLB.sqlite'] = dict(size=st.st_size, mtime_ns=st.st_mtime_ns)
        json_save('preservation_manifest', records)
    records = json.loads(path.read_text())
    for name, value in records.items():
        p = ROOT/name; st = p.stat()
        assert (st.st_size, st.st_mtime_ns) == (value['size'], value['mtime_ns']), name
        if 'sha256' in value:
            assert sha(p) == value['sha256'], name
    return len(records)


def pair_support(a):
    rows = []
    for hi, lo in PAIRS:
        counts = a[a.boundary.isin([hi, lo])].groupby(['batter', 'boundary']).size().unstack(fill_value=0)
        for threshold in [1, 3]:
            keep = counts.index[counts[hi].ge(threshold)&counts[lo].ge(threshold)]
            s = a[a.batter.isin(keep)&a.boundary.isin([hi, lo])]
            rows.append(dict(comparison=f'{hi} minus {lo}', minimum_each_boundary=threshold,
                             batters=len(keep), errors=len(s), games=s.game_pk.nunique(),
                             n_high=int(s.boundary.eq(hi).sum()), n_low=int(s.boundary.eq(lo).sum()),
                             corrections=int(s.corrected.sum())))
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(exist_ok=True)
    assert (OUT/'literature_audit.md').exists()
    preservation(initialize=True)
    design = json.loads((HERE/'design.json').read_text())
    if (OUT/'analysis_design.json').exists():
        assert json.loads((OUT/'analysis_design.json').read_text()) == design
    else:
        json_save('analysis_design', design)
    meta = json.loads((PRIOR/'data_manifest.json').read_text())
    source = PRIOR/'called_sample.pkl.gz'
    assert sha(source) == meta['called_sample_sha256']
    f = pd.read_pickle(source); split, permitted = allowed(f)
    assert not f.duplicated(['game_pk', 'at_bat_number', 'pitch_number']).any()
    assert set(f.split) == {'training', 'exploration'}
    assert np.isfinite(f[['plate_x', 'plate_z', 'sz_top', 'sz_bot', 'bat_inventory']]).all().all()
    assert f.bat_inventory.isin([0, 1, 2]).all()
    tr = f[f.split.eq('training')].copy()
    e = f[f.split.eq('exploration')].copy()
    a = e[e.adverse.eq(1)].copy().reset_index(drop=True)
    # Independently reproduce the earlier results before any new estimates.
    assert len(a) == 4818 and a.corrected.sum() == 986 and a.available.sum() == 4461
    assert a.attempt.ge(a.corrected).all()
    assert not (a.attempt.eq(1)&a.available.eq(0)).any()
    assert a.human_call.eq('S').all() and a.distance.gt(.5).all()
    d = BoundaryDesign(tr)
    rates = mean_summary(a); save('boundary_rates', rates)
    grouped = []
    for group, s in a.groupby('height_group'):
        z = mean_summary(s); z['height_group'] = group; grouped.append(z)
    save('boundary_by_height_rates', pd.concat(grouped, ignore_index=True))
    distribution = []
    for group, s in a.groupby('height_group'):
        for boundary in BOUNDARIES:
            y = s.boundary.eq(boundary).to_numpy(float)
            distribution.append(dict(height_group=group, boundary=boundary, n=len(s), errors=int(y.sum()),
                                     **uncertainty(y.mean(), (y-y.mean())/len(s), s)))
    save('error_location_distributions', pd.DataFrame(distribution))
    composition = a.groupby('boundary').agg(errors=('game_pk', 'size'), corrections=('corrected', 'sum'),
        attempts=('attempt', 'sum'), inventory=('available', 'sum'),
        mean_distance=('distance', 'mean'), median_distance=('distance', 'median'),
        mean_speed=('release_speed', 'mean'), two_strike_share=('strikes', lambda v: v.eq(2).mean()),
        late_share=('inning', lambda v: v.ge(7).mean()), batters=('batter', 'nunique'), games=('game_pk', 'nunique')).reset_index()
    save('boundary_composition', composition)
    raw = []
    for label, sample in [('All estimated errors', a), ('Inventory supported', a[a.available.eq(1)])]:
        z = raw_contrasts(sample); z['sample'] = label; raw.append(z)
    save('raw_boundary_contrasts', pd.concat(raw, ignore_index=True))
    support = pair_support(a); save('within_batter_support', support)
    models = []
    specs = [
        ('Raw', a, 'raw', False, (), False),
        ('Distance only', a, 'distance', False, (), False),
        ('Context without inventory', a, 'context', False, (), False),
        ('Context with inventory', a, 'context', True, (), False),
        ('Inventory-supported context', a[a.available.eq(1)], 'context', True, (), False),
        ('Within batter', a, 'context', True, ('batter',), False),
        ('Within batter and pitcher', a, 'context', True, ('batter', 'pitcher'), False),
        ('Boundary-specific distance slopes', a, 'context', True, (), True),
        ('Within batter with boundary slopes', a, 'context', True, ('batter',), True),
    ]
    for label, sample, stage, inventory, fixed, interactions in specs:
        result = fit_linear(sample, d, stage, inventory, fixed, interactions)
        result['model'] = label; models.append(result)
        print(label, ':', len(sample), 'errors', flush=True)
    for hi, lo in PAIRS:
        counts = a[a.boundary.isin([hi, lo])].groupby(['batter', 'boundary']).size().unstack(fill_value=0)
        for threshold in [1, 3]:
            keep = counts.index[counts[hi].ge(threshold)&counts[lo].ge(threshold)]
            sample = a[a.batter.isin(keep)&a.boundary.isin([hi, lo])]
            r = fit_linear(sample, d, fixed=('batter',))
            r['model'] = 'Pair-only within batter; min'+str(threshold)
            models.append(r)
    save('boundary_models', pd.concat(models, ignore_index=True))
    save('bounded_logistic_diagnostic', bounded_diagnostic(a, d))
    full_dec, _ = decomposition(a); save('boundary_decomposition', full_dec)
    ac = add_cells(a)
    keys = ['boundary', 'distance_bin', 'two_strike', 'available']
    retained, cell_table = common_cells(ac, 'height_group', ['Small', 'Large'], keys)
    save('decomposition_common_cells', cell_table)
    detailed_dec, _ = decomposition(retained, keys); save('comparable_location_decomposition', detailed_dec)
    retention = ac[ac.height_group.isin(['Small', 'Large'])].groupby('height_group').size().rename('all_errors').to_frame()
    retention['retained_errors'] = retained.groupby('height_group').size()
    retention['retained_corrections'] = retained.groupby('height_group').corrected.sum()
    save('decomposition_retention', retention.reset_index())
    pair_rows = []; pair_cells = []
    for hi, lo in PAIRS:
        r, table = pair_standardization(ac, hi, lo); pair_rows.append(r)
        table['comparison'] = f'{hi} minus {lo}'; pair_cells.append(table)
    save('boundary_common_standardization', pd.concat(pair_rows, ignore_index=True))
    save('boundary_common_cells', pd.concat(pair_cells, ignore_index=True))
    # Both sides of the boundary: challenging a reconstructed correct strike is
    # a separate action, never included among adverse errors in the primary target.
    band = e[e.human_call.eq('S')&e.available.eq(1)&e.distance.abs().gt(.5)&e.distance.abs().le(2)].copy()
    band['side'] = np.where(band.distance.gt(0), 'Estimated ball', 'Estimated strike')
    threshold_rows = []
    for side, sample in band.groupby('side'):
        for boundary, s in sample.groupby('boundary'):
            y = s.attempt.to_numpy(float)
            threshold_rows.append(dict(side=side, boundary=boundary, n=len(s), attempts=int(y.sum()),
                                      **uncertainty(y.mean(), (y-y.mean())/len(s), s)))
    save('two_sided_band_behavior', pd.DataFrame(threshold_rows))
    # Descriptive adjusted band diagnostic uses absolute distance on both sides.
    band_models = []
    for side, sample in band.groupby('side'):
        sample = sample.copy(); sample['distance'] = sample.distance.abs()
        r = fit_linear(sample, d, outcome='attempt'); r['side'] = side
        band_models.append(r)
    save('two_sided_band_models', pd.concat(band_models, ignore_index=True))
    # Report every fixed geometric variant, irrespective of interval signs.
    grid_rates = []; grid_models = []; grid_dec = []; grid_quality = []
    for radius in [9/(2*np.pi), 1.45, 9.25/(2*np.pi)]:
        for buffer in [0, .25, .5, 1.]:
            z = classify(e, radius, buffer)
            v = z[z.adverse.eq(1)].copy().reset_index(drop=True)
            r = mean_summary(v); r['radius'] = radius; r['buffer'] = buffer; grid_rates.append(r)
            for name, fixed in [('Context with inventory', ()), ('Within batter', ('batter',))]:
                r = fit_linear(v, d, fixed=fixed)
                r['radius'] = radius; r['buffer'] = buffer; r['model'] = name; grid_models.append(r)
            r, _ = decomposition(v)
            r['radius'] = radius; r['buffer'] = buffer; grid_dec.append(r)
            grid_quality.append(dict(radius=radius, buffer=buffer, errors=len(v), corrected=int(v.corrected.sum()),
                                     attempts=int(v.attempt.sum()), inventory=int(v.available.sum()),
                                     challenged_not_overturned=int((v.attempt.eq(1)&v.corrected.eq(0)).sum())))
            print('Geometry', radius, buffer, len(v), flush=True)
    save('geometry_boundary_rates', pd.concat(grid_rates, ignore_index=True))
    save('geometry_boundary_models', pd.concat(grid_models, ignore_index=True))
    save('geometry_decompositions', pd.concat(grid_dec, ignore_index=True))
    save('geometry_sample_sizes', pd.DataFrame(grid_quality))
    # Corners are a separate curved boundary in the primary geometry. Sensitivity
    # assigns their dominant out-of-rectangle displacement to an adjacent edge.
    corner = a.copy()
    dx = (corner.plate_x.abs()*12-8.5).clip(lower=0)
    dz_top = ((corner.plate_z-corner.sz_top)*12).clip(lower=0)
    dz_bottom = ((corner.sz_bot-corner.plate_z)*12).clip(lower=0)
    cc = corner.boundary.eq('Corner')
    vertical = cc & pd.concat([dz_top, dz_bottom], axis=1).max(axis=1).ge(dx)
    corner.loc[vertical, 'boundary'] = np.where(dz_top[vertical].gt(dz_bottom[vertical]), 'Upper', 'Lower')
    side = cc & ~vertical
    inside = (corner.plate_x.lt(0)&corner.stand.eq('R'))|(corner.plate_x.gt(0)&corner.stand.eq('L'))
    corner.loc[side, 'boundary'] = np.where(inside[side], 'Inside', 'Outside')
    extra = []
    for name, sample in [('Corners assigned to dominant edge', corner), ('Distance at most6in', a[a.distance.le(6)])]:
        for label, fixed in [('Context with inventory', ()), ('Within batter', ('batter',))]:
            r = fit_linear(sample, d, fixed=fixed); r['sensitivity'] = name; r['model'] = label; extra.append(r)
    save('additional_boundary_sensitivities', pd.concat(extra, ignore_index=True))
    # Validate against official reviewed outcomes within THIS permitted called cache.
    reviews = f[f.is_overturned.notna()].copy()
    agreement = []; disagreements = []
    for radius in [9/(2*np.pi), 1.45, 9.25/(2*np.pi)]:
        z = classify(reviews, radius, 0)
        z['predicted_final'] = np.where(z.distance.le(0), 'S', 'B')
        z['agrees'] = z.predicted_final.eq(z.final_call)
        for (split_name, boundary), s in z.groupby(['split', 'boundary']):
            agreement.append(dict(radius=radius, split=split_name, boundary=boundary, n=len(s),
                                  agreements=int(s.agrees.sum()), beyond_half_inch=int(s.distance.abs().gt(.5).sum()),
                                  disagreements_beyond_half_inch=int((~s.agrees&s.distance.abs().gt(.5)).sum())))
        if radius == 1.45:
            disagreements.append(z.loc[~z.agrees, ['game_pk', 'at_bat_number', 'pitch_number', 'split', 'boundary', 'distance', 'human_call', 'final_call', 'predicted_final']])
    save('review_geometry_agreement', pd.DataFrame(agreement))
    save('review_geometry_disagreements', pd.concat(disagreements, ignore_index=True))
    unseen = {k: int((~a[k].fillna('Missing').astype(str).isin(d.levels[k])).sum()) for k in d.categories}
    audit = dict(source=str(source.relative_to(ROOT)), source_sha256=sha(source),
        split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),
        cached_rows=len(f), training_called=len(tr), exploration_called=len(e),
        exploration_games=e.game_pk.nunique(), error_games=a.game_pk.nunique(), error_batters=a.batter.nunique(),
        adverse_errors=len(a), corrections=int(a.corrected.sum()), attempts=int(a.attempt.sum()),
        inventory_supported=int(a.available.sum()), reserved_games_excluded=483,
        reserved_records_accessed=False, database_opened=False, confirmatory_test_run=False,
        called_reviews=len(reviews), called_review_disagreements=len(disagreements[0]),
        beyond6in=int(a.distance.gt(6).sum()), missing_velocity=int(a.release_speed.isna().sum()),
        training_unseen_categories=unseen, min_distance=float(a.distance.min()),
        earlier_files_verified=preservation(), design_sha256=sha(HERE/'design.json'),
        note='Review validation uses the 8245 reviewed pitches present in the prior equity called cache, matching the previous reported review count. No legal-outage/position-player flags or private perception observed.')
    json_save('data_audit', audit)
    save('exploration_game_whitelist', split.loc[split.split.eq('exploration'), ['game_pk', 'split']])
    preservation()
    print('Completed; earlier files preserved; no reserved records or confirmatory evaluation.', flush=True)


if __name__ == '__main__':
    main()
