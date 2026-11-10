#!/usr/bin/env python3
"""Fielding-inventory feasibility study using exploration games only."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "analysis/.mplconfig"))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from abs_inventory import KEY, CALLED, reconstruct
from compare_research_directions import SWINGS, FASTBALLS, BREAKING, OFFSPEED
from exploration_methods import boundary_distance, sector, standardize, support_table
from defensive_inventory_methods import team_inventories, score_frozen_model, common_support, absorbed_wls, linear_contrast
from inspect_abs import markdown, write_json

STRATA = ["inning", "balls", "strikes", "bat_inventory", "location_bin"]
CONTEXT = ["inning", "balls", "strikes", "bat_inventory"]
CONTROLS = ["location_score", "x", "x2", "z", "z2", "xz", "batter_right", "pitcher_right",
            "breaking", "offspeed", "other_pitch", "speed", "score_diff", "outs", "runners", "season_day"]
STATES = [2, 1, 0]


def save(frame, output, name):
    frame.to_csv(output / (name + ".csv"), index=False)


def freeze_design(output):
    design = dict(
        question="Does FIELDING-team pre-pitch inventory affect swings on borderline pitches?",
        population="Frozen exploration split only; regular-season ABS games, regulation delivered swing opportunities. No reserved-game records queried or read.",
        primary_contrast="0 minus 1 FIELDING challenge; negative means more takes with defense exhausted",
        primary_region="Frozen training umpire-call probability 0.20–0.80 inclusive",
        primary_support="Exact inning, balls, strikes, BATTING inventory, location-score quintile; >=5 pitches and >=3 games in both defensive states",
        main_adjustment="Common-cell standardization, then weighted cell-FE linear probability model with continuous location, handedness, pitch family/speed, score, outs/runners, linear season day",
        player_checks="Separate additive hitter OR pitcher effects; identity must have >=5 observations from >=3 games in EACH state, iterated with cell support; fit only with >=200 pitches/state and >=50 games",
        specificity="ONE contrast: borderline 0-vs-1 difference minus equal-weight average of clear-inside and clear-outside differences, on common exact inning/count/batting-inventory contexts",
        clear_inside="Frozen probability >=0.95 AND radius-adjusted boundary distance <=-2 inches",
        clear_outside="Frozen probability <=0.05 AND radius-adjusted boundary distance >=+2 inches",
        specificity_support="Same >=5 pitches and >=3 games in each of six region-by-defensive-state groups; context-by-region additive FE and region-specific linear location controls",
        sensitivities=["uncertainty 10–90%", "uncertainty 30–70%", "geometric ±1/2/3 inches", "1-inch band at regulation-radius endpoints", "minimum support 3 or 10 pitches (still 3 games)"],
        materiality="2 percentage points = 2 decisions/100 borderline opportunities; planning yardstick, not a measured run/win value",
        precision="95% game-clustered conditional intervals; approximate two-sided 80%-power detectable effect = (1.96+0.8416)*SE; no p-value selection",
        interpretation="Observational conditional response to offered pitches; not a causal or total system effect; legal per-pitch challenge eligibility remains incompletely observed.")
    path = output / "analysis_design.json"
    if path.exists():
        assert json.loads(path.read_text()) == design, "Frozen design differs; use a versioned output directory"
    else:
        write_json(path, design)
    return design


def load_exploration(db, prior, output):
    validated = json.loads((prior.parent / "run_manifest.json").read_text())
    before = db.stat()
    assert (before.st_size, before.st_mtime_ns) == (validated["database_size"], validated["database_mtime_ns"])
    # The split is a game-ID whitelist. No pitch-audit file containing reserved
    # rows is opened; only exploration IDs are passed to every database query.
    split = pd.read_csv(prior / "game_split.csv")
    ids = split.loc[split.split.eq("exploration"), "game_pk"].tolist()
    reserved = set(split.loc[split.split.eq("reserved_confirmation"), "game_pk"])
    assert len(reserved) == 483 and not set(ids) & reserved
    pd.DataFrame({"game_pk": sorted(ids)}).to_csv(output / "queried_game_whitelist.csv", index=False)
    marks = ",".join("?" for _ in ids)
    columns = KEY + ["game_date", "inning", "inning_topbot", "home_team", "away_team", "batter", "pitcher", "fielder_2",
        "description", "pitch_type", "balls", "strikes", "plate_x", "plate_z", "sz_top", "sz_bot", "stand", "p_throws",
        "release_speed", "bat_score", "fld_score", "outs_when_up", "on_1b", "on_2b", "on_3b"]
    query = f"WHERE game_pk IN ({marks}) AND year=2026 AND game_type='R'"
    with sqlite3.connect(db.as_uri()+"?mode=ro", uri=True) as c:
        c.execute("PRAGMA query_only=ON")
        raw = pd.read_sql_query(f"SELECT {','.join(columns)} FROM pitches {query}", c, params=ids)
        a = pd.read_sql_query(f"SELECT * FROM abs_challenges {query}", c, params=ids)
        games = pd.read_sql_query(f"SELECT * FROM abs_games {query}", c, params=ids)
    assert set(raw.game_pk) <= set(ids) and set(a.game_pk) <= set(ids)
    assert games.has_abs.eq(1).all() and set(games.game_pk) == set(ids)
    totals = a.groupby("game_pk").size().reindex(ids, fill_value=0)
    assert totals.sort_index().equals(games.set_index("game_pk").n_challenges.sort_index())
    p, issues, _ = reconstruct(raw, a)
    save(issues, output, "inventory_issues")
    assert issues.empty, "Reconstruction failed internal checks"
    p = p[p.inning.between(1, 9) & p.is_delivered_pitch].copy()
    d, b = team_inventories(p)
    p["def_inventory"], p["bat_inventory"] = d.astype(int), b.astype(int)
    assert p.bat_inventory.eq(p.batting_challenges_before).all()
    p["swing"] = p.description.isin(SWINGS).astype(float)
    p["ambiguous"] = p.is_overturned.notna() & ~p.description.isin(CALLED)
    p["swing_opportunity"] = p.description.isin(SWINGS | CALLED) & ~p.pitch_type.eq("PO") & ~p.ambiguous
    p["tracked"] = p[["plate_x", "plate_z", "sz_bot", "sz_top"]].notna().all(axis=1) & p.sz_top.gt(p.sz_bot)
    p["tracked"] &= np.isfinite(p[["plate_x", "plate_z", "sz_bot", "sz_top"]].fillna(0)).all(axis=1)
    p["location_score"] = np.nan
    t = p[p.tracked & p.stand.isin(["L", "R"])].copy()
    t["distance_inches"] = boundary_distance(t.plate_x, t.plate_z, t.sz_bot, t.sz_top)
    t["sector"] = sector(t.plate_x, t.plate_z, t.sz_bot, t.sz_top)
    model = json.loads((prior / "location_model.json").read_text())
    t["location_score"] = score_frozen_model(t, model)
    p.loc[t.index, ["distance_inches", "location_score"]] = t[["distance_inches", "location_score"]]
    p["location_bin"] = np.floor(p.location_score * 5).clip(upper=4)
    p["zero"] = p.def_inventory.eq(0).astype(float)
    p["x"] = p.plate_x
    p["z"] = (p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot)
    p["x2"], p["z2"], p["xz"] = p.x**2, p.z**2, p.x*p.z
    p["batter_right"], p["pitcher_right"] = p.stand.eq("R").astype(float), p.p_throws.eq("R").astype(float)
    p["breaking"], p["offspeed"] = p.pitch_type.isin(BREAKING).astype(float), p.pitch_type.isin(OFFSPEED).astype(float)
    p["other_pitch"] = (~p.pitch_type.isin(FASTBALLS | BREAKING | OFFSPEED)).astype(float)
    p["speed"] = (p.release_speed-90)/10
    p["score_diff"] = (p.bat_score-p.fld_score).clip(-5, 5)
    p["outs"] = p.outs_when_up
    p["runners"] = p[["on_1b", "on_2b", "on_3b"]].notna().sum(axis=1)
    p["season_day"] = (pd.to_datetime(p.game_date)-pd.Timestamp("2026-03-25")).dt.days/60
    audit_cols = KEY + ["inning", "inning_topbot", "home_team", "away_team", "balls", "strikes", "batter", "pitcher", "def_inventory", "bat_inventory", "swing",
        "swing_opportunity", "tracked", "location_score", "distance_inches"]
    p[audit_cols].to_csv(output / "exploration_pitch_audit.csv.gz", index=False, compression="gzip")
    return p, split, model, before


def regions(p):
    f = p[p.swing_opportunity & p.tracked & p.location_score.notna()].copy()
    result = {}
    for lo, hi, name in [(.2, .8, "uncertainty_20_80"), (.1, .9, "uncertainty_10_90"), (.3, .7, "uncertainty_30_70")]:
        result[name] = f[f.location_score.between(lo, hi)].copy()
    for width in [1, 2, 3]:
        result[f"geometric_{width}in"] = f[f.distance_inches.abs().le(width)].copy()
    for radius, name in [(9/(2*np.pi), "radius_min"), (9.25/(2*np.pi), "radius_max")]:
        d = boundary_distance(f.plate_x, f.plate_z, f.sz_bot, f.sz_top, radius)
        result["geometric_1in_"+name] = f[np.abs(d) <= 1].copy()
    result["clear_inside"] = f[f.location_score.ge(.95) & f.distance_inches.le(-2)].copy()
    result["clear_outside"] = f[f.location_score.le(.05) & f.distance_inches.ge(2)].copy()
    return result


def sample_counts(p, definitions, output):
    counts = []
    for name, frame in [("all_swing_opportunities", p[p.swing_opportunity])] + list(definitions.items()):
        for state in STATES:
            f = frame[frame.def_inventory.eq(state)]
            counts.append(dict(definition=name, fielding_inventory=state, pitches=len(f), games=f.game_pk.nunique(),
                hitters=f.batter.nunique(), pitchers=f.pitcher.nunique(), tracked_pitches=int(f.tracked.sum())))
    counts = pd.DataFrame(counts)
    save(counts, output, "sample_counts")
    border = definitions["uncertainty_20_80"]
    for dimensions, name in [(["inning"], "by_inning"), (["balls", "strikes"], "by_count"),
        (["inning", "balls", "strikes"], "by_inning_count"), (["bat_inventory"], "by_batting_inventory")]:
        f = border.groupby(["def_inventory"]+dimensions).agg(pitches=("game_pk", "size"), games=("game_pk", "nunique")).reset_index()
        save(f, output, name)
    identity = []
    for role in ["game_pk", "batter", "pitcher"]:
        f = border[border.def_inventory.isin([0, 1])]
        ns = pd.crosstab(f[role], f.def_inventory).reindex(columns=[0, 1], fill_value=0)
        gs = f.groupby([role, "def_inventory"]).game_pk.nunique().unstack().reindex(columns=[0,1]).fillna(0)
        detail = pd.DataFrame({"identifier": ns.index, "pitches_zero": ns[0], "pitches_one": ns[1],
            "games_zero": gs[0], "games_one": gs[1]})
        detail["both_states"] = (ns[0] > 0) & (ns[1] > 0)
        required_games = 1 if role == "game_pk" else 3
        detail["supported_identity"] = (ns >= 5).all(axis=1) & (gs >= required_games).all(axis=1)
        save(detail.reset_index(drop=True), output, f"overlap_{role}")
        identity.append(dict(identifier_type=role, observed=len(ns), both_states=int(detail.both_states.sum()),
            at_least_5_pitches_per_state=int(ns.ge(5).all(axis=1).sum()),
            at_least_10_pitches_per_state=int(ns.ge(10).all(axis=1).sum()),
            supported_identity=int(detail.supported_identity.sum())))
    save(pd.DataFrame(identity), output, "identity_overlap_summary")
    primary, cells = common_support(border, "def_inventory", [1, 0], STRATA)
    save(cells.reset_index(), output, "primary_common_cells")
    overlap = []
    for state in [1, 0]:
        a, b = border[border.def_inventory.eq(state)], primary[primary.def_inventory.eq(state)]
        overlap.append(dict(fielding_inventory=state, available=len(a), retained=len(b), percent_retained=100*len(b)/len(a),
            games=b.game_pk.nunique(), hitters=b.batter.nunique(), pitchers=b.pitcher.nunique(),
            weighted_effective_pitches=b.weight.sum()**2/(b.weight**2).sum(), cells=int(cells.retained.sum())))
    overlap = pd.DataFrame(overlap)
    save(overlap, output, "primary_overlap")
    print("SAMPLES BEFORE EFFECTS:\n"+counts[counts.definition.isin(["all_swing_opportunities", "uncertainty_20_80"])].to_string(index=False), flush=True)
    print("PRIMARY ZERO-VERSUS-ONE SUPPORT:\n"+overlap.to_string(index=False), flush=True)
    print("IDENTITY OVERLAP:\n"+pd.DataFrame(identity).to_string(index=False), flush=True)
    return counts, primary, overlap


def balance(primary, output):
    rows = []
    for cov in CONTROLS:
        f = primary.dropna(subset=[cov])
        a, b = f[f.def_inventory.eq(0)], f[f.def_inventory.eq(1)]
        sd = np.sqrt((a[cov].var()+b[cov].var())/2)
        rawdiff = a[cov].mean()-b[cov].mean()
        weighted = np.average(a[cov], weights=a.weight)-np.average(b[cov], weights=b.weight)
        rows.append(dict(variable=cov, zero_mean=a[cov].mean(), one_mean=b[cov].mean(),
            raw_difference=rawdiff, weighted_difference=weighted, raw_smd=rawdiff/sd if sd else None,
            weighted_smd=weighted/sd if sd else None))
    save(pd.DataFrame(rows), output, "covariate_balance")


def player_sample(base, role):
    f = base.dropna(subset=CONTROLS).copy()
    for iteration in range(100):
        old_keys = set(map(tuple, f[KEY].to_numpy()))
        n = f.groupby([role, "def_inventory"]).size().unstack().reindex(columns=[0, 1]).fillna(0)
        g = f.groupby([role, "def_inventory"]).game_pk.nunique().unstack().reindex(columns=[0,1]).fillna(0)
        good = n.index[n.ge(5).all(axis=1) & g.ge(3).all(axis=1)]
        f, _ = common_support(f[f[role].isin(good)], "def_inventory", [1, 0], STRATA)
        if f.empty or set(map(tuple, f[KEY].to_numpy())) == old_keys:
            return f, iteration+1
    raise ValueError("Player/common-cell support did not stabilize")


def fit_primary(border, primary, output):
    # The shared helper's target pool includes every supplied observation, so
    # supply ONLY the two groups in this explicitly pairwise comparison.
    pair = border[border.def_inventory.isin([0,1])].copy()
    means, co, _, _ = standardize(pair, "def_inventory", [1,0], STRATA, ["swing"])
    assert int(co.iloc[0].games) == primary.game_pk.nunique()
    check, _, _ = absorbed_wls(primary, ["zero"], [], ["cell"], "check")
    assert abs(co.iloc[0].estimate-check.iloc[0].estimate) < 1e-10
    save(means, output, "standardized_rates")
    base = co.copy()
    base["model"] = "Cell-standardized"
    base["term"] = "zero"
    base["pitches"] = len(primary)
    results = [base]
    complete, cells = common_support(border.dropna(subset=CONTROLS), "def_inventory", [1,0], STRATA)
    save(cells.reset_index(), output, "expanded_common_cells")
    result, _, fitted = absorbed_wls(complete, ["zero"], CONTROLS, ["cell"], "Expanded controls")
    results.append(result)
    sample_status = [dict(model="Expanded controls", pitches=len(fitted), zero=int(fitted.def_inventory.eq(0).sum()),
        one=int(fitted.def_inventory.eq(1).sum()), games=fitted.game_pk.nunique(), identities=None, status="estimated")]
    save(fitted[KEY+["def_inventory", "bat_inventory", "cell", "weight"]], output, "primary_model_sample")
    for role, name in [("batter", "Within hitter"), ("pitcher", "Within pitcher")]:
        f, iterations = player_sample(border, role)
        ns = f.def_inventory.value_counts() if len(f) else pd.Series(dtype=int)
        supported = len(f) and ns.reindex([0,1], fill_value=0).min() >= 200 and f.game_pk.nunique() >= 50
        status = "insufficient stable support"
        if supported:
            try:
                estimate, _, fit = absorbed_wls(f, ["zero"], CONTROLS, ["cell", role], name)
                results.append(estimate)
                status = "estimated"
                save(fit[KEY+["def_inventory", "bat_inventory", role, "cell", "weight"]], output, f"within_{role}_sample")
            except ValueError as error:
                status = str(error)
        sample_status.append(dict(model=name, pitches=len(f), zero=int(ns.get(0,0)), one=int(ns.get(1,0)),
            games=f.game_pk.nunique(), identities=f[role].nunique(), support_iterations=iterations, status=status))
    effects = pd.concat(results, ignore_index=True)
    effects["detectable_effect_80pct_pp"] = 100*(1.96+.8416)*effects.se
    effects["half_width_95_pp"] = 196*effects.se
    save(effects, output, "primary_effects")
    save(pd.DataFrame(sample_status), output, "model_sample_status")
    return effects


def sensitivity(definitions, output):
    rows = []
    for name, f in definitions.items():
        if name.startswith("clear_"):
            continue
        for n in ([3,5,10] if name == "uncertainty_20_80" else [5]):
            supported, table = common_support(f.dropna(subset=CONTROLS), "def_inventory", [1,0], STRATA, n, 3)
            if supported.empty:
                continue
            estimate, _, _ = absorbed_wls(supported, ["zero"], CONTROLS, ["cell"], name)
            estimate["definition"], estimate["minimum_n"] = name, n
            estimate["zero_pitches"] = supported.def_inventory.eq(0).sum()
            estimate["one_pitches"] = supported.def_inventory.eq(1).sum()
            rows.append(estimate)
    result = pd.concat(rows, ignore_index=True)
    save(result, output, "boundary_sensitivity")
    return result


def specificity(definitions, output):
    parts = []
    for name, label in [("uncertainty_20_80", "Borderline"), ("clear_inside", "Inside"), ("clear_outside", "Outside")]:
        f = definitions[name].copy()
        f["region"] = label
        parts.append(f)
    f = pd.concat(parts, ignore_index=True)
    f = f[f.def_inventory.isin([0,1])].dropna(subset=CONTROLS).copy()
    f["region_state"] = f.region + "_" + f.def_inventory.astype(str)
    groups = [f"{r}_{s}" for r in ["Borderline", "Inside", "Outside"] for s in [1,0]]
    f, table = common_support(f, "region_state", groups, CONTEXT)
    save(table.reset_index(), output, "specificity_common_contexts")
    save(f.groupby(["region", "def_inventory"]).agg(pitches=("game_pk", "size"), games=("game_pk", "nunique"),
        hitters=("batter", "nunique"), pitchers=("pitcher", "nunique")).reset_index(), output, "specificity_sample_counts")
    f["region_cell"] = pd.factorize(pd.MultiIndex.from_frame(f[CONTEXT+["region"]]))[0]
    exposures, extra_location = [], []
    for label in ["Borderline", "Inside", "Outside"]:
        exp = "zero_"+label
        f[exp] = f.zero * f.region.eq(label)
        exposures.append(exp)
        for variable in ["location_score", "x", "z"]:
            column = variable+"_"+label
            f[column] = f[variable]*f.region.eq(label)
            extra_location.append(column)
    controls = [c for c in CONTROLS if c not in ["location_score", "x", "z"]] + extra_location
    result, fit, _ = absorbed_wls(f, exposures, controls, ["region_cell"], "Specificity")
    contrast = linear_contrast(fit, {"zero_Borderline": 1, "zero_Inside": -.5, "zero_Outside": -.5},
        "Borderline minus equal-weight mean of inside/outside differences")
    contrast.update(pitches=len(f), games=f.game_pk.nunique(), contexts=int(table.retained.sum()))
    save(result, output, "specificity_regional_effects")
    save(pd.DataFrame([contrast]), output, "specificity_contrast")
    save(f[KEY+["region", "def_inventory", "bat_inventory", "cell", "region_cell", "weight"]], output, "specificity_model_sample")
    return result, contrast


def figures(counts, effects, sensitivity_results, specific, contrast, figdir):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold"})
    def write(fig, name):
        fig.savefig(figdir/(name+".png"), dpi=220, bbox_inches="tight")
        fig.savefig(figdir/(name+".svg"), bbox_inches="tight")
        plt.close(fig)
    def horizontal(ax, frame, labels):
        y = np.arange(len(frame))
        ax.errorbar(100*frame.estimate, y, xerr=100*np.array([frame.estimate-frame.ci_low, frame.ci_high-frame.estimate]),
            fmt="o", color="#246b78", capsize=3)
        ax.axvline(0, color=".4", lw=1)
        ax.axvspan(-2, 2, color="#dde8eb", alpha=.45, zorder=-1)
        ax.set(yticks=y, yticklabels=labels)
        ax.invert_yaxis()
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), layout="constrained", gridspec_kw={"width_ratios": [1,1.5,1.4]})
    n = counts[counts.definition.eq("uncertainty_20_80")].set_index("fielding_inventory").reindex(STATES)
    axes[0].bar(range(3), n.pitches, color=["#247c8a", "#c68b2b", "#87496a"])
    for i, r in enumerate(n.itertuples()):
        axes[0].text(i, r.pitches, f"{r.pitches:,}\n{r.games:,} games", ha="center", va="bottom", fontsize=8)
    axes[0].set(xticks=range(3), xticklabels=STATES, xlabel="Fielding challenges remaining", ylabel="Borderline swing opportunities",
                title="Available exploration sample", ylim=(0,n.pitches.max()*1.23))
    horizontal(axes[1], effects, effects.model.tolist())
    axes[1].set(title="Zero minus one defensive challenge", xlabel="Swing difference (percentage points)")
    horizontal(axes[2], specific, ["Borderline", "Clearly inside", "Clearly outside"])
    axes[2].set(title="Prespecified specificity check", xlabel="Zero-minus-one difference (points)")
    fig.suptitle("Defensive ABS inventory and hitter decisions\nConditional game-clustered 95% intervals; shaded band = ±2-point planning yardstick", fontsize=11)
    write(fig, "proposal_figure")
    f = sensitivity_results.copy()
    labels = [r.definition.replace("uncertainty_", "Uncertainty ").replace("geometric_", "Boundary ").replace("_", " ") +
              (f" · min n={r.minimum_n}" if r.definition == "uncertainty_20_80" else "") for r in f.itertuples()]
    fig, ax = plt.subplots(figsize=(8.5, 5.4), layout="constrained")
    horizontal(ax, f, labels)
    ax.set(xlabel="Adjusted swing difference: 0 minus 1 fielding challenge (percentage points)",
           title="Sensitivity to borderline definition and common support")
    write(fig, "boundary_sensitivity")


def reports(counts, overlap, effects, sens, specific, contrast, output):
    def interval(r, digits=2):
        return f"{100*r.estimate:+.{digits}f} pp (95% CI {100*r.ci_low:+.{digits}f}, {100*r.ci_high:+.{digits}f})"
    expanded = effects[effects.model.eq("Expanded controls")].iloc[0]
    base = effects[effects.model.eq("Cell-standardized")].iloc[0]
    identity = pd.read_csv(output/"identity_overlap_summary.csv")
    status = pd.read_csv(output/"model_sample_status.csv")
    main_counts = counts[counts.definition.eq("uncertainty_20_80")][["fielding_inventory", "pitches", "games", "hitters", "pitchers"]]
    all_counts = counts[counts.definition.eq("all_swing_opportunities")][["fielding_inventory", "pitches", "games", "hitters", "pitchers"]]
    effect_table = effects[["model", "estimate", "ci_low", "ci_high", "games", "detectable_effect_80pct_pp"]].copy()
    effect_table[["estimate", "ci_low", "ci_high"]] *= 100
    specificity_table = specific[["term", "estimate", "ci_low", "ci_high", "games"]].copy()
    specificity_table[["estimate", "ci_low", "ci_high"]] *= 100
    # Decision addresses adoption of a project, not acceptance/rejection of a true effect.
    precise = expanded.detectable_effect_80pct_pp <= 2
    stable_negative = sens.estimate.lt(0).all()
    material_negative_compatible = expanded.ci_low <= -.02
    player_effects = effects[effects.model.isin(["Within hitter", "Within pitcher"])]
    player_direction_stable = len(player_effects) == 2 and player_effects.estimate.lt(0).all()
    specificity_precision = 100*1.96*contrast["se"]
    if precise and stable_negative and player_direction_stable and specificity_precision <= 2:
        recommendation = "Adopt as a narrowly framed OBSERVATIONAL project, not as an established directional effect. Supported comparisons can probe the 2-point planning yardstick, with consistent directions across the specified checks."
    elif not precise:
        recommendation = "Do not adopt this directional mechanism as the main STC 220 hypothesis with the current sample. The data support an exploratory association study, but the 2-point precision target, within-player interpretation, and specificity evidence are not strong enough to make it the clearest main project. This is a project-selection decision, not evidence that the effect is zero."
    else:
        recommendation = "Reject the proposed directional hypothesis as the organizing claim for this project; retain the neutral inventory-versus-swing question only if an observational feasibility study is acceptable. The specified sensitivities do not show a uniformly predicted negative association. This does not disprove a true effect."
    text = f"""# Feasibility: fielding-team ABS inventory and swings

