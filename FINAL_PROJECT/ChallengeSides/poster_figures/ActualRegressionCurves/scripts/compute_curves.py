"""Model-predicted challenge-request probability versus pitch location, from the SAVED primary fit.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ActualRegressionCurves/scripts/compute_curves.py

What it does (no refitting, no reserved games):
  1. Loads the historical development cohort with the original loader (common.load), which asserts
     that no reserved-validation game is present.
  2. Rebuilds the primary design (core.Design(q,'primary')): same splines, one-hot coding,
     centring/scaling, and 190 columns. Checks names/means/scales against tables/primary_coefficients.csv.
  3. Uses the SAVED coefficients (beta column of primary_coefficients.csv). Nothing is optimized.
  4. Verifies reproduction of the saved full-role standardized probabilities
     (tables/regression_probability_effects.csv) and of the saved conditional OR-ratio SE.
  5. For each role and each location value m on a grid, averages the model's predicted probabilities
     over the observed development opportunities of that role located near m (Gaussian kernel in the
     signed margin M), once with inventory set to 2 and once set to 1 (same pitches, same weights).
  6. 95% bands: delta-method row influences from the penalized Hessian at the saved fit, summed by
     cluster with the project's development envelope (largest of game, game+team, game+catcher,
     game+pitcher variances) and t(29) — the convention in STATISTICAL_METHODS_REPORT section 7.
     Kernel weights are treated as fixed.
Outputs: ../curves.csv, ../verification.json
"""
import os, sys, json
sys.dont_write_bytecode = True   # do not leave __pycache__ in the research code folders
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTDIR = HERE.parent
os.environ["MPLCONFIGDIR"] = str(HERE / ".mplconfig")      # keep caches out of research folders
import matplotlib  # noqa: E402,F401  (import first so later env changes do not redirect caches)

CS = OUTDIR.parents[1]
sys.path.insert(0, str(CS / "code"))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import sparse  # noqa: E402
from scipy.special import expit  # noqa: E402
from scipy.stats import t as tdist  # noqa: E402
import core  # noqa: E402  (ChallengeSides/code/core.py -> abs_behavior_new_findings common.py)

H_BW = 0.35          # kernel standard deviation, inches of margin
GRID = np.round(np.arange(-8.0, 4.01, 0.1), 2)
MIN_LOCAL_N, MIN_LOCAL_REQ, MIN_LOCAL_STATE = 300, 30, 75   # support rule within +-0.5 in


def cluster_cov(a, q):
    """Same algebra as common.covariances, using sparse cluster sums."""
    def S(cols):
        codes, uniq = pd.factorize(pd.MultiIndex.from_frame(q[cols]))
        m = sparse.csr_matrix((np.ones(len(q)), (codes, np.arange(len(q)))), shape=(len(uniq), len(q)))
        b = m @ a
        return b.T @ b * len(uniq) / (len(uniq) - 1)
    g = S(["game_pk"])
    out = {"game": g}
    for c in ["team", "catcher", "pitcher"]:
        out["game_" + c] = g + S([c]) - S(["game_pk", c])
    return out


