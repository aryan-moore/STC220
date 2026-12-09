"""Sections 05-08: raw results, adjusted results, validation/robustness, takeaways."""
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
from common import *  # noqa: F401,F403

SRC_P = "ResearchSummary/DATA/primary_results.csv"
SRC_R = "ResearchSummary/DATA/robustness_results.csv"
BANKS = (("two", "2 challenges left"), ("one", "1 challenge left"))
KEY = {"Batting": "bat", "Fielding": "def"}


def marker(ax, x, y, role, filled, s=170, z=4):
    c, m, _ = ROLE[role]
    ax.scatter([x], [y], marker=m, s=s, color=c if filled else "white", edgecolor=c, lw=2.4, zorder=z)


def interval(ax, lo, hi, y, color, lw=3.2, horiz=True):
    if horiz:
        ax.plot([lo, hi], [y, y], color=color, lw=lw, solid_capstyle="butt", zorder=3)
        for v in (lo, hi):
            ax.plot([v, v], [y - 0.09, y + 0.09], color=color, lw=lw * 0.6, zorder=3)
    else:
        ax.plot([y, y], [lo, hi], color=color, lw=lw, solid_capstyle="butt", zorder=3)
        for v in (lo, hi):
            ax.plot([y - 0.05, y + 0.05], [v, v], color=color, lw=lw * 0.6, zorder=3)


def rate_rows(prefix, figid):
    out = []
    for role in ("Batting", "Fielding"):
        for b, lab in BANKS:
            e, lo, hi = D.p(f"{prefix}_{KEY[role]}_{b}")
            log(figid, f"{role} {lab} request probability (%)", e, lo, hi, f"{SRC_P} {prefix}_{KEY[role]}_{b}")
            out.append((role, b, lab, e, lo, hi))
    return out


# =============================================================== 05 RAW
def s05A():
    data = rate_rows("Raw_observed", "05A")
    fig = new_fig("Observed rates · development sample",
                  "Raw challenge-request rates by role and inventory",
                  "Requests per adverse called pitch, with 95% intervals · 1,339 games")
    ax = fig.add_axes([0.34, 0.13, 0.55, 0.60])
    clean(ax)
    ax.set_xlim(0, 6); ax.set_ylim(-0.3, 4.9)
    ys = [4.0, 3.0, 1.4, 0.4]
    for (role, b, lab, e, lo, hi), y in zip(data, ys):
        c = ROLE[role][0]
        interval(ax, lo, hi, y, c)
        marker(ax, e, y, role, b == "one")
        ax.text(hi + 0.15, y, f"{e:.2f}%", va="center", fontsize=FS["label"] - 1, fontweight="bold", color=INK)
        fig.text(0.10, fig_y(fig, ax, y), lab, va="center", fontsize=FS["note"], color=INK)
    ax.set_xlim(0, 6); ax.set_ylim(-0.3, 4.9); ax.set_yticks([])
    pct_axis(ax.xaxis, [0, 1, 2, 3, 4, 5, 6])
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    for role, y in (("Batting", 4.62), ("Fielding", 2.02)):
        fig.text(0.045, fig_y(fig, ax, y), ("● " if role == "Batting" else "■ ") + role,
                 fontsize=FS["label"], fontweight="bold", color=INK, va="center")
    fig.text(0.34, 0.035, "Hollow = 2 left · filled = 1 left", fontsize=FS["small"], color=INK2)
    save(fig, "05", "05A_Raw_Rates_with_Intervals")


