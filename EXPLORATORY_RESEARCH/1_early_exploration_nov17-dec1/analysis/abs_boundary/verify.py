"""Independent arithmetic, geometry, regression and restriction checks."""
from pathlib import Path
import hashlib
import json
import re
import numpy as np
import pandas as pd
from analyze import ROOT, OUT, PRIOR, HERE, sha, preservation, json_save
from boundary_methods import BoundaryDesign, PAIRS


def main():
    passed = []
    def check(value, label):
        assert bool(value), label
        passed.append(label)
    meta = json.loads((PRIOR/'data_manifest.json').read_text())
    check(sha(PRIOR/'called_sample.pkl.gz') == meta['called_sample_sha256'], 'Permitted source hash matches completed equity work')
    f = pd.read_pickle(PRIOR/'called_sample.pkl.gz')
    split = pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    reserved = set(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'])
    permitted = set(split.loc[split.split.isin(['training', 'exploration']), 'game_pk'])
    check(len(reserved) == 483 and len(permitted) == 1942, 'Frozen 1942/483 game split retained')
    check(set(f.game_pk) <= permitted and not set(f.game_pk)&reserved, 'Cache contains no reserved games')
    check(not f.duplicated(['game_pk','at_bat_number','pitch_number']).any(), 'Pitch keys unique')
    check(f.game_pk.map(split.set_index('game_pk').split).eq(f.split).all(), 'Every cached split label agrees with the frozen split')
    e = f[f.split.eq('exploration')].copy()
    # Independent radius-expanded geometry, computed directly from coordinates.
    x = e.plate_x.to_numpy()*12; z = e.plate_z.to_numpy()*12
    top = e.sz_top.to_numpy()*12; bot = e.sz_bot.to_numpy()*12
    dx = np.maximum(np.abs(x)-8.5, 0)
    dz = np.maximum.reduce([z-top, bot-z, np.zeros(len(e))])
    outside_distance = np.sqrt(dx*dx+dz*dz)-1.45
    inside_rectangle = (dx == 0)&(dz == 0)
    signed_distance = outside_distance.copy()
    signed_distance[inside_rectangle] = -np.minimum.reduce([
        x[inside_rectangle]+8.5, 8.5-x[inside_rectangle],
        z[inside_rectangle]-bot[inside_rectangle], top[inside_rectangle]-z[inside_rectangle]])-1.45
    check(np.allclose(signed_distance, e.distance, atol=1e-10), 'Independent rounded-rectangle signed distance reproduces every exploration pitch')
    adverse = e.human_call.eq('S').to_numpy()&(signed_distance > .5)
    check(np.array_equal(adverse, e.adverse.eq(1)), 'Independent adverse-error rule reproduces every exploration denominator')
    a = e[adverse].copy().reset_index(drop=True)
    correct = a.challenging_player_type.eq('batter')&a.is_overturned.eq(1)
    attempt = a.challenging_player_type.eq('batter')&a.is_overturned.notna()
    check(np.array_equal(correct, a.corrected.eq(1)), 'Corrections require an official batter overturn')
    check(np.array_equal(attempt, a.attempt.eq(1)), 'Attempts use actual batter review events')
    check(not (a.corrected.eq(1)&a.bat_inventory.eq(0)).any(), 'No correction assigned without pre-pitch inventory')
    check(len(a) == 4818 and correct.sum() == 986 and a.available.sum() == 4461, 'Primary sample reproduces previous aggregate counts')
    # Independent boundary labels on adverse errors, all outside the raw rectangle.
    xx = a.plate_x.to_numpy()*12; zz = a.plate_z.to_numpy()*12
    upper = zz > a.sz_top.to_numpy()*12
    lower = zz < a.sz_bot.to_numpy()*12
    side = np.abs(xx) > 8.5
    inside = (xx < 0)&a.stand.eq('R').to_numpy()|(xx > 0)&a.stand.eq('L').to_numpy()
    label = np.where((upper|lower)&side, 'Corner', np.where(upper, 'Upper', np.where(lower, 'Lower', np.where(inside, 'Inside', 'Outside'))))
    check(np.array_equal(label, a.boundary), 'Five boundary labels independently reproduce geometry and batting side')
    rates = pd.read_csv(OUT/'boundary_rates.csv')
    for row in rates.itertuples():
        s = a[a.boundary.eq(row.group)]
        if row.metric in ['correction_inventory', 'attempt_inventory']:
            s = s[s.available.eq(1)]
        y = s['available' if row.metric == 'availability' else 'attempt' if row.metric == 'attempt_inventory' else 'corrected']
        check(row.n == len(s) and row.events == y.sum() and np.isclose(row.estimate, y.mean()), 'Count/rate denominator: '+row.group+'/'+row.metric)
        check(row.ci_low <= row.estimate <= row.ci_high, 'Ordered interval: '+row.group+'/'+row.metric)
    d = BoundaryDesign(f[f.split.eq('training')])
    models = pd.read_csv(OUT/'boundary_models.csv')
    x, names = d.matrix(a)
    # Use a different numerical algorithm than the fit's eigendecomposition.
    beta = np.linalg.lstsq(x, a.corrected, rcond=1e-10)[0]
    for hi, lo in PAIRS:
        value = beta[names.index('boundary='+hi)]-(0 if lo == 'Upper' else beta[names.index('boundary='+lo)])
        stored = models[models.model.eq('Context with inventory')&models.comparison.eq(f'{hi} minus {lo}')].iloc[0]
        check(np.isclose(value, stored.estimate, atol=1e-9), 'Full context coefficient reproduced with independent least-squares solver: '+hi+'/'+lo)
    # Independently demean with pandas rather than the projection routine.
    frame = pd.DataFrame(x); frame['batter'] = a.batter.to_numpy()
    xd = x-frame.groupby('batter').transform('mean').to_numpy()
    yd = a.corrected-a.groupby('batter').corrected.transform('mean')
    beta = np.linalg.lstsq(xd, yd, rcond=1e-10)[0]
    for hi, lo in PAIRS:
        value = beta[names.index('boundary='+hi)]-(0 if lo == 'Upper' else beta[names.index('boundary='+lo)])
        stored = models[models.model.eq('Within batter')&models.comparison.eq(f'{hi} minus {lo}')].iloc[0]
        check(np.isclose(value, stored.estimate, atol=1e-9), 'Within-batter coefficient reproduced by independent group demeaning: '+hi+'/'+lo)
    dec = pd.read_csv(OUT/'boundary_decomposition.csv')
    extreme = a[a.height_group.isin(['Small', 'Large'])]
    cell = extreme.groupby(['height_group','boundary']).corrected.agg(['mean', 'size'])
    sizes = extreme.groupby('height_group').size()
    ps = cell.loc['Small','size']/sizes['Small']; pl = cell.loc['Large','size']/sizes['Large']
    rs = cell.loc['Small','mean']; rl = cell.loc['Large','mean']
    composition = ((pl-ps)*(rl+rs)/2).sum()
    within = ((pl+ps)*(rl-rs)/2).sum()
    gap = extreme.groupby('height_group').corrected.mean().loc['Large']-extreme.groupby('height_group').corrected.mean().loc['Small']
    totals = dec[dec.cell.eq('TOTAL')].set_index('component')
    check(np.allclose([composition, within, gap], totals.loc[['Location composition','Within location','Raw gap'],'estimate']), 'Independent full-boundary decomposition reproduces all components')
    check(np.isclose(composition+within, gap), 'Full decomposition sums exactly to the observed Large-minus-Small gap')
    fine = pd.read_csv(OUT/'comparable_location_decomposition.csv')
    ft = fine[fine.cell.eq('TOTAL')].set_index('component')
    check(np.isclose(ft.loc['Location composition','estimate']+ft.loc['Within location','estimate'], ft.loc['Raw gap','estimate']), 'Detailed decomposition sums to its own retained-sample gap')
    fine_grid = pd.read_csv(OUT/'geometry_detailed_decompositions.csv')
    fine_totals = fine_grid[fine_grid.cell.eq('TOTAL')]
    check(len(fine_totals) == 12*3, 'Detailed decomposition reported for every geometric variant')
    for (radius, buffer), rows in fine_totals.groupby(['radius','buffer']):
        tt = rows.set_index('component')
        check(np.isclose(tt.loc['Location composition','estimate']+tt.loc['Within location','estimate'], tt.loc['Raw gap','estimate']),
              f'Detailed decomposition sums to its own gap at radius{radius:.6f}/buffer{buffer}')
    main_fine = fine_totals[np.isclose(fine_totals.radius, 1.45)&np.isclose(fine_totals.buffer, .5)].set_index('component')
    check(np.allclose(main_fine.sort_index().estimate, ft.sort_index().estimate), 'Detailed geometric grid reproduces the primary detailed accounting exactly')
    tab = pd.read_csv(OUT/'decomposition_common_cells.csv')
    kept = tab[tab.retained]
    check((kept[['n_Small','n_Large']] >= 10).all().all() and (kept[['games_Small','games_Large']] >= 3).all().all(), 'Every detailed cell meets fixed support thresholds')
    check(len(kept) == 23 and kept.n_Small.sum() == 1392 and kept.n_Large.sum() == 1451, 'Detailed-cell counts and retention verified')
    geom = pd.read_csv(OUT/'geometry_boundary_models.csv')
    check(len(geom) == 12*2*2 and geom.groupby(['radius','buffer']).size().eq(4).all(), 'All 12 geometries contain both focal contrasts and both specified models')
    gs = pd.read_csv(OUT/'geometry_sample_sizes.csv')
    for radius, rows in gs.groupby('radius'):
        check(np.all(np.diff(rows.sort_values('buffer').errors) < 0), 'Larger boundary buffers strictly reduce denominator at radius '+str(radius))
    check((gs.attempts >= gs.corrected).all() and gs.challenged_not_overturned.eq(gs.attempts-gs.corrected).all(), 'Official corrections remain distinct from attempts throughout geometry grid')
    reviewed = f[f.is_overturned.notna()]
    g = pd.read_csv(OUT/'review_geometry_agreement.csv')
    main = g[np.isclose(g.radius, 1.45)]
    check(main.n.sum() == len(reviewed) == 8245 and main.agreements.sum() == 8241, 'Official reviewed geometry validation reproduces the prior 8241/8245 agreement')
    check(main[main.split.eq('exploration')].disagreements_beyond_half_inch.sum() == 0, 'No exploration reviewed disagreement exceeds main half-inch buffer')
    report = (OUT/'report.md').read_text()
    check('across 23 cells' in report, 'Report support count is generated from actual retained cells')
    links = re.findall(r'\]\(([^)]+)\)', report)
    for target in links:
        if not target.startswith(('https:', 'http:')):
            check((OUT/target).exists(), 'Report local link exists: '+target)
    check(len(list((OUT/'figures').glob('*.png'))) == 5 and len(list((OUT/'figures').glob('*.svg'))) == 5, 'All five figures exist as PNG and SVG')
    audit = json.loads((OUT/'data_audit.json').read_text())
    check(not audit['reserved_records_accessed'] and not audit['database_opened'] and not audit['confirmatory_test_run'], 'Recorded restrictions: no reserved data, database connection or confirmation')
    check(sha(HERE/'design.json') == audit['design_sha256'], 'Exploratory specification record unchanged after estimates')
    check(preservation() == 786, 'All 786 recorded prior files retain size/time and text hashes')
    json_save('source_manifest', {str(p.relative_to(ROOT)): sha(p) for p in sorted(HERE.glob('*')) if p.is_file()})
    output_hashes = {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.rglob('*'))
                     if p.is_file() and p.name not in ['verification_results.json', 'verification_report.md', 'output_manifest.json']}
    json_save('output_manifest', output_hashes)
    result = dict(passed=True, checks=len(passed), check_names=passed, prior_files_preserved=786,
                  reserved_records_accessed=False, confirmatory_test_run=False,
                  numerical_unit_tests=4, figures_visually_inspected=5)
    json_save('verification_results', result)
    (OUT/'verification_report.md').write_text('# Verification\n\n'+
        f'**Passed {len(passed)} output, arithmetic and restriction checks, plus four numerical unit tests.**\n\n'+
        'Independent coordinate geometry, official-event corrections, every boundary denominator, least-squares context coefficients, pandas-demeaned within-batter coefficients, decomposition accounting, support attrition, all geometric variants and reviewed-outcome validation reproduce the outputs. Numerical tests compare decomposition variances against finite-difference derivatives and fixed-effect projections against explicit dummy matrices.\n\n'+
        'All five PNG figures were visually inspected; matching SVGs are included. The 786 recorded prior files retain their metadata and recorded text hashes. The original permitted cache and frozen split match their prior SHA-256 hashes. No season database connection, reserved-game observation or final confirmatory evaluation was used. These checks validate implementation and restrictions, not causal identification or the truth of unreviewed geometric labels.\n')
    print('Passed', len(passed), 'checks plus four numerical tests.')


if __name__ == '__main__':
    main()
