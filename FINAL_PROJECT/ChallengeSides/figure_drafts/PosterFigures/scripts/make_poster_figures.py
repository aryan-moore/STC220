"""Poster-ready redesign of the ChallengeSides figures.

Presentation only: every number is read from saved, audited result tables in
ChallengeSides/ResearchSummary/DATA and ChallengeSides/HoldoutValidation/tables.
No models are fitted, no data are altered, and no intervals are computed here.
Each value is checked against the figure brief before anything is drawn.

Run with the project environment:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/PosterFigures/scripts/make_poster_figures.py
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
CS = OUT.parents[1]                                # ChallengeSides/
DATA = CS / "ResearchSummary" / "DATA"
HOLD = CS / "HoldoutValidation" / "tables"

# ---------------------------------------------------------------- style
BAT = "#257de0"        # Batting  (validated categorical slot 1)
BAT_LIGHT = "#84b9f3"  # Batting tint (same hue, raw series in Fig 4)
FLD = "#f47230"        # Fielding (validated categorical slot 2)
INK = "#191919"
INK2 = "#666666"
GRID = "#e6e6e6"
REF = "#9c9c9c"
RESULT = "#2d2d2d"     # neutral ink for cross-role comparisons (neither role)

W, H = 10.0, 6.25      # inches; identical for every figure
DPI = 300
T_TITLE, T_SUB, T_LABEL, T_TICK, T_NOTE, T_BIG = 25, 17, 20, 16, 16, 46

plt.rcParams.update({
    "font.family": ["Avenir Next", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": T_TICK,
    "svg.fonttype": "none",          # keep text editable in the SVG
    "axes.edgecolor": INK2,
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})


# ---------------------------------------------------------------- data access
def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pick(table, **match):
    hits = [r for r in table if all(r[k] == v for k, v in match.items())]
    assert len(hits) == 1, (match, len(hits))
    return hits[0]


def check(value, expected, tol, name):
    assert abs(value - expected) <= tol, f"{name}: {value} != {expected}"
    return value


primary = rows(DATA / "primary_results.csv")
holdout = rows(DATA / "holdout_results.csv")
robust = rows(DATA / "robustness_results.csv")
explain = rows(DATA / "explanatory_details.csv")
hold_primary = rows(HOLD / "holdout_primary.csv")
dev_comp = rows(HOLD / "development_comparator.csv")


def holdout_rate(role, bank):
    r = pick(holdout, record_type="observed_role_inventory_counts",
             sample_id="holdout_frozen", role=role, challenges_remaining=bank)
    return 100 * float(r["estimate"]), int(r["requests"]), int(r["opportunities"])


def prim(result_id, field="estimate"):
    return float(pick(primary, result_id=result_id)[field])


# ---------------------------------------------------------------- helpers
def new_fig(title, subtitle):
    fig = plt.figure(figsize=(W, H))
    fig.text(0.045, 0.935, title, fontsize=T_TITLE, fontweight="bold", color=INK,
             ha="left", va="center")
    fig.text(0.045, 0.865, subtitle, fontsize=T_SUB, color=INK2, ha="left", va="center")
    return fig


def clean_axes(ax, left=False, bottom=False):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)
    ax.tick_params(length=0, labelsize=T_TICK, pad=8)


def save(fig, stem):
    for ext in ("svg", "png"):
        fig.savefig(OUT / f"{stem}.{ext}", dpi=DPI, facecolor="white")
    plt.close(fig)
    print("wrote", stem)


pct = FuncFormatter(lambda v, _: f"{v:.0f}%")
ratio_fmt = FuncFormatter(lambda v, _: f"{v:g}")


# ================================================================= Figure 1
def fig1():
    vals = {
        ("Batting", "2"): check(holdout_rate("Batting", "2")[0], 4.545, 0.001, "bat2"),
        ("Batting", "1"): check(holdout_rate("Batting", "1")[0], 4.620, 0.001, "bat1"),
        ("Fielding", "2"): check(holdout_rate("Fielding", "2")[0], 2.617, 0.001, "fld2"),
        ("Fielding", "1"): check(holdout_rate("Fielding", "1")[0], 2.045, 0.001, "fld1"),
    }
    fig = new_fig("How often did players challenge?",
                  "Observed requests in 483 reserved MLB games")
    ymax = 6.0
    for i, (role, color) in enumerate((("Batting", BAT), ("Fielding", FLD))):
        ax = fig.add_axes([0.11 + i * 0.45, 0.17, 0.38, 0.54])
        clean_axes(ax, bottom=True)
        ax.set_ylim(0, ymax)
        ax.set_xlim(-0.6, 1.6)
        ax.yaxis.set_major_locator(FixedLocator([0, 1, 2, 3, 4, 5]))
        ax.yaxis.set_major_formatter(pct)
        ax.grid(axis="y", color=GRID, lw=1)
        ax.set_axisbelow(True)
        if i:
            ax.tick_params(labelleft=False)
        ax.spines["bottom"].set_color(INK2)
        for x, bank in enumerate(("2", "1")):
            v = vals[(role, bank)]
            ax.bar(x, v, width=0.62, color=color, zorder=2)
            ax.text(x, v + 0.18, f"{v:.1f}%", ha="center", va="bottom",
                    fontsize=T_LABEL + 4, fontweight="bold", color=INK, zorder=4,
                    bbox=dict(facecolor="white", edgecolor="none", pad=1))
        ax.set_xticks([0, 1], ["2 challenges\nleft", "1 challenge\nleft"],
                      fontsize=T_TICK, color=INK)
        ax.text(0.5, 1.07, role, transform=ax.transAxes, ha="center", va="bottom",
                fontsize=T_LABEL + 2, fontweight="bold", color=INK)
        ax.plot([0.5 - 0.09, 0.5 + 0.09], [1.045, 1.045], transform=ax.transAxes,
                color=color, lw=5, solid_capstyle="round", clip_on=False)
    save(fig, "Poster_Fig1_Observed_Challenge_Rates_483_Reserved_Games")
    return vals


# ================================================================= Figure 2
def fig2():
    b2 = check(prim("Adjusted_full_role_bat_two"), 4.787, 0.001, "adj bat2")
    b1 = check(prim("Adjusted_full_role_bat_one"), 3.770, 0.001, "adj bat1")
    f2 = check(prim("Adjusted_full_role_def_two"), 2.756, 0.001, "adj fld2")
    f1 = check(prim("Adjusted_full_role_def_one"), 1.645, 0.001, "adj fld1")
    brel = check(prim("Adjusted_full_role_bat_RR_relative_reduction"), 21.25, 0.01, "bat rel")
    frel = check(prim("Adjusted_full_role_def_RR_relative_reduction"), 40.33, 0.01, "fld rel")
    brd = prim("Adjusted_full_role_bat_RD")
    frd = prim("Adjusted_full_role_def_RD")
    assert 0.9 < abs(brd) < 1.15 and 0.9 < abs(frd) < 1.15  # "both ~1 point"

    fig = new_fig("Fielding shows a larger proportional decline",
                  "Model-adjusted challenge rates, development sample (1,339 games)")
    ax = fig.add_axes([0.20, 0.25, 0.52, 0.50])
    clean_axes(ax, bottom=True)
    ax.set_xlim(0, 5.5)
    ax.set_ylim(-0.6, 1.75)
    ax.xaxis.set_major_locator(FixedLocator([0, 1, 2, 3, 4, 5]))
    ax.xaxis.set_major_formatter(pct)
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_yticks([])
    ax.set_xlabel("Challenge rate", fontsize=T_TICK, color=INK2, labelpad=8)

    data = [("Batting", BAT, 1.0, b2, b1, brel), ("Fielding", FLD, 0.0, f2, f1, frel)]
    for role, color, y, two, one, rel in data:
        ax.annotate("", xy=(one + 0.11, y), xytext=(two - 0.09, y),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.6,head_width=0.35",
                                    color=color, lw=3.5, shrinkA=0, shrinkB=0))
        ax.scatter([two], [y], s=260, facecolor="white", edgecolor=color, lw=3.5, zorder=3)
        ax.scatter([one], [y], s=260, color=color, zorder=3)
        ax.text(two, y + 0.24, f"{two:.1f}%", ha="center", va="bottom",
                fontsize=T_LABEL, fontweight="bold", color=INK)
        ax.text(one, y + 0.24, f"{one:.1f}%", ha="center", va="bottom",
                fontsize=T_LABEL, fontweight="bold", color=INK)
        ax.text(two, y - 0.22, "2 left", ha="center", va="top", fontsize=T_NOTE - 1, color=INK2)
        ax.text(one, y - 0.22, "1 left", ha="center", va="top", fontsize=T_NOTE - 1, color=INK2)
        # role label (left of plot)
        fig.text(0.045, ax.transData.transform((0, y))[1] / fig.dpi / H, role,
                 fontsize=T_LABEL + 2, fontweight="bold", color=INK, va="center")
        # hero number (right of plot)
        yy = ax.transData.transform((0, y))[1] / fig.dpi / H
        fig.text(0.865, yy + 0.015, f"−{rel:.0f}%", ha="center", va="center",
                 fontsize=T_BIG, fontweight="bold", color=INK)
        fig.text(0.865, yy - 0.075, "relative to\n2-left rate", ha="center", va="center",
                 fontsize=T_NOTE - 2, color=INK2, linespacing=1.1)
    fig.text(0.045, 0.065, "Both absolute changes are approximately 1 percentage point.",
             fontsize=T_NOTE + 1, color=INK, ha="left", va="center")
    save(fig, "Poster_Fig2_Adjusted_Relative_Decline_by_Role_Development")
    return dict(b2=b2, b1=b1, f2=f2, f1=f1, brel=brel, frel=frel, brd=brd, frd=frd)


# ================================================================= Figure 3
def fig3():
    d = dev_comp[0]
    h = hold_primary[0]
    dev = pick(holdout, record_type="frozen_model_result", sample_id="development_matched")
    hol = pick(holdout, record_type="frozen_model_result", sample_id="holdout_frozen")
    est = [
        ("Development", "1,339 games",
         check(float(dev["estimate"]), 0.640, 0.0005, "dev"),
         check(float(dev["ci_low"]), 0.538, 0.0005, "dev lo"),
         check(float(dev["ci_high"]), 0.761, 0.0005, "dev hi")),
        ("483-game validation", "reserved before analysis",
         check(float(hol["estimate"]), 0.666, 0.0005, "hold"),
         check(float(hol["ci_low"]), 0.502, 0.0005, "hold lo"),
         check(float(hol["ci_high"]), 0.883, 0.0005, "hold hi")),
    ]
    # cross-check against the HoldoutValidation source tables themselves
    for row, (_, _, e, lo, hi) in ((d, est[0]), (h, est[1])):
        for k, v in (("OR_ratio", e), ("low", lo), ("high", hi)):
            assert abs(float(row[k]) - v) < 1e-9, (row["sample"], k)

    fig = new_fig("The main pattern appeared again in reserved games",
                  "Fielding-vs.-batting comparison, with 95% intervals")
    ax = fig.add_axes([0.37, 0.22, 0.43, 0.47])
    clean_axes(ax, bottom=True)
    ax.set_xscale("log")
    ax.set_xlim(0.45, 1.2)
    ax.set_ylim(-0.6, 1.6)
    ax.xaxis.set_major_locator(FixedLocator([0.5, 0.75, 1.0]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: {0.5: "0.5", 0.75: "0.75", 1.0: "1"}[v]))
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_yticks([])
    ax.axvline(1.0, color=REF, lw=2, ls=(0, (4, 3)), zorder=1)
    ax.text(1.0, 1.62, "1 = no difference\nbetween roles", ha="center", va="bottom",
            fontsize=T_NOTE - 2, color=INK2, linespacing=1.1)

    for y, (lab, sub, e, lo, hi) in zip((1.0, 0.0), est):
        ax.plot([lo, hi], [y, y], color=RESULT, lw=4, solid_capstyle="round", zorder=2)
        ax.scatter([e], [y], s=300, color=RESULT, edgecolor="white", lw=2.5, zorder=3)
        ax.text(e, y + 0.22, f"{e:.2f}", ha="center", va="bottom",
                fontsize=T_LABEL + 2, fontweight="bold", color=INK)
        yy = ax.transData.transform((1, y))[1] / fig.dpi / H
        fig.text(0.045, yy + 0.028, lab, fontsize=T_LABEL, fontweight="bold", color=INK, va="center")
        fig.text(0.045, yy - 0.040, sub, fontsize=T_NOTE - 1, color=INK2, va="center")
    fig.text(0.045, 0.065, "Below 1 = stronger relative inventory association for fielding",
             fontsize=T_NOTE, color=INK, ha="left", va="center")
    save(fig, "Poster_Fig3_Development_vs_Reserved_Game_Validation")
    return est


# ================================================================= Figure 4
def fig4():
    r2 = check(prim("Raw_observed_bat_two"), 4.409, 0.001, "raw bat2")
    r1 = check(prim("Raw_observed_bat_one"), 4.557, 0.001, "raw bat1")
    a2 = check(prim("Adjusted_full_role_bat_two"), 4.787, 0.001, "adj bat2")
    a1 = check(prim("Adjusted_full_role_bat_one"), 3.770, 0.001, "adj bat1")
    inn = {}
    for bank in ("1.0", "2.0"):
        r = pick(explain, category="history_composition", role="Batter", bank=bank, metric="mean_inning")
        inn[bank] = float(r["value"])
    check(inn["2.0"], 4.109, 0.001, "inning2")
    check(inn["1.0"], 6.188, 0.001, "inning1")

    fig = new_fig("Game context changes the batting comparison",
                  "Batting challenge rate, development sample (1,339 games)")
    ax = fig.add_axes([0.10, 0.17, 0.50, 0.58])
    clean_axes(ax, bottom=True)
    ax.set_xlim(-0.45, 1.95)
    ax.set_ylim(0, 6)
    ax.yaxis.set_major_locator(FixedLocator([0, 2, 4, 6]))
    ax.yaxis.set_major_formatter(pct)
    ax.grid(axis="y", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_xticks([0, 1], ["2 challenges\nleft", "1 challenge\nleft"], fontsize=T_TICK, color=INK)

    for color, v2, v1 in ((BAT_LIGHT, r2, r1), (BAT, a2, a1)):
        ax.annotate("", xy=(0.93, v1 + (v2 - v1) * 0.07), xytext=(0.0, v2),
                    arrowprops=dict(arrowstyle="-|>,head_length=0.7,head_width=0.38",
                                    color=color, lw=4, shrinkA=9, shrinkB=0))
        ax.scatter([0, 1], [v2, v1], s=200, color=color, zorder=3, edgecolor="white", lw=2)
    lab = dict(fontsize=T_LABEL - 1, fontweight="bold", color=INK)
    ax.text(-0.08, r2 - 0.08, f"{r2:.1f}%", ha="right", va="top", **lab)
    ax.text(-0.08, a2 + 0.08, f"{a2:.1f}%", ha="right", va="bottom", **lab)
    ax.text(1.08, r1 + 0.02, f"{r1:.1f}%", ha="left", va="bottom", **lab)
    ax.text(1.08, a1 - 0.02, f"{a1:.1f}%", ha="left", va="top", **lab)
    ax.text(1.08, r1 - 0.02, "Raw", ha="left", va="top", fontsize=T_NOTE, color=INK2)
    ax.text(1.08, a1 - 0.62, "Adjusted for\ngame situation", ha="left", va="top",
            fontsize=T_NOTE, color=INK2, linespacing=1.05)

    # inning callout
    bx = fig.add_axes([0.71, 0.24, 0.25, 0.34])
    clean_axes(bx)
    bx.set_xlim(0.5, 9.5)
    bx.set_ylim(-0.7, 1.9)
    bx.set_yticks([])
    bx.set_xticks([1, 3, 5, 7, 9], ["1", "3", "5", "7", "9"], fontsize=T_TICK - 1)
    bx.text(-1.6, 2.45, "Average inning", ha="left", va="bottom",
            fontsize=T_LABEL, fontweight="bold", color=INK, clip_on=False)
    bx.text(-1.6, 2.05, "batting opportunities", ha="left", va="bottom",
            fontsize=T_NOTE - 1, color=INK2, clip_on=False)
    for y, lab, v, color in ((1.0, "2 left", inn["2.0"], RESULT), (0.0, "1 left", inn["1.0"], RESULT)):
        bx.plot([1, 9], [y, y], color=GRID, lw=6, solid_capstyle="round", zorder=1)
        bx.scatter([v], [y], s=230, color=color, edgecolor="white", lw=2, zorder=3)
        bx.text(v, y + 0.30, f"{v:.1f}", ha="center", va="bottom",
                fontsize=T_LABEL, fontweight="bold", color=INK)
        bx.text(0.35, y, lab, ha="right", va="center", fontsize=T_NOTE, color=INK, clip_on=False)
    fig.text(0.665, 0.085, "1-left situations come\nlater in games.",
             fontsize=T_NOTE - 1, color=INK2, ha="left", va="center")
    save(fig, "Poster_Fig4_Raw_vs_Adjusted_Batting_and_Inning")
    return dict(r2=r2, r1=r1, a2=a2, a1=a1, inn2=inn["2.0"], inn1=inn["1.0"])


# ================================================================= Figure 5
def fig5():
    main = pick(primary, result_id="Historical_adjusted_primary")
    m, mlo, mhi = (float(main[k]) for k in ("estimate", "ci_low", "ci_high"))
    check(m, 0.643, 0.0005, "main OR ratio")
    specs = [r for r in robust if r["result_id"].startswith("fixed_specification_")]
    assert len(specs) == 10
    spec_vals = [float(r["estimate"]) for r in specs]
    assert all(float(r["ci_high"]) < 1 for r in specs)
    teams = [r for r in robust if r["result_id"].startswith("delete_team_")]
    assert len(teams) == 30
    team_vals = [float(r["estimate"]) for r in teams]
    check(min(team_vals), 0.624, 0.0005, "team min")
    check(max(team_vals), 0.666, 0.0005, "team max")

    fig = new_fig("The result held up across model choices",
                  "Fielding-vs.-batting comparison, development sample")
    ax = fig.add_axes([0.37, 0.20, 0.43, 0.50])
    clean_axes(ax, bottom=True)
    ax.set_xscale("log")
    ax.set_xlim(0.45, 1.2)
    ax.set_ylim(-0.6, 2.6)
    ax.xaxis.set_major_locator(FixedLocator([0.5, 0.75, 1.0]))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: {0.5: "0.5", 0.75: "0.75", 1.0: "1"}[v]))
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)
    ax.set_yticks([])
    ax.axvline(1.0, color=REF, lw=2, ls=(0, (4, 3)), zorder=1)
    ax.text(1.0, 2.62, "1 = no difference\nbetween roles", ha="center", va="bottom",
            fontsize=T_NOTE - 2, color=INK2, linespacing=1.1)

    # main estimate with its 95% interval
    ax.plot([mlo, mhi], [2, 2], color=RESULT, lw=4, solid_capstyle="round", zorder=2)
    ax.scatter([m], [2], s=300, color=RESULT, edgecolor="white", lw=2.5, zorder=3)
    ax.text(m, 2.22, f"{m:.2f}", ha="center", va="bottom", fontsize=T_LABEL + 2,
            fontweight="bold", color=INK)
    # point estimates only (no intervals): small vertical offsets so dots stay visible
    offs = [(-0.13, 0.0, 0.13)[i % 3] for i in range(30)]
    for y, vals in ((1.0, sorted(spec_vals)), (0.0, sorted(team_vals))):
        o = offs[: len(vals)]
        ax.scatter(vals, [y + d for d in o], s=70, color=RESULT, alpha=0.55,
                   edgecolor="none", zorder=3)
        ax.text(max(vals) + 0.03, y, f"{min(vals):.2f}–{max(vals):.2f}", ha="left",
                va="center", fontsize=T_NOTE, color=INK, transform=ax.transData)

    labels = [(2, "Main estimate", "with 95% interval"),
              (1, "10 model versions", "one dot per version"),
              (0, "Leave one team out", "30 re-estimates")]
    for y, lab, sub in labels:
        yy = ax.transData.transform((1, y))[1] / fig.dpi / H
        fig.text(0.045, yy + 0.025, lab, fontsize=T_LABEL, fontweight="bold", color=INK, va="center")
        fig.text(0.045, yy - 0.037, sub, fontsize=T_NOTE - 1, color=INK2, va="center")
    fig.text(0.045, 0.065, "The result stayed below 1 in every version tested.",
             fontsize=T_NOTE, color=INK, ha="left", va="center")
    save(fig, "Poster_Fig5_Robustness_Model_Versions_and_Team_Deletion")
    return dict(m=m, mlo=mlo, mhi=mhi, spec_min=min(spec_vals), spec_max=max(spec_vals),
                spec_hi_max=max(float(r["ci_high"]) for r in specs),
                team_min=min(team_vals), team_max=max(team_vals))


if __name__ == "__main__":
    for f in (fig1, fig2, fig3, fig4, fig5):
        print(f.__name__, f())