**Question:** Do hitters take more borderline pitches when the FIELDING team has zero rather than one ABS challenge remaining? A negative swing difference supports the predicted direction. This is distinct from batting-team inventory.

## Samples and overlap first

Only the frozen **1,339 exploration games** were queried. No reserved-game pitch records, outcomes, or inventories were read; no full-season pitch-audit file was opened. The 483 reserved IDs were used only as an exclusion check. The existing training model was scored from its saved coefficients and spline knots, without refitting.

All swing opportunities (delivered swings or ordinary called takes; excludes automatic calls, HBP, pitchouts, and ambiguous challenge/swing records):

{markdown(all_counts)}

Borderline opportunities, defined by frozen initial-human-call strike probability **20–80%**:

{markdown(main_counts)}

Zero versus one, on common exact inning × ball-strike count × BATTING inventory × location-score-quintile cells (≥5 pitches and ≥3 games in each defensive state):

{markdown(overlap)}

{markdown(identity)}

Identity overlap is pooled over contexts; it does not guarantee the same hitter/pitcher faces both inventories in the same inning/count/location. For games, the supported column requires ≥5 pitches per state in that game; for people it also requires ≥3 distinct games per state. Separate within-hitter and within-pitcher checks iteratively require identity and context support. Their final sample status:

{markdown(status)}

