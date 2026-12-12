"""Exploratory estimands, two-way clustered intervals and descriptive decomposition."""
import numpy as np
import pandas as pd
from scipy.linalg import eigh, solve
from scipy.special import expit

BOUNDARIES = ['Upper', 'Lower', 'Inside', 'Outside', 'Corner']
PAIRS = [('Lower', 'Upper'), ('Inside', 'Outside')]


def covariance(influence, frame):
    a = np.asarray(influence, float)
    if a.ndim == 1:
        a = a[:, None]
    def component(keys):
        g = pd.factorize(pd.MultiIndex.from_frame(frame[keys]))[0]
        ng = g.max() + 1
        if ng < 2:
            raise ValueError('Fewer than two clusters')
        sums = np.zeros((ng, a.shape[1]))
        np.add.at(sums, g, a)
        return sums.T @ sums * ng / (ng - 1)
    vg = component(['game_pk'])
    vb = component(['batter'])
    vi = component(['game_pk', 'batter'])
    return vg + vb - vi, vg, vb


def uncertainty(value, influence, frame, df_factor=1):
    vt, vg, vb = covariance(influence, frame)
    variances = np.array([vt[0, 0], vg[0, 0], vb[0, 0]]) * df_factor
    se = float(np.sqrt(max(0, *variances)))
    return dict(estimate=float(value), se=se, ci_low=float(value)-1.96*se,
                ci_high=float(value)+1.96*se,
                focal_family_ci_low=float(value)-2.241402727604947*se,
                focal_family_ci_high=float(value)+2.241402727604947*se,
                se_two_way=float(np.sqrt(max(0, variances[0]))),
                se_game=float(np.sqrt(max(0, variances[1]))),
                se_batter=float(np.sqrt(max(0, variances[2]))),
                detectable_80=2.8*se)


def mean_summary(q, group='boundary'):
    rows = []
    for level, s in q.groupby(group, observed=True):
        for metric in ['correction_all', 'correction_inventory', 'attempt_inventory', 'availability']:
            v = s if metric in ['correction_all', 'availability'] else s[s.available.eq(1)]
            if not len(v):
                continue
            y = v['available' if metric == 'availability' else 'attempt' if metric == 'attempt_inventory' else 'corrected'].to_numpy(float)
            rows.append(dict(group=level, metric=metric, n=len(v), events=int(y.sum()),
                             games=v.game_pk.nunique(), batters=v.batter.nunique(),
                             **uncertainty(y.mean(), (y-y.mean())/len(v), v)))
    return pd.DataFrame(rows)


def raw_contrasts(q, outcome='corrected'):
    rows = []
    for hi, lo in PAIRS:
        a, b = q.boundary.eq(hi).to_numpy(), q.boundary.eq(lo).to_numpy()
        if min(a.sum(), b.sum()) < 2:
            continue
        y = q[outcome].to_numpy(float)
        m1, m0 = y[a].mean(), y[b].mean()
        inf = a*(y-m1)/a.sum() - b*(y-m0)/b.sum()
        rows.append(dict(comparison=f'{hi} minus {lo}', outcome=outcome, n=len(q),
                         n_high=int(a.sum()), n_low=int(b.sum()),
                         **uncertainty(m1-m0, inf, q)))
    return pd.DataFrame(rows)


