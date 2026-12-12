#!/usr/bin/env python3
"""Read-only MLB ABS Phase 1–2 audit, counts, and descriptive figures.

Run from any directory. See analysis/README.md for definitions and limitations.
"""
from pathlib import Path
import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "analysis" / ".mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
from abs_inventory import KEY, AUTOMATIC, reconstruct

STATES = [2, 1, 0]
COLORS = ["#247c8a", "#c68b2b", "#87496a"]
SOURCES = {
    "ABS rules and zone": "https://baseballsavant.mlb.com/abs",
    "Statcast field definitions": "https://baseballsavant.mlb.com/csv-docs",
    "Extra-inning replenishment": "https://www.mlb.com/news/abs-challenge-system-mlb-2026",
    "Framing versus challenges": "https://baseballsavant.mlb.com/abs-metrics-documentation",
}


def qi(name):
    return '"' + name.replace('"', '""') + '"'


def markdown(frame):
    def value(x):
        if pd.isna(x):
            return "—"
        if isinstance(x, (int, np.integer)):
            return f"{x:,}"
        if isinstance(x, (float, np.floating)):
            return f"{x:,.2f}"
        return str(x).replace("|", "\\|")
    return "\n".join(["| " + " | ".join(map(str, frame.columns)) + " |",
                      "| " + " | ".join(["---"] * len(frame.columns)) + " |"] +
                     ["| " + " | ".join(map(value, row)) + " |"
                      for row in frame.itertuples(index=False, name=None)])


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, default=lambda x: x.item() if hasattr(x, "item") else str(x)) + "\n")