def s05B():
    data = rate_rows("Raw_observed", "05B")
    fig = new_fig("Observed rates · development sample",
                  "Raw rates: fielding falls, batting barely moves",
                  "Same rates as connected pairs, 95% intervals · axis starts at 0")
    ax = fig.add_axes([0.10, 0.12, 0.56, 0.62])
    clean(ax, left=False)
    for role in ("Batting", "Fielding"):
        c = ROLE[role][0]
        pts = [(0 if b == "two" else 1, e, lo, hi) for r, b, _, e, lo, hi in data if r == role]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=c, lw=3, zorder=2)
        for x, e, lo, hi in pts:
            interval(ax, lo, hi, x, c, lw=2.4, horiz=False)
            marker(ax, x, e, role, x == 1, s=190)
        e2, e1 = pts[0][1], pts[1][1]
        ax.text(-0.09, e2, f"{e2:.1f}%", ha="right", va="center", fontsize=FS["label"] - 1, fontweight="bold", color=INK)
        ax.text(1.09, e1, f"{e1:.1f}%", ha="left", va="center", fontsize=FS["label"] - 1, fontweight="bold", color=INK)
        ax.text(1.42, e1, role, ha="left", va="center", fontsize=FS["label"], fontweight="bold", color=c)
    ax.set_xlim(-0.45, 1.85); ax.set_ylim(0, 6)
    pct_axis(ax.yaxis, [0, 2, 4, 6])
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.set_xticks([0, 1], ["2 challenges\nleft", "1 challenge\nleft"], fontsize=FS["tick"], color=INK)
    # side note box
    fig.text(0.72, 0.56, "Batting", fontsize=FS["note"], fontweight="bold", color=INK)
    fig.text(0.72, 0.51, "slight, uncertain rise", fontsize=FS["note"], color=INK2)
    fig.text(0.72, 0.40, "Fielding", fontsize=FS["note"], fontweight="bold", color=INK)
    fig.text(0.72, 0.35, "clear decline", fontsize=FS["note"], color=INK2)
    fig.text(0.72, 0.22, "Before any adjustment", fontsize=FS["small"], color=INK2, style="italic")
    save(fig, "05", "05B_Within_Role_Slope_Chart")


def s05C():
    fig = new_fig("Observed differences · development sample",
                  "Change in raw rate, 2 left → 1 left",
                  "Percentage points, with 95% intervals")
    ax = fig.add_axes([0.25, 0.20, 0.62, 0.50])
    clean(ax)
    ax.set_xlim(-1.0, 1.0); ax.set_ylim(-0.5, 1.6)
    for role, y in (("Batting", 1.0), ("Fielding", 0.0)):
        e, lo, hi = D.p(f"Raw_observed_{KEY[role]}_RD")
        log("05C", f"{role} raw RD (pp)", e, lo, hi, f"{SRC_P} Raw_observed_{KEY[role]}_RD")
        c = ROLE[role][0]
        interval(ax, lo, hi, y, c, lw=4)
        marker(ax, e, y, role, True, s=230)
        ax.text(e, y + 0.24, f"{e:+.2f} pts".replace("-", "−"), ha="center", va="bottom", fontsize=FS["label"],
                fontweight="bold", color=INK, bbox=dict(fc="white", ec="none", pad=1), zorder=5)
        ax.text(e, y - 0.22, f"95% CI {lo:+.2f} to {hi:+.2f}".replace("-", "−"), ha="center", va="top",
                fontsize=FS["small"], color=INK2, bbox=dict(fc="white", ec="none", pad=1), zorder=5)
        fig.text(0.045, fig_y(fig, ax, y), ("● " if role == "Batting" else "■ ") + role, fontsize=FS["label"],
                 fontweight="bold", color=INK, va="center")
    ax.axvline(0, color=INK3, lw=1.8, ls=(0, (4, 3)), zorder=1)
    ax.text(0, 1.62, "0 = no change", ha="center", fontsize=FS["small"], color=INK2)
    ax.set_xlim(-1.0, 1.0); ax.set_ylim(-0.5, 1.6); ax.set_yticks([])
    ax.set_xticks([-1, -0.5, 0, 0.5, 1], ["−1.0", "−0.5", "0", "+0.5", "+1.0"])
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    fig.text(0.045, 0.075, "Batting interval includes 0: the raw rise is not established.",
             fontsize=FS["note"], color=INK)
    save(fig, "05", "05C_Raw_Rate_Differences")


