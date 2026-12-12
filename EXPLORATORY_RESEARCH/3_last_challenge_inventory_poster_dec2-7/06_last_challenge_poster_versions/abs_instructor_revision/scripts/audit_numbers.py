"""Recheck completed estimates without refitting or reading reserved outcomes.

Rebuild common-cell masks and overlap-weighted rates from exploration-only
pitch rows. Recover the saved coefficient function solely to verify weights
and balance. No model fitting or new hypothesis test is performed.
"""
from pathlib import Path
import ast, hashlib, json, sys
import numpy as np
import pandas as pd
import patsy
from scipy import sparse
from scipy.special import expit
from scipy.stats import t
from sklearn.preprocessing import StandardScaler, OneHotEncoder

sys.dont_write_bytecode = True
OUT = Path(__file__).resolve().parents[1]
ROOT = OUT.parents[1]
R = OUT / 'results'
D = json.loads((OUT / 'sources/chart_data.json').read_text())
KEY = ['game_pk', 'at_bat_number', 'pitch_number']
INPUTS = {}

def record(path):
    p = ROOT / path
    INPUTS[path] = hashlib.sha256(p.read_bytes()).hexdigest()
    return p

def support(s, omit=None):
    """Independently construct the documented opportunity-only support rule."""
    f = pd.DataFrame({
        'inning': s.inning.astype(int),
        'count': s.balls.astype(int) * 3 + s.strikes.astype(int),
        'hand': s.stand,
        'score': np.select([s.score < -2, s.score > 2], [-1, 1], 0),
        'location': pd.cut(s.margin, [-np.inf, -3, -1, -.5, 0, .5, 1, 3, np.inf], labels=False),
        'bank': s.own_inventory.astype(int), 'game': s.game_pk,
    })
    dims = [x for x in ['inning', 'count', 'hand', 'score', 'location'] if x != omit]
    g = f.groupby(dims + ['bank'], observed=True).agg(n=('game', 'size'), games=('game', 'nunique')).unstack('bank').fillna(0)
    keep = (g['n'][1] >= 5) & (g['n'][2] >= 5) & (g['games'][1] >= 3) & (g['games'][2] >= 3)
    return pd.MultiIndex.from_frame(f[dims]).isin(g.index[keep])