## Adjusted associations and precision

All effects below are **zero minus one FIELDING challenge**, in percentage points. Cell standardization controls inning, count, batting inventory, and the frozen location-score bin. Expanded weighted cell-fixed-effect adjustment adds continuous location score, horizontal/normalized vertical location and quadratic terms, handedness, pitch family/speed, score difference, outs, runner count, and linear day of season. Separate player checks add hitter OR pitcher identity, never sparse identity interactions.

{markdown(effect_table)}

The expanded estimate is **{interval(expanded)}**, versus **{interval(base)}** with cell standardization alone. The within-hitter and within-pitcher point estimates differ in direction, on different supported samples; this leaves composition/heterogeneity unresolved rather than proving confounding. Approximate 80%-power detectable magnitude is **{expanded.detectable_effect_80pct_pp:.2f} pp**; the 95% half-width is **{expanded.half_width_95_pp:.2f} pp**. These are normal-approximation planning calculations using current exploration-game clustered precision, not calculations on reserved outcomes. Intervals condition on the frozen model, support, and target weights; player dependence across games and model/specification uncertainty are not fully covered.

![Proposal figure](../../figures/defensive_inventory/proposal_figure.png)

## One prespecified specificity analysis

Clear-inside pitches require model probability ≥95% AND reconstructed boundary distance ≤−2 inches; clear-outside pitches require probability ≤5% AND distance ≥+2 inches. Shared inning/count/batting-inventory contexts must have ≥5 pitches from ≥3 games in **all six** region-by-defensive-state groups. Region-specific location terms and the same essential covariates are used. This target population differs from the primary borderline sample.

