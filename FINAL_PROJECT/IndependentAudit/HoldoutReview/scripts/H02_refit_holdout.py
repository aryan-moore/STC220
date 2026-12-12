"""Independent refits of the single prespecified holdout endpoint (role_last).

(a) FROZEN SPEC, SEPARATE IMPLEMENTATION: Codex's sealed frozen_design.pkl supplies the 190
    columns/transform (that IS the frozen model); I fit with scipy L-BFGS-B on the same
    penalized objective and compute my own Hessian, influence and game-cluster sandwich, t(G-1).
(b) SEPARATE MODEL IMPLEMENTATION: my own patsy design (natural splines, same covariate set),
    unpenalized statsmodels GLM, my own game sandwich, t(G-1).
(c) Matched development comparator recomputed the same way as (a) on 188,046 dev rows.
Non-prespecified uncertainty SENSITIVITY on fit (a): multiway envelope (game+team/catcher/pitcher, t29)
as used in development. No new hypotheses, exclusions, subgroups, or alternative endpoints.
Geometry M is recomputed independently from raw plate/zone and checked against Codex's rows.
"""
import sys, os, json, pickle, warnings
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/HoldoutReview/tables'; HV = ROOT / 'FINAL_PROJECT/ChallengeSides/HoldoutValidation'
os.environ['MPLCONFIGDIR'] = str(OUT / 'mplconfig'); warnings.filterwarnings('ignore')
sys.path.insert(0, str(HV / 'code'))
import model_core  # noqa: needed to unpickle the frozen Design (definitions only)
import numpy as np, pandas as pd, patsy, statsmodels.api as sm
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import t as tdist
K = ['game_pk', 'at_bat_number', 'pitch_number']
design = pickle.load(open(HV / 'pre_analysis/frozen_design.pkl', 'rb'))
if isinstance(design, dict): design = design.get('design', design)
h = pd.read_pickle(HV / 'audit/holdout_analysis_rows.pkl.gz').sort_values(K).reset_index(drop=True)
me = pd.read_pickle(OUT / 'indep_holdout_cohort.pkl.gz')
assert len(h) == len(me) and set(map(tuple, h[K].values)) == set(map(tuple, me[K].values))

# Independent geometry check
x = h.plate_x * 12; zz = h.plate_z * 12; lo = h.sz_bot * 12; hi = h.sz_top * 12
dx = np.maximum(abs(x) - 8.5, 0); dz = np.maximum.reduce([lo - zz, zz - hi, np.zeros(len(h))])
inside = np.minimum.reduce([8.5 - abs(x), zz - lo, hi - zz])
D = np.where((dx > 0) | (dz > 0), np.hypot(dx, dz), -inside) - 1.45; M = D * np.where(h.role.eq('Batter'), 1, -1)
geo_err = float(np.max(abs(M - h.M)))

def frozen_fit(q, label):
    X = design.transform(q); y = q.attempt.to_numpy(float); pen = np.asarray(design.pen, float)
    def f(b):
        e = X @ b; return np.logaddexp(0, e).sum() - y @ e + .5 * (pen * b) @ b, X.T @ (expit(e) - y) + pen * b
    b0 = np.zeros(X.shape[1])
    r = minimize(f, b0, jac=True, method='L-BFGS-B', options=dict(maxiter=20000, gtol=1e-9, ftol=1e-15, maxcor=50))
    b = r.x
    for _ in range(5):  # polish with Newton (my own)
        p = expit(X @ b); H = X.T @ (X * (p * (1 - p))[:, None]) + np.diag(pen); b = b - np.linalg.solve(H, f(b)[1])
    p = expit(X @ b); H = X.T @ (X * (p * (1 - p))[:, None]) + np.diag(pen)
    j = design.names.index('role_last'); e = np.zeros(len(b)); e[j] = 1
    a = (X @ np.linalg.solve(H, e)) * (y - p); a -= a.mean()
    def V(cols):
        c = pd.factorize(pd.MultiIndex.from_frame(q[cols]) if len(cols) > 1 else q[cols[0]])[0]; G = c.max() + 1
        s = np.bincount(c, weights=a, minlength=G); return float(s @ s * G / (G - 1)), G
    vg, G = V(['game_pk']); se = np.sqrt(vg); df = G - 1; cr = tdist.ppf(.975, df); g = b[j]
    out = dict(sample=label, n=len(q), requests=int(y.sum()), games=G, max_grad=float(abs(f(b)[1]).max()), log_OR_ratio=float(g),
               OR_ratio=float(np.exp(g)), se_game=se, low=float(np.exp(g - cr * se)), high=float(np.exp(g + cr * se)),
               p_two_sided=float(2 * tdist.sf(abs(g / se), df)), OR_batting=float(np.exp(b[design.names.index('last')])),
               OR_fielding=float(np.exp(b[design.names.index('last')] + g)))
    env = {'game': vg}
    for c in ['team', 'catcher', 'pitcher']:
        env['game+' + c] = vg + V([c])[0] - V(['game_pk', c])[0]
    se_env = float(np.sqrt(max(env.values()))); out['sensitivity_multiway_se'] = se_env
    out['sensitivity_multiway_t29'] = [float(np.exp(g - tdist.ppf(.975, 29) * se_env)), float(np.exp(g + tdist.ppf(.975, 29) * se_env))]
    out['sensitivity_multiway_p_t29'] = float(2 * tdist.sf(abs(g / se_env), 29))
    out['se_components'] = {k: float(np.sqrt(max(v, 0))) for k, v in env.items()}
    return out

