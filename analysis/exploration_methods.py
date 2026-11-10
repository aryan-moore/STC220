"""Geometry and descriptive, common-support, game-clustered comparisons."""
import numpy as np
import pandas as pd


def boundary_distance(x, z, bottom, top, radius_inches=1.45):
    """Signed center-to-expanded-rectangle distance, inches; negative is inside.

    This is a public-data reconstruction, not an official ABS ruling. Euclidean
    expansion correctly rounds corners instead of expanding both axes as a box.
    """
    qx = np.abs(np.asarray(x)) - 17 / 24
    qz = np.maximum(np.asarray(bottom) - np.asarray(z), np.asarray(z) - np.asarray(top))
    signed_rectangle = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0)
    return 12 * signed_rectangle - radius_inches


def sector(x, z, bottom, top):
    x, z = np.asarray(x), np.asarray(z)
    qx = np.abs(x) - 17 / 24
    qz = np.maximum(np.asarray(bottom) - z, z - np.asarray(top))
    horizontal = np.where(x < 0, "left", "right")
    vertical = np.where(z < (np.asarray(bottom) + np.asarray(top)) / 2, "bottom", "top")
    return np.where((qx > 0) & (qz > 0), "corner", np.where(qx >= qz, horizontal, vertical))


def support_table(frame, group, levels, strata, minimum_n=5, minimum_games=3):
    """Require observations AND independent games in every compared group."""
    a = frame.groupby(strata + [group], observed=True).agg(n=("game_pk", "size"), games=("game_pk", "nunique"))
    ns = a.n.unstack(group).reindex(columns=levels).fillna(0).astype(int)
    gs = a.games.unstack(group).reindex(columns=levels).fillna(0).astype(int)
    keep = ns.ge(minimum_n).all(axis=1) & gs.ge(minimum_games).all(axis=1)
    table = pd.concat([ns.rename(columns={v: f"n_{v}" for v in levels}),
                       gs.rename(columns={v: f"games_{v}" for v in levels})], axis=1)
    table["retained"] = keep
    return table


def standardize(frame, group, levels, strata, outcomes, minimum_n=5, minimum_games=3):
    """Pooled-cell direct standardization with conditional game-clustered CIs.

    Uses only common cells. Target weights are each cell's pooled observation
    share. They and the support rule are held fixed for these descriptive CIs.
    The game influence for a cell/group mean is sum(y-mean)/n. Aggregating that
    influence over a game retains covariance between groups, outcomes, and events.
    No independence of pitches/windows within games is assumed. Frozen location
    and training-mean nuisance estimates are not refit for these conditional CIs.
    """
    clean = frame.dropna(subset=outcomes + strata + [group, "game_pk"]).copy()
    table = support_table(clean, group, levels, strata, minimum_n, minimum_games)
    keys = table.index[table.retained]
    idx = pd.MultiIndex.from_frame(clean[strata]) if len(strata) > 1 else pd.Index(clean[strata[0]])
    kept = clean.loc[idx.isin(keys)].copy()
    if kept.empty:
        return pd.DataFrame(), pd.DataFrame(), table, kept
    kept["_cell"] = pd.factorize(pd.MultiIndex.from_frame(kept[strata]))[0]
    total_cells = kept.groupby("_cell").size()
    target = total_cells / total_cells.sum()
    all_games = pd.Index(sorted(kept.game_pk.unique()))
    g = len(all_games)
    factor = g / (g - 1) if g > 1 else np.nan
    influences, estimates, rows = {}, {}, []
    for outcome in outcomes:
        for level in levels:
            s = kept[kept[group].eq(level)].copy()
            sizes = s.groupby("_cell").size()
            means = s.groupby("_cell")[outcome].mean()
            estimate = float((target * means).sum())
            s["_weight"] = s._cell.map(target / sizes)
            influence = (s._weight * (s[outcome] - s._cell.map(means))).groupby(s.game_pk).sum().reindex(all_games, fill_value=0)
            se = float(np.sqrt(factor * np.square(influence).sum()))
            influences[(outcome, level)] = influence
            estimates[(outcome, level)] = estimate
            rows.append(dict(outcome=outcome, group=level, estimate=estimate, se=se,
                ci_low=estimate - 1.96 * se, ci_high=estimate + 1.96 * se, n=len(s), games=s.game_pk.nunique(),
                cells=len(target), effective_weighted_n=float(1 / np.square(s._weight).sum())))
    contrasts = []
    for outcome in outcomes:
        for level in levels[1:]:
            ref = levels[0]
            delta = estimates[(outcome, level)] - estimates[(outcome, ref)]
            influence = influences[(outcome, level)] - influences[(outcome, ref)]
            se = float(np.sqrt(factor * np.square(influence).sum()))
            contrasts.append(dict(outcome=outcome, comparison=f"{level} minus {ref}", estimate=delta, se=se,
                                  ci_low=delta - 1.96 * se, ci_high=delta + 1.96 * se, games=g, cells=len(target)))
    return pd.DataFrame(rows), pd.DataFrame(contrasts), table, kept
