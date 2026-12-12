#!/usr/bin/env python3
"""Exploratory comparisons; reserved games are never used in fits or effects."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "analysis" / ".mplconfig"))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.api as sm
import patsy
from exploration_methods import boundary_distance, sector, standardize, support_table
from inspect_abs import markdown, write_json
from abs_inventory import KEY, CALLED

STATES = [2, 1, 0]
COLORS = ["#247c8a", "#c68b2b", "#87496a"]
SALT = "STC220-ABS-directions-2026-v1"
SWINGS = {"swinging_strike", "swinging_strike_blocked", "foul", "foul_tip", "hit_into_play",
          "foul_bunt", "missed_bunt", "bunt_foul_tip", "swinging_pitchout"}
FASTBALLS = {"FF", "SI", "FC"}
BREAKING = {"SL", "ST", "CU", "KC", "CS", "SV"}
OFFSPEED = {"CH", "FS", "FO", "SC"}


def save(frame, directory, name):
    frame.to_csv(directory / (name + ".csv"), index=False)


def split_games(audit, output):
    meta = audit[audit.exclusion_reason.eq("included")][["game_pk", "game_date"]].drop_duplicates()
    meta["month"] = meta.game_date.str[:7]
    meta["hash"] = meta.game_pk.map(lambda pk: hashlib.sha256(f"{SALT}:{pk}".encode()).hexdigest())
    rows = []
    for _, sub in meta.groupby("month", sort=True):
        sub = sub.sort_values("hash").copy()
        ntrain, nreserve = int(len(sub) * .25), int(len(sub) * .20)
        sub["split"] = ["training"] * ntrain + ["reserved_confirmation"] * nreserve + ["exploration"] * (len(sub) - ntrain - nreserve)
        sub["training_role"] = "not_applicable"
        train_indices = sub.index[:ntrain]
        nfit = int(ntrain * .8)
        sub.loc[train_indices[:nfit], "training_role"] = "fit"
        sub.loc[train_indices[nfit:], "training_role"] = "calibration"
        rows.append(sub)
    split = pd.concat(rows).sort_values("game_pk").reset_index(drop=True)
    path = output / "game_split.csv"
    if path.exists():
        old = pd.read_csv(path)
        pd.testing.assert_frame_equal(old.astype(str), split.astype(str), check_dtype=False)
    else:
        save(split, output, "game_split")
    return split


def load_data(db, base_results, output):
    manifest = json.loads((base_results / "run_manifest.json").read_text())
    st = db.stat()
    if (st.st_size, st.st_mtime_ns) != (manifest["database_size"], manifest["database_mtime_ns"]):
        raise ValueError("Source differs from the validated Phase 1–2 manifest; revalidate before continuing")
    fields = KEY + ["game_date", "inning", "inning_topbot", "batting_team", "fielding_team", "home_challenges_before",
        "away_challenges_before", "batting_challenges_before", "exclusion_reason"]
    audit = pd.read_csv(base_results / "pitch_inventory_audit.csv.gz", usecols=fields)
    split = split_games(audit, output)
    save(split.groupby(["split", "training_role"]).size().rename("games").reset_index(), output, "split_sizes")
    selected = split[split.split.ne("reserved_confirmation")].game_pk.tolist()
    assert set(selected).isdisjoint(set(split[split.split.eq("reserved_confirmation")].game_pk))
    placeholders = ",".join("?" for _ in selected)
    cols = KEY + ["batter", "pitcher", "fielder_2", "description", "pitch_type", "pitch_name", "balls", "strikes",
        "plate_x", "plate_z", "sz_top", "sz_bot", "stand", "p_throws", "release_speed", "outs_when_up", "bat_score", "fld_score"]
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as con:
        con.execute("PRAGMA query_only=ON")
        p = pd.read_sql_query(f"SELECT {','.join(cols)} FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ({placeholders})", con, params=selected)
        a = pd.read_sql_query(f"SELECT * FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ({placeholders})", con, params=selected)
    p = p.merge(audit[audit.exclusion_reason.eq("included")], on=KEY, how="inner", validate="one_to_one")
    p = p.merge(split[["game_pk", "split", "training_role"]], on="game_pk", validate="many_to_one")
    p = p.merge(a[KEY + ["original_call", "final_call", "is_overturned", "challenging_player_type", "challenge_team"]],
                on=KEY, how="left", validate="one_to_one").sort_values(KEY).reset_index(drop=True)
    p["state"] = p.batting_challenges_before.astype(int)
    p["fielding_state"] = p.home_challenges_before.where(p.inning_topbot.eq("Top"), p.away_challenges_before).astype(int)
    p["initial_strike"] = p.original_call.map({"S": 1., "B": 0.}).fillna(p.description.map({"called_strike": 1., "ball": 0., "blocked_ball": 0.}))
    p["final_strike"] = p.final_call.map({"S": 1., "B": 0.}).fillna(p.initial_strike)
    p["challenged"] = p.is_overturned.notna()
    p["ambiguous"] = p.challenged & ~p.description.isin(CALLED)
    save(p.loc[p.ambiguous, KEY + ["description", "original_call", "final_call", "split"]], output, "ambiguous_pitch_records")
    p["swing"] = p.description.isin(SWINGS).astype(float)
    p["swing_eligible"] = (p.description.isin(SWINGS | CALLED) & ~p.ambiguous)
    p.loc[p.pitch_type.eq("PO"), "swing_eligible"] = False
    # HBP and pitchouts are excluded from the swing opportunity denominator.
    p["take_eligible"] = p.description.isin(CALLED) & ~p.ambiguous
    mismatch = pd.read_csv(base_results / "catcher_id_discrepancies.csv")
    p["catcher_discrepancy"] = pd.MultiIndex.from_frame(p[KEY]).isin(pd.MultiIndex.from_frame(mismatch[KEY]))
    p["tracked"] = p[["plate_x", "plate_z", "sz_top", "sz_bot"]].notna().all(axis=1) & p.sz_top.gt(p.sz_bot)
    p.loc[p.tracked, "distance_inches"] = boundary_distance(p.loc[p.tracked, "plate_x"], p.loc[p.tracked, "plate_z"],
                                p.loc[p.tracked, "sz_bot"], p.loc[p.tracked, "sz_top"])
    p.loc[p.tracked, "sector"] = sector(p.loc[p.tracked, "plate_x"], p.loc[p.tracked, "plate_z"], p.loc[p.tracked, "sz_bot"], p.loc[p.tracked, "sz_top"])
    p["z_norm"] = (p.plate_z - p.sz_bot) / (p.sz_top - p.sz_bot)
    p["abs_x"] = p.plate_x.abs()
    p["fastball"] = p.pitch_type.isin(FASTBALLS).astype(float).where(p.pitch_type.notna())
    p["pitch_family"] = np.select([p.pitch_type.isin(FASTBALLS), p.pitch_type.isin(BREAKING), p.pitch_type.isin(OFFSPEED)],
                                    ["Fastball", "Breaking", "Offspeed"], default="Other")
    p["inning_phase"] = ((p.inning - 1) // 3).astype(int)
    p["count"] = p.balls.astype(str) + "-" + p.strikes.astype(str)
    p["d_clip"] = p.distance_inches.clip(-8, 8)
    for side in ["left", "right", "top", "corner"]:
        p["d_" + side] = p.d_clip * p.sector.eq(side).astype(float)
    return p, a, split, st


def location_model(p, output):
    fit = p[p.training_role.eq("fit") & p.take_eligible & p.tracked].copy()
    validation = p[p.training_role.eq("calibration") & p.take_eligible & p.tracked].copy()
    # The spline already contains a linear distance component. Omit the bottom
    # sector's extra slope to avoid a redundant linear combination of columns.
    formula = "bs(d_clip, df=5, degree=3, lower_bound=-8, upper_bound=8) + C(sector) + C(stand) + d_left + d_right + d_top + d_corner"
    x = patsy.dmatrix(formula, fit, return_type="dataframe")
    assert np.linalg.matrix_rank(x.to_numpy()) == x.shape[1], "Location design is rank deficient"
    model = sm.GLM(fit.initial_strike, x, family=sm.families.Binomial()).fit(maxiter=60)
    if not model.converged or not np.isfinite(model.params).all():
        raise ValueError("Location model failed to converge; no region or comparisons should be used")
    pred_rows = p.tracked & p.sector.notna() & p.stand.isin(["L", "R"])
    pred_x = patsy.build_design_matrices([x.design_info], p.loc[pred_rows], return_type="dataframe")[0]
    p.loc[pred_rows, "expected_strike"] = model.predict(np.asarray(pred_x))
    v = p.loc[validation.index].copy()
    v["probability_bin"] = pd.cut(v.expected_strike, np.linspace(0, 1, 11), include_lowest=True).astype(str)
    calibration = v.groupby("probability_bin", observed=True).agg(pitches=("game_pk", "size"),
        games=("game_pk", "nunique"), predicted=("expected_strike", "mean"), observed=("initial_strike", "mean")).reset_index()
    save(calibration, output, "location_model_calibration")
    knots = []
    for info in x.design_info.factor_infos.values():
        for transform in info.state.get("transforms", {}).values():
            if hasattr(transform, "_all_knots"):
                knots = transform._all_knots.tolist()
    assert knots, "Spline knot metadata missing"
    write_json(output / "location_model.json", dict(formula=formula, parameters=len(model.params), converged=bool(model.converged),
        design_columns=x.columns.tolist(), spline_all_knots=knots, distance_clip_inches=[-8, 8], spline_degree=3,
        fit_games=int(fit.game_pk.nunique()), fit_takes=len(fit), calibration_games=int(v.game_pk.nunique()),
        calibration_takes=len(v), calibration_brier=float(np.mean((v.initial_strike - v.expected_strike)**2)),
        coefficients=dict(zip(x.columns, model.params)),
        purpose="Frozen descriptive location expectation / empirical uncertainty region; no challenge-state or player-ID predictors."))
    geom = p[p.split.eq("training") & p.challenged & p.take_eligible & p.tracked].copy()
    validations = []
    for radius in [9 / (2 * np.pi), 1.45, 9.25 / (2 * np.pi)]:
        distance = boundary_distance(geom.plate_x, geom.plate_z, geom.sz_bot, geom.sz_top, radius)
        agrees = (distance <= 0) == geom.final_strike.to_numpy().astype(bool)
        validations.append(dict(radius_inches=radius, challenged_pitches=len(geom), games=geom.game_pk.nunique(),
            agreement=float(agrees.mean()), disagreements=int((~agrees).sum()),
            disagreements_within_half_inch=int(((~agrees) & (np.abs(distance) <= .5)).sum())))
        if radius == 1.45:
            save(geom.loc[~agrees, KEY + ["distance_inches", "original_call", "final_call", "plate_x", "plate_z", "sz_bot", "sz_top"]],
                 output, "geometry_disagreements_training")
    save(pd.DataFrame(validations), output, "geometry_validation_training")
    # Training-only count/inning/handedness baseline for feedback-window outcomes.
    keys = ["inning_phase", "balls", "strikes", "stand", "p_throws"]
    train = p[p.split.eq("training") & p.tracked & ~p.ambiguous].copy()
    baseline = train.groupby(keys).agg(n=("game_pk", "size"), z_norm=("z_norm", "mean"),
                abs_x=("abs_x", "mean"), fastball=("fastball", "mean")).reset_index()
    save(baseline, output, "feedback_training_baselines")
    baseline = baseline[baseline.n.ge(30)].set_index(keys)
    idx = pd.MultiIndex.from_frame(p[keys])
    for field in ["z_norm", "abs_x", "fastball"]:
        p[field + "_residual"] = p[field] - baseline[field].reindex(idx).to_numpy()
    return p


def swing_regions(p):
    eligible = p.split.eq("exploration") & p.swing_eligible & p.tracked & p.expected_strike.notna()
    base = p[eligible].copy()
    base["location_bin"] = np.minimum((base.expected_strike * 5).astype(int), 4)
    regions = {}
    for lo, hi, label in [(.2, .8, "uncertainty_20_80"), (.1, .9, "uncertainty_10_90"), (.3, .7, "uncertainty_30_70")]:
        regions[label] = base[base.expected_strike.between(lo, hi)].copy()
    for width in [.5, 1, 2, 3]:
        regions[f"geometric_{width:g}in"] = base[base.distance_inches.abs().le(width)].copy()
    for radius, label in [(9 / (2 * np.pi), "radius_min"), (9.25 / (2 * np.pi), "radius_max")]:
        d = boundary_distance(base.plate_x, base.plate_z, base.sz_bot, base.sz_top, radius)
        regions[f"geometric_1in_{label}"] = base[np.abs(d) <= 1].copy()
    return regions


def feedback_windows(p, k):
    """Exclude anchor, substitutions/half-inning boundaries, other challenges and overlap."""
    s = p[p.split.eq("exploration")].sort_values(KEY).copy()
    change = s.game_pk.ne(s.game_pk.shift()) | s.pitcher.ne(s.pitcher.shift()) | s.inning.ne(s.inning.shift()) | s.inning_topbot.ne(s.inning_topbot.shift())
    s["stint"] = change.cumsum()
    rows, flow = [], {"all_anchors": 0, "ambiguous_or_catcher_discrepancy": 0, "too_close_to_stint_boundary": 0,
                      "another_challenge_in_window": 0, "missing_window_features": 0, "overlapping_window": 0, "retained": 0}
    for _, stint in s.groupby("stint", sort=False):
        stint = stint.reset_index(drop=True)
        anchors = np.flatnonzero(stint.challenged)
        last_end = -1
        for i in anchors:
            flow["all_anchors"] += 1
            a = stint.iloc[i]
            if a.ambiguous or a.catcher_discrepancy:
                flow["ambiguous_or_catcher_discrepancy"] += 1
                continue
            if i < k or i + k >= len(stint):
                flow["too_close_to_stint_boundary"] += 1
                continue
            if ((anchors >= i - k) & (anchors <= i + k)).sum() > 1:
                flow["another_challenge_in_window"] += 1
                continue
            pre, post = stint.iloc[i-k:i], stint.iloc[i+1:i+k+1]
            features = ["z_norm", "abs_x", "fastball", "z_norm_residual", "abs_x_residual", "fastball_residual"]
            if pd.concat([pre, post])[features].isna().any().any():
                flow["missing_window_features"] += 1
                continue
            if i - k <= last_end:
                flow["overlapping_window"] += 1
                continue
            last_end = i + k
            row = {key: a[key] for key in KEY + ["pitcher", "fielder_2", "inning", "inning_phase", "balls", "strikes", "count", "stand"]}
            row.update(window_k=k, side="Batter" if a.challenging_player_type == "batter" else "Defense",
                       success=int(a.is_overturned), challenger_role=a.challenging_player_type,
                       same_batter_window=bool(pd.concat([pre, post]).batter.eq(a.batter).all()),
                       original_call=a.original_call, final_call=a.final_call)
            for field in features:
                row["pre_" + field] = pre[field].mean()
                row["post_" + field] = post[field].mean()
                row["delta_" + field] = row["post_" + field] - row["pre_" + field]
            for family in ["Fastball", "Breaking", "Offspeed", "Other"]:
                row["pre_" + family] = pre.pitch_family.eq(family).mean()
                row["post_" + family] = post.pitch_family.eq(family).mean()
            rows.append(row)
            flow["retained"] += 1
    return pd.DataFrame(rows), pd.DataFrame([dict(window_k=k, reason=r, anchors=n) for r, n in flow.items()])


def sample_tables(regions, windows, takes, output):
    counts = []
    for label, r in regions.items():
        for state in STATES:
            s = r[r.state.eq(state)]
            counts.append(dict(direction="Swing", definition=label, group=state, observations=len(s), games=s.game_pk.nunique(),
                batters=s.batter.nunique(), pitchers=s.pitcher.nunique(), catchers=s.fielder_2.nunique()))
    for k, w in windows.items():
        for (side, success), s in w.groupby(["side", "success"]):
            counts.append(dict(direction="Feedback", definition=f"{k}_before_{k}_after_{side}", group=int(success),
                observations=len(s), games=s.game_pk.nunique(), pitchers=s.pitcher.nunique(), catchers=s.fielder_2.nunique(),
                batters=np.nan))
    for state in STATES:
        s = takes[takes.state.eq(state)]
        counts.append(dict(direction="Calls", definition="ordinary_takes", group=state, observations=len(s), games=s.game_pk.nunique(),
                          batters=s.batter.nunique(), pitchers=s.pitcher.nunique(), catchers=s.fielder_2.nunique()))
    counts = pd.DataFrame(counts)
    save(counts, output, "comparison_sample_sizes")
    overlap = []
    for direction, definition, f, group, levels, strat, minimum_n, minimum_games in [
        ("Swing", "uncertainty_20_80", regions["uncertainty_20_80"], "state", STATES,
         ["inning", "balls", "strikes", "location_bin"], 5, 3),
        ("Calls", "ordinary_takes", takes, "state", STATES, ["inning", "balls", "strikes", "location_bin"], 5, 3),
    ]:
        t = support_table(f, group, levels, strat, minimum_n, minimum_games)
        save(t.reset_index(), output, f"{direction.lower()}_common_cells")
        matched = f.merge(t[t.retained].reset_index()[strat], on=strat)
        for level in levels:
            sub = matched[matched[group].eq(level)]
            overlap.append(dict(direction=direction, comparison=definition, group=level, common_cells=int(t.retained.sum()),
                available_cells=len(t), retained_observations=len(sub), retained_games=sub.game_pk.nunique(),
                retained_percent=100 * len(sub) / (f[group].eq(level).sum())))
    for side in ["Batter", "Defense"]:
        w = windows[3].loc[windows[3].side.eq(side)]
        strat = ["inning", "balls", "strikes"]
        t = support_table(w, "success", [0, 1], strat, 3, 2)
        save(t.reset_index(), output, f"feedback_{side.lower()}_common_cells")
        matched = w.merge(t[t.retained].reset_index()[strat], on=strat)
        for group in [0, 1]:
            sub = matched[matched.success.eq(group)]
            overlap.append(dict(direction="Feedback", comparison=f"3_before_3_after_{side}", group=group,
                common_cells=int(t.retained.sum()), available_cells=len(t), retained_observations=len(sub),
                retained_games=sub.game_pk.nunique(), retained_percent=100 * len(sub) / w.success.eq(group).sum()))
    overlap = pd.DataFrame(overlap)
    save(overlap, output, "comparison_common_support")
    player_overlap = []
    for direction, f in [("Swing", regions["uncertainty_20_80"]), ("Calls", takes)]:
        for role in ["game_pk", "batter", "pitcher", "fielder_2"]:
            t = pd.crosstab(f[role], f.state).reindex(columns=STATES, fill_value=0)
            player_overlap.append(dict(direction=direction, identifier=role, observed_in_all_states=int(t.gt(0).all(axis=1).sum()),
                at_least_20_in_each_state=int(t.ge(20).all(axis=1).sum()), total_identifiers=len(t)))
    for side in ["Batter", "Defense"]:
        f = windows[3][windows[3].side.eq(side)]
        for role in ["game_pk", "pitcher"]:
            t = pd.crosstab(f[role], f.success).reindex(columns=[0, 1], fill_value=0)
            player_overlap.append(dict(direction=f"Feedback_{side}", identifier=role,
                observed_in_all_states=int(t.gt(0).all(axis=1).sum()), at_least_20_in_each_state=int(t.ge(20).all(axis=1).sum()),
                total_identifiers=len(t)))
    save(pd.DataFrame(player_overlap), output, "identifier_overlap")
    print("SAMPLE SIZES — before effects:", flush=True)
    print(counts[counts.definition.isin(["uncertainty_20_80", "ordinary_takes", "3_before_3_after_Batter", "3_before_3_after_Defense"])].to_string(index=False), flush=True)
    print("COMMON SUPPORT:\n" + overlap.to_string(index=False), flush=True)
    return counts, overlap


def comparisons(regions, windows, takes, output):
    means, contrasts = [], []
    for label, r in regions.items():
        for threshold in ([3, 5, 10] if label == "uncertainty_20_80" else [5]):
            mu, co, _, _ = standardize(r, "state", STATES, ["inning", "balls", "strikes", "location_bin"], ["swing"], threshold, 3)
            for f in [mu, co]:
                f["definition"], f["minimum_cell_n"] = label, threshold
            means.append(mu)
            contrasts.append(co)
    swing_means, swing_contrasts = pd.concat(means, ignore_index=True), pd.concat(contrasts, ignore_index=True)
    save(swing_means, output, "swing_standardized_rates")
    save(swing_contrasts, output, "swing_contrasts")
    raw = regions["uncertainty_20_80"].groupby("state").agg(pitches=("game_pk", "size"), games=("game_pk", "nunique"), swing_rate=("swing", "mean")).reset_index()
    save(raw, output, "swing_raw_rates")
    means, contrasts = [], []
    for k, w in windows.items():
        for side in ["Batter", "Defense"]:
            f = w[w.side.eq(side)].copy()
            outcomes = ["delta_fastball", "delta_z_norm", "delta_abs_x", "delta_fastball_residual", "delta_z_norm_residual", "delta_abs_x_residual"]
            mu, co, _, _ = standardize(f, "success", [0, 1], ["inning", "balls", "strikes"], outcomes, 3, 2)
            for data in [mu, co]:
                data["side"], data["window_k"] = side, k
            means.append(mu)
            contrasts.append(co)
    feedback_means, feedback_contrasts = pd.concat(means, ignore_index=True), pd.concat(contrasts, ignore_index=True)
    save(feedback_means, output, "feedback_standardized_changes")
    save(feedback_contrasts, output, "feedback_success_failure_contrasts")
    # Additional exploratory diagnostic motivated by low same-batter continuity
    # in multi-pitch windows; this is explicitly not a confirmatory analysis.
    write_json(output / "additional_diagnostic_design.json", dict(
        label="Exploratory same-batter continuity diagnostic", window_k=1,
        rule="Keep existing nonoverlapping one-before/one-after windows only if both adjacent pitches face the anchor batter",
        matching="Same exact anchor inning/count support rule; success/failure separate by challenging side",
        motivation="Only a small fraction of three-pitch windows stay within one batter; check that source of composition sensitivity."))
    diagnostic_means, diagnostic_contrasts = [], []
    for side in ["Batter", "Defense"]:
        f = windows[1][windows[1].side.eq(side) & windows[1].same_batter_window].copy()
        mu, co, table, _ = standardize(f, "success", [0, 1], ["inning", "balls", "strikes"],
            ["delta_fastball_residual", "delta_z_norm_residual", "delta_abs_x_residual"], 3, 2)
        for data in [mu, co]:
            data["side"] = side
        diagnostic_means.append(mu)
        diagnostic_contrasts.append(co)
        save(table.reset_index(), output, f"feedback_same_batter_{side.lower()}_support")
    save(pd.concat(diagnostic_means, ignore_index=True), output, "feedback_same_batter_k1_changes")
    save(pd.concat(diagnostic_contrasts, ignore_index=True), output, "feedback_same_batter_k1_contrasts")
    families = []
    for k, w in windows.items():
        for (side, success), f in w.groupby(["side", "success"]):
            for family in ["Fastball", "Breaking", "Offspeed", "Other"]:
                families.append(dict(window_k=k, side=side, success=int(success), family=family, anchors=len(f),
                    pre_share=f["pre_" + family].mean(), post_share=f["post_" + family].mean()))
    save(pd.DataFrame(families), output, "feedback_pitch_family_pre_post")
    means, contrasts = [], []
    for bins in [5, 10]:
        f = takes.copy()
        f["location_bin"] = np.minimum((f.expected_strike * bins).astype(int), bins - 1)
        outcomes = ["initial_strike", "final_strike", "initial_excess", "final_excess", "net_review_change"]
        mu, co, table, kept = standardize(f, "state", STATES, ["inning", "balls", "strikes", "location_bin"], outcomes, 5, 3)
        for data in [mu, co]:
            data["location_bins"] = bins
        means.append(mu)
        contrasts.append(co)
        if bins == 5:
            save(kept.groupby(["state", "fielder_2"]).size().rename("takes").reset_index(), output, "catcher_counts_in_common_support")
    call_means, call_contrasts = pd.concat(means, ignore_index=True), pd.concat(contrasts, ignore_index=True)
    save(call_means, output, "call_standardized_rates")
    save(call_contrasts, output, "call_contrasts")
    raw = takes.groupby("state").agg(takes=("game_pk", "size"), games=("game_pk", "nunique"),
        initial_strike_rate=("initial_strike", "mean"), final_strike_rate=("final_strike", "mean"),
        initial_strikes=("initial_strike", "sum"), strikes_reversed_to_ball=("strike_to_ball", "sum"),
        balls_reversed_to_strike=("ball_to_strike", "sum")).reset_index()
    save(raw, output, "call_raw_rates_and_review_changes")
    return swing_means, swing_contrasts, feedback_means, feedback_contrasts, call_means, call_contrasts


def figures(results, output):
    swing_means, swing_contrasts, feedback_means, feedback_contrasts, call_means, call_contrasts = results
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold"})
    def savefig(fig, name):
        fig.savefig(output / (name + ".png"), dpi=180, bbox_inches="tight")
        fig.savefig(output / (name + ".svg"), bbox_inches="tight")
        plt.close(fig)
    def points(ax, f, positions, scale=100, color="#16324f", label=None, marker="o"):
        ax.errorbar(positions, scale * f.estimate.to_numpy(),
            yerr=scale * np.array([f.estimate-f.ci_low, f.ci_high-f.estimate]), fmt=marker,
            color=color, capsize=3, label=label, markersize=6)

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.7), layout="constrained")
    mu = swing_means[swing_means.definition.eq("uncertainty_20_80") & swing_means.minimum_cell_n.eq(5)].set_index("group").reindex(STATES)
    for i, state in enumerate(STATES):
        points(axes[0], mu.loc[[state]], [i], color=COLORS[i])
    axes[0].set(xticks=range(3), xticklabels=STATES, xlabel="Batting-team challenges remaining", ylabel="Standardized swing probability (%)",
                title="Human-call uncertainty region (20–80%)")
    order = ["uncertainty_30_70", "uncertainty_20_80", "uncertainty_10_90", "geometric_0.5in", "geometric_1in", "geometric_2in", "geometric_3in"]
    labels = ["Uncertainty 30–70%", "Uncertainty 20–80%", "Uncertainty 10–90%", "Boundary ±0.5 in", "Boundary ±1 in", "Boundary ±2 in", "Boundary ±3 in"]
    co = swing_contrasts[swing_contrasts.comparison.eq("0 minus 2") & swing_contrasts.minimum_cell_n.eq(5)].set_index("definition").reindex(order)
    axes[1].errorbar(100 * co.estimate, np.arange(len(co)), xerr=100 * np.array([co.estimate-co.ci_low, co.ci_high-co.estimate]), fmt="o", capsize=3, color=COLORS[2])
    axes[1].axvline(0, color="0.5", lw=1)
    axes[1].set(yticks=range(len(co)), yticklabels=labels, xlabel="Swing difference: 0 minus 2 (percentage points)", title="Sensitivity to the boundary definition")
    axes[1].invert_yaxis()
    fig.suptitle("1 · Hitter swing behavior\nCommon inning/count/location-score cells; conditional game-clustered 95% intervals", fontsize=12)
    savefig(fig, "direction_1_swing_behavior")

    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), layout="constrained")
    for ax, outcome, scale, title, unit in zip(axes,
        ["delta_fastball_residual", "delta_z_norm_residual", "delta_abs_x_residual"], [100, 1, 12],
        ["Fastball selection", "Normalized height", "Absolute horizontal location"], ["Percentage points", "Fraction of zone height", "Inches"]):
        for j, (k, marker) in enumerate([(1, "s"), (3, "o"), (5, "^")]):
            f = feedback_contrasts[feedback_contrasts.outcome.eq(outcome) & feedback_contrasts.window_k.eq(k)].set_index("side").reindex(["Batter", "Defense"])
            points(ax, f, np.arange(2) + (j-1)*.14, scale=scale, color=["#9ca8b4", "#247c8a", "#87496a"][j], label=f"{k} before / {k} after", marker=marker)
        ax.axhline(0, color="0.5", lw=1)
        ax.set(xticks=[0, 1], xticklabels=["Batter challenge", "Defensive challenge"], title=title, ylabel=unit)
        ax.tick_params(axis="x", labelrotation=12)
    axes[0].legend(frameon=False, fontsize=8)
    fig.suptitle("2 · Pitcher behavior after ABS feedback\nSuccess minus failure in pre/post changes; anchor excluded; count/inning/handedness baseline removed", fontsize=12)
    savefig(fig, "direction_2_pitcher_feedback")

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7), layout="constrained")
    x = np.arange(3)
    for outcome, offset, color, label in [("initial_strike", -.07, "#16324f", "Initial human call"),
                                         ("final_strike", .07, "#c68b2b", "Final realized call")]:
        f = call_means[call_means.outcome.eq(outcome) & call_means.location_bins.eq(5)].set_index("group").reindex(STATES)
        points(axes[0], f, x + offset, color=color, label=label)
    axes[0].set(title="Common location / inning / count distribution", ylabel="Standardized strike rate on takes (%)")
    for outcome, offset, color, label in [("initial_excess", -.07, "#16324f", "Initial minus location expectation"),
                                         ("final_excess", .07, "#c68b2b", "Final minus location expectation")]:
        f = call_means[call_means.outcome.eq(outcome) & call_means.location_bins.eq(5)].set_index("group").reindex(STATES)
        points(axes[1], f, x + offset, color=color, label=label)
    axes[1].axhline(0, color="0.5", lw=1)
    axes[1].set(title="Location-adjusted excess strike rate", ylabel="Observed minus expected (percentage points)")
    for ax in axes:
        ax.set(xticks=x, xticklabels=STATES, xlabel="Batting-team challenges remaining")
        ax.legend(frameon=False, fontsize=8)
    fig.suptitle("3 · Initial calls and realized outcomes\nOrdinary takes; frozen training-game location model; conditional game-clustered 95% intervals", fontsize=12)
    savefig(fig, "direction_3_catcher_calls")


def report(p, regions, windows, counts, overlap, results, output):
    swing_means, swing_contrasts, feedback_means, feedback_contrasts, call_means, call_contrasts = results
    cols = ["definition", "group", "observations", "games", "batters", "pitchers", "catchers"]
    samples = counts[counts.definition.isin(["uncertainty_20_80", "ordinary_takes", "3_before_3_after_Batter", "3_before_3_after_Defense"])][cols]
    split_counts = pd.read_csv(output / "split_sizes.csv")
    geom = pd.read_csv(output / "geometry_validation_training.csv")
    lm = json.loads((output / "location_model.json").read_text())
    swin = swing_contrasts[swing_contrasts.definition.eq("uncertainty_20_80") & swing_contrasts.minimum_cell_n.eq(5)].copy()
    swin[["estimate", "ci_low", "ci_high"]] *= 100
    fb = feedback_contrasts[feedback_contrasts.window_k.eq(3) & feedback_contrasts.outcome.isin(
        ["delta_fastball_residual", "delta_z_norm_residual", "delta_abs_x_residual"])].copy()
    fb["unit"] = fb.outcome.map({"delta_fastball_residual": "percentage points", "delta_z_norm_residual": "zone-height fraction", "delta_abs_x_residual": "inches"})
    fb.loc[fb.outcome.eq("delta_fastball_residual"), ["estimate", "ci_low", "ci_high"]] *= 100
    fb.loc[fb.outcome.eq("delta_abs_x_residual"), ["estimate", "ci_low", "ci_high"]] *= 12
    calls = call_contrasts[call_contrasts.location_bins.eq(5) & call_contrasts.outcome.isin(["initial_excess", "final_excess", "net_review_change"])].copy()
    calls[["estimate", "ci_low", "ci_high"]] *= 100
    raw_calls = pd.read_csv(output / "call_raw_rates_and_review_changes.csv")
    ranks = """The call-outcome direction has the clearest measurement and largest take sample, making it the strongest descriptive project. It can separate initial calls from the value of surviving review, but it cannot establish a change in framing technique. Hitter swing behavior is the strongest candidate for a behavioral follow-up: swing decisions are directly observed, and the boundary definition can be frozen before confirmation. Pitcher feedback is feasible as an event-study pilot, but is the least clean comparison because success changes the count and sometimes ends the plate appearance; follow-up windows also select pitchers who remain in the inning. These priorities reflect measurement, overlap, and interpretability, not p-values."""
    text = f"""# Methods and full exploratory results