# =============================================================== 06 ADJUSTED
def s06A():
    data = rate_rows("Adjusted_full_role", "06A")
    fig = new_fig("Model-adjusted estimates · development sample",
                  "After adjustment, both roles request less with 1 left",
                  "Model-based probabilities (not observed frequencies), 95% intervals")
    ax = fig.add_axes([0.10, 0.12, 0.84, 0.60])
    clean(ax)
    xs = [0, 1, 2.6, 3.6]
    for (role, b, lab, e, lo, hi), x in zip(data, xs):
        c = ROLE[role][0]
        interval(ax, lo, hi, x, c, lw=2.6, horiz=False)
        marker(ax, x, e, role, b == "one", s=220)
        ax.text(x + (0.12 if b == "one" else -0.12), e, f"{e:.2f}%", ha="left" if b == "one" else "right",
                va="center", fontsize=FS["label"] - 1, fontweight="bold", color=INK)
    for role, x0 in (("Batting", 0), ("Fielding", 2.6)):
        e2 = next(d[3] for d in data if d[0] == role and d[1] == "two")
        e1 = next(d[3] for d in data if d[0] == role and d[1] == "one")
        ax.annotate("", xy=(x0 + 0.86, e1 + 0.12), xytext=(x0 + 0.14, e2 - 0.08),
                    arrowprops=dict(arrowstyle="-|>", color=ROLE[role][0], lw=1.8, mutation_scale=16), zorder=2)
        ax.text(x0 + 0.5, 6.25, role, ha="center", fontsize=FS["label"] + 1, fontweight="bold", color=INK)
    ax.set_xlim(-0.5, 4.3); ax.set_ylim(0, 6.6)
    pct_axis(ax.yaxis, [0, 2, 4, 6])
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.set_xticks(xs, ["2 left", "1 left", "2 left", "1 left"], fontsize=FS["tick"], color=INK)
    save(fig, "06", "06A_Adjusted_Probabilities")


def s06B():
    fig = new_fig("Model-adjusted estimates · development sample",
                  "Similar absolute declines, different relative declines",
                  "Change from 2 left to 1 left, with 95% intervals")
    panels = (("Absolute change", "percentage points", "RD", (-1.6, 0.25), [-1.5, -1.0, -0.5, 0], lambda v: f"{v:.1f}" if v else "0"),
              ("Relative change", "% of the 2-left rate", "RR_relative_reduction", (-50, 4), [-40, -20, 0], lambda v: f"{v:.0f}%" if v else "0"))
    for i, (name, unit, suffix, xl, ticks, fmt) in enumerate(panels):
        ax = fig.add_axes([0.20 + i * 0.41, 0.15, 0.33, 0.52])
        clean(ax)
        ax.set_xlim(*xl); ax.set_ylim(-0.5, 1.65)
        for role, y in (("Batting", 1.0), ("Fielding", 0.0)):
            e, lo, hi = D.p(f"Adjusted_full_role_{KEY[role]}_{suffix}")
            if suffix != "RD":                     # stored as reduction; plot as change
                e, lo, hi = -e, -hi, -lo
            log("06B", f"{role} adjusted {name}", e, lo, hi, f"{SRC_P} Adjusted_full_role_{KEY[role]}_{suffix}")
            c = ROLE[role][0]
            interval(ax, lo, hi, y, c, lw=4)
            marker(ax, e, y, role, True, s=220)
            txt = f"{e:+.2f} pts" if suffix == "RD" else f"{e:+.0f}%"
            ax.text(e, y + 0.24, txt.replace("+", "").replace("-", "−"), ha="center", va="bottom",
                    fontsize=FS["label"] + 1, fontweight="bold", color=INK)
            if i == 0:
                fig.text(0.045, fig_y(fig, ax, y), ("● " if role == "Batting" else "■ ") + role,
                         fontsize=FS["label"], fontweight="bold", color=INK, va="center")
        ax.axvline(0, color=INK3, lw=1.8, ls=(0, (4, 3)))
        ax.set_xlim(*xl); ax.set_ylim(-0.5, 1.65); ax.set_yticks([])
        ax.set_xticks(ticks, [fmt(t).replace("-", "−") for t in ticks])
        ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
        fig.text(0.20 + i * 0.41, 0.745, name, fontsize=FS["label"], fontweight="bold", color=INK)
        fig.text(0.20 + i * 0.41, 0.705, unit, fontsize=FS["small"], color=INK2)
    fig.text(0.045, 0.045, "Fielding starts from a lower rate, so a similar drop is a larger share.",
             fontsize=FS["note"], color=INK)
    save(fig, "06", "06B_Absolute_vs_Relative_Change")


