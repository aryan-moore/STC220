"""Additive extension of the original ridge framework; training-only transforms."""
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.stats import rankdata
from trajectory_models import Features, Spline

CONVENTIONAL = ['pfx_x', 'pfx_z', 'release_pos_x', 'release_pos_z',
                'release_extension', 'release_spin_rate']


class AuditFeatures:
    """Keep the exact A block and append a jointly fitted conventional block.

    C's approach column is residualized against the FULL B design, using only
    training features (ridge 0.001, intercept unpenalized), then standardized.
    This prevents redundant location/movement from entering with a cheaper ridge
    penalty. A location-only residual version is a declared diagnostic.
    """
    def __init__(self, train, strong=True, full_residual=True, exact_inning=False):
        self.base = Features(train)
        self.strong, self.full_residual = strong, full_residual
        self.exact_inning = exact_inning
        self.specs = {}
        if strong:
            for field in CONVENTIONAL:
                x = train[field].to_numpy(dtype=float)
                finite = x[np.isfinite(x)]
                if not len(finite):
                    raise ValueError('No finite training values for ' + field)
                median = float(np.median(finite))
                lo, hi = np.quantile(finite, [.005, .995])
                if hi <= lo:
                    hi = lo + 1
                filled = np.where(np.isfinite(x), x, median)
                # Three quadratic basis columns; five continuous fields flexible,
                # spin rate linear. Sector slopes encode boundary orientation
                # without supplying HAA, VAA or their exact kinematic components.
                spline = None if field == 'release_spin_rate' else Spline(filled, 3, float(lo), float(hi), degree=2)
                self.specs[field] = dict(median=median, lo=float(lo), hi=float(hi),
                                         spline=spline, has_missing=bool((~np.isfinite(x)).any()))
        raw, self.extra_names = self.extra(train)
        self.mean = raw.mean(axis=0)
        self.scale = raw.std(axis=0)
        self.scale[self.scale < 1e-8] = 1
        self.names = self.base.names[:-1] + self.extra_names + ['trajectory_residual']
        xb = self.baseline(train).toarray()
        if full_residual and strong:
            reg = np.full(xb.shape[1], .001)
            reg[0] = 0
            self.motion_beta = np.linalg.solve(xb.T @ xb + np.diag(reg), xb.T @ train.approach_out.to_numpy())
            residual = train.approach_out.to_numpy() - xb @ self.motion_beta
            self.motion_scale = max(float(np.std(residual)), 1e-6)
        else:
            self.motion_beta = None
            self.motion_scale = self.base.motion_scale

    def extra(self, f):
        pieces, names = [], []
        for field, spec in self.specs.items():
            raw = f[field].to_numpy(dtype=float)
            missing = ~np.isfinite(raw)
            x = np.clip(np.where(missing, spec['median'], raw), spec['lo'], spec['hi'])
            if spec['spline'] is None:
                pieces.append(x[:, None]); names.append(field)
            else:
                basis = spec['spline'].transform(x)
                pieces.append(basis)
                names.extend(f'{field}_spline_{i}' for i in range(basis.shape[1]))
            for region in ['left', 'right', 'top', 'corner']:
                pieces.append((x * f.sector.eq(region).to_numpy())[:, None])
                names.append(field + '_by_' + region)
            if spec['has_missing']:
                pieces.append(missing.astype(float)[:, None]); names.append(field + '_missing')
        if self.exact_inning:
            # A already spans phase intercepts. Add six independent contrasts.
            for inning in [2, 3, 5, 6, 8, 9]:
                pieces.append(f.inning.eq(inning).to_numpy(dtype=float)[:, None])
                names.append(f'inning_{inning}')
        return (np.column_stack(pieces) if pieces else np.empty((len(f), 0))), names

    def baseline(self, f):
        extra, _ = self.extra(f)
        return sparse.hstack([self.base.transform(f, trajectory=False),
                              sparse.csr_matrix((extra-self.mean)/self.scale)], format='csr')

    def transform(self, f, trajectory=True, override=None):
        xb = self.baseline(f)
        if not trajectory:
            return xb
        if self.motion_beta is None:
            a = self.base.transform(f, override=override)[:, -1]
        else:
            value = f.approach_out.to_numpy() if override is None else np.asarray(override)
            a = sparse.csr_matrix(((value - xb @ self.motion_beta)/self.motion_scale)[:, None])
        return sparse.hstack([xb, a], format='csr')

    def configuration(self):
        return dict(strong=self.strong, exact_inning=self.exact_inning,
            full_B_residualization=self.full_residual,
            names=self.names, extra_mean=self.mean.tolist(), extra_scale=self.scale.tolist(),
            conventional={k:{**{a:b for a,b in v.items() if a != 'spline'},
                              'knots':v['spline'].knots if v['spline'] else []} for k,v in self.specs.items()},
            approach_scale=self.motion_scale,
            approach_B_beta=self.motion_beta.tolist() if self.motion_beta is not None else None,
            original_A=dict(mean=self.base.mean.tolist(), scale=self.base.scale.tolist(),
                types=self.base.types, motion_beta=self.base.motion_beta.tolist(),
                motion_scale=self.base.motion_scale,
                knots={name:getattr(self.base,name).knots for name in ['sx','sz','sd','ss']}))


def discrimination(y, p):
    """Tie-correct ROC AUC and noninterpolated average precision, no threshold."""
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=float)
    positives = y.sum(); negatives = len(y)-positives
    if not positives or not negatives:
        return dict(roc_auc=np.nan, average_precision=np.nan)
    auc = (rankdata(p)[y == 1].sum()-positives*(positives+1)/2)/(positives*negatives)
    t = pd.DataFrame(dict(p=p,y=y)).groupby('p').y.agg(['sum','size']).sort_index(ascending=False)
    precision = t['sum'].cumsum()/t['size'].cumsum()
    ap = np.sum(precision*t['sum']/positives)
    return dict(roc_auc=float(auc), average_precision=float(ap))


def design_effective_n(f, values=None):
    """Concentration diagnostics, not independent observations or formal ESS."""
    g=f.groupby('game_pk').agg(n=('attempt','size'), events=('attempt','sum'))
    result=dict(opportunities=len(f), attempts=int(f.attempt.sum()), games=len(g),
        event_games=int(g.events.gt(0).sum()), cells=f.support_cell.nunique(),
        game_size_concentration_n=float(g.n.sum()**2/np.square(g.n).sum()),
        event_game_concentration_n=float(g.events.sum()**2/np.square(g.events).sum()) if g.events.sum() else 0)
    if values is not None:
        v=np.asarray(values, dtype=float)
        result['influence_concentration_games']=float(np.square(v).sum()**2/np.power(v,4).sum()) if np.square(v).sum() else 0
    return result
