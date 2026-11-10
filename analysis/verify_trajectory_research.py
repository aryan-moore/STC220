"""Independent audit of saved trajectory results, without reserved-game queries.

Checks inventories against whitelisted raw challenge losses, independently
recomputes geometry/selected physics and primary scores, and reconciles figures,
reports and source/code fingerprints. Does not refit or select models.
"""
from pathlib import Path
from bisect import bisect_left
import hashlib
import json
import re
import sqlite3
import numpy as np
import pandas as pd
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/trajectory_research'
KEY = ['game_pk', 'at_bat_number', 'pitch_number']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return pd.read_csv(OUT / (name + '.csv'))


def main():
    split = pd.read_csv(ROOT / 'results/exploratory_directions/game_split.csv')
    reserved = set(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'])
    permitted = set(split.loc[split.split.isin(['training', 'exploration']), 'game_pk'])
    assert len(reserved) == 483 and len(permitted) == 1942
    assert set(read('queried_games').game_pk) == permitted
    f = pd.read_pickle(ROOT / 'analysis/.trajectory_cache/prepared.pkl.gz')
    assert set(f.game_pk) == permitted and not set(f.game_pk) & reserved
    assert not f.duplicated(KEY).any() and f.inning.between(1, 9).all()
    assert f.is_delivered_pitch.all()
    manifest = json.loads((OUT / 'model_run_manifest.json').read_text())
    db = ROOT / 'Data/MLB.sqlite'
    st = db.stat()
    assert (st.st_size, st.st_mtime_ns) == (manifest['source_size'], manifest['source_mtime_ns'])
    assert manifest['source_unchanged'] and not manifest['reserved_records_accessed']
    assert manifest['split_sha256'] == digest(ROOT / 'results/exploratory_directions/game_split.csv')
    for name, expected in manifest['code_hashes'].items():
        assert digest(ROOT / 'analysis' / name) == expected, name

    ids = sorted(permitted)
    with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as connection:
        connection.execute('PRAGMA query_only=ON')
        a = pd.read_sql_query(
            'SELECT game_pk,at_bat_number,pitch_number,challenge_team,is_overturned,'
            'original_call,final_call FROM abs_challenges WHERE game_pk IN ('
            + ','.join('?' for _ in ids) + ')', connection, params=ids)
    assert set(a.game_pk) <= permitted and not set(a.game_pk) & reserved
    losses = {}
    for r in a.loc[a.is_overturned.eq(0)].itertuples(index=False):
        losses.setdefault((r.game_pk, r.challenge_team), []).append((r.at_bat_number, r.pitch_number))
    for positions in losses.values():
        positions.sort()
    for r in f[KEY + ['inning_topbot', 'home_team', 'away_team', 'bat_inventory', 'def_inventory']].itertuples(index=False):
        batting = r.away_team if r.inning_topbot == 'Top' else r.home_team
        defense = r.home_team if r.inning_topbot == 'Top' else r.away_team
        position = (r.at_bat_number, r.pitch_number)
        assert r.bat_inventory == 2 - bisect_left(losses.get((r.game_pk, batting), []), position)
        assert r.def_inventory == 2 - bisect_left(losses.get((r.game_pk, defense), []), position)
    calls = f.merge(a, on=KEY, suffixes=('', '_source'), how='inner', validate='one_to_one')
    assert calls.human_call.eq(calls.original_call_source).all()
    assert calls.final_call.eq(calls.final_call_source).all()
    assert calls.is_overturned.eq(calls.is_overturned_source).all()
    assert f.loc[f.eligible, 'own_inventory'].ge(1).all()

    # Independent signed distance to a rounded rectangle, using center/half-sizes.
    def distance(x, z, bot, top):
        qx = np.abs(np.asarray(x)) - 17 / 24
        qz = np.abs(np.asarray(z) - (np.asarray(top) + np.asarray(bot)) / 2) - (np.asarray(top) - np.asarray(bot)) / 2
        return 12 * (np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)) - 1.45
    d = distance(f.plate_x, f.plate_z, f.sz_bot, f.sz_top)
    assert np.allclose(d, f.distance_inches, atol=1e-10)
    assert np.array_equal(d <= 0, f.estimated_abs_strike)
    assert np.allclose(distance(f.boundary_x, f.boundary_z, f.sz_bot, f.sz_top), 0, atol=1e-10)
    assert np.allclose(f.nx**2 + f.nz**2, 1, atol=1e-12)

    # Direct quadratic root (different implementation) on a fixed observed sample.
    s = f.sample(n=5000, random_state=2202026)
    tp = (-s.vy0 - np.sqrt(s.vy0**2 - 2*s.ay*(50 - 17/24))) / s.ay
    tr = (-s.vy0 - np.sqrt(s.vy0**2 - 2*s.ay*(50 - s.release_pos_y))) / s.ay
    px = s.release_pos_x + s.vx0*(tp-tr) + .5*s.ax*(tp**2-tr**2)
    pz = s.release_pos_z + s.vz0*(tp-tr) + .5*s.az*(tp**2-tr**2)
    assert np.allclose(tp, s.time_plate, atol=1e-12)
    assert np.allclose(12*np.hypot(px-s.plate_x, pz-s.plate_z), s.position_error_inches, atol=1e-9)
    physical_a = 12 * (s.nx*(s.vx0+s.ax*tp) + s.nz*(s.vz0+s.az*tp)) / (-(s.vy0+s.ay*tp))
    assert np.allclose(physical_a, s.approach_out, atol=1e-10)

    samples = read('sample_counts')
    for row in samples.loc[~samples['sample'].eq('all_eligible')].itertuples(index=False):
        mask = f.split.eq(row.split) & f.role.eq(row.role) & f.eligible
        if row.sample == 'valid_motion':
            mask &= f.motion_valid
        if row.sample == 'primary_region':
            mask &= f.primary
        sub = f.loc[mask]
        actual = (len(sub), int(sub.attempt.sum()), sub.game_pk.nunique(), sub.batter.nunique(), sub.pitcher.nunique(), sub.catcher.nunique())
        expected = (row.opportunities, row.attempts, row.games, row.batters, row.pitchers, row.catchers)
        assert actual == expected, (row, actual)
    for row in read('within_type_effect_sample').itertuples(index=False):
        sub = f[f.split.eq(row.split) & f.role.eq(row.role) & f.primary & f.common_support & f.type_supported]
        assert (len(sub), int(sub.attempt.sum()), sub.game_pk.nunique()) == (row.opportunities, row.attempts, row.games)

    pred = pd.read_csv(OUT / 'primary_exploration_predictions.csv.gz')
    assert not pred.duplicated(KEY).any()
    assert set(pred.game_pk) <= set(split.loc[split.split.eq('exploration'), 'game_pk'])
    joined = pred.merge(f[KEY + ['primary', 'common_support', 'own_inventory', 'initial_strike', 'attempt']], on=KEY, suffixes=('', '_cache'), validate='one_to_one')
    assert joined.primary.all() and joined.common_support.all() and joined.own_inventory.ge(1).all()
    assert joined.attempt.eq(joined.attempt_cache).all()
    assert joined.role.eq('Batter').eq(joined.initial_strike).all()
    summary = json.loads((OUT / 'primary_predictive_test.json').read_text())
    y = pred.attempt.to_numpy()
    assert (len(pred), pred.game_pk.nunique(), int(y.sum())) == (summary['pitches'], summary['games'], summary['attempts'])
    loss_arrays = {}
    for model, prefix in [('baseline', 'base'), ('trajectory', 'trajectory')]:
        p = pred[model + '_prediction'].to_numpy()
        assert np.isfinite(p).all() and ((p > 0) & (p < 1)).all()
        ll = -(y*np.log(p) + (1-y)*np.log1p(-p))
        br = (y-p)**2
        loss_arrays[prefix] = (ll, br)
        assert np.isclose(ll.mean(), summary[prefix + '_logloss'], atol=1e-12)
        assert np.isclose(br.mean(), summary[prefix + '_brier'], atol=1e-12)
    for j, name in enumerate(['logloss', 'brier']):
        gain = loss_arrays['base'][j] - loss_arrays['trajectory'][j]
        observed = gain.mean()
        grouped = pd.DataFrame({'game_pk': pred.game_pk, 'gain': gain}).groupby('game_pk').gain.agg(['sum', 'size'])
        score = (grouped['sum'] - observed*grouped['size']) / len(pred)
        se = np.sqrt(len(grouped)/(len(grouped)-1)*np.square(score).sum())
        assert np.isclose(observed, summary[name + '_gain'], atol=1e-12)
        assert np.isclose(se, summary[name + '_gain_se'], atol=1e-12)
        if name == 'logloss':
            assert np.isclose(2*norm.sf(abs(observed/se)), summary['primary_normal_p'], atol=1e-12)

    effects = read('marginal_effects')
    assert np.isfinite(effects[['estimate', 'se', 'ci_low', 'ci_high']]).all().all()
    assert np.allclose(effects.ci_low, effects.estimate - 1.96*effects.se)
    assert np.allclose(effects.ci_high, effects.estimate + 1.96*effects.se)
    rates = read('observed_adjusted_rates')
    for row in effects.loc[effects.variant.eq('Primary_type_speed')].itertuples(index=False):
        curve = rates[rates.role.eq(row.role) & rates.kind.eq('Adjusted')].set_index('percentile')
        assert np.isclose(curve.loc[75, 'rate']-curve.loc[25, 'rate'], row.estimate, atol=1e-12)
        assert curve.pitches.eq(row.evaluation_pitches).all()
    assert read('fit_diagnostics').status.eq('converged').all()

    for md in OUT.glob('*.md'):
        for target in re.findall(r'\]\(([^)]+)\)', md.read_text()):
            if not target.startswith(('https:', 'http:', '#')):
                assert (md.parent / target.split('#')[0]).exists(), (md, target)
    for name in ['feasibility_report', 'statistical_results', 'research_recommendation', 'proposal_material', 'literature_review']:
        assert (OUT / (name + '.md')).stat().st_size > 100
    figures = list((ROOT / 'figures/trajectory_research').glob('figure_*.png'))
    assert len(figures) == 6
    for figure in figures:
        assert figure.stat().st_size > 10000 and figure.with_suffix('.svg').stat().st_size > 10000
    assert (db.stat().st_size, db.stat().st_mtime_ns) == (st.st_size, st.st_mtime_ns)
    record = dict(status='passed', reserved_records_accessed=False, whitelisted_games=len(permitted),
        inventories_independently_checked=len(f), physics_sample=5000, primary_predictions_checked=len(pred),
        primary_effects_reconciled=2, figures_checked=len(figures), source_unchanged=True,
        report_script_sha256=digest(ROOT/'analysis/report_trajectory_research.py'),
        verifier_sha256=digest(Path(__file__)),
        checks=['split isolation', 'code/source fingerprints', 'independent raw-loss inventories',
                'original/final call separation', 'independent geometry and physics', 'sample tables',
                'primary log loss/Brier/clustered SE/p', 'risk contrasts and CIs', 'report links and figures'])
    (OUT / 'verification.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))


if __name__ == '__main__':
    main()