def schema_audit(con, results, year):
    objects = con.execute("SELECT type,name,sql FROM sqlite_master WHERE type IN ('table','view') "
                          "AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall()
    schema, nulls = [], []
    for kind, name, sql in objects:
        columns = [dict(zip(["cid", "name", "type", "notnull", "default", "pk"], row))
                   for row in con.execute(f"PRAGMA table_info({qi(name)})")]
        n = con.execute(f"SELECT count(*) FROM {qi(name)}").fetchone()[0]
        schema.append(dict(type=kind, name=name, rows=n, columns=columns, sql=sql))
        where, params = (" WHERE year=?", [year]) if name == "pitches" else ("", [])
        expressions = [f"sum({qi(c['name'])} IS NULL)" for c in columns]
        row = con.execute(f"SELECT count(*), {','.join(expressions)} FROM {qi(name)}{where}", params).fetchone()
        for col, missing in zip(columns, row[1:]):
            nulls.append(dict(table=name, column=col["name"], scope=f"year={year}" if where else "all rows",
                              rows=row[0], nulls=missing or 0,
                              null_percent=100 * (missing or 0) / row[0] if row[0] else None))
    write_json(results / "schema.json", schema)
    (results / "schema.sql").write_text("\n\n".join(s["sql"] + ";" for s in schema if s["sql"]) + "\n")
    sections = ["# Database structure", "Every user table/view and every column, inspected with sqlite_master and PRAGMA table_info."]
    for item in schema:
        sections += [f"## `{item['name']}` — {item['rows']:,} rows",
                     markdown(pd.DataFrame(item["columns"])[["name", "type", "notnull", "pk"]])]
    (results / "schema.md").write_text("\n\n".join(sections) + "\n")
    pd.DataFrame(nulls).to_csv(results / "column_missingness.csv", index=False)
    return schema


def make_figures(p, samples, figures):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titleweight": "bold", "figure.facecolor": "white"})
    def save(fig, name):
        fig.savefig(figures / (name + ".png"), dpi=180, bbox_inches="tight")
        fig.savefig(figures / (name + ".svg"), bbox_inches="tight")
        plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4.6), layout="constrained")
    x = np.arange(3)
    ax.bar(x, samples.total_pitches, color=COLORS, label="All delivered pitches")
    ax.bar(x, samples.called_pitches, color="#16324f", label="Ordinary called pitches")
    for i, row in enumerate(samples.itertuples()):
        ax.text(i, row.total_pitches, f"{row.total_pitches:,}\n{row.unique_games:,} games", ha="center", va="bottom", fontsize=10)
    ax.set(xticks=x, xticklabels=STATES, xlabel="Batting-team challenges remaining before pitch", ylabel="Pitches",
           title="Challenge-state sample availability", ylim=(0, samples.total_pitches.max() * 1.23))
    ax.legend(frameon=False, loc="upper right")
    save(fig, "sample_availability")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout="constrained")
    for state, color in zip(STATES, COLORS):
        sub = p[p.batting_challenges_before.eq(state)]
        vals = sub.inning.value_counts().reindex(range(1, 10), fill_value=0)
        axes[0].plot(vals.index, 100 * vals / len(sub), marker="o", color=color, label=f"{state} remaining")
    axes[0].set(title="Innings within each state", xlabel="Inning", ylabel="Percent of state's pitches", xticks=range(1, 10))
    axes[0].legend(frameon=False)
    table = p.groupby(["batting_challenges_before", "balls", "strikes"]).size().unstack(0).reindex(columns=STATES).fillna(0)
    pct = 100 * table / p.batting_challenges_before.value_counts().reindex(STATES)
    im = axes[1].imshow(pct.T.to_numpy(dtype=float), cmap="Blues", vmin=0,
                        vmax=pct.to_numpy(dtype=float).max(), aspect="auto")
    axes[1].set(yticks=range(3), yticklabels=STATES, xticks=range(len(pct)),
                xticklabels=[f"{b}–{s}" for b, s in pct.index], ylabel="Challenges remaining",
                xlabel="Pre-pitch ball–strike count", title="Counts within each state")
    axes[1].tick_params(axis="x", labelrotation=45)
    fig.colorbar(im, ax=axes[1], label="Percent of state's pitches", shrink=.85)
    save(fig, "inning_count_composition")

    valid = p.dropna(subset=["plate_x", "plate_z", "sz_top", "sz_bot"]).copy()
    valid = valid[np.isfinite(valid[["plate_x", "plate_z", "sz_top", "sz_bot"]]).all(axis=1) & valid.sz_top.gt(valid.sz_bot)]
    valid["normalized_z"] = (valid.plate_z - valid.sz_bot) / (valid.sz_top - valid.sz_bot)
    xbins, zbins = np.linspace(-2, 2, 41), np.linspace(-.75, 1.75, 51)
    histograms = []
    for state in STATES:
        sub = valid[valid.batting_challenges_before.eq(state)]
        hist, _, _ = np.histogram2d(sub.plate_x, sub.normalized_z, bins=[xbins, zbins])
        histograms.append((hist.T * 100 / len(sub), len(sub)))
    vmax = max(h.max() for h, _ in histograms)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharex=True, sharey=True, layout="constrained")
    for state, ax, (hist, n) in zip(STATES, axes, histograms):
        im = ax.pcolormesh(xbins, zbins, hist, cmap="magma", vmin=0, vmax=vmax, shading="auto")
        ax.add_patch(Rectangle((-17/24, 0), 17/12, 1, fill=False, edgecolor="white", lw=1.1, linestyle="--"))
        ax.set(title=f"{state} remaining · n={n:,}", xlabel="Horizontal location (feet)")
        ax.text(.02, .02, f"Shown: {hist.sum():.1f}% of valid locations", transform=ax.transAxes, color="white", fontsize=8)
    axes[0].set_ylabel("Height relative to batter's ABS zone")
    fig.suptitle("Raw pitch locations · regulation, regular season\nDashed rectangle is the zone itself; it is not the ball-center decision boundary", fontsize=12)
    fig.colorbar(im, ax=axes, label="Percent of valid pitches in bin", shrink=.8)
    save(fig, "pitch_location_preview")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout="constrained")
    for state, color in zip(STATES, COLORS):
        sub = valid[valid.batting_challenges_before.eq(state)]
        for ax, field, label, limits in [(axes[0], "plate_x", "Horizontal location (feet)", (-2, 2)),
                                        (axes[1], "normalized_z", "Height relative to batter's ABS zone", (-.75, 1.75))]:
            edges = np.linspace(*limits, 70)
            h, _ = np.histogram(sub[field], edges)
            ax.stairs(100 * h / len(sub), edges, color=color, label=f"{state} remaining")
            ax.set(xlabel=label, ylabel="Percent of valid pitches per bin")
    axes[0].legend(frameon=False)
    fig.suptitle("Raw location distributions · no adjustment for inning, count, or pitcher")
    save(fig, "location_distributions_preview")

    ptype = p.pitch_type.fillna("Missing")
    top = ptype.value_counts().head(9).index
    cats = ptype.where(ptype.isin(top), "Other")
    mix = pd.crosstab(cats, p.batting_challenges_before).reindex(columns=STATES).fillna(0)
    mix = mix.div(mix.sum(axis=0), axis=1) * 100
    mix = mix.loc[mix.mean(axis=1).sort_values(ascending=False).index]
    fig, ax = plt.subplots(figsize=(10, 4.5), layout="constrained")
    x = np.arange(len(mix))
    for i, (state, color) in enumerate(zip(STATES, COLORS)):
        ax.bar(x + (i - 1) * .25, mix[state], .25, label=f"{state} remaining", color=color)
    ax.set(xticks=x, xticklabels=mix.index, ylabel="Percent of state's delivered pitches", xlabel="Statcast pitch type",
           title="Raw pitch selection · differences may reflect game composition")
    ax.legend(frameon=False)
    save(fig, "pitch_selection_preview")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "Data" / "MLB.sqlite")
    parser.add_argument("--output-root", type=Path, default=ROOT)
    parser.add_argument("--year", type=int, default=2026, choices=[2026], help="Rule implementation is restricted to verified 2026 rules")
    args = parser.parse_args()
    db = args.db.expanduser().resolve()
    if not db.is_file():
        parser.error(f"Database is missing: {db}; no analysis was performed")
    out = args.output_root.expanduser().resolve()
    results, figures = out / "results", out / "figures"
    results.mkdir(parents=True, exist_ok=True)
    figures.mkdir(parents=True, exist_ok=True)
    before = db.stat()
    con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    con.execute("PRAGMA query_only=ON")
    print("Inspecting schema, table sizes, and column missingness...", flush=True)
    schema = schema_audit(con, results, args.year)
    if not {"pitches", "games", "abs_games", "abs_challenges"}.issubset({s["name"] for s in schema}):
        raise ValueError("Required tables absent; see schema.md. No challenge states assigned.")
    coverage = pd.read_sql_query("SELECT year,game_year,game_type,count(*) pitch_events,count(distinct game_pk) games,"
        "min(game_date) first_date,max(game_date) last_date FROM pitches GROUP BY 1,2,3", con)
    coverage.to_csv(results / "pitch_coverage.csv", index=False)
    games = pd.read_sql_query("SELECT * FROM games", con)
    ag = pd.read_sql_query("SELECT * FROM abs_games", con)
    all_a = pd.read_sql_query("SELECT * FROM abs_challenges", con)
    ag.groupby(["year", "game_type", "has_abs"], dropna=False).agg(games=("game_pk", "size"),
        first_date=("game_date", "min"), last_date=("game_date", "max"),
        challenges=("n_challenges", "sum")).reset_index().to_csv(results / "abs_game_coverage.csv", index=False)
    # Full-database key audit. The source has no uniqueness constraint on pitches.
    duplicates = pd.read_sql_query("SELECT game_pk,at_bat_number,pitch_number,count(*) rows_per_key FROM pitches "
                                   "GROUP BY 1,2,3 HAVING count(*)>1", con)
    duplicates.to_csv(results / "duplicate_pitch_keys.csv", index=False)
    full_null_keys = con.execute("SELECT count(*) FROM pitches WHERE game_pk IS NULL OR at_bat_number IS NULL OR pitch_number IS NULL").fetchone()[0]
    fields = KEY + ["game_date", "game_year", "year", "game_type", "inning", "inning_topbot", "home_team", "away_team",
        "batter", "pitcher", "fielder_2", "batter_name", "pitcher_name", "pitch_type", "pitch_name", "description", "type",
        "events", "balls", "strikes", "plate_x", "plate_z", "sz_top", "sz_bot", "umpire", "stand", "p_throws",
        "release_speed", "outs_when_up", "bat_score", "fld_score"]
    all_p = pd.read_sql_query(f"SELECT {','.join(map(qi, fields))} FROM pitches WHERE year=?", con, params=[args.year])
    con.close()
    p = all_p[all_p.game_type.eq("R")].copy()
    a = all_a[all_a.year.eq(args.year) & all_a.game_type.eq("R")].copy()
    print(f"Reconstructing inventories for {len(p):,} regular-season events and {len(a):,} challenges...", flush=True)
    m, inventory_issues, linked = reconstruct(p, a)
    inventory_issues.to_csv(results / "inventory_issues.csv", index=False)
    catcher_mismatch = linked[linked.catcher_abs.ne(linked.catcher)]
    catcher_mismatch[KEY + ["catcher_abs", "catcher", "challenging_player_type", "challenge_team"]].to_csv(
        results / "catcher_id_discrepancies.csv", index=False)

    # Reconcile logs to game-level counts, not merely the challenge rows that happen to join.
    audit = ag.merge(all_a.groupby("game_pk").agg(recorded_challenges=("is_overturned", "size"),
                  recorded_overturned=("is_overturned", "sum")), on="game_pk", how="outer")
    audit[["recorded_challenges", "recorded_overturned"]] = audit[["recorded_challenges", "recorded_overturned"]].fillna(0)
    audit["totals_match"] = audit.n_challenges.eq(audit.recorded_challenges) & audit.n_overturned.eq(audit.recorded_overturned)
    audit.to_csv(results / "challenge_log_reconciliation.csv", index=False)
    abs_flag_conflicts = audit[audit.has_abs.eq(0) & audit.recorded_challenges.gt(0)]
    abs_flag_conflicts.to_csv(results / "abs_availability_flag_conflicts.csv", index=False)
    bad_totals = set(audit.loc[~audit.totals_match, "game_pk"])
    meta = m.merge(games, on="game_pk", how="left", suffixes=("", "_metadata"), validate="many_to_one", indicator=True)
    mismatch = meta._merge.ne("both")
    for field in ["game_type", "game_year", "home_team", "away_team"]:
        mismatch |= meta[field].ne(meta[field + "_metadata"])
    mismatch |= meta.game_date.str[:10].ne(meta.game_date_metadata.str[:10])
    mismatch |= meta.year.ne(meta.game_year) | meta.game_date.str[:4].ne(str(args.year))
    bad_meta = set(meta.loc[mismatch, "game_pk"])
    meta.loc[mismatch, KEY + ["game_date", "game_date_metadata", "home_team", "home_team_metadata",
                            "away_team", "away_team_metadata"]].to_csv(results / "pitch_game_metadata_discrepancies.csv", index=False)
    abs_meta = ag.set_index("game_pk")
    m["has_abs"] = m.game_pk.map(abs_meta.has_abs)
    m["exclusion_reason"] = "included"
    # Mutually exclusive funnel; event-level flags remain separately inspectable.
    rules = [
        (m.has_abs.isna(), "missing_abs_game_metadata"),
        (m.has_abs.ne(1), "game_without_abs"),
        (m.game_pk.isin(bad_totals | bad_meta | set(inventory_issues.game_pk)), "unreconciled_game"),
        (m.inning.gt(9), "extra_innings"),
        (~m.is_delivered_pitch, "automatic_call_not_thrown"),
        (~m.batting_challenges_before.isin(STATES), "unverified_inventory"),
    ]
    for mask, reason in rules:
        m.loc[mask & m.exclusion_reason.eq("included"), "exclusion_reason"] = reason
    funnel = m.groupby("exclusion_reason").agg(pitch_events=("game_pk", "size"), games=("game_pk", "nunique")).reset_index()
    funnel.to_csv(results / "sample_exclusions.csv", index=False)
    sample = m[m.exclusion_reason.eq("included")].copy()
    if sample.empty:
        raise ValueError("No verified-inventory regulation pitches; inspect audit files")
    counts = []
    for state in STATES:
        s = sample[sample.batting_challenges_before.eq(state)]
        raw = m[m.batting_challenges_before.eq(state) & m.has_abs.eq(1) &
                ~m.game_pk.isin(bad_totals | bad_meta)]
        counts.append(dict(batting_challenges_before=state, total_pitches=len(s), unique_games=s.game_pk.nunique(),
            unique_pitchers=s.pitcher.nunique(), unique_catchers=s.catcher.nunique(), called_pitches=int(s.is_called.sum()),
            all_pitch_events=len(raw), automatic_events_excluded=int((~raw.is_delivered_pitch).sum()),
            pitches_with_xy=int(s[["plate_x", "plate_z"]].notna().all(axis=1).sum()),
            pitches_with_zone_and_xy=int(s[["plate_x", "plate_z", "sz_top", "sz_bot"]].notna().all(axis=1).sum()),
            missing_pitcher=int(s.pitcher.isna().sum()), missing_catcher=int(s.catcher.isna().sum())))
    counts = pd.DataFrame(counts)
    assert counts.total_pitches.sum() == len(sample)
    assert funnel.pitch_events.sum() == len(p)
    counts.to_csv(results / "challenge_state_sample_counts.csv", index=False)
    for dims, filename in [(["inning"], "sample_by_inning.csv"), (["balls", "strikes"], "sample_by_count.csv"),
                            (["inning", "balls", "strikes"], "sample_by_inning_count.csv")]:
        grouped = sample.groupby(["batting_challenges_before"] + dims, dropna=False).agg(
            pitches=("game_pk", "size"), games=("game_pk", "nunique"), called_pitches=("is_called", "sum")).reset_index()
        levels = [STATES] + [range(1, 10) if d == "inning" else range(4) if d == "balls" else range(3) for d in dims]
        index = pd.MultiIndex.from_product(levels, names=["batting_challenges_before"] + dims)
        grouped = grouped.set_index(["batting_challenges_before"] + dims).reindex(index, fill_value=0).reset_index()
        totals = counts.set_index("batting_challenges_before").total_pitches
        grouped["percent_within_state"] = 100 * grouped.pitches / grouped.batting_challenges_before.map(totals)
        grouped.to_csv(results / filename, index=False)
    game_counts = pd.crosstab(sample.game_pk, sample.batting_challenges_before).reindex(columns=STATES, fill_value=0)
    game_counts.rename(columns={s: f"pitches_state_{s}" for s in STATES}).to_csv(results / "within_game_state_counts.csv")
    support = []
    for low, high in [(0, 2), (1, 2), (0, 1)]:
        both = game_counts[low].gt(0) & game_counts[high].gt(0)
        support.append(dict(lower_state=low, higher_state=high, games_with_both=int(both.sum()),
                            lower_state_pitches_in_shared_games=int(game_counts.loc[both, low].sum()),
                            higher_state_pitches_in_shared_games=int(game_counts.loc[both, high].sum())))
    support = pd.DataFrame(support)
    support.to_csv(results / "within_game_overlap.csv", index=False)
    cells = pd.read_csv(results / "sample_by_inning_count.csv").pivot(index=["inning", "balls", "strikes"],
                                             columns="batting_challenges_before", values="pitches").reindex(columns=STATES)
    cells.columns = [f"pitches_state_{s}" for s in STATES]
    cells["all_states_observed"] = cells.gt(0).all(axis=1)
    cells.to_csv(results / "inning_count_overlap.csv")
    missing = []
    for scope, data in [("all_2026_events", all_p), ("primary_delivered_pitches", sample)]:
        for field in fields:
            missing.append(dict(scope=scope, column=field, rows=len(data), nulls=int(data[field].isna().sum()),
                blank_strings=int(data[field].astype("string").str.strip().eq("").sum())))
    pd.DataFrame(missing).to_csv(results / "relevant_field_quality.csv", index=False)
    identifier_variants = []
    for role in ["batter", "pitcher"]:
        pairs = all_p[[role, role + "_name"]].dropna().drop_duplicates()
        for player, group in pairs.groupby(role):
            if len(group) > 1:
                identifier_variants.append(dict(role=role, kind="one_id_multiple_names", identifier=player,
                    values=" | ".join(sorted(group[role + "_name"].astype(str)))))
        for name, group in pairs.groupby(role + "_name"):
            if len(group) > 1:
                identifier_variants.append(dict(role=role, kind="one_name_multiple_ids", identifier=name,
                    values=" | ".join(map(str, sorted(group[role])))))
    pd.DataFrame(identifier_variants, columns=["role", "kind", "identifier", "values"]).to_csv(
        results / "player_identifier_variants.csv", index=False)
    sample.groupby(["batting_challenges_before", "description"], dropna=False).size().rename("pitches").reset_index().to_csv(
        results / "outcome_counts.csv", index=False)
    sample.groupby(["batting_challenges_before", "pitch_type", "pitch_name"], dropna=False).size().rename("pitches").reset_index().to_csv(
        results / "pitch_type_counts.csv", index=False)
    invalid_count = ~sample.balls.between(0, 3) | ~sample.strikes.between(0, 2)
    zone_invalid = sample.sz_top.notna() & sample.sz_bot.notna() & sample.sz_top.le(sample.sz_bot)
    loc_nonfinite = sample[["plate_x", "plate_z"]].notna().all(axis=1) & ~np.isfinite(sample[["plate_x", "plate_z"]]).all(axis=1)
    # An audit file makes every retained state and every exclusion independently reviewable.
    audit_fields = KEY + ["game_date", "inning", "inning_topbot", "batting_team", "fielding_team", "pitcher", "catcher",
        "balls", "strikes", "home_challenges_before", "away_challenges_before", "batting_challenges_before",
        "description", "human_call", "original_call", "final_call", "challenge_team", "is_overturned",
        "has_abs", "is_delivered_pitch", "exclusion_reason"]
    m[audit_fields].to_csv(results / "pitch_inventory_audit.csv.gz", index=False, compression="gzip")
    ag_regular = ag[ag.year.eq(args.year) & ag.game_type.eq("R")]
    # Global relational coverage, including historical games.
    local_2026 = set(all_p.game_pk)
    game_2026 = set(games.loc[games.game_year.eq(args.year), "game_pk"])
    abs_2026 = set(ag.loc[ag.year.eq(args.year), "game_pk"])
    quality = dict(full_database_duplicate_pitch_keys=len(duplicates), full_database_null_pitch_keys=full_null_keys,
        regular_season_duplicate_pitch_keys=int(p.duplicated(KEY).sum()), regular_season_pitch_events=len(p),
        regular_season_challenges=len(a), regular_season_inventory_issues=len(inventory_issues),
        unmatched_regular_challenges=int(linked._merge.ne("both").sum()), catcher_id_discrepancies=len(catcher_mismatch),
        game_challenge_total_mismatches=int((~audit.totals_match).sum()), regular_game_metadata_mismatch_events=int(mismatch.sum()),
        abs_unavailable_flag_with_recorded_challenges=len(abs_flag_conflicts), player_identifier_variants=len(identifier_variants),
        primary_delivered_pitches=len(sample), primary_games=int(sample.game_pk.nunique()),
        primary_invalid_counts=int(invalid_count.sum()), primary_invalid_zone_order=int(zone_invalid.sum()),
        primary_nonfinite_locations=int(loc_nonfinite.sum()), primary_missing_umpire=int(sample.umpire.isna().sum()),
        pitches_2026_games_missing_games_metadata=sorted(local_2026 - game_2026),
        pitches_2026_games_missing_abs_metadata=sorted(local_2026 - abs_2026),
        games_2026_without_pitch_events=sorted(game_2026-local_2026),
        abs_games_2026_without_pitch_events=sorted(abs_2026-local_2026),
        regular_games_without_abs=ag_regular[ag_regular.has_abs.eq(0)].game_pk.tolist(),
        called_definition=["ball", "blocked_ball", "called_strike"],
        challenge_eligibility="Inventory only; position-player pitching and per-pitch challenge restrictions are not identified.",
        completeness="Spans the season in local records; external schedule and raw-feed completeness are not certified.")
    write_json(results / "quality_summary.json", quality)
    print("Generating descriptive figures...", flush=True)
    make_figures(sample, counts, figures)
    regular_cov = coverage[coverage.year.eq(args.year) & coverage.game_type.eq("R")]
    postseason = coverage[coverage.year.eq(args.year) & coverage.game_type.isin(["F", "D", "L", "W"])]
    missing_xy = int(sample[["plate_x", "plate_z"]].isna().any(axis=1).sum())
    missing_zone = int(sample[["sz_top", "sz_bot"]].isna().any(axis=1).sum())
    inning_means = sample.groupby("batting_challenges_before").inning.mean().reindex(STATES)
    first_zero = sample.loc[sample.batting_challenges_before.eq(0), "inning"].min()
    selected_cols = ["batting_challenges_before", "total_pitches", "unique_games", "unique_pitchers", "unique_catchers", "called_pitches"]
    # Report is intentionally confined to the requested checkpoint; no fitted models/p-values.
    report = f"""# ABS research: Phase 1–2 findings

## Main finding

The local database supports reconstruction of batting-team challenge inventory. There are **{len(sample):,} delivered pitches from {sample.game_pk.nunique():,} ABS regular-season games in innings 1–9** after the documented exclusions. The zero-challenge group is observable; its comparability, rather than only its size, needs attention. No hypothesis tests or adjusted effects have been estimated at this checkpoint. These data do not yet support a conclusion for or against the original edge-targeting hypothesis.

## Database structure and availability

{markdown(pd.DataFrame([dict(table=s['name'], rows=s['rows'], columns=len(s['columns'])) for s in schema]))}

All columns and declared keys are listed in [schema.md](schema.md), with machine-readable [schema.json](schema.json) and [schema.sql](schema.sql). `pitches` joins `abs_challenges` on `(game_pk, at_bat_number, pitch_number)`; `games` and `abs_games` join by `game_pk`. `pitches` has indexes but no declared unique pitch key. The other three tables declare their keys.

- Challenge data: role, team, challenger ID, original and final calls, overturned status, pending status, catcher, and edge distance. **No table stores pre-pitch challenges remaining.** `edge_distance_ft` is available only for challenged pitches and its provenance/sign convention is not documented in this workspace.
- Pitch data: `plate_x`, `plate_z`, `sz_top`, `sz_bot`, pitch type/name, description, events, count, inning, batter, pitcher, catcher (`fielder_2`), handedness, scores, and runners. The `umpire` field exists but is missing on {quality['primary_missing_umpire']:,}/{len(sample):,} primary pitches; umpire-specific work needs another source. No direct glove motion, catcher framing score, position-player-pitching flag, or general challenge-eligibility flag was found.
- The pitch records span 2021–2026. Local 2026 regular-season coverage is {regular_cov.iloc[0].first_date[:10]} through {regular_cov.iloc[0].last_date[:10]}, with {int(regular_cov.iloc[0].games):,} games and {len(p):,} pitch events. Postseason records run through {postseason.last_date.max()[:10]}. The regular-season data span the season, but a date range and 2,429 local games do not establish a complete official schedule or complete pitch feeds. Reconcile game IDs against a final schedule before claiming full-season completeness. Spring/exhibition/All-Star/postseason records are outside the primary sample.

## Reconstructing inventory

Both clubs start with two challenges. Events are sorted by game, plate appearance, and pitch number. A successful challenge consumes none; a failed challenge reduces **the challenging team's** shared offensive/defensive inventory only after that pitch. Thus a team's failed catcher challenge also reduces its later batting inventory. The pitch that exhausts a team's last challenge is still in state 1. Inventories do not reset at a half-inning or pitcher substitution. This implements the [official rules](https://baseballsavant.mlb.com/abs).

Extra innings replenish an exhausted inventory to one at the inning's start. They are excluded here; their states remain unassigned. See [MLB's extra-inning explanation](https://www.mlb.com/news/abs-challenge-system-mlb-2026). No inferred extra-inning state enters the sample.

All {len(a):,} regular-season challenge events match unique pitch keys. The challenger team, role, player IDs, resolved result, and call change are checked. Game totals are reconciled to `abs_games`, and neither team's regulation inventory is allowed below zero. Unmatched events or unresolved/inconsistent logs quarantine the entire game. These checks detect internal inconsistencies; they cannot prove that an upstream source omitted no events.

The [pitch audit](pitch_inventory_audit.csv.gz) records every regular-season event, each team's pre-event inventory, the batting team's state, and exclusion reason. No-ABS games are excluded rather than assigned state 0. **Inventory is not identical to legal challenge availability:** position-player pitching and other pitch-specific restrictions are not identifiable here. The current counts describe remaining inventory; later availability analyses must resolve those restrictions.

## Sample sizes

`total_pitches` counts delivered pitches, excluding automatic balls/strikes but retaining genuine pitches with missing tracking. Ordinary called pitches are `ball`, `blocked_ball`, and `called_strike`; HBP, pitchouts, swings, and automatic calls are outside that called-pitch denominator. Unique catchers use the pitch-level `fielder_2`; missing IDs are excluded from unique counts.

{markdown(counts[selected_cols])}

Games and players can appear in several states; these columns must not be added to obtain unique totals. The [counts CSV](challenge_state_sample_counts.csv) also gives all event totals, automatic-call exclusions, and tracking availability.

{markdown(funnel)}

Exclusions are mutually exclusive and ordered; the primary sample plus excluded events equals {len(p):,}. Games in this exclusion table overlap across reasons.

## Comparability and figures

Mean inning by state is {', '.join(f'{s}: {inning_means.loc[s]:.2f}' for s in STATES)}. The first observed zero-inventory pitch is in inning {int(first_zero)}. This temporal imbalance means a raw difference can reflect starters versus relievers, fatigue, score, count, or player composition.

{markdown(support)}

Across the 108 inning-by-count cells, {int(cells.all_states_observed.sum())} contain all three states. Presence alone is not adequate precision. Inspect cell-level pitch and game counts in [sample_by_inning_count.csv](sample_by_inning_count.csv), plus [inning_count_overlap.csv](inning_count_overlap.csv); totals by inning and count are saved separately. Shared games improve comparisons but do not make inventory changes random.

![Sample availability](../figures/sample_availability.png)

![Inning and count composition](../figures/inning_count_composition.png)

Additional figures show [raw location heatmaps](../figures/pitch_location_preview.png), [location distributions](../figures/location_distributions_preview.png), and [pitch selection](../figures/pitch_selection_preview.png). They are descriptive previews with common scales and within-state denominators. No edge band was selected. Differences are unadjusted and cannot establish changes in targeting or causation. Full vector versions accompany every PNG.

## Data-quality findings and measurement limits

- Across the entire pitch table: {len(duplicates):,} duplicated pitch keys and {full_null_keys:,} rows with null pitch keys. For regular-season inventory reconstruction: {len(inventory_issues):,} flagged issues; {int(mismatch.sum()):,} pitch/game metadata discrepancies. Across all ABS games: {int((~audit.totals_match).sum()):,} challenge-total reconciliation failures. Details are saved even when empty.
- {len(catcher_mismatch):,} regular-season challenged pitches have inconsistent catcher IDs across tables. [catcher_id_discrepancies.csv](catcher_id_discrepancies.csv) preserves them. They do not alter team inventory, but require source review before catcher-level analysis.
- {len(identifier_variants):,} 2026 player ID/name mappings have multiple variants; see [player_identifier_variants.csv](player_identifier_variants.csv). Variants need review and are not automatically duplicate people. Games with recorded challenges despite `has_abs=0`: {len(abs_flag_conflicts):,}; see [abs_availability_flag_conflicts.csv](abs_availability_flag_conflicts.csv) for game types. No unavailable-flag game is admitted to the primary sample.
- Within the primary sample: {missing_xy:,} pitches lack an x or z coordinate; {missing_zone:,} lack a zone boundary; {int(zone_invalid.sum()):,} have inverted/equal boundaries; {int(invalid_count.sum()):,} have invalid counts; {int(loc_nonfinite.sum()):,} have nonfinite nonmissing locations. Missingness for **every database column** is in [column_missingness.csv](column_missingness.csv) (pitch-table scope: all 2026 events; other tables: all rows). [relevant_field_quality.csv](relevant_field_quality.csv) adds blank-string checks and primary-sample missingness.
- For challenged takes, the initial human call is recovered from `original_call`. A post-review Statcast description must not be treated as the initial umpire call. Unchallenged ordinary takes use their recorded descriptions. Official ABS final calls are observed on challenged pitches only, so their disagreement rates are selected by challenge behavior.
- [Statcast documentation](https://baseballsavant.mlb.com/csv-docs) defines 2026 locations at the middle of the plate and 2026 `sz_top`/`sz_bot` as ABS zone bounds. Vertical previews use `(plate_z - sz_bot)/(sz_top - sz_bot)`. This convention differs from older seasons. Coordinate/zone provenance in this particular import still needs raw-feed verification.
- The [ABS zone](https://baseballsavant.mlb.com/abs) is 17 inches wide with height fractions 27% and 53.5%. Its rectangle is distinct from the boundary for the baseball's center. No radius-adjusted distance, official decision reconstruction, or empirical borderline region is asserted here; verify the ball-radius convention and rounded-corner geometry against raw ABS rulings before computing those outcomes. Rounding and tracking uncertainty also matter.

## Next analysis checkpoint

First resolve catcher discrepancies, position-player pitching, and schedule/feed completeness. Use the inning/count tables to define comparable samples before examining test results. Then choose a small set of outcomes and report observed differences with game-clustered 95% intervals. Estimate detectable effects using game-level resampling and the actual overlap, rather than treating pitches as independent.

For umpire uncertainty, fit a location-call model on separate training games and evaluate it on held-out games; never define and test a borderline region on the same observations. Additional pitcher/catcher controls should depend on within-player state overlap. Separate existing framing becoming more valuable from a catcher actually changing behavior; catcher identity and called outcomes alone cannot identify glove behavior. [MLB's framing metrics](https://baseballsavant.mlb.com/abs-metrics-documentation) also distinguish initial calls from challenge value.

Inferential tests, p-values, confidence intervals, minimum detectable effects, and framing/umpire models are **deferred**, as requested, until this Phase 1–2 checkpoint is reviewed. The current result neither proves nor disproves the original hypothesis.
"""
    (results / "phase1_phase2_report.md").write_text(report)
    write_json(results / "statistical_analysis_status.json", dict(status="deferred_at_requested_phase_1_2_checkpoint",
        effect_sizes=None, confidence_intervals=None, p_values=None, minimum_detectable_effect=None,
        reason="Sample sizes and measurement/comparability checks precede hypothesis testing."))
    after = db.stat()
    assert (before.st_size, before.st_mtime_ns) == (after.st_size, after.st_mtime_ns), "Source file changed during audit"
    write_json(results / "run_manifest.json", dict(database=str(db), database_size=before.st_size,
        database_mtime_ns=before.st_mtime_ns, source_size_and_mtime_unchanged=True, sqlite_mode="ro; query_only=ON",
        generated_at_utc=datetime.now(timezone.utc).isoformat(), command=sys.argv, python=sys.version,
        packages=dict(pandas=pd.__version__, numpy=np.__version__, matplotlib=matplotlib.__version__), sources=SOURCES,
        scope="2026 regular season, innings 1–9, delivered pitches, ABS games with internally reconciled inventories"))
    print(counts[selected_cols].to_string(index=False))
    print(f"Saved report: {results / 'phase1_phase2_report.md'}", flush=True)


if __name__ == "__main__":
    main()