class BoundaryDesign:
    def __init__(self, training):
        self.categories = ['pitch_type', 'stand', 'p_throws', 'count', 'inning',
                           'outs_when_up', 'bases', 'home', 'month', 'starter', 'batting_team']
        self.levels = {k: sorted(training[k].fillna('Missing').astype(str).unique()) for k in self.categories}
        self.speed = float(training.release_speed.median())
        self.height = float(training.zone_inches.median())

    def matrix(self, q, stage='context', inventory=True, interactions=False):
        a = [np.ones(len(q))]
        names = ['Intercept']
        for v in ['Lower', 'Inside', 'Outside', 'Corner']:
            a.append(q.boundary.eq(v).to_numpy(float)); names.append('boundary='+v)
        if stage == 'raw':
            return np.column_stack(a), names
        d = q.distance.clip(upper=12).to_numpy(float)
        a.append((d-1.5)/3); names.append('distance')
        for knot in [1, 2, 3, 6]:
            a.append(np.maximum(d-knot, 0)/3); names.append('distance_hinge'+str(knot))
        if interactions:
            for v in ['Lower', 'Inside', 'Outside', 'Corner']:
                a.append(q.boundary.eq(v).to_numpy(float)*(d-1.5)/3)
                names.append('slope='+v)
        if stage == 'distance':
            return np.column_stack(a), names
        for k in self.categories:
            value = q[k].fillna('Missing').astype(str)
            # A training-absent level maps to the training reference; record counts in audit.
            for level in self.levels[k][1:]:
                a.append(value.eq(level).to_numpy(float)); names.append(k+'='+level)
        if inventory:
            for v in [1, 2]:
                a.append(q.bat_inventory.eq(v).to_numpy(float)); names.append('inventory='+str(v))
        margin = (q.bat_score-q.fld_score).clip(-5, 5).to_numpy(float)
        a += [(q.release_speed.fillna(self.speed).to_numpy()-self.speed)/10,
              q.release_speed.isna().to_numpy(float), (q.zone_inches.to_numpy()-self.height),
              margin/5, np.abs(margin)/5,
              (q.inning.ge(7) & (q.bat_score-q.fld_score).abs().le(2)).to_numpy(float)]
        names += ['velocity10', 'velocity_missing', 'zone_inches', 'score_margin5', 'abs_margin5', 'late_close']
        return np.column_stack(a), names


def absorb(x, y, q, fixed):
    """Alternating orthogonal projections; no dummy-matrix inversion for player effects."""
    if not fixed:
        return x, y, 0, 0
    codes = [pd.factorize(q[k])[0] for k in fixed]
    sizes = [np.bincount(c) for c in codes]
    xy = np.column_stack([x, y]).copy()
    for iteration in range(10000):
        old = xy.copy()
        for c, ns in zip(codes, sizes):
            sums = np.zeros((len(ns), xy.shape[1])); np.add.at(sums, c, xy)
            xy -= sums[c]/ns[c, None]
        if np.max(np.abs(xy-old)) < 1e-10:
            break
    else:
        raise ValueError('Absorption failed to converge')
    if len(codes) == 1:
        nfe = len(sizes[0])
    else:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        c0, c1 = codes; n0, n1 = map(len, sizes)
        adjacency = coo_matrix((np.ones(2*len(q)),
                               (np.r_[c0, c1+n0], np.r_[c1+n0, c0])), shape=(n0+n1, n0+n1))
        components = connected_components(adjacency, directed=False, return_labels=False)
        nfe = n0+n1-components
    return xy[:, :-1], xy[:, -1], nfe, iteration+1


def contrast_vector(q, names, hi, lo):
    v = np.zeros(len(names))
    dm = float(((q.loc[q.boundary.isin([hi, lo]), 'distance'].clip(upper=12)-1.5)/3).mean())
    for boundary, sign in [(hi, 1), (lo, -1)]:
        if boundary != 'Upper':
            v[names.index('boundary='+boundary)] += sign
            if 'slope='+boundary in names:
                v[names.index('slope='+boundary)] += sign*dm
    return v


def fit_linear(q, design, stage='context', inventory=True, fixed=(), interactions=False, outcome='corrected'):
    x, names = design.matrix(q, stage, inventory, interactions)
    original_x = x.copy(); original_y = q[outcome].to_numpy(float)
    x, y, nfe, iterations = absorb(x, original_y, q, fixed)
    gram = x.T @ x
    eig, vec = eigh(gram)
    good = eig > max(1., eig.max())*1e-10
    inv = (vec[:, good]/eig[good]) @ vec[:, good].T
    beta = inv @ (x.T@y); residual = y-x@beta
    rank = int(good.sum()); df = len(q)-rank-nfe
    assert df > 0
    rows = []
    for hi, lo in PAIRS:
        if not q.boundary.eq(hi).any() or not q.boundary.eq(lo).any():
            continue
        v = contrast_vector(q, names, hi, lo)
        estimability = float(np.linalg.norm((np.eye(len(names))-inv@gram)@v))
        assert estimability < 1e-6, (hi, lo, estimability)
        influence = (x@(inv@v))*residual
        prediction = original_y-residual
        rows.append(dict(comparison=f'{hi} minus {lo}', outcome=outcome, n=len(q), events=int(original_y.sum()),
                         games=q.game_pk.nunique(), batters=q.batter.nunique(), rank=rank, nfe=nfe, df=df,
                         absorption_iterations=iterations, estimability_residual=estimability,
                         condition_number=float(eig[good].max()/eig[good].min()),
                         predictions_below_zero=int((prediction < 0).sum()), predictions_above_one=int((prediction > 1).sum()),
                         **uncertainty(v@beta, influence, q, (len(q)-1)/df)))
    return pd.DataFrame(rows)


