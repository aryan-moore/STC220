"""Frozen scoring and weighted, absorbed linear probability associations."""
import re
import numpy as np
import pandas as pd
import patsy
from scipy.special import expit
from exploration_methods import boundary_distance, sector, support_table


def team_inventories(p):
    top = p.inning_topbot.eq("Top")
    defense = p.home_challenges_before.where(top, p.away_challenges_before)
    batting = p.away_challenges_before.where(top, p.home_challenges_before)
    return defense, batting


def score_frozen_model(p, model):
    """Reconstruct the saved training basis exactly; do not refit any model."""
    d = np.clip(p.distance_inches.to_numpy(), *model["distance_clip_inches"])
    all_knots = model["spline_all_knots"]
    degree = model["spline_degree"]
    inner_knots = all_knots[degree+1:-(degree+1)]
    bs = np.asarray(patsy.bs(d, knots=inner_knots, degree=degree, include_intercept=False,
                            lower_bound=all_knots[0], upper_bound=all_knots[-1]))
    columns = []
    for name in model["design_columns"]:
        if name == "Intercept":
            column = np.ones(len(p))
        elif name.startswith("C(sector)[T."):
            category = name.split("[T.")[1][:-1]
            column = p.sector.eq(category).to_numpy(dtype=float)
        elif name == "C(stand)[T.R]":
            column = p.stand.eq("R").to_numpy(dtype=float)
        elif name.startswith("bs("):
            column = bs[:, int(re.search(r"\[(\d+)\]$", name).group(1))]
        elif name.startswith("d_"):
            column = d * p.sector.eq(name[2:]).to_numpy(dtype=float)
        else:
            raise ValueError(f"Unknown frozen model column: {name}")
        columns.append(column)
    x = np.column_stack(columns)
    beta = np.array([model["coefficients"][c] for c in model["design_columns"]])
    return expit(x @ beta)


def common_support(p, group, levels, strata, minimum_n=5, minimum_games=3):
    f = p[p[group].isin(levels)].copy()
    table = support_table(f, group, levels, strata, minimum_n, minimum_games)
    keys = table.index[table.retained]
    ix = pd.MultiIndex.from_frame(f[strata]) if len(strata) > 1 else pd.Index(f[strata[0]])
    f = f.loc[ix.isin(keys)].copy()
    if f.empty:
        return f, table
    f["cell"] = pd.factorize(pd.MultiIndex.from_frame(f[strata]))[0]
    q = f.groupby("cell").size() / len(f)
    sizes = f.groupby(["cell", group]).size()
    ns = sizes.reindex(pd.MultiIndex.from_frame(f[["cell", group]])).to_numpy()
    f["weight"] = f.cell.map(q).to_numpy() / ns
    f["weight"] *= len(f) / f.weight.sum()
    return f, table


def _absorbed_rank(codes):
    if len(codes) == 1:
        return int(codes[0].max() + 1)
    if len(codes) != 2:
        raise ValueError("Only one or two additive absorbed factors are supported")
    a, b = codes
    na, nb = int(a.max()+1), int(b.max()+1)
    parent = list(range(na+nb))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i, j in zip(a, b):
        ri, rj = root(int(i)), root(na+int(j))
        if ri != rj:
            parent[ri] = rj
    components = len({root(i) for i in range(na+nb)})
    return na + nb - components


def _residualize(matrix, codes, weights):
    z = matrix.copy()
    for iteration in range(2000):
        old = z.copy()
        for group in codes:
            sums = np.bincount(group, weights=weights)
            means = np.column_stack([np.bincount(group, weights=weights*z[:, j]) / sums
                                     for j in range(z.shape[1])])
            z -= means[group]
        if np.max(np.abs(z-old)) < 1e-10:
            return z, iteration+1
    raise ValueError("Alternating weighted fixed-effect absorption did not converge")


def absorbed_wls(frame, exposure_columns, covariates, absorb, label):
    """Weighted linear probability differences with CR1 game-clustered covariance.

    Weights and common support are fixed. At balanced cell weights, the no-extra-
    covariate fit equals the pooled-cell standardized risk difference. Separate
    player fits absorb additive hitter OR pitcher identity, never sparse identity
    interactions. Constant/redundant nuisance columns are omitted and recorded.
    """
    required = ["swing", "game_pk", "weight"] + exposure_columns + covariates + absorb
    f = frame.dropna(subset=required).copy()
    if f.empty:
        raise ValueError("Empty model sample")
    weights = f.weight.to_numpy(dtype=float)
    raw_x = f[exposure_columns + covariates].to_numpy(dtype=float)
    y = f.swing.to_numpy(dtype=float)
    codes = [pd.factorize(f[a])[0] for a in absorb]
    z, iterations = _residualize(np.column_stack([y, raw_x]), codes, weights)
    yr, xr = z[:, 0], z[:, 1:]
    names = exposure_columns + covariates
    # Keep exposures first; append only nuisance columns that add numerical rank.
    selected, dropped = [], []
    rank = 0
    for i, name in enumerate(names):
        proposal = selected + [i]
        new_rank = np.linalg.matrix_rank(xr[:, proposal] * np.sqrt(weights)[:, None], tol=1e-8)
        if new_rank > rank:
            selected.append(i)
            rank = new_rank
        elif name in exposure_columns:
            raise ValueError(f"Exposure {name} is not identifiable after absorption")
        else:
            dropped.append(name)
    xr = xr[:, selected]
    names = [names[i] for i in selected]
    xw, yw = xr * np.sqrt(weights)[:, None], yr * np.sqrt(weights)
    beta = np.linalg.lstsq(xw, yw, rcond=None)[0]
    residual = yr - xr @ beta
    bread = np.linalg.inv(xw.T @ xw)
    game_codes, game_ids = pd.factorize(f.game_pk)
    scores = np.column_stack([np.bincount(game_codes, weights=weights*xr[:, j]*residual)
                              for j in range(xr.shape[1])])
    n, ng = len(f), len(game_ids)
    fixed_rank = _absorbed_rank(codes)
    total_rank = fixed_rank + len(names)
    if ng < 30 or n - total_rank <= 30:
        raise ValueError("Insufficient games or residual degrees of freedom for the specified fit")
    covariance = bread @ (scores.T @ scores) @ bread
    covariance *= (ng / (ng-1)) * ((n-1) / (n-total_rank))
    rows = []
    for name in exposure_columns:
        i = names.index(name)
        estimate, se = float(beta[i]), float(np.sqrt(max(0, covariance[i, i])))
        rows.append(dict(model=label, term=name, estimate=estimate, se=se,
            ci_low=estimate-1.96*se, ci_high=estimate+1.96*se, pitches=n, games=ng,
            cells=f.cell.nunique() if "cell" in f else np.nan,
            absorbed_rank=fixed_rank, slope_parameters=len(names), iterations=iterations,
            condition_number=float(np.linalg.cond(xw)), omitted_nuisance=" | ".join(dropped)))
    return pd.DataFrame(rows), dict(names=names, beta=beta, covariance=covariance), f


def linear_contrast(fit, values, label):
    vector = np.array([values.get(name, 0.) for name in fit["names"]])
    est = float(vector @ fit["beta"])
    se = float(np.sqrt(max(0., vector @ fit["covariance"] @ vector)))
    return dict(comparison=label, estimate=est, se=se, ci_low=est-1.96*se, ci_high=est+1.96*se)