## Sample sizes and overlap first

All analyses use internally reconciled 2026 regular-season ABS games, delivered pitches, and innings 1–9. The original audit is unchanged. Counts below use **exploration games only**, before common-support restrictions. Feedback observations are challenge **anchors**, each with three pre- and three post-pitches; they are not independent pitches. Feedback group 1 means overturned/successful and 0 means confirmed/unsuccessful. Swing/Calls groups are batting-team pre-pitch inventory.

{markdown(samples)}

Common support requires at least 5 pitches from 3 games **in every state** within exact inning × pre-pitch balls × strikes × training-location-score quintile. Feedback compares success/failure separately for batter and defensive challenges, requiring 3 anchors from 2 games in each group within exact **anchor** inning/count. These thresholds depend on sample support, not outcomes.

{markdown(overlap[["direction", "comparison", "group", "common_cells", "available_cells", "retained_observations", "retained_games", "retained_percent"]])}

The full [sample table](comparison_sample_sizes.csv) includes all sensitivity definitions and window sizes. [Identifier overlap](identifier_overlap.csv) records games, hitters, pitchers, and catchers represented in all relevant states/outcomes; identity overlap alone does not balance player quality. [Common-cell files](comparison_common_support.csv) quantify the loss of support. Every sensitivity estimate uses its own stated support and target population, so shifts can reflect sample composition as well as the definition.