def s06C():
    fig = new_fig("Model estimate · development sample",
                  "Fielding's inventory association is more downward",
                  "Fielding-to-batting odds-ratio ratio, 95% intervals")
    ax = fig.add_axes([0.40, 0.24, 0.44, 0.43])
    clean(ax)
    ratio_axis(ax)
    ax.set_ylim(-0.5, 1.6)
    rows_ = (("Raw_role_contrast", "Before adjustment", "observed rates only"),
             ("Historical_adjusted_primary", "After context adjustment", "main model"))
    for (rid, lab, sub), y in zip(rows_, (1.0, 0.0)):
        e, lo, hi = D.p(rid)
        log("06C", lab + " OR ratio", e, lo, hi, f"{SRC_P} {rid}")
        w = 4 if y == 0 else 3
        ax.plot([lo, hi], [y, y], color=NEUT if y == 0 else INK3, lw=w, solid_capstyle="round", zorder=2)
        ax.scatter([e], [y], s=260 if y == 0 else 190, marker="D", color=NEUT if y == 0 else "white",
                   edgecolor=NEUT if y == 0 else INK2, lw=2.2, zorder=3)
        ax.text(e, y + 0.22, f"{e:.2f}", ha="center", va="bottom", fontsize=FS["label"] + 2, fontweight="bold", color=INK)
        ax.text(e, y - 0.2, f"95% CI {lo:.2f}–{hi:.2f}", ha="center", va="top", fontsize=FS["small"], color=INK2)
        fig.text(0.045, fig_y(fig, ax, y) + 0.025, lab, fontsize=FS["label"], fontweight="bold", color=INK, va="center")
        fig.text(0.045, fig_y(fig, ax, y) - 0.03, sub, fontsize=FS["small"], color=INK2, va="center")
    ax.set_ylim(-0.5, 1.6); ax.set_yticks([])
    null_line(ax, 1.62)
    fig.text(0.045, 0.085, "Odds-ratio ratio < 1: fielding's 1-vs-2 change is more downward than batting's.",
             fontsize=FS["note"], color=INK)
    fig.text(0.045, 0.035, "A different scale from the 21% / 40% probability declines.",
             fontsize=FS["note"], color=INK2)
    save(fig, "06", "06C_Odds_Ratio_Ratio_Role_Contrast")


# =============================================================== 07 VALIDATION / ROBUSTNESS
def s07A():
    dv, hv = D.hv_dev, D.hv_hold
    fig = new_fig("Frozen validation · run once",
                  "The association reappeared in 483 reserved games",
                  "Fielding-to-batting odds-ratio ratio, identical frozen model and inference")
    ax = fig.add_axes([0.40, 0.22, 0.44, 0.45])
    clean(ax)
    ratio_axis(ax)
    ax.set_ylim(-0.55, 1.6)
    rows_ = ((dv, "Development (matched)", "1,339 games · 188,046 calls", False),
             (hv, "Reserved validation", "483 games · 67,743 calls", True))
    for (r, lab, sub, hold), y in zip(rows_, (1.0, 0.0)):
        e, lo, hi, p = (float(r[k]) for k in ("OR_ratio", "low", "high", "p_two_sided"))
        log("07A", lab + " OR ratio", e, lo, hi, "HoldoutValidation/tables/" + ("holdout_primary.csv" if hold else "development_comparator.csv"))
        ax.plot([lo, hi], [y, y], color=NEUT, lw=4, solid_capstyle="round", zorder=2)
        ax.scatter([e], [y], s=280, marker="D", color="white" if hold else NEUT, edgecolor=NEUT, lw=2.6, zorder=3)
        ax.text(e, y + 0.22, f"{e:.2f}", ha="center", va="bottom", fontsize=FS["label"] + 3, fontweight="bold", color=INK)
        ax.text(e, y - 0.2, f"95% CI {lo:.2f}–{hi:.2f}", ha="center", va="top", fontsize=FS["small"], color=INK2)
        fig.text(0.045, fig_y(fig, ax, y) + 0.027, lab, fontsize=FS["label"], fontweight="bold", color=INK, va="center")
        fig.text(0.045, fig_y(fig, ax, y) - 0.03, sub, fontsize=FS["small"], color=INK2, va="center")
    ax.set_ylim(-0.55, 1.6); ax.set_yticks([])
    null_line(ax, 1.62)
    p = float(hv["p_two_sided"])
    fig.text(0.045, 0.085, f"Pre-set rule: whole interval below 1 → met  (reserved p = {p:.4f})",
             fontsize=FS["note"], color=INK, fontweight="bold")
    fig.text(0.045, 0.035, "Same 2026 season; not an independent new-season replication.",
             fontsize=FS["note"], color=INK2)
    save(fig, "07", "07A_Development_vs_Reserved_Validation")


