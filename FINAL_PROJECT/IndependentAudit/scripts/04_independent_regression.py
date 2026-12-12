"""INDEPENDENT conceptual replication of the role x inventory logistic model.

Differences from Codex on purpose: my own design (patsy natural cubic splines, not their
B-spline bases), UNPENALIZED maximum likelihood via statsmodels GLM (not their ridge
Newton code), my own cluster sandwich, and my own wild-score bootstrap at BOTH game and
team level. Also an adjustment ladder to show which covariates create the adjusted
batting decline that is absent in raw rates.
Input: Codex's analytic cache (verified row-for-row against my raw rebuild in script 01).
"""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd, patsy
import statsmodels.api as sm
from scipy.special import expit
from scipy.stats import t as tdist, norm
warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
q = pd.read_pickle(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz').reset_index(drop=True)
q['day'] = (pd.to_datetime(q.game_date) - pd.Timestamp('2026-03-25')).dt.days / 100
q['L'] = q['last'].astype(float); q['D'] = q.role.eq('Defense').astype(float)
q['Mc'] = q.M.clip(-12, 12); q['xc'] = q.x_norm.clip(-2.5, 2.5); q['zc'] = q.z_norm.clip(-.75, 1.75)
q['score_c'] = q.score_own.clip(-5, 5)
q['opp_one'] = q.other_inventory.eq(1).astype(float)
q['h_os'] = np.log1p(q.own_successes); q['h_ps'] = np.log1p(q.opp_successes)
q['h_ob'] = np.log1p(q.opportunities_before.clip(lower=0)); q['h_sr'] = np.log1p(q.since_review_opportunities.clip(lower=0))
q['never_reviewed'] = (q.since_review_opportunities < 0).astype(float)
y = q.attempt.to_numpy(float)

TERMS = {
 'L0_none': '1',
 'L1_geometry': '1 + cr(Mc, df=6, constraints="center") + cr(xc, df=4, constraints="center") + cr(zc, df=4, constraints="center") + xc:zc + C(edge)',
}
TERMS['L2_+count'] = TERMS['L1_geometry'] + ' + C(count)'
TERMS['L3_+inning'] = TERMS['L2_+count'] + ' + C(inning)'
TERMS['L4_+context'] = TERMS['L3_+inning'] + ' + C(outs_when_up) + C(bases) + score_c + home + C(team) + C(stand) + C(p_throws) + day'
TERMS['L5_+opp_bank'] = TERMS['L4_+context'] + ' + opp_one + exhausted'
TERMS['L6_+histories(full)'] = TERMS['L5_+opp_bank'] + ' + h_os + h_ps + h_ob + h_sr'
TERMS['L6b_full_minus_since_review'] = TERMS['L5_+opp_bank'] + ' + h_os + h_ps + h_ob'

def design(rhs):
    Xs = []; names = []
    for r, ind in [('B', 1 - q.D), ('F', q.D)]:
        X = patsy.dmatrix(rhs, q, return_type='dataframe')
        X = X.loc[:, X.std() > 0].copy() if X.shape[1] > 1 else X
        if 'Intercept' not in X: X.insert(0, 'Intercept', 1.0)
        Xs.append(X.to_numpy() * ind.to_numpy()[:, None]); names += [f'{r}:{c}' for c in X.columns]
    X = np.column_stack(Xs + [q.L.to_numpy(), (q.L * q.D).to_numpy()]); names += ['L', 'L_x_D']
    return X, names

def sandwich(X, p, cols_idx, groups):
    W = p * (1 - p); H = X.T @ (X * W[:, None]); Hinv = np.linalg.pinv(H)
    U = X * (y - p)[:, None]; infl = U @ Hinv[:, cols_idx]  # n x k influence for selected coefs
    out = {}
    for gname, g in groups.items():
        codes = pd.factorize(g)[0]; G = codes.max() + 1
        S = np.zeros((G, infl.shape[1])); np.add.at(S, codes, infl)
        out[gname] = S.T @ S * G / (G - 1)
    out['iid'] = infl.T @ infl
    return out, infl, Hinv

groups = {'game': q.game_pk.to_numpy(), 'team': q.team.to_numpy(),
          'pitcher': q.pitcher.to_numpy(), 'catcher': q.catcher.to_numpy()}

def standardize(X, names, b):
    iL, iLD = names.index('L'), names.index('L_x_D'); out = {}
    for role, dval in [('bat', 0.0), ('def', 1.0)]:
        m = (q.D == dval).to_numpy(); Xr = X[m].copy(); ps = []
        for lval in [0.0, 1.0]:
            Xr[:, iL] = lval; Xr[:, iLD] = lval * dval; ps.append(expit(Xr @ b).mean())
        out[f'{role}_two'], out[f'{role}_one'] = ps
        out[f'{role}_RR'] = ps[1] / ps[0]; out[f'{role}_RD_pp'] = 100 * (ps[1] - ps[0])
    out['RR_ratio'] = out['def_RR'] / out['bat_RR']; out['RD_diff_pp'] = out['def_RD_pp'] - out['bat_RD_pp']
    return out

rows = []; fits = {}
for label, rhs in TERMS.items():
    X, names = design(rhs)
    mod = sm.GLM(y, X, family=sm.families.Binomial()).fit(method='newton', maxiter=100, tol=1e-10, disp=0)
    b = mod.params; p = expit(X @ b)
    iL, iLD = names.index('L'), names.index('L_x_D')
    V, infl, Hinv = sandwich(X, p, [iL, iLD], groups)
    se = {k: float(np.sqrt(v[1, 1])) for k, v in V.items()}
    # two-way game+team
    gt = pd.factorize(pd.MultiIndex.from_arrays([q.game_pk, q.team]))[0]; Sgt = np.zeros((gt.max() + 1, 2)); np.add.at(Sgt, gt, infl)
    Vgt = V['game'] + V['team'] - Sgt.T @ Sgt * (gt.max() + 1) / gt.max(); se['game+team_2way'] = float(np.sqrt(max(Vgt[1, 1], 0)))
    st = standardize(X, names, b)
    seb = float(np.sqrt(V['game'][0, 0])); sef = float(np.sqrt(V['game'][0, 0] + V['game'][1, 1] + 2 * V['game'][0, 1]))
    r = dict(spec=label, p=X.shape[1], converged=bool(mod.mle_retvals['converged']), max_abs_grad=float(np.abs(X.T @ (y - expit(X @ mod.params))).max()), OR_bat=float(np.exp(b[iL])), OR_def=float(np.exp(b[iL] + b[iLD])),
             OR_ratio=float(np.exp(b[iLD])), se_game=se['game'], se_team=se['team'], se_pitcher=se['pitcher'], se_catcher=se['catcher'],
             se_iid=se['iid'], se_game_team=se['game+team_2way'],
             low_maxse_t29=float(np.exp(b[iLD] - tdist.ppf(.975, 29) * max(se.values()))),
             high_maxse_t29=float(np.exp(b[iLD] + tdist.ppf(.975, 29) * max(se.values()))), **st)
    rows.append(r); fits[label] = (X, names, b, p)
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
lad = pd.DataFrame(rows); lad.to_csv(OUT / 'indep_regression_ladder.csv', index=False)

# ---------- Wild-score bootstrap on the FULL independent model, game and team clusters -------------
X, names, b, p = fits['L6_+histories(full)']
iLD = names.index('L_x_D'); keep = [i for i in range(X.shape[1]) if i != iLD]
X0 = X[:, keep]; null = sm.GLM(y, X0, family=sm.families.Binomial()).fit(method='newton', maxiter=100, tol=1e-10, disp=0)
p0 = expit(X0 @ null.params); W0 = p0 * (1 - p0)
gcol = X[:, iLD]; proj = X0 @ np.linalg.solve(X0.T @ (X0 * W0[:, None]), X0.T @ (W0 * gcol))
score = (gcol - proj) * (y - p0)
rng = np.random.default_rng(20261208); wild = {}
for gname in ['game', 'team']:
    codes = pd.factorize(groups[gname])[0]; G = codes.max() + 1; S = np.bincount(codes, weights=score, minlength=G)
    obs = S.sum(); Sc = S - S.mean(); V = (Sc ** 2).sum() * G / (G - 1); T = obs ** 2 / V
    out = {}
    for wname in ['rademacher', 'webb6']:
        B = 99999
        if wname == 'rademacher': w = rng.choice([-1.0, 1.0], size=(B, G))
        else: w = rng.choice(np.array([-np.sqrt(1.5), -1, -np.sqrt(.5), np.sqrt(.5), 1, np.sqrt(1.5)]), size=(B, G))
        d = w @ Sc; Tb = d ** 2 / V  # same studentization as Codex (fixed V)
        dU = w @ S; Tu = dU ** 2 / V  # uncentered variant
        out[wname] = dict(B=B, p_centered=float((1 + (Tb >= T).sum()) / (B + 1)), p_uncentered=float((1 + (Tu >= T).sum()) / (B + 1)))
    wild[gname] = dict(clusters=int(G), score_stat=float(T), asymptotic_chi2_p=float(2 * norm.sf(np.sqrt(T))), **out)
print(json.dumps(wild, indent=2))
(OUT / 'indep_wild_score.json').write_text(json.dumps(wild, indent=2))

# ---------- Positivity diagnostic: never-reviewed rows exist only at bank 2 ----------
pos = q.groupby(['role', 'own_inventory']).never_reviewed.mean().rename('share_never_reviewed').reset_index()
pos.to_csv(OUT / 'positivity_never_reviewed.csv', index=False)
# Standardize the full model ONLY over rows that had >=1 prior own-team review (states where both banks are possible)
Xf, nf, bf, _ = fits['L6_+histories(full)']; m = (q.since_review_opportunities >= 0).to_numpy()
iL, iLD2 = nf.index('L'), nf.index('L_x_D'); res = {}
for role, dval in [('bat', 0.0), ('def', 1.0)]:
    mm = m & (q.D == dval).to_numpy(); Xr = Xf[mm].copy(); ps = []
    for lval in [0.0, 1.0]:
        Xr[:, iL] = lval; Xr[:, iLD2] = lval * dval; ps.append(float(expit(Xr @ bf).mean()))
    res[role] = dict(n=int(mm.sum()), two=ps[0], one=ps[1], RR=ps[1] / ps[0], RD_pp=100 * (ps[1] - ps[0]))
res['RR_ratio'] = res['def']['RR'] / res['bat']['RR']
# Raw rates restricted to rows with a prior review (descriptive, both banks feasible)
rr = q[m].groupby(['role', 'own_inventory']).attempt.agg(['size', 'sum', 'mean']).reset_index()
res['raw_rates_prior_review_rows'] = rr.to_dict('records')
(OUT / 'positivity_reviewed_target.json').write_text(json.dumps(res, indent=2, default=float))
print(json.dumps(res, indent=2, default=float))