def main():
    q = core.load()
    saved = pd.read_csv(CS / "tables" / "primary_coefficients.csv")
    d = core.Design(q, "primary")
    assert d.names == saved.name.tolist(), "design column names differ from saved fit"
    assert np.allclose(d.mean, saved["mean"], atol=1e-9) and np.allclose(d.scale, saved["scale"], atol=1e-9)
    assert np.array_equal(d.pen, saved.penalty.to_numpy())
    b = saved.beta.to_numpy()
    X = d.transform(q)
    y = q.attempt.to_numpy(float)
    p = expit(X @ b)
    jl, jr = d.names.index("last"), d.names.index("role_last")
    role = q.role.eq("Defense").to_numpy(float)
    last = q["last"].to_numpy(float)
    expo = b[jl] + role * b[jr]
    eta0 = X @ b - last * expo
    P = {0: expit(eta0), 1: expit(eta0 + expo)}          # inventory 2 (last=0) and 1 (last=1)

    # ---- check 1: saved standardized full-role probabilities
    eff = pd.read_csv(CS / "tables" / "regression_probability_effects.csv")
    eff = eff[eff.method.eq("Regression_full_role")].set_index("quantity").estimate
    rep = {}
    for r, tag in (("Batter", "bat"), ("Defense", "def")):
        m = q.role.eq(r).to_numpy()
        rep[f"{tag}_two"] = (float(P[0][m].mean()), float(eff[f"{tag}_two"]))
        rep[f"{tag}_one"] = (float(P[1][m].mean()), float(eff[f"{tag}_one"]))
    assert all(abs(a - s) < 1e-8 for a, s in rep.values()), rep
    gradient = X.T @ (p - y) + d.pen * b
    # ---- check 2: penalized Hessian + influence reproduce the saved conditional SE
    w = p * (1 - p)
    Hm = X.T @ (X * w[:, None]) + np.diag(d.pen)
    Hinv = np.linalg.inv(Hm)
    e = np.zeros(len(b)); e[jr] = 1
    a0 = (X @ (Hinv @ e)) * (y - p); a0 -= a0.mean()
    se_cond = max(np.sqrt(c[0, 0]) for c in cluster_cov(a0[:, None], q).values())
    se_saved = float(pd.read_csv(CS / "tables" / "conditional_effect.csv").se.iloc[0])
    assert abs(se_cond - se_saved) < 1e-8, (se_cond, se_saved)

    # ---- curves
    M = q.M.to_numpy(float)
    rows = []
    t29 = tdist.ppf(0.975, 29)
    for r in ("Batter", "Defense"):
        m = q.role.eq(r).to_numpy()
        idx = np.where(m)[0]
        Mr = M[idx]
        K = np.exp(-0.5 * ((Mr[:, None] - GRID[None, :]) / H_BW) ** 2)        # n_r x G
        K /= K.sum(0, keepdims=True)
        G = np.zeros((len(b), 2 * len(GRID)))
        vals = np.zeros(2 * len(GRID))
        for s in (0, 1):
            ps = P[s][idx]
            vals[s * len(GRID):(s + 1) * len(GRID)] = ps @ K
            wv = K * (ps * (1 - ps))[:, None]                                    # n_r x G
            g = X[idx].T @ wv
            g[jl] = s * wv.sum(0)
            g[jr] = s * (r == "Defense") * wv.sum(0)
            G[:, s * len(GRID):(s + 1) * len(GRID)] = g
        A = (X @ (Hinv @ G)) * (y - p)[:, None]
        A -= A.mean(0)
        covs = cluster_cov(A, q)
        se = np.max(np.vstack([np.sqrt(np.clip(np.diag(c), 0, None)) for c in covs.values()]), 0)
        for s in (0, 1):
            for k, mg in enumerate(GRID):
                j = s * len(GRID) + k
                near = np.abs(Mr - mg) <= 0.5
                st = q["last"].to_numpy()[idx][near]
                rows.append(dict(role=r, challenges_left=2 - s, margin_in=mg, predicted=vals[j],
                                 low=vals[j] - t29 * se[j], high=vals[j] + t29 * se[j], se=se[j],
                                 local_n=int(near.sum()), local_requests=int(y[idx][near].sum()),
                                 local_n_two=int((st == 0).sum()), local_n_one=int((st == 1).sum())))
    cur = pd.DataFrame(rows)
    cur["supported"] = (cur.local_n.ge(MIN_LOCAL_N) & cur.local_requests.ge(MIN_LOCAL_REQ)
                        & cur.local_n_two.ge(MIN_LOCAL_STATE) & cur.local_n_one.ge(MIN_LOCAL_STATE))
    cur.to_csv(OUTDIR / "curves.csv", index=False)
    ver = dict(
        cohort="historical development (common.load; asserts no reserved games)", n=len(q),
        games=int(q.game_pk.nunique()), requests=int(y.sum()),
        design_columns=len(b), design_matches_saved=True, coefficients="tables/primary_coefficients.csv (no refit)",
        saved_fit_max_penalized_score=float(abs(gradient).max()),
        reproduced_full_role_probabilities={k: dict(reproduced=a, saved=s) for k, (a, s) in rep.items()},
        reproduced_conditional_logOR_ratio_se=se_cond, saved_conditional_logOR_ratio_se=se_saved,
        kernel_sd_in=H_BW, grid=[float(GRID[0]), float(GRID[-1]), 0.1],
        support_rule=f"within +-0.5 in: >= {MIN_LOCAL_N} opportunities, >= {MIN_LOCAL_REQ} requests, "
                     f">= {MIN_LOCAL_STATE} at each inventory level",
        supported_range={r: [float(cur[(cur.role == r) & cur.supported].margin_in.min()),
                             float(cur[(cur.role == r) & cur.supported].margin_in.max())] for r in ("Batter", "Defense")},
        interval="delta method; development envelope max(game, game+team, game+catcher, game+pitcher); t(29); kernel weights fixed",
    )
    (OUTDIR / "verification.json").write_text(json.dumps(ver, indent=2) + "\n")
    print(json.dumps(ver, indent=2))


if __name__ == "__main__":
    main()