def s07B():
    fig = new_fig("Sensitivity · selected specifications",
                  "Main result across model choices and checks",
                  "Ratio with 95% interval · log scale · full list in README")
    groups = [
        ("Development: model versions (odds-ratio ratio)", [
            ("rb", "fixed_specification_primary", "Main specification"),
            ("rb", "fixed_specification_no_history", "Without prior-review histories"),
            ("rb", "fixed_specification_participant_intercepts", "Player intercepts added"),
            ("rb", "fixed_specification_progression_context", "Extra game-progression terms"),
            ("rb", "fixed_specification_common_mask_refit", "Shared-support subset refit"),
            ("rb", "ladder_OR_L0", "No context adjustment")]),
        ("Reserved games (odds-ratio ratio)", [
            ("hv", None, "Frozen primary test"),
            ("rb", "holdout_auditor_multiway", "Auditor: wider uncertainty method")]),
        ("Different estimand (risk-ratio ratio)", [
            ("rb", "historical_H1_original", "Original smoother test, p = 0.144")]),
    ]
    ax = fig.add_axes([0.47, 0.07, 0.40, 0.68])
    clean(ax)
    ratio_axis(ax, 0.42, 1.25)
    y = 0
    ylabels = []
    for g, items in groups:
        y -= 0.35
        ylabels.append((y, g, True))
        y -= 0.85
        for kind, rid, lab in items:
            if kind == "hv":
                e, lo, hi = (float(D.hv_hold[k]) for k in ("OR_ratio", "low", "high"))
                src = "HoldoutValidation/tables/holdout_primary.csv"
            else:
                e, lo, hi = D.rb(rid)
                src = f"{SRC_R} {rid}"
            log("07B", lab, e, lo, hi, src)
            smoother = rid == "historical_H1_original"
            main = rid == "fixed_specification_primary" or kind == "hv"
            col = INK2 if smoother else NEUT
            ax.plot([lo, hi], [y, y], color=col, lw=3 if main else 2.2, zorder=2,
                    ls=(0, (3, 1.5)) if smoother else "-")
            ax.scatter([e], [y], s=150 if main else 95, marker="D", zorder=3,
                       color="white" if smoother else NEUT, edgecolor=col, lw=2)
            ax.text(1.27, y, f"{e:.2f}", ha="left", va="center", fontsize=FS["small"],
                    fontweight="bold" if main else "normal", color=INK, transform=ax.transData, clip_on=False)
            ylabels.append((y, lab, False))
            y -= 0.78
    ax.set_ylim(y + 0.3, 0.25); ax.set_yticks([])
    ax.axvline(1.0, color=INK3, lw=1.8, ls=(0, (4, 3)), zorder=1)
    for yy, lab, head in ylabels:
        fig.text(0.045 if head else 0.06, fig_y(fig, ax, yy), lab, va="center",
                 fontsize=FS["small"] + (0.5 if head else 0.5), fontweight="bold" if head else "normal",
                 color=INK if not head else INK2)
    save(fig, "07", "07B_Model_Sensitivity_Forest")