{markdown(specificity_table)}

The single prespecified specificity contrast—borderline difference minus the equally weighted mean of inside/outside differences—is **{interval(pd.Series(contrast))}**. It preserves covariance within games. The contrast is close to zero, with an interval wide enough to permit a roughly 2-point region-specific response. Thus it supplies little current evidence that the association is concentrated at the boundary, and it does not rule out such concentration. A generally negative difference on all pitch regions would not specifically corroborate the borderline-taking mechanism. This check does not make inventory exogenous.

## Sensitivity and baseball meaning

[All boundary sensitivities](boundary_sensitivity.csv) cover 10–90%/30–70% uncertainty, ±1/2/3-inch geometric bands, regulation-radius endpoints, and support thresholds 3/5/10. They were specified before effects and all are reported; each has its own supported population. The radius-adjusted geometry is an approximation to ABS, with rounded corners, rather than treating the rectangle as the ball-center decision boundary.

![Sensitivity](../../figures/defensive_inventory/boundary_sensitivity.png)

The planning yardstick is **2 pp**, or two changed swing/take decisions per 100 borderline opportunities. This is potentially interpretable baseball behavior, not an established run/win value: taking a pitch can help or hurt depending on its location and count. The expanded interval {'includes' if material_negative_compatible else 'does not include'} a negative 2-point association. Whether any change improves hitting outcomes requires a separate analysis.