## Game separation and analysis design

{markdown(split_counts)}

Games are assigned once by SHA-256 of a fixed salt and game ID, within calendar month: approximately 25% training, 55% exploration, 20% reserved. Training games are further separated into fitting and calibration games. [game_split.csv](game_split.csv) is frozen and verified on reruns. **After assignment, the pipeline does not query reserved-game outcomes or use them in fits, comparisons, or figures.** Earlier Phase 1–2 descriptions and initial aggregate source sanity checks did use the whole season; this reservation is therefore a prospective separation for the next analysis, not a claim that these games have never informed any prior description. A new-season replication would provide a cleaner independent confirmation.

The plan and thresholds were saved before effects were computed in [analysis_design.json](analysis_design.json). No p-values are calculated and no direction is selected by interval exclusion of zero. Intervals below are descriptive 95% game-clustered intervals, conditional on the frozen training model, training baselines, target cell weights, and selected common support. They do not include uncertainty from choosing questions or definitions and are not confirmatory intervals.

## Boundary and call measurement

The [official ABS geometry](https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf) is a 17-inch rectangle at mid-plate; a ball touching it counts as a strike. We compute a signed Euclidean distance to that rectangle and subtract a **modeled** 1.45-inch ball radius, retaining rounded corners. Radius sensitivities use 9/(2π) and 9.25/(2π) inches from the [regulation circumference range](https://mktg.mlbstatic.com/mlb/official-information/2026-official-baseball-rules.pdf). This is a public-data approximation, not an official ruling for unchallenged pitches. On training-game challenged takes only:

{markdown(geom[["radius_inches", "challenged_pitches", "games", "agreement", "disagreements", "disagreements_within_half_inch"]])}

An initial-call logistic model is trained only on fitting-game ordinary takes, using a five-degree-of-freedom spline of boundary distance, boundary sector, batter side, and sector-specific linear distance slopes ({lm['parameters']} parameters; no challenge state or player IDs). It uses {lm['fit_takes']:,} takes from {lm['fit_games']:,} games and is checked on {lm['calibration_takes']:,} takes from {lm['calibration_games']:,} different games (Brier score {lm['calibration_brier']:.3f}). See [calibration](location_model_calibration.csv), [coefficients](location_model.json), and training geometry disagreements. Pooled model calibration cannot guarantee correct expectations for each catcher, umpire, pitch type, or game.

For challenged takes, `original_call` supplies the initial human call and `final_call` supplies the reviewed call. For ordinary unchallenged takes these agree with the observed description. One source challenge is labeled as a swing; any such exploration/training record is flagged and excluded. HBP and pitchouts are excluded from swing opportunities; automatic calls were already excluded. Catcher-ID discrepancy pitches are excluded from the call comparison and as feedback anchors. A final call on an **unchallenged** pitch remains a human call, not an ABS truth label. This separation follows [MLB's framing/challenge convention](https://baseballsavant.mlb.com/abs-metrics-documentation).

## 1. Hitter swing behavior

The central region is where the **training-game human-call model** predicts a 20–80% chance of a strike on a take. Sensitivities use 10–90% and 30–70%, plus geometric distances within ±0.5, ±1, ±2, and ±3 inches and the radius endpoints. No band was chosen because it produced a larger difference. The empirical region reflects uncertainty for **takes** and is transferred to all swing opportunities by location; it is not an estimate of what a particular swung-at pitch would certainly have been called.

Rates are standardized to the pooled common-cell distribution of inning, count, and location-score quintile. Contrasts against two remaining challenges, in **percentage points**:

{markdown(swin[["comparison", "estimate", "ci_low", "ci_high", "games", "cells"]])}

![Swing behavior](../../figures/exploratory_directions/direction_1_swing_behavior.png)

Assess [all swing sensitivities](swing_contrasts.csv), including minimum cell sizes 3/5/10. Inning/count balance removes an obvious source of composition differences, but not hitter discipline, pitcher ability, pitch type/speed, score/leverage, fatigue, or selection into exhausting inventory. Conditioning on delivered pitch location describes hitter response to the pitches received; location and pitch selection may themselves respond to inventory. It is not a total causal effect of the challenge system.

## 2. Pitcher behavior after ABS feedback

We compare nonoverlapping windows of 1/3/5 pitches before and after a challenge, excluding the challenged pitch itself. Windows cannot cross a half-inning or a pitcher substitution, contain another challenge, or have missing outcome features. This avoids using an unusually borderline challenged pitch as its own baseline and limits immediate contamination from another review. The [window flow](feedback_window_flow.csv) documents selection; [anchor records](feedback_windows.csv.gz) make each window reviewable.

Successful and unsuccessful **batter** challenges are kept separate from **defensive** challenges because they reverse opposite initial calls. Location outcomes are normalized zone height and absolute horizontal distance from plate center. Pitch selection is fastball share (FF/SI/FC), with full fastball/breaking/offspeed/other shares saved separately. Before forming changes, each pitch's outcome is centered on a training-only count × inning-phase × batter-side × pitcher-hand baseline, with at least 30 training pitches per baseline cell. Thus “adjusted” below is a change in these centered outcomes, then standardized over common anchor innings/counts. It is not a learning-effect estimate.

Success minus failure in pre/post change, three-pitch windows:

{markdown(fb[["side", "outcome", "unit", "estimate", "ci_low", "ci_high", "games", "cells"]])}

![Pitcher feedback](../../figures/exploratory_directions/direction_2_pitcher_feedback.png)

Success itself depends strongly on pitch location and who challenges. A reversal changes the next count, may end/extend a plate appearance, and can affect substitutions. Removing count-related baselines is a descriptive conditional comparison, not an estimate of the total feedback effect. Window requirements select continued pitching and mix subsequent batters; compare [same-batter fractions](feedback_window_composition.csv) before deeper work. Excluding the anchor reduces one regression-to-the-mean artifact but does not remove feedback selection. Pitcher-ID overlap and window-width stability determine feasibility, not the smallest interval.

## 3. Initial calls, review, and catcher-related outcomes

Ordinary takes are compared at a common inning/count/location-score distribution. We also subtract the frozen location expectation pitch by pitch to reduce residual location imbalance within score bins. “Excess strike rate” means observed initial/final strike indicator minus that expectation. It is model-assisted, not a direct measure of catcher glove technique. Five score bins are the main description and ten are a coarsening sensitivity.

Contrasts against state 2, in **percentage points**, for location-adjusted excess rates and net review change:

{markdown(calls[["outcome", "comparison", "estimate", "ci_low", "ci_high", "games", "cells"]])}

Raw review counts, provided to distinguish initial calls from what survives review:

{markdown(raw_calls[["state", "takes", "initial_strikes", "strikes_reversed_to_ball", "balls_reversed_to_strike"]])}

![Initial and final calls](../../figures/exploratory_directions/direction_3_catcher_calls.png)

Batting teams with zero inventory cannot reverse an initial strike through their own challenge. The resulting persistence of strikes is partly a **mechanical rule consequence**, not evidence that framing behavior changed. Defensive challenges may still turn balls into strikes; fielding-team inventory also matters and is not randomized or balanced by the main three-state comparison. Initial excess strikes can reflect existing catcher quality, pitcher command/movement, hitter stance, umpire/game composition, and residual model error. There are no glove-motion data or umpire IDs. Catcher overlap is reported, but catcher composition is not controlled by a large fixed-effects model here. Separate stable framing value from altered framing behavior before interpreting any catcher effect.

## Feasibility and recommended follow-up

{ranks}

For the chosen follow-up, freeze one population, one boundary definition, one contrast, count/inning restrictions, player-composition checks, and a game-clustered analysis before unlocking reserved games. Use the reserved set once; do not cycle through directions until something appears significant. Additional necessary work includes source review of geometry/catcher discrepancies, verified position-player pitching flags, per-pitch legal challenge eligibility, and final schedule/feed completeness. Current “availability” is reconstructed inventory, which can remain positive while challenges are temporarily prohibited. Neither the held-back games nor these observational comparisons establish causation by themselves.
"""
    (output / "methods_and_full_results.md").write_text(text)
    short_report(counts, overlap, results, output, lm, split_counts)


def short_report(counts, overlap, results, output, lm, split_counts):
    swing_means, swing_contrasts, feedback_means, feedback_contrasts, call_means, call_contrasts = results
    def swing(label="uncertainty_20_80", comparison="0 minus 2"):
        return swing_contrasts.loc[swing_contrasts.definition.eq(label) & swing_contrasts.minimum_cell_n.eq(5) & swing_contrasts.comparison.eq(comparison)].iloc[0]
    def feedback(side, outcome, k=3):
        return feedback_contrasts.loc[feedback_contrasts.side.eq(side) & feedback_contrasts.outcome.eq(outcome) & feedback_contrasts.window_k.eq(k)].iloc[0]
    def call(outcome, bins=5):
        return call_contrasts.loc[call_contrasts.outcome.eq(outcome) & call_contrasts.comparison.eq("0 minus 2") & call_contrasts.location_bins.eq(bins)].iloc[0]
    def interval(row, scale=100, digits=2):
        return f"{scale*row.estimate:+.{digits}f} (95% interval {scale*row.ci_low:+.{digits}f} to {scale*row.ci_high:+.{digits}f})"
    table = []
    for label, direction, definition, group_order in [
        ("Swing pitches: 2 / 1 / 0", "Swing", "uncertainty_20_80", STATES),
        ("Batter feedback: failed / successful", "Feedback", "3_before_3_after_Batter", [0, 1]),
        ("Defensive feedback: failed / successful", "Feedback", "3_before_3_after_Defense", [0, 1]),
        ("Called takes: 2 / 1 / 0", "Calls", "ordinary_takes", STATES)]:
        a = counts[counts.direction.eq(direction) & counts.definition.eq(definition)].set_index("group").reindex(group_order)
        b = overlap[overlap.direction.eq(direction) & overlap.comparison.eq(definition)].set_index("group").reindex(group_order)
        table.append(dict(comparison=label, available=" / ".join(f"{int(n):,}" for n in a.observations),
            common_support=" / ".join(f"{int(n):,}" for n in b.retained_observations),
            games_available=" / ".join(f"{int(n):,}" for n in a.games)))
    mu = swing_means[swing_means.definition.eq("uncertainty_20_80") & swing_means.minimum_cell_n.eq(5)].set_index("group").reindex(STATES)
    main_swing = swing()
    n_exploration = int(split_counts.loc[split_counts.split.eq("exploration"), "games"].sum())
    n_reserved = int(split_counts.loc[split_counts.split.eq("reserved_confirmation"), "games"].sum())
    planning_halfwidth = 100 * 1.96 * main_swing.se * np.sqrt(n_exploration/n_reserved)
    write_json(output / "planning_precision.json", dict(
        comparison="Primary swing 0 versus 2", exploratory_se_percentage_points=100*main_swing.se,
        reserved_game_count=n_reserved, exploration_game_count=n_exploration,
        projected_95_percent_half_width_pp=planning_halfwidth,
        caveat="Rough square-root-game-count extrapolation from exploration only, conditional on comparable support; no reserved outcomes used. Not a formal power analysis."))
    diag = pd.read_csv(output / "feedback_same_batter_k1_contrasts.csv")
    same_batter_z = diag[diag.side.eq("Batter") & diag.outcome.eq("delta_z_norm_residual")].iloc[0]
    calibration = pd.read_csv(output / "location_model_calibration.csv")
    uncertain = calibration[calibration.predicted.between(.2, .8)]
    max_error_pp = 100 * (uncertain.predicted-uncertain.observed).abs().max()
    ids = pd.read_csv(output / "identifier_overlap.csv")
    catcher_overlap = ids[ids.direction.eq("Calls") & ids.identifier.eq("fielder_2")].iloc[0]
    batter_feedback_overlap = ids[ids.direction.eq("Feedback_Batter") & ids.identifier.eq("pitcher")].iloc[0]
    defense_feedback_overlap = ids[ids.direction.eq("Feedback_Defense") & ids.identifier.eq("pitcher")].iloc[0]
    def retained_cells(direction, comparison):
        return int(overlap.loc[overlap.direction.eq(direction) & overlap.comparison.eq(comparison), "common_cells"].iloc[0])
    geom = pd.read_csv(output / "geometry_validation_training.csv")
    geom = geom.loc[np.isclose(geom.radius_inches, 1.45)].iloc[0]
    raw_calls = pd.read_csv(output / "call_raw_rates_and_review_changes.csv").set_index("state")
    zero_calls = raw_calls.loc[0]
    availability = pd.read_csv(output / "joint_batting_fielding_inventory.csv")
    def fielding_two(state):
        return availability.loc[availability.state.eq(state) & availability.fielding_state.eq(2), "percent_within_batting_state"].iloc[0]
    composition = pd.read_csv(output / "feedback_window_composition.csv")
    same3 = composition.loc[composition.window_k.eq(3), "same_batter_fraction"] * 100
    same1 = composition.loc[composition.window_k.eq(1), "same_batter_fraction"] * 100
    uncertainty_rows = swing_contrasts[swing_contrasts.definition.str.startswith("uncertainty_") &
        swing_contrasts.minimum_cell_n.eq(5) & swing_contrasts.comparison.eq("0 minus 2")]
    sample_table = pd.DataFrame(table).rename(columns={"comparison": "Comparison", "available": "Available observations",
        "common_support": "On common support", "games_available": "Games available"})
    text = f"""# Exploratory comparison of three ABS research directions

## Samples and overlap

Effects use **{n_exploration:,} exploration games**. Counts are delivered regulation pitches in ABS regular-season games. “Swing pitches” are in the training-defined 20–80% human-call uncertainty region. Feedback units are challenge anchors with three pitches before and after, excluding the anchor.

{markdown(sample_table)}

Common support matches exact inning and pre-pitch count. Swing/call comparisons also match location-score quintiles and require ≥5 pitches from ≥3 games in every inventory state. Feedback matches anchor inning/count separately by challenging side, requiring ≥3 events from ≥2 games per outcome. Retained cells: {retained_cells('Swing','uncertainty_20_80')} swing, {retained_cells('Feedback','3_before_3_after_Batter')} batter-feedback, {retained_cells('Feedback','3_before_3_after_Defense')} defensive-feedback, and {retained_cells('Calls','ordinary_takes')} call cells. There are {int(catcher_overlap.observed_in_all_states)} catchers observed in all three call states; {int(catcher_overlap.at_least_20_in_each_state)} have ≥20 takes in each. Feedback includes {int(batter_feedback_overlap.observed_in_all_states)} pitchers with both successful/unsuccessful batter challenges and {int(defense_feedback_overlap.observed_in_all_states)} with both defensive outcomes, before matching. See [complete sample/overlap tables](comparison_sample_sizes.csv) and [common support](comparison_common_support.csv).

## 1. Hitter swing behavior: feasible behavioral follow-up, small uncertain difference

Standardized swing rates at 2/1/0 inventory are **{' / '.join(f'{100*v:.2f}%' for v in mu.estimate)}**. Zero versus two differs by **{interval(main_swing)} percentage points**; one versus two differs by {interval(swing(comparison='1 minus 2'))}.

The zero-versus-two estimate stays negative across the prespecified uncertainty and geometric definitions, but size and precision vary. The ±1-inch estimate is {100*swing('geometric_1in').estimate:+.2f} points; uncertainty thresholds yield {100*uncertainty_rows.estimate.min():+.1f} to {100*uncertainty_rows.estimate.max():+.1f} points. These are different supported populations, not independent replications. The narrowest region must not be selected because its interval happens to exclude zero.

![Swing behavior](../../figures/exploratory_directions/direction_1_swing_behavior.png)

This is directly observed behavior with useful overlap. The main unresolved confounds are hitter/pitcher composition, pitch type/speed, score, and selection into exhausting inventory. It describes response to the locations received, not the total effect of availability. Next, check within-hitter and within-pitcher comparability before freezing a confirmatory specification.

## 2. Pitcher feedback: interesting height pattern, difficult interpretation

For three-pitch windows, raw success-minus-failure fastball changes are **{100*feedback('Batter', 'delta_fastball').estimate:+.2f} points after batter challenges** and **{100*feedback('Defense', 'delta_fastball').estimate:+.2f} after defensive challenges**. After subtracting training-only count/inning-phase/handedness baselines, they shrink to **{interval(feedback('Batter', 'delta_fastball_residual'))}** and **{interval(feedback('Defense', 'delta_fastball_residual'))} points**, respectively.

Normalized-height changes differ by **{interval(feedback('Batter', 'delta_z_norm_residual'), 1, 3)} zone-height fractions** after batter challenges. Defensive challenges show {interval(feedback('Defense', 'delta_z_norm_residual'), 1, 3)}. The batter-height estimates are {' / '.join(f'{feedback("Batter", "delta_z_norm_residual", k).estimate:+.3f}' for k in [1,3,5])} for 1/3/5-pitch windows; those windows also select different events.

![Pitcher feedback](../../figures/exploratory_directions/direction_2_pitcher_feedback.png)

Only about {same3.min():.0f}–{same3.max():.0f}% of three-pitch windows remain within the anchor batter, versus {same1.min():.0f}–{same1.max():.0f}% of one-pitch windows. An additional, explicitly exploratory same-batter one-pitch diagnostic gives a batter-height contrast of {interval(same_batter_z, 1, 3)}. Successful challenges change the count and may end/extend plate appearances; they also reveal different underlying pitch locations. Continued-pitching requirements select which events survive. **This direction warrants a tightly defined pilot, not a claim that pitchers learn from ABS feedback.** Fastball results particularly illustrate count-related confounding.

## 3. Calls and framing value: strongest descriptive decomposition, no evidence of changed technique

Initial and final calls are separated pitch by pitch. The comparison also subtracts a frozen location expectation. At zero versus two inventory, the initial excess-strike difference is **{interval(call('initial_excess'))} points**, and the final excess-strike difference is **{interval(call('final_excess'))}**. With ten rather than five location-score bins, those estimates are {100*call('initial_excess',10).estimate:+.2f} and {100*call('final_excess',10).estimate:+.2f} points. This sensitivity cautions against a strong framing interpretation.

The **net review contribution** differs by **{interval(call('net_review_change'))} points**. In raw zero-inventory takes, {int(zero_calls.strikes_reversed_to_ball):,} of {int(zero_calls.initial_strikes):,} initial strikes were reversed, while {int(zero_calls.balls_reversed_to_strike):,} initial balls became strikes through defensive challenges. This persistence is partly a mechanical consequence of losing batting challenges, and it distinguishes realized value from a catcher changing behavior.

![Initial versus final calls](../../figures/exploratory_directions/direction_3_catcher_calls.png)

There is no glove-motion or umpire-ID evidence, and catcher composition and fielding-team inventory remain confounds. The raw share of takes with two **fielding** challenges is {fielding_two(0):.1f}% when batting inventory is zero, versus {fielding_two(2):.1f}% when batting inventory is two; joint inventories are not balanced. This direction is well suited to describing what survives review and how existing receiving value is realized. The present estimates do not demonstrate improved framing when batting inventory is zero.

## Measurement, uncertainty, and recommendation

The [official zone](https://img.mlbstatic.com/opprops-images/image/upload/opprops/jgdgj1bak2bgiskwpdnm.pdf) is evaluated at mid-plate and accounts for contact by any part of the ball. Our reconstructed boundary uses rounded corners and a modeled 1.45-inch radius, with regulation-radius and ±0.5/1/2/3-inch sensitivities. It agrees with {int(geom.challenged_pitches-geom.disagreements):,}/{int(geom.challenged_pitches):,} training-game challenged rulings; unchallenged classifications remain estimates. The {lm['parameters']}-parameter location model uses {lm['fit_games']:,} fitting games and {lm['calibration_games']:,} separate calibration games. Calibration differences in uncertain probability bins reach about **{max_error_pp:.1f} points**, so location adjustment is approximate. Initial-versus-final treatment follows [MLB's framing convention](https://baseballsavant.mlb.com/abs-metrics-documentation).

Intervals account for clustering within games but condition on the training model, target weights, and selected common cells. They do not adjust for exploratory question selection. No p-values were calculated. Inventory is not verified legal eligibility on every pitch; position-player pitching restrictions and upstream feed/schedule completeness still require source checks.

**Prioritize hitter swings for a behavioral project**, with the call-outcome decomposition as a strong descriptive companion. Keep the pitcher-height pattern as a secondary pilot. This ranking weighs measurement, overlap, adjustment sensitivity, and interpretability. None currently identifies a causal ABS effect.

**{n_reserved:,} games are reserved in [game_split.csv](game_split.csv)** and excluded from all fits/effect calculations. After assignment, the pipeline does not query their outcomes. Earlier full-season summaries and initial aggregate sanity checks already included these games, so this is not a historically untouched holdout. Freeze one question, population, outcome, and adjustment before using it once. A rough exploration-based extrapolation suggests a reserved-set 95% half-width near **{planning_halfwidth:.1f} swing percentage points**, so this set may be too small to pin down a 1–2-point difference; new-season replication may be needed.

[Methods, all effects, and limitations](methods_and_full_results.md) · [Analysis design](analysis_design.json) · [Same-batter diagnostic](additional_diagnostic_design.json)
"""
    (output / "research_directions_report.md").write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "Data" / "MLB.sqlite")
    parser.add_argument("--validated-results", type=Path, default=ROOT / "results")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    db, base, root = args.db.resolve(), args.validated_results.resolve(), args.output_root.resolve()
    output, figdir = root / "results" / "exploratory_directions", root / "figures" / "exploratory_directions"
    output.mkdir(parents=True, exist_ok=True)
    figdir.mkdir(parents=True, exist_ok=True)
    design = dict(salt=SALT, split="Within month: 25% training (80/20 fit/calibration), 55% exploration, 20% reserved; floor counts then remainder exploration",
        primary_swing_region="Training-location-model take-strike probability 0.20 to 0.80 inclusive",
        region_sensitivities=["0.1–0.9", "0.3–0.7", "geometric ±0.5/1/2/3 inches", "regulation-radius endpoints"],
        main_support="Each exact inning/count/location-score-quintile cell: >=5 pitches and >=3 games in every state",
        feedback="3 before/3 after, sensitivities 1 and 5; anchor excluded; same continuous pitcher/half-inning; nonoverlapping windows; no other challenge",
        feedback_support="Exact anchor inning/count; >=3 events and >=2 games in success AND failure, separately by challenging side",
        call_adjustment="Initial and final indicator minus training-only location expectation; direct common-cell standardization; 5 versus 10 score bins",
        uncertainty="95% normal game-clustered influence intervals conditional on fixed support, pooled target, location model and training baselines; no p-values",
        caveat="Reserved games were included in earlier full-season aggregate profiling; not a claim of historically pristine holdout.")
    plan_path = output / "analysis_design.json"
    if plan_path.exists():
        assert json.loads(plan_path.read_text()) == design, "Design changed; use a versioned output rather than overwriting the frozen plan"
    else:
        write_json(plan_path, design)
    print("Assigning games and loading only training/exploration outcomes...", flush=True)
    p, a, split, source_stat = load_data(db, base, output)
    print("Fitting and validating the training-only location model...", flush=True)
    p = location_model(p, output)
    regions = swing_regions(p)
    windows, flows = {}, []
    for k in [1, 3, 5]:
        windows[k], flow = feedback_windows(p, k)
        flows.append(flow)
    save(pd.concat(flows, ignore_index=True), output, "feedback_window_flow")
    pd.concat(windows.values(), ignore_index=True).to_csv(output / "feedback_windows.csv.gz", index=False, compression="gzip")
    save(pd.concat(windows.values(), ignore_index=True).groupby(["window_k", "side", "success"]).agg(
        anchors=("game_pk", "size"), same_batter_fraction=("same_batter_window", "mean")).reset_index(), output, "feedback_window_composition")
    takes = p[p.split.eq("exploration") & p.take_eligible & p.tracked & p.expected_strike.notna() & ~p.catcher_discrepancy].copy()
    takes["initial_excess"] = takes.initial_strike - takes.expected_strike
    takes["final_excess"] = takes.final_strike - takes.expected_strike
    takes["net_review_change"] = takes.final_strike - takes.initial_strike
    takes["strike_to_ball"] = takes.initial_strike.eq(1) & takes.final_strike.eq(0)
    takes["ball_to_strike"] = takes.initial_strike.eq(0) & takes.final_strike.eq(1)
    takes["location_bin"] = np.minimum((takes.expected_strike * 5).astype(int), 4)
    availability = takes.groupby(["state", "fielding_state"]).size().rename("takes").reset_index()
    availability["percent_within_batting_state"] = 100 * availability.takes / availability.groupby("state").takes.transform("sum")
    save(availability, output, "joint_batting_fielding_inventory")
    counts, overlap = sample_tables(regions, windows, takes, output)
    print("Estimating descriptive standardized effects and game-clustered intervals...", flush=True)
    results = comparisons(regions, windows, takes, output)
    figures(results, figdir)
    report(p, regions, windows, counts, overlap, results, output)
    after = db.stat()
    assert (source_stat.st_size, source_stat.st_mtime_ns) == (after.st_size, after.st_mtime_ns)
    write_json(output / "run_manifest.json", dict(database=str(db), source_unchanged=True, source_size=after.st_size,
        source_mtime_ns=after.st_mtime_ns, reserved_outcomes_queried_by_pipeline=False, reserved_outcomes_used_for_effects=False,
        prior_all_game_aggregate_sanity_checks=True, reserved_games=int(split.split.eq("reserved_confirmation").sum()),
        exploration_games=int(split.split.eq("exploration").sum()), training_games=int(split.split.eq("training").sum()),
        python=sys.version, packages=dict(numpy=np.__version__, pandas=pd.__version__, statsmodels=sm.__version__, matplotlib=matplotlib.__version__),
        generated_at_utc=datetime.now(timezone.utc).isoformat(),
        analysis_code_sha256={name: hashlib.sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
            for name in ["compare_research_directions.py", "exploration_methods.py"]},
        command=sys.argv))
    print(f"Saved {output / 'research_directions_report.md'}", flush=True)


if __name__ == "__main__":
    main()