def s07C():
    m, mlo, mhi = D.p("Historical_adjusted_primary")
    teams = sorted(((r["result_id"].replace("delete_team_", ""), float(r["estimate"]))
                    for r in D.robust if r["result_id"].startswith("delete_team_")), key=lambda t: t[1])
    assert len(teams) == 30
    for t, v in teams:
        log("07C", f"drop team {t}", v, src=f"{SRC_R} delete_team_{t}")
    log("07C", "main OR ratio", m, mlo, mhi, f"{SRC_P} Historical_adjusted_primary")
    fig = new_fig("Influence check · development sample",
                  "No single team drives the result",
                  "Main estimate refit 30 times, each time leaving out one team")
    # top: full scale
    a = fig.add_axes([0.08, 0.53, 0.84, 0.17])
    clean(a)
    ratio_axis(a, 0.45, 1.2)
    a.set_ylim(-0.6, 0.8); a.set_yticks([])
    a.plot([mlo, mhi], [0, 0], color=NEUT, lw=4, solid_capstyle="round")
    a.scatter([m], [0], s=200, marker="D", color=NEUT, zorder=3)
    a.text(mhi * 1.02, 0, f"main {m:.2f} [{mlo:.2f}, {mhi:.2f}]", va="center", fontsize=FS["small"], color=INK2)
    a.axvline(1, color=INK3, lw=1.8, ls=(0, (4, 3)))
    a.text(1.0, 0.85, "1 = no role difference", ha="center", va="bottom", fontsize=FS["small"], color=INK2)
    lo_t, hi_t = teams[0][1], teams[-1][1]
    a.add_patch(Rectangle((lo_t, -0.45), hi_t - lo_t, 0.9, fc="none", ec=INK, lw=1.4, zorder=4))
    # bottom: zoom
    b = fig.add_axes([0.08, 0.11, 0.84, 0.25])
    clean(b)
    b.set_xlim(0.615, 0.675); b.set_ylim(-0.2, 1.6); b.set_yticks([])
    b.set_xticks([0.62, 0.63, 0.64, 0.65, 0.66, 0.67])
    b.grid(axis="x", color=GRID); b.set_axisbelow(True)
    # stack dots in 0.002-wide bins
    bins = {}
    for t, v in teams:
        k = round(v / 0.002)
        n = bins.get(k, 0); bins[k] = n + 1
        b.scatter([v], [0.15 + n * 0.32], s=95, color=NEUT, edgecolor="white", lw=1, zorder=3)
    b.axvline(m, color=NEUT, lw=1.6, ls=(0, (3, 2)), zorder=1)
    b.text(m, 1.58, f"main {m:.3f}", ha="center", va="bottom", fontsize=FS["small"], color=INK)
    b.annotate(f"{teams[0][0]} left out: {lo_t:.3f}", xy=(lo_t, 0.15), xytext=(lo_t, 1.05),
               ha="center", fontsize=FS["small"], color=INK2, arrowprops=dict(arrowstyle="-", color=INK3))
    b.annotate(f"{teams[-1][0]} left out: {hi_t:.3f}", xy=(hi_t, 0.15), xytext=(hi_t - 0.001, 1.05),
               ha="center", fontsize=FS["small"], color=INK2, arrowprops=dict(arrowstyle="-", color=INK3))
    # connectors from box to zoom
    for xv, xb in ((lo_t, 0.615), (hi_t, 0.675)):
        fx1 = fig.transFigure.inverted().transform(a.transData.transform((xv, -0.45)))
        fx2 = fig.transFigure.inverted().transform(b.transData.transform((xb, 1.6)))
        fig.lines.append(plt.Line2D([fx1[0], fx2[0]], [fx1[1], fx2[1] + 0.04], transform=fig.transFigure,
                                    color=INK3, lw=1, ls=(0, (2, 2))))
    fig.text(0.08, 0.025, "Zoom: each dot is one leave-one-team-out point estimate (no intervals; not a confidence range)",
             fontsize=FS["small"], color=INK, fontweight="bold")
    save(fig, "07", "07C_Leave_One_Team_Out")


# =============================================================== 08 TAKEAWAYS
def _mini_frame(fig, x, w):
    fig.patches.append(FancyBboxPatch((x, 0.06), w, 0.70, boxstyle="round,pad=0,rounding_size=0.012",
                                      transform=fig.transFigure, fc=PANEL, ec="none", zorder=0))