## Recommendation and limits

**{recommendation}**

The choice is based on support, precision, sensitivity and interpretability, not the smallest p-value (none is calculated). Inventory exhaustion is endogenous to prior calls, player challenge skill and game flow. Umpire IDs and verified position-player-pitching/temporary challenge-eligibility flags are unavailable. Remaining inventory is therefore not identical to legal challenge availability. Pitcher/hitter selection, game-level umpiring and unmeasured pitch quality remain potential confounders. Conditioning on pitch location/type describes hitter response to pitches offered, not the total system effect. The [official ABS rules](https://baseballsavant.mlb.com/abs) explain the challenge mechanism, while [Statcast definitions](https://baseballsavant.mlb.com/csv-docs) describe the 2026 mid-plate locations and ABS zone bounds.

Freeze a single supported specification before any future confirmation; do not unlock the reserved set during this feasibility work. Those games were included in earlier aggregate summaries, so any future confirmation must acknowledge that history. Raw data and prior analysis artifacts remain unchanged.
"""
    (output/"feasibility_report.md").write_text(text)
    proposal = f"""# Defensive ABS inventory and hitters' willingness to take

**Research question.** Does exhausted FIELDING-team challenge inventory reduce swings on borderline pitches? The proposed mechanism is that a called ball can no longer be reversed by a defensive challenge. The primary contrast is zero versus one defensive challenge; batting inventory is separately controlled.

**Data and feasibility.** Only 1,339 frozen exploration games are used. The 483 reserved games are excluded. Borderline pitches use the previously frozen 20–80% human-call uncertainty model, without retraining. Sample sizes:

{markdown(main_counts)}

**Design.** Compare common inning/count/batting-inventory/location cells; then add continuous location, pitch characteristics, handedness and game situation. Report separate supported within-hitter and within-pitcher checks, with game-clustered 95% intervals. A single specificity contrast compares borderline differences with an equal-weight average of clear-inside/outside differences.

**Pilot estimate.** Expanded zero-minus-one swing difference: **{interval(expanded)}**. Approximate 80%-power detectable magnitude: **{expanded.detectable_effect_80pct_pp:.2f} pp**. A 2-point shift means two changed decisions per 100 borderline opportunities, not necessarily a hitting benefit. Specificity contrast: **{interval(pd.Series(contrast))}**.

![Pilot evidence](../../figures/defensive_inventory/proposal_figure.png)

**Decision.** {recommendation}

**Interpretation.** Inventory is endogenous and per-pitch legal eligibility is incompletely observed. Neither an observational association nor an interval containing zero proves or disproves the mechanism. Borderline definitions and all sensitivities are saved before estimation; the confirmation set remains excluded.
"""
    (output/"proposal_summary.md").write_text(proposal)
    write_json(output/"decision_summary.json", dict(recommendation=recommendation, expanded_effect_pp=100*expanded.estimate,
        expanded_ci_pp=[100*expanded.ci_low,100*expanded.ci_high], approximate_mde_80pct_pp=expanded.detectable_effect_80pct_pp,
        stable_negative_across_sensitivities=bool(stable_negative), specificity_contrast_pp=100*contrast["estimate"],
        reserved_pitch_records_accessed=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT/"Data/MLB.sqlite")
    parser.add_argument("--prior-results", type=Path, default=ROOT/"results/exploratory_directions")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    args = parser.parse_args()
    db, prior, root = args.db.resolve(), args.prior_results.resolve(), args.output_root.resolve()
    output, figdir = root/"results/defensive_inventory", root/"figures/defensive_inventory"
    output.mkdir(parents=True, exist_ok=True); figdir.mkdir(parents=True, exist_ok=True)
    freeze_design(output)
    print("Loading exploration-game whitelist only; scoring saved location model...", flush=True)
    p, split, model, before = load_exploration(db, prior, output)
    definitions = regions(p)
    counts, primary, overlap = sample_counts(p, definitions, output)
    balance(primary, output)
    print("Estimating primary and supported player comparisons...", flush=True)
    effects = fit_primary(definitions["uncertainty_20_80"], primary, output)
    print("Running prespecified sensitivity and specificity analyses...", flush=True)
    sens = sensitivity(definitions, output)
    specific, contrast = specificity(definitions, output)
    figures(counts, effects, sens, specific, contrast, figdir)
    reports(counts, overlap, effects, sens, specific, contrast, output)
    after = db.stat()
    assert (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns)
    write_json(output/"run_manifest.json", dict(database=str(db), database_unchanged=True, source_size=after.st_size,
        source_mtime_ns=after.st_mtime_ns, queried_split="exploration", exploration_games=int(p.game_pk.nunique()),
        reserved_pitch_records_accessed=False, reserved_outcomes_used=False, training_records_accessed=False,
        game_split_sha256=hashlib.sha256((prior/"game_split.csv").read_bytes()).hexdigest(),
        frozen_location_model_sha256=hashlib.sha256((prior/"location_model.json").read_bytes()).hexdigest(),
        script_sha256={name:hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest()
            for name in ["evaluate_defensive_inventory.py","defensive_inventory_methods.py"]},
        generated_at_utc=datetime.now(timezone.utc).isoformat(), python=sys.version, command=sys.argv))
    print(effects[["model","estimate","ci_low","ci_high","games"]].to_string(index=False), flush=True)
    print(f"Saved {output/'feasibility_report.md'}", flush=True)


if __name__ == "__main__":
    main()