def bounded_diagnostic(q, design):
    """Ridge=1, fixed a priori; penalty-conditional sandwich; not a selected estimator."""
    x, names = design.matrix(q, 'context', True)
    y = q.corrected.to_numpy(float)
    penalty = np.ones(x.shape[1]); penalty[0] = 0
    beta = np.zeros(x.shape[1]); beta[0] = np.log(y.mean()/(1-y.mean()))
    def objective(b):
        return np.logaddexp(0, x@b).sum()-y@(x@b)+.5*np.sum(penalty*b*b)
    for iteration in range(150):
        p = expit(x@beta)
        h = x.T@((p*(1-p))[:, None]*x)+np.diag(penalty)
        step = solve(h, x.T@(y-p)-penalty*beta, assume_a='pos')
        scale = 1.
        while objective(beta+scale*step) > objective(beta)+1e-9 and scale > 1e-8:
            scale *= .5
        beta += scale*step
        if np.max(np.abs(scale*step)) < 1e-7:
            break
    else:
        raise ValueError('Logistic diagnostic failed to converge')
    p = expit(x@beta); h = x.T@((p*(1-p))[:, None]*x)+np.diag(penalty)
    rows = []
    for hi, lo in PAIRS:
        target = q.boundary.isin([hi, lo]).to_numpy()
        targets = []
        for level in [hi, lo]:
            xx = x[target].copy()
            for name in names:
                if name.startswith('boundary='):
                    xx[:, names.index(name)] = float(name == 'boundary='+level)
            pp = expit(xx@beta)
            targets.append((xx, pp))
        (xh, ph), (xl, pl) = targets
        gradient = (xh*(ph*(1-ph))[:, None]-xl*(pl*(1-pl))[:, None]).mean(axis=0)
        inf = (x@solve(h, gradient, assume_a='pos'))*(y-p)
        rows.append(dict(comparison=f'{hi} minus {lo}', n=len(q), target_n=int(target.sum()),
                         high_standardized=float(ph.mean()), low_standardized=float(pl.mean()),
                         penalty=1., iterations=iteration+1,
                         **uncertainty((ph-pl).mean(), inf, q)))
    return pd.DataFrame(rows)