def s08A():
    fig = new_fig("Summary", "Three takeaways")
    cols = [0.035, 0.355, 0.675]
    w = 0.29
    heads = [("1", "Larger relative\ndecline in fielding"), ("2", "Context reverses\nraw batting pattern"),
             ("3", "Reappeared in\nreserved games")]
    notes = ["Adjusted, development model.\nBoth ≈ 1 point absolute.",
             "1-left batting chances come\nlater (inning 6.2 vs. 4.1).",
             "Odds-ratio ratio, same season.\nInterval entirely below 1."]
    for x, (n, h), note in zip(cols, heads, notes):
        _mini_frame(fig, x, w)
        fig.text(x + 0.02, 0.715, n, fontsize=FS["label"] + 8, fontweight="bold", color=INK3, va="center")
        fig.text(x + 0.06, 0.715, h, fontsize=FS["note"] + 1, fontweight="bold", color=INK, va="center", linespacing=1.1)
        fig.text(x + 0.02, 0.115, note, fontsize=FS["small"], color=INK2, va="center", linespacing=1.25)
    # mini 1: adjusted dumbbells
    a = fig.add_axes([cols[0] + 0.03, 0.29, w - 0.06, 0.32]); clean(a); a.set_zorder(3); a.patch.set_alpha(0)
    for role, y in (("Batting", 1), ("Fielding", 0)):
        e2 = D.p(f"Adjusted_full_role_{KEY[role]}_two")[0]; e1 = D.p(f"Adjusted_full_role_{KEY[role]}_one")[0]
        rel = D.p(f"Adjusted_full_role_{KEY[role]}_RR_relative_reduction")[0]
        c = ROLE[role][0]
        a.plot([e1, e2], [y, y], color=c, lw=3)
        marker(a, e2, y, role, False, s=110); marker(a, e1, y, role, True, s=110)
        a.text(e1 - 0.45, y, f"−{rel:.0f}%", ha="right", va="center", fontsize=FS["label"], fontweight="bold", color=INK)
        a.text(e2 + 0.3, y, role, ha="left", va="center", fontsize=FS["small"], color=INK2)
        log("08A", f"{role} adjusted relative decline", -rel, src=SRC_P)
    a.set_xlim(0, 7.2); a.set_ylim(-0.6, 1.6); a.set_yticks([]); pct_axis(a.xaxis, [0, 2, 4])
    a.tick_params(labelsize=FS["small"])
    # mini 2: reversal
    b = fig.add_axes([cols[1] + 0.05, 0.29, w - 0.09, 0.32]); clean(b); b.set_zorder(3); b.patch.set_alpha(0)
    for prefix, col, lab in (("Raw_observed", BAT_MID, "raw"), ("Adjusted_full_role", BAT, "adjusted")):
        e2, e1 = D.p(f"{prefix}_bat_two")[0], D.p(f"{prefix}_bat_one")[0]
        b.plot([0, 1], [e2, e1], color=col, lw=3, marker="o", ms=8)
        b.text(1.08, e1, lab, va="center", fontsize=FS["small"], color=INK)
    b.set_xlim(-0.2, 1.6); b.set_ylim(0, 6); pct_axis(b.yaxis, [0, 3, 6]); b.tick_params(labelsize=FS["small"])
    b.set_xticks([0, 1], ["2 left", "1 left"])
    # mini 3: intervals
    c3 = fig.add_axes([cols[2] + 0.03, 0.29, w - 0.06, 0.32]); clean(c3); c3.set_zorder(3); c3.patch.set_alpha(0)
    ratio_axis(c3, 0.45, 1.2); c3.tick_params(labelsize=FS["small"])
    for r, y, lab, fill in ((D.hv_dev, 1, "dev.", NEUT), (D.hv_hold, 0, "reserved", "white")):
        e, lo, hi = (float(r[k]) for k in ("OR_ratio", "low", "high"))
        c3.plot([lo, hi], [y, y], color=NEUT, lw=3)
        c3.scatter([e], [y], marker="D", s=110, color=fill, edgecolor=NEUT, lw=2, zorder=3)
        c3.text(e, y + 0.28, f"{e:.2f} {lab}", ha="center", fontsize=FS["small"], color=INK)
    c3.axvline(1, color=INK3, lw=1.5, ls=(0, (4, 3))); c3.set_ylim(-0.6, 1.7); c3.set_yticks([])
    save(fig, "08", "08A_Three_Key_Takeaways")