res = {'geometry_M_max_abs_error_vs_codex': geo_err}
res['A_frozen_spec_holdout'] = frozen_fit(h, 'holdout (frozen spec, my optimizer + sandwich)')
print(json.dumps(res, indent=2, default=float), flush=True)

# (c) matched development comparator
dev = pd.read_pickle(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz')
pos = set(json.loads((HV / 'pre_analysis/position_player_policy_ids.json').read_text()))
dev = dev[~dev.pitcher.isin(pos) & ~(dev.game_pk.eq(824212) & dev.at_bat_number.eq(43) & dev.pitch_number.isin([5, 7, 9]))]
dev = model_core.prev.prepare(dev) if hasattr(model_core.prev, 'prepare') else dev
dev = dev.sort_values(K).reset_index(drop=True)
res['C_frozen_spec_development'] = frozen_fit(dev, 'development matched (frozen spec, my optimizer + sandwich)')
print(json.dumps(res['C_frozen_spec_development'], indent=2, default=float), flush=True)

# (b) separate model implementation on holdout
q = h.copy()
q['L'] = q['last'].astype(float); q['Dd'] = q.role.eq('Defense').astype(float)
q['Mc'] = q.M.clip(-12, 12); q['xc'] = q.x_norm.clip(-2.5, 2.5); q['zc'] = q.z_norm.clip(-.75, 1.75)
q['score_c'] = q.score_own.clip(-5, 5); q['opp_one'] = q.other_inventory.eq(1).astype(float)
for c, n in [('own_successes', 'h1'), ('opp_successes', 'h2'), ('opportunities_before', 'h3'), ('since_review_opportunities', 'h4')]:
    q[n] = np.log1p(q[c].clip(lower=0))
rhs = ('1 + cr(Mc, df=6, constraints="center") + cr(xc, df=4, constraints="center") + cr(zc, df=4, constraints="center") + xc:zc + C(edge)'
       ' + C(count) + C(inning) + C(outs_when_up) + C(bases) + score_c + home + C(team) + C(stand) + C(p_throws) + day + opp_one + exhausted + h1 + h2 + h3 + h4')
Xs = []
for ind in [1 - q.Dd, q.Dd]:
    Xr = patsy.dmatrix(rhs, q, return_type='dataframe'); Xr = Xr.loc[:, (Xr.std() > 0) | (Xr.columns == 'Intercept')]
    Xs.append(Xr.to_numpy() * ind.to_numpy()[:, None])
X = np.column_stack(Xs + [q.L, q.L * q.Dd]); y = q.attempt.to_numpy(float)
fit = sm.GLM(y, X, family=sm.families.Binomial()).fit(method='newton', maxiter=200, tol=1e-10, disp=0)
b = fit.params; p = expit(X @ b); H = X.T @ (X * (p * (1 - p))[:, None]); j = X.shape[1] - 1
a = (X @ np.linalg.pinv(H)[:, j]) * (y - p); c = pd.factorize(q.game_pk)[0]; G = c.max() + 1; s = np.bincount(c, weights=a); se = np.sqrt(s @ s * G / (G - 1))
cr = tdist.ppf(.975, G - 1)
res['B_separate_model_holdout'] = dict(n=len(q), columns=X.shape[1], max_raw_grad=float(abs(X.T @ (y - p)).max()), OR_ratio=float(np.exp(b[j])),
    low=float(np.exp(b[j] - cr * se)), high=float(np.exp(b[j] + cr * se)), se_game=float(se), p_two_sided=float(2 * tdist.sf(abs(b[j] / se), G - 1)),
    OR_batting=float(np.exp(b[j - 1])), OR_fielding=float(np.exp(b[j - 1] + b[j])))
print(json.dumps(res['B_separate_model_holdout'], indent=2, default=float))
(OUT / 'indep_holdout_refits.json').write_text(json.dumps(res, indent=2, default=float))