def decomposition(q, keys=('boundary',), outcome='corrected'):
    """Symmetric Kitagawa, with delta method for both shares AND rates.

    Contributions sum exactly to Large minus Small. All derivatives use the
    original event rows, retaining covariance between components and groups.
    """
    s = q[q.height_group.isin(['Small', 'Large'])].copy().reset_index(drop=True)
    cells = pd.MultiIndex.from_frame(s[list(keys)])
    labels = sorted(set(cells))
    n = len(s); y = s[outcome].to_numpy(float)
    params = {}; deriv = {}
    for group in ['Small', 'Large']:
        g = s.height_group.eq(group).to_numpy(); ng = g.sum()
        for cell in labels:
            c = np.asarray(cells == cell); mask = g & c; nc = mask.sum()
            if nc == 0:
                raise ValueError('No shared decomposition support: '+str(cell))
            p, r = nc/ng, y[mask].mean()
            dp = g*(c-p)/ng
            dr = mask*(y-r)/nc
            params[group, cell] = (p, r)
            deriv[group, cell] = (dp, dr)
    rows = []; infs = []; values = []
    for cell in labels:
        ps, rs = params['Small', cell]; pl, rl = params['Large', cell]
        dps, drs = deriv['Small', cell]; dpl, drl = deriv['Large', cell]
        composition = (pl-ps)*(rl+rs)/2
        within = (pl+ps)*(rl-rs)/2
        ic = (dpl-dps)*(rl+rs)/2 + (pl-ps)*(drl+drs)/2
        iw = (dpl+dps)*(rl-rs)/2 + (pl+ps)*(drl-drs)/2
        values.append([composition, within]); infs.append(np.column_stack([ic, iw]))
        for component, value, inf in [('Location composition', composition, ic), ('Within location', within, iw)]:
            row = dict(cell=' | '.join(map(str, cell)), component=component,
                       small_share=ps, large_share=pl, small_rate=rs, large_rate=rl,
                       **uncertainty(value, inf, s))
            row.update(dict(zip(keys, cell))); rows.append(row)
    total_value = np.sum(values, axis=0); total_inf = np.sum(infs, axis=0)
    for j, component in enumerate(['Location composition', 'Within location']):
        rows.append(dict(cell='TOTAL', component=component, **uncertainty(total_value[j], total_inf[:, j], s)))
    gap = y[s.height_group.eq('Large')].mean()-y[s.height_group.eq('Small')].mean()
    raw_inf = np.zeros(n)
    for group, sign in [('Large', 1), ('Small', -1)]:
        g = s.height_group.eq(group).to_numpy(); mean = y[g].mean()
        raw_inf += sign*g*(y-mean)/g.sum()
    assert np.isclose(total_value.sum(), gap, atol=1e-12)
    assert np.allclose(total_inf.sum(axis=1), raw_inf, atol=1e-12)
    rows.append(dict(cell='TOTAL', component='Raw gap', **uncertainty(gap, raw_inf, s)))
    return pd.DataFrame(rows), s


def add_cells(q, buffer=.5):
    q = q.copy()
    q['distance_bin'] = pd.cut(q.distance, [buffer, 1, 2, 3, 6, np.inf], duplicates='drop').astype(str)
    q['two_strike'] = q.strikes.eq(2).astype(int)
    return q


def common_cells(q, comparison_group, levels, keys, min_n=10, min_games=3):
    s = q[q[comparison_group].isin(levels)].copy()
    tab = s.groupby(list(keys)+[comparison_group], observed=True).agg(n=('game_pk', 'size'), games=('game_pk', 'nunique'))
    ns = tab.n.unstack(comparison_group).reindex(columns=levels).fillna(0)
    gs = tab.games.unstack(comparison_group).reindex(columns=levels).fillna(0)
    keep = ns.ge(min_n).all(axis=1) & gs.ge(min_games).all(axis=1)
    table = pd.concat([ns.add_prefix('n_'), gs.add_prefix('games_')], axis=1)
    table['retained'] = keep
    s = s[pd.MultiIndex.from_frame(s[list(keys)]).isin(table.index[keep])].reset_index(drop=True)
    return s, table.reset_index()


def pair_standardization(q, hi, lo):
    keys = ['distance_bin', 'two_strike', 'available']
    s, table = common_cells(q, 'boundary', [hi, lo], keys)
    if not len(s):
        return pd.DataFrame(), table
    s['cell'] = pd.factorize(pd.MultiIndex.from_frame(s[keys]))[0]
    weights = s.groupby('cell').size()/len(s)
    rows = []; means = {}; influence = {}
    # Target weights are fixed; this is a conditional standardization diagnostic.
    for level in [hi, lo]:
        mask = s.boundary.eq(level); a = s[mask]
        rates = a.groupby('cell').corrected.mean(); counts = a.groupby('cell').size()
        means[level] = float(weights@rates)
        full = np.zeros(len(s))
        full[mask] = (a.corrected-a.cell.map(rates))*a.cell.map(weights/counts)
        influence[level] = full
    rows.append(dict(comparison=f'{hi} minus {lo}', n=len(s), cells=len(weights),
                     n_high=int(s.boundary.eq(hi).sum()), n_low=int(s.boundary.eq(lo).sum()),
                     high_standardized=means[hi], low_standardized=means[lo],
                     **uncertainty(means[hi]-means[lo], influence[hi]-influence[lo], s)))
    raw = raw_contrasts(s)
    rows[0]['same_sample_raw'] = float(raw.loc[raw.comparison.eq(f'{hi} minus {lo}'), 'estimate'].iloc[0])
    return pd.DataFrame(rows), table