def s08B():
    fig = new_fig("Scientific boundaries", "What the evidence supports, and its limits")
    ax = canvas(fig)
    box(ax, 10, 41, 80, 8, "", fc=NEUT, ec=NEUT)
    ax.text(50, 45, "Supported: a conditional association, reappearing in reserved games",
            ha="center", va="center", fontsize=FS["note"] + 1, fontweight="bold", color="white")
    p = float(pick(D.robust, result_id="historical_H1_original")["p_value"])
    items = [("Observational data", ["Inventory is not assigned;", "it follows earlier reviews", "and game history."],
              "Association, not cause"),
             ("Method sensitivity", ["Original smoother test", f"not significant (p = {p:.3f}).", "Depends on model choices."],
              "Not every method agrees"),
             ("Same-season validation", ["Reserved games share", "season, teams, players;", "freeze was self-sealed."],
              "Not external replication")]
    for i, (h, lines, bottom) in enumerate(items):
        x = 2 + i * 33
        ax.plot([x + 15.5, x + 15.5], [41, 37], color=NEUT, lw=1.8)
        box(ax, x, 6, 31, 31, "", fc="white", ec=NEUT, lw=1.8)
        ax.text(x + 2, 32.6, h, fontsize=FS["label"] - 1, fontweight="bold", color=INK, va="center")
        for j, l in enumerate(lines):
            ax.text(x + 2, 26.6 - j * 3.6, l, fontsize=FS["small"] + 0.5, color=INK, va="center")
        ax.plot([x + 2, x + 29], [13.4, 13.4], color=LINE, lw=1)
        ax.text(x + 2, 9.6, bottom, fontsize=FS["note"], fontweight="bold", color=INK2, va="center")
    save(fig, "08", "08B_Limitations_Diagram")


def s08C():
    fig = new_fig("Future work · not yet done", "Validation roadmap")
    ax = canvas(fig)
    ax.plot([5, 95], [26, 26], color=LINE, lw=3, zorder=0)
    ax.plot([52, 95], [26, 26], color="white", lw=3.4, zorder=0)
    ax.plot([52, 95], [26, 26], color=INK3, lw=3, ls=(0, (2, 2)), zorder=0)
    nodes = [(12, "Development\nanalysis", ["1,339 games", "role × inventory model"], True),
             (36, "Frozen\nvalidation", ["483 reserved games", "pre-set criterion met"], True),
             (64, "New-season\nvalidation", ["next season's games", "same frozen model"], False),
             (88, "Strategic\nconsequences", ["value of a challenge", "quality of decisions"], False)]
    for x, h, lines, done in nodes:
        ax.add_patch(Circle((x, 26), 2.6, fc=NEUT if done else "white", ec=NEUT if done else INK2,
                            lw=2.2, ls="-" if done else (0, (2, 1.5)), zorder=3))
        if done:
            ax.text(x, 25.8, "✓", ha="center", va="center", color="white", fontsize=FS["note"], fontweight="bold", zorder=4)
        ax.text(x, 30.5, h, ha="center", va="bottom", linespacing=1.1, fontsize=FS["note"], fontweight="bold", color=INK if done else INK2)
        for j, l in enumerate(lines):
            ax.text(x, 18.6 - j * 3.6, l, ha="center", fontsize=FS["small"], color=INK2)
    for x0, x1, lab, done in ((3, 48, "This study (completed)", True), (52, 98, "Future work (proposed)", False)):
        ax.plot([x0, x0, x1, x1], [40.5, 42, 42, 40.5], color=NEUT if done else INK3, lw=1.6,
                ls="-" if done else (0, (3, 2)))
        ax.text((x0 + x1) / 2, 43.2, lab, ha="center", fontsize=FS["note"] + 1, fontweight="bold",
                color=INK if done else INK2)
    ax.text(50, 4, "Future steps are proposals, not findings.", ha="center", fontsize=FS["note"], color=INK2)
    save(fig, "08", "08C_Future_Validation_Roadmap")


ALL = [s05A, s05B, s05C, s06A, s06B, s06C, s07A, s07B, s07C, s08A, s08B, s08C]