def recover(s, role):
    """Re-evaluate saved model coefficients; never optimize a coefficient."""
    p = record('analysis/abs_inventory_discovery_2026_12_01/methods.py')
    tree = ast.parse(p.read_text())
    nodes = [x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name in {'design', 'exposure'}]
    ns = dict(np=np, pd=pd, patsy=patsy, BROAD_CONTRASTS={})
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(p), 'exec'), ns)
    a, names, _, _ = ns['design'](s, 'challenge', True, False)
    a = StandardScaler().fit_transform(a[:, 1:]); names = names[1:]
    cats = s[['batter', 'pitcher', 'catcher', 'team', 'home_team']].fillna('Missing').astype(str)
    enc = OneHotEncoder(handle_unknown='ignore', sparse_output=True, dtype=float).fit(cats)
    x = sparse.hstack([sparse.csr_matrix(a), enc.transform(cats), np.ones((len(s), 1))], format='csr')
    names += list(enc.get_feature_names_out(cats.columns)) + ['intercept']
    m = json.loads(record(f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text())
    assert m['feature_names'] == names
    eta = x @ np.asarray(m['beta']); e = expit(eta)
    z = s.own_inventory.eq(1).to_numpy()
    w = np.where(z, expit(-eta), e)
    mu, var, wm = [], [], []
    for group in [z, ~z]:
        u = np.asarray(x.T @ group.astype(float)).ravel() / group.sum()
        v = np.asarray(x.power(2).T @ group.astype(float)).ravel() / group.sum() - u**2
        q = w * group
        mu.append(u); var.append(np.maximum(v, 0)); wm.append(np.asarray(x.T @ q).ravel() / q.sum())
    sd = np.sqrt((var[0] + var[1]) / 2); valid = sd > 1e-8
    before = np.max(np.abs((mu[0] - mu[1])[valid] / sd[valid]))
    after = np.max(np.abs((wm[0] - wm[1])[valid] / sd[valid]))
    return w, float(before), float(after)

def main():
    split = pd.read_csv(record('results/exploratory_directions/game_split.csv'))
    reserved = set(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'])
    explore = set(split.loc[split.split.eq('exploration'), 'game_pk'])
    assert len(reserved) == 483 and len(explore) == 1339 and not reserved & explore
    base = pd.read_csv(record('abs_inventory_paper/tables/unified_outcomes.csv'))
    bridge = pd.read_csv(record('abs_poster_final/tables/bridge_results.csv'))
    paired = pd.read_csv(record('abs_methods_extension/results/selection_bridge_changes.csv'))
    nine = pd.read_csv(record('FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv'))
    relax = pd.read_csv(record('FINAL PRESENTATION/abs_hostile_review/results/relaxation_estimates.csv'))
    previous = json.loads(record('FINAL PRESENTATION/abs_hostile_review/results/raw_audit.json').read_text())
    assert previous['source_duplicate_keys'] == previous['challenge_duplicate_keys'] == previous['unmatched_challenges'] == 0
    assert previous['database_unchanged'] and not previous['protected_outcomes_opened']
    checks = []; count_rows = []; computed = []; retention = []
    for role in ['Batter', 'Defense']:
        s = pd.read_pickle(record(f'abs_poster_final/logs/audited_rows_{role}.pkl.gz')).reset_index(drop=True)
        assert set(s.game_pk) <= explore and not set(s.game_pk) & reserved
        assert not s.duplicated(KEY).any() and s.inning.between(1, 9).all()
        assert s.own_inventory.isin([1, 2]).all()
        assert s.human_call.eq('S' if role == 'Batter' else 'B').all()
        assert s.won_request.le(s.attempt).all()
        assert s.loc[s.won_request.eq(1), 'is_overturned'].eq(1).all()
        mask = support(s)
        assert np.array_equal(mask, s.retained)
        w, before, after = recover(s, role)
        saved = pd.read_pickle(record(f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz'))
        assert s[KEY].equals(saved[KEY])
        assert np.max(np.abs(w - saved.weight)) < 1e-12
        assert np.max(np.abs(w - s.full_overlap_weight)) < 1e-12
        br = next(q for q in D['balance'] if q['role'] == role)
        assert abs(before - br['max_smd_before']) < 1e-10 and abs(after - br['max_smd_after']) < 1e-10
        for state in [2, 1]:
            sel = s.own_inventory.eq(state).to_numpy(); ww = w[sel]
            request = 1000 * np.dot(ww, s.loc[sel, 'attempt']) / ww.sum()
            correction = 1000 * np.dot(ww, s.loc[sel, 'won_request']) / ww.sum()
            success = 100 * correction / request
            for key, value in [('request', request), ('success', success), ('yield', correction)]:
                label = f'{key}_{"one" if state == 1 else "two"}'
                row = next(q for q in D['baseline'] if q['role'] == role and q['outcome'] == label)
                assert abs(value - row['estimate']) < 1e-10
                computed.append(dict(role=role, outcome=label, recomputed=value))
            assert abs(correction - request * success / 100) < 1e-10
        for row in [q for q in D['baseline'] if q['role'] == role]:
            q = base[(base.role == role) & (base.method == 'overlap_geometry') & (base.outcome == row['outcome'])]
            assert len(q) == 1
            for k in ['estimate', 'ci_low', 'ci_high']:
                assert abs(row[k] - q.iloc[0][k]) < 1e-10
            half = t.ppf(.975, 29) * row['se']
            assert abs(row['ci_low'] - row['estimate'] + half) < 1e-10
            assert abs(row['ci_high'] - row['estimate'] - half) < 1e-10
        b = []
        for state in [1, 2]:
            sel = mask & s.own_inventory.eq(state).to_numpy()
            b.append(1000 * np.dot(w[sel], s.loc[sel, 'won_request']) / w[sel].sum())
        row = bridge[(bridge.role == role) & (bridge.method == 'full_fit_matched_target') & (bridge.outcome == 'yield_difference')].iloc[0]
        assert abs(b[0] - b[1] - row['estimate']) < 1e-10
        checks.append(dict(role=role, n=len(s), games=s.game_pk.nunique(), requests=int(s.attempt.sum()), successes=int(s.won_request.sum()), retained=int(mask.sum()), retained_requests=int(s.loc[mask, 'attempt'].sum()), retained_successes=int(s.loc[mask, 'won_request'].sum()), max_abs_smd_before=before, max_abs_smd_weighted=after, min_date=str(s.game_date.min()), max_date=str(s.game_date.max())))
        if role == 'Defense':
            for omit, label in [(None, 'reference'), ('inning', 'omit_inning'), ('count', 'omit_count'), ('location', 'omit_geometry')]:
                m = support(s, omit); r = next(q for q in D['relaxations'] if q['role'] == role and q['rule'] == label)
                assert int(s.loc[m, 'won_request'].sum()) == r['corrections']
                assert abs(100 * s.loc[m, 'won_request'].sum() / s.won_request.sum() - r['correction_pct']) < 1e-10
                retention.append(dict(rule=label, original=int(s.won_request.sum()), retained=int(s.loc[m, 'won_request'].sum()), retention_pct=r['correction_pct']))
            for b in range(4):
                for z in range(3):
                    sel = s.balls.eq(b) & s.strikes.eq(z); q = s[sel]; k = q[q.retained]
                    row = next(a for a in D['counts'] if a['balls'] == b and a['strikes'] == z)
                    for key, value in [('n', len(q)), ('retained_n', len(k)), ('corrections', int(q.won_request.sum())), ('retained_corrections', int(k.won_request.sum()))]:
                        assert row[key] == value
                    assert row['corrections'] > 0  # All zeros in this heatmap are observed zero retention, never missing.
                    count_rows.append(row)
            rare = s.margin.gt(0)
            assert rare.sum() == 5657 and round(100 * rare.mean(), 1) == 4.4
            assert s.loc[s.won_request.eq(1), 'margin'].gt(0).all()
    for row in D['bridge']:
        q = bridge[(bridge.role == row['role']) & (bridge.method == row['method']) & (bridge.outcome == row['outcome'])].iloc[0]
        for k in ['estimate', 'ci_low', 'ci_high']: assert abs(row[k] - q[k]) < 1e-10
    for row in D['scatter']:
        q = (nine[(nine.role == 'Defense') & (nine.rule == row['rule'])].iloc[0] if row['type'] == 'original_nine' else relax[(relax.role == 'Defense') & (relax.rule == row['rule'])].iloc[0])
        assert abs(row['estimate'] - q['contrast' if row['type'] == 'original_nine' else 'estimate']) < 1e-10
        for k in ['ci_low', 'ci_high']: assert abs(row[k] - q[k]) < 1e-10
        assert abs(row['retention_pct'] - (100 * q.correction_retention if row['type'] == 'original_nine' else q.correction_retention_pct)) < 1e-10
    p = paired.query('role == "Defense" and before == "overlap_full" and after == "fixed_fit_selected"').iloc[0]
    assert np.allclose([p.change, p.ci_low, p.ci_high], [4.970051937025491, 3.662025417300929, 6.278078456750053], atol=1e-10, rtol=0)
    zero = next(q for q in count_rows if q['balls'] == q['strikes'] == 0)
    assert round(100 * zero['retained_corrections'] / zero['corrections'], 1) == 37.6
    assert round(100 * zero['retained_corrections'] / 198, 1) == 91.4
    pd.DataFrame(checks).to_csv(R / 'recomputed_cohort_and_balance.csv', index=False)
    pd.DataFrame(computed).to_csv(R / 'recomputed_adjusted_means.csv', index=False)
    pd.DataFrame(retention).to_csv(R / 'recomputed_success_retention.csv', index=False)
    pd.DataFrame(count_rows).to_csv(R / 'count_denominators.csv', index=False)
    (R / 'input_hashes.json').write_text(json.dumps(INPUTS, indent=2) + '\n')
    result = dict(passed=True, source_hashes=len(INPUTS), protected_games=483, protected_outcomes_read=False, cohort=checks, independent_support_reconstruction=True, frozen_coefficients_recovered=True, full_rates_recomputed=True, balance_recomputed=True, all_18_baseline_intervals_checked=True, all_12_sensitivity_points_checked=True, both_count_percentages_checked=True, all_heatmap_denominators_nonzero=True, new_model_fits=0, new_hypothesis_tests=0, uncertainty_limit='Existing conditional fit-aware working intervals checked against original outputs and t(29); full influence calculations were previously audited and were not rerun here.', raw_database_limit='Existing raw-query audit verified by hashes/code; source pitch rows and masks independently rechecked here. No new raw database query.')
    (R / 'numerical_audit.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
