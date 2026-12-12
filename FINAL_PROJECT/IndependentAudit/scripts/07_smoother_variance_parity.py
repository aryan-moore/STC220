"""Is the empirical smoother 'less conclusive' partly because its uncertainty method differs?

Regression intervals use a two-way sandwich V_game + V_team - V_(game,team).
The smoother's envelope uses a crossed bootstrap (game multinomial x team Poisson), which
approximately ADDS the intersection component. Here: same smoother point estimator
(Codex's Grid class, imported read-only), my own bootstraps for game, team and team-game
clusters, then the two-way combination used for the regression. Writes only to IndependentAudit.
"""
import sys, os, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
os.environ['MPLCONFIGDIR'] = str(OUT / 'mplconfig')
sys.path.insert(0, str(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/scripts'))
from grids import Grid  # noqa
from common import load  # noqa
import numpy as np
from scipy.stats import t as tdist
q = load(); g = Grid(q, 'A', 1.0)
_, est, _ = g.calc(g.rawN, g.rawY); est = float(est)
rng = np.random.default_rng(7)
T = g.T; G = g.G; P = g.N.shape[0]
def draws(kind, B):
    out = []
    for s in range(0, B, 16):
        n = min(16, B - s)
        if kind == 'game': w = rng.multinomial(G, np.ones(G) / G, size=n)[:, g.gamecodes]
        elif kind == 'team': w = rng.multinomial(T, np.ones(T) / T, size=n)[:, g.teamcodes]
        elif kind == 'pair': w = rng.multinomial(P, np.ones(P) / P, size=n)
        elif kind == 'codex_crossed': w = rng.multinomial(G, np.ones(G) / G, size=n)[:, g.gamecodes] * rng.poisson(1, size=(n, T))[:, g.teamcodes]
        a = (g.N.T @ w.T).T.reshape(n, g.groups, g.ns, 9, -1); b = (g.Y.T @ w.T).T.reshape(a.shape)
        out.extend(g.calc(a, b)[1])
    return np.asarray(out)
B = 600; res = {'estimate_log': est, 'estimate_ratio': float(np.exp(est))}
V = {}
for kind in ['game', 'team', 'pair', 'codex_crossed']:
    d = draws(kind, B); V[kind] = float(np.var(d, ddof=1)); res[f'se_{kind}'] = float(np.sqrt(V[kind])); print(kind, res[f'se_{kind}'], flush=True)
v2 = V['game'] + V['team'] - V['pair']; res['se_two_way_game_team'] = float(np.sqrt(max(v2, 0)))
crit = tdist.ppf(.975, 29)
for k in ['game', 'two_way_game_team', 'codex_crossed', 'team']:
    se = res[f'se_{k}']; res[f'CI_{k}'] = [float(np.exp(est - crit * se)), float(np.exp(est + crit * se))]; res[f'p_{k}'] = float(2 * tdist.sf(abs(est / se), 29))
res['B_each'] = B
(OUT / 'smoother_variance_parity.json').write_text(json.dumps(res, indent=2)); print(json.dumps(res, indent=2))
