"""Development-only, game-grouped 5-fold CV of nested slices of the primary regression design.

Predictive diagnostic only. Does not refit, replace or re-test the frozen primary model.
- Data: prev.load() (asserts 1,339 exploration games, no reserved-game overlap).
- Design: ChallengeSides core.Design('primary') (190 features), rebuilt on each training fold
  (encoders, medians, scaling); nested specifications keep subsets of its columns.
- Fixed ridge penalty from the primary specification (1 on nuisance terms, 0 on intercepts and
  inventory terms): no hyperparameter is selected.
- Folds: existing game assignment EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/05_final_scientific_audit/results/fold_assignment.csv.
- Paired step differences: game-clustered 95% intervals (ratio linearisation over 1,339 games).
Run from STC220/: .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/model_complexity_cv.py
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]  # repo root
sys.path.insert(0, str(ROOT / 'FINAL_PROJECT/ChallengeSides/code'))
from core import *  # noqa: E402,F403  (load, Design, prev, np, pd, expit)
from scipy.stats import norm  # noqa: E402

SPEC = ['Role × inventory', '+ Pitch location', '+ Game state', '+ Team, hands, time, history']
STAT = {'count', 'inning', 'outs_when_up', 'bases'}


def group(name):
    s = name.split(':', 1)[-1]
    if name in ('last', 'role_last') or s == 'intercept':
        return 0
    if s.startswith('geo') or s.startswith('edge_'):
        return 1
    if s == 'score_own' or any(s.startswith(c + '_') for c in STAT):
        return 2
    return 3


class Slice:
    def __init__(self, d, level):
        self.d = d
        keep = np.array([group(n) <= level for n in d.names])
        self.keep, self.names, self.pen = keep, [n for n, k in zip(d.names, keep) if k], d.pen[keep]

    def transform(self, q):
        return self.d.transform(q)[:, self.keep]


def main():
    q = load().reset_index(drop=True)
    assert (len(q), q.game_pk.nunique(), int(q.attempt.sum())) == (188289, 1339, 5707)
    folds = pd.read_csv(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/05_final_scientific_audit/results/fold_assignment.csv').set_index('game_pk').fold
    fold = q.game_pk.map(folds).to_numpy()
    assert not np.isnan(fold).any() and len(set(fold)) == 5
    full = Design(q)
    assert len(full.names) == 190
    frozen = pd.read_csv(ROOT / 'FINAL_PROJECT/ChallengeSides/HoldoutValidation/pre_analysis/frozen_features.csv')
    assert frozen.name.tolist() == full.names, 'primary design differs from frozen design'
    nfeat = [sum(group(n) <= k for n in full.names) for k in range(4)]
    y = q.attempt.to_numpy(float)
    pred = np.zeros((len(q), 4))
    fits = []
    for k in range(5):
        tr, te = fold != k, fold == k
        train = q.loc[tr].reset_index(drop=True)
        d = Design(train)
        for level in range(4):
            s = Slice(d, level)
            f = prev.Fit(train, design=s)
            pred[te, level] = f.predict(q.loc[te])
            fits.append(dict(fold=k, spec=level, features=len(s.names), gradient=f.gradient))
            print('fold', k, 'spec', level, len(s.names), f'{f.gradient:.1e}', flush=True)
    p = np.clip(pred, 1e-15, 1 - 1e-15)
    loss = -(y[:, None] * np.log(p) + (1 - y[:, None]) * np.log(1 - p))   # per-row OOF log loss
    g = pd.DataFrame(loss).groupby(q.game_pk.to_numpy()).sum().to_numpy()
    n_g = q.groupby('game_pk').size().to_numpy()
    N, G = len(q), len(n_g)
    z = norm.ppf(.975)

    def clustered(a):  # mean per-row quantity from game sums a_g
        est = a.sum() / N
        u = (a - est * n_g) / N
        se = np.sqrt(G / (G - 1) * (u @ u))
        return est, est - z * se, est + z * se

    rows = []
    for level in range(4):
        e, lo, hi = clustered(g[:, level])
        r = dict(spec=level, label=SPEC[level], features=nfeat[level], oof_logloss=e, ll_low=lo, ll_high=hi)
        if level:
            de, dlo, dhi = clustered(g[:, level] - g[:, level - 1])
            r.update(step_change=de, step_low=dlo, step_high=dhi)
        r['fold_logloss'] = ';'.join(f'{loss[fold == k, level].mean():.6f}' for k in range(5))
        rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(HERE / 'model_complexity_cv.csv', index=False)
    pd.DataFrame(fits).to_csv(HERE / 'model_complexity_cv_fits.csv', index=False)
    print(out.to_string())


if __name__ == '__main__':
    main()
