"""Build the seven poster-ready figures (6 main + 1 optional) and source_values.csv.

Run:  .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_figures.py
Inputs are read-only saved research tables (see style.py). No model is fitted, no test is run.
"""
import csv
from style import *  # noqa: F401,F403

SRC_P = "ResearchSummary/DATA/primary_results.csv"
SRC_R = "ResearchSummary/DATA/robustness_results.csv"
SRC_S = "ResearchSummary/DATA/summary_statistics.csv"
SRC_HV = "HoldoutValidation/tables/"
KEY = {"Batting": "bat", "Fielding": "def"}


# ======================================================================= 1. ABS challenge system
def fig1():
    """Simple left-to-right flowchart of one ABS challenge, with emphasized outcomes."""
    FW, HC, TOP = 11.5, 2.78, 0.08                  # figure width, canvas height, canvas top (in)
    F = Fig(HC + TOP, "", None, w=FW)          # no title: the poster heading labels it
    ax = F.canvas(top=TOP)
    sw, sh, ag = 1.72, 1.08, 0.3                   # step width/height, arrow gap
    ym = HC / 2                                     # flow centre line
    x = 0.15
    for i, label in enumerate(("Pitch is\nthrown", "Umpire calls\nball or strike",
                               "If a player\nchallenges", "ABS reviews\ntracked pitch")):
        rbox(ax, x, ym - sh / 2, sw, sh)
        ax.text(x + sw / 2, ym, label, ha="center", va="center", fontsize=FS["label"] - 3,
                fontweight="bold", color=INK, linespacing=0.95)
        if i < 3:
            arrow(ax, (x + sw + 0.04, ym), (x + sw + ag - 0.04, ym), lw=2.2, ms=15)
        x += sw + ag
    # fork to two stacked outcomes
    xe = x - ag                                     # right edge of last step
    ow, oh, og = 2.92, 1.22, 0.2
    ox = FW - 0.15 - ow
    yc = (ym + og / 2 + oh / 2, ym - og / 2 - oh / 2)
    xj = xe + 0.26
    ax.plot([xe + 0.04, xj], [ym, ym], color=NEUT, lw=2.4, zorder=1)
    ax.plot([xj, xj], [yc[1], yc[0]], color=NEUT, lw=2.4, zorder=1)
    for y in yc:
        arrow(ax, (xj, y), (ox - 0.04, y), lw=2.4, ms=17)
    for y, title, l1, l2 in ((yc[0], "Overturned", "Call is reversed", "Challenge kept"),
                             (yc[1], "Call stands", "Call is confirmed", "One challenge used")):
        rbox(ax, ox, y - oh / 2, ow, oh, fc=PANEL, lw=2.8)
        ax.text(ox + ow / 2, y + 0.3, title, ha="center", va="center",
                fontsize=FS["title"] - 4, fontweight="bold", color=INK)
        ax.text(ox + ow / 2, y - 0.07, l1, ha="center", va="center", fontsize=FS["small"], color=INK2)
        ax.text(ox + ow / 2, y - 0.35, l2, ha="center", va="center", fontsize=FS["label"] - 2,
                fontweight="bold", color=INK)
    return F.save("01_ABS_Challenge_System", "Fig1_ABS_Challenge_System")


# ======================================================================= 2. Data and study design
def fig2():
    gd, od, rd = D.totals("development_historical")
    gm, om, rm = D.totals("development_matched")
    gh, oh, rh = D.totals("holdout_frozen")
    for q, v in (("development games", gd), ("development opportunities (historical)", od),
                 ("development opportunities (cleaned, frozen comparison)", om),
                 ("reserved games", gh), ("reserved opportunities", oh)):
        log("Fig2", q, v, src=SRC_S)
    F = Fig(5.05, "From Pitches to Analysis Samples", "2026 MLB regular season, innings 1–9")
    ax = F.canvas(top=0.98)                         # height 4.07
    H = 4.07
    # ---- top row: three stages
    ty, th, tw = H - 1.42, 1.32, 3.15
    xs = (0.35, 3.93, 7.51)
    rbox(ax, xs[0], ty, tw, th)
    ax.text(xs[0] + tw / 2, ty + 0.86, "Recorded pitches", ha="center", va="center",
            fontsize=FS["label"] - 1, fontweight="bold", color=INK)
    ax.text(xs[0] + tw / 2, ty + 0.42, "every tracked pitch", ha="center", va="center",
            fontsize=FS["small"], color=INK2)
    rbox(ax, xs[1], ty, tw, th)
    ax.text(xs[1] + tw / 2, ty + 0.98, "Adverse umpire calls", ha="center", va="center",
            fontsize=FS["label"] - 1, fontweight="bold", color=INK)
    ax.text(xs[1] + tw / 2, ty + 0.58, "usable pitch data", ha="center", va="center",
            fontsize=FS["small"], color=INK2)
    ax.text(xs[1] + tw / 2, ty + 0.27, "≥ 1 challenge left", ha="center", va="center",
            fontsize=FS["small"], color=INK2)
    rbox(ax, xs[2], ty, tw, th)
    for role, yy, txt in (("Batting", ty + 0.90, "Batting: called strike"),
                          ("Fielding", ty + 0.42, "Fielding: called ball")):
        role_glyph(ax, xs[2] + 0.38, yy, role, 0.12)
        ax.text(xs[2] + 0.62, yy, txt, ha="left", va="center", fontsize=FS["note"], color=INK)
    for i in (0, 1):
        arrow(ax, (xs[i] + tw + 0.06, ty + th / 2), (xs[i + 1] - 0.06, ty + th / 2), lw=2.2, ms=16)
    # ---- split connector
    bt = 1.72                                       # top of bottom boxes
    dx0, dw, hx0, hw = 0.35, 5.0, 5.7, 4.96
    yj = ty - 0.36
    ax.plot([xs[2] + tw / 2] * 2, [ty, yj], color=NEUT, lw=2.2, zorder=1)
    ax.plot([dx0 + dw / 2, xs[2] + tw / 2], [yj, yj], color=NEUT, lw=2.2, zorder=1)
    for x in (dx0 + dw / 2, hx0 + hw / 2):
        arrow(ax, (x, yj), (x, bt + 0.05), lw=2.2, ms=16)
    ax.text(xs[2] + tw / 2 + 0.12, yj + 0.18, "split by game", ha="left", va="center",
            fontsize=FS["small"], color=INK2)
    # ---- development (one sample; cleaned version nested inside)
    bh = 1.62
    rbox(ax, dx0, bt - bh, dw, bh, fc=PANEL, ec=NEUT, lw=2.4)
    ax.text(dx0 + 0.25, bt - 0.33, "Development", ha="left", va="center", fontsize=FS["label"],
            fontweight="bold", color=INK)
    ax.text(dx0 + dw - 0.25, bt - 0.33, f"{gd:,} games", ha="right", va="center",
            fontsize=FS["label"] - 2, fontweight="bold", color=INK)
    ax.text(dx0 + 0.25, bt - 0.84, f"{od:,}", ha="left", va="center", fontsize=FS["value"] + 4,
            fontweight="bold", color=INK)
    ax.text(dx0 + 1.95, bt - 0.84, "opportunities", ha="left", va="center", fontsize=FS["note"], color=INK2)
    ax.plot([dx0 + 0.3, dx0 + 0.3], [bt - 1.17, bt - 1.45], color=INK3, lw=2)
    ax.text(dx0 + 0.45, bt - 1.31, f"cleaned: {om:,} for frozen comparison",
            ha="left", va="center", fontsize=FS["small"], color=INK2)
    # ---- reserved
    rbox(ax, hx0, bt - bh, hw, bh, fc="white", ec=NEUT, lw=2.4, ls=(0, (4, 2.5)))
    ax.text(hx0 + 0.25, bt - 0.33, "Reserved validation", ha="left", va="center", fontsize=FS["label"],
            fontweight="bold", color=INK)
    ax.text(hx0 + hw - 0.25, bt - 0.33, f"{gh:,} games", ha="right", va="center",
            fontsize=FS["label"] - 2, fontweight="bold", color=INK)
    ax.text(hx0 + 0.25, bt - 0.84, f"{oh:,}", ha="left", va="center", fontsize=FS["value"] + 4,
            fontweight="bold", color=INK)
    ax.text(hx0 + 1.68, bt - 0.84, "opportunities", ha="left", va="center", fontsize=FS["note"], color=INK2)
    ax.text(hx0 + 0.25, bt - 1.31, "held out; analyzed once", ha="left", va="center",
            fontsize=FS["small"], color=INK2)
    return F.save("02_Data_and_Methods", "Fig2_Data_and_Study_Design")


# ======================================================================= 3. Raw challenge behavior
def fig3():
    F = Fig(6.0, "Observed Challenge Rates",
            "Raw request rates before adjustment · development sample · 95% CIs")
    ax = F.axes(1.55, 1.25, 8.9, 4.05)
    clean(ax)
    ax.set_xlim(-0.62, 1.62)
    ax.set_ylim(0, 6.15)
    ann = {"Batting": (5.92, 5.42), "Fielding": (1.28, 0.78)}
    for role in ("Batting", "Fielding"):
        c = ROLE[role][0]
        pts = []
        for x, b in ((0, "two"), (1, "one")):
            e, lo, hi = D.p(f"Raw_observed_{KEY[role]}_{b}")
            log("Fig3", f"{role} raw request rate, {b} left (%)", e, lo, hi,
                f"{SRC_P} Raw_observed_{KEY[role]}_{b}", f"{e:.2f}%")
            pts.append((x, e, lo, hi))
        ax.plot([0, 1], [pts[0][1], pts[1][1]], color=c, lw=LW["conn"], zorder=2)
        for x, e, lo, hi in pts:
            ci_v(ax, lo, hi, x, c)
            role_marker(ax, x, e, role, filled=(x == 1))
        ax.text(-0.09, pts[0][1], f"{pts[0][1]:.2f}%", ha="right", va="center",
                fontsize=FS["value"], fontweight="bold", color=INK)
        ax.text(1.09, pts[1][1], f"{pts[1][1]:.2f}%", ha="left", va="center",
                fontsize=FS["value"], fontweight="bold", color=INK)
        d, dlo, dhi = D.p(f"Raw_observed_{KEY[role]}_RD")
        log("Fig3", f"{role} raw change 1 minus 2 (points)", d, dlo, dhi,
            f"{SRC_P} Raw_observed_{KEY[role]}_RD", f"{d:+.2f} [{dlo:+.2f}, {dhi:+.2f}]")
        y1, y2 = ann[role]
        ax.text(0.5, y1, role, ha="center", va="center", fontsize=FS["label"], fontweight="bold", color=c)
        ax.text(0.5, y2, m(f"{d:+.2f} points  [{dlo:+.2f}, {dhi:+.2f}]"), ha="center", va="center",
                fontsize=FS["note"], color=INK2)
    pct_axis(ax.yaxis, [0, 2, 4, 6])
    ax.grid(axis="y", color=GRID, lw=LW["grid"])
    ax.set_axisbelow(True)
    ax.set_ylabel("Requests per adverse call", fontsize=FS["note"], color=INK2, labelpad=12)
    ax.set_xticks([0, 1], ["2 challenges left", "1 challenge left"], fontsize=FS["tick"], color=INK)
    return F.save("03_Raw_Challenge_Behavior", "Fig3_Observed_Challenge_Rates")


# ======================================================================= 4. Inning composition
def fig4():
    F = Fig(5.85, "Teams Reach One Challenge Left Later in Games",
            "Batting opportunities by inning · development sample")
    ax = F.axes(1.45, 1.25, 9.15, 3.55)
    clean(ax)
    inn2, s2, n2 = D.inning_shares("Batter", "2.0")
    inn1, s1, n1 = D.inning_shares("Batter", "1.0")
    m2, m1 = D.mean_inning("Batter", "2.0"), D.mean_inning("Batter", "1.0")
    for i, a, b in zip(inn2, s2, s1):
        log("Fig4", f"Batting share of opportunities in inning {i}, 2 left / 1 left (%)", a, b, "",
            "ChallengeSides/tables/raw_inning_distribution.csv", f"{a:.1f}% / {b:.1f}%")
    log("Fig4", "Batting mean inning, 2 left", m2, src="explanatory_details.csv history_composition", shown=f"{m2:.1f}")
    log("Fig4", "Batting mean inning, 1 left", m1, src="explanatory_details.csv history_composition", shown=f"{m1:.1f}")
    log("Fig4", "Batting opportunities 2 left / 1 left", n2, n1, "", SRC_S)
    ax.plot(inn2, s2, color=BAT, lw=LW["conn"] - 0.6, zorder=2)
    ax.plot(inn1, s1, color=BAT, lw=LW["conn"], zorder=2)
    for x, y in zip(inn2, s2):
        role_marker(ax, x, y, "Batting", False, s=MS * 0.8)
    for x, y in zip(inn1, s1):
        role_marker(ax, x, y, "Batting", True, s=MS * 0.8)
    ax.set_xlim(0.55, 9.45)
    ax.set_ylim(0, 21.5)
    # direct series labels
    ax.text(1.32, s2[0] + 0.35, "2 challenges left", ha="left", va="bottom",
            fontsize=FS["label"], fontweight="bold", color=INK)
    ax.text(8.0, s1[7] + 1.15, "1 challenge left", ha="center", va="bottom",
            fontsize=FS["label"], fontweight="bold", color=INK)
    # mean innings
    for mv, lab, ha, dx in ((m2, f"2 left: mean {m2:.1f}", "right", -0.1),
                            (m1, f"1 left: mean {m1:.1f}", "left", 0.1)):
        ax.plot([mv, mv], [0, 5.6], color=NEUT, lw=2.0, ls=(0, (3, 2)), zorder=1)
        ax.text(mv + dx, 1.6, lab, ha=ha, va="center", fontsize=FS["note"], fontweight="bold", color=INK2)
    ax.set_xticks(range(1, 10))
    ax.set_xlabel("Inning", fontsize=FS["note"], color=INK2, labelpad=8)
    pct_axis(ax.yaxis, [0, 5, 10, 15, 20])
    ax.grid(axis="y", color=GRID, lw=LW["grid"])
    ax.set_axisbelow(True)
    ax.set_ylabel("Share of opportunities", fontsize=FS["note"], color=INK2, labelpad=12)
    return F.save("04_Inning_and_Context", "Fig4_Inning_Composition_Batting")


# ======================================================================= 5. Adjusted main result
def fig5():
    F = Fig(5.25, "Similar Absolute, Different Relative Declines",
            "Model-adjusted change from 2 to 1 challenge left · development sample · 95% CIs")
    panels = (("Absolute change", "percentage points", "RD", (-1.62, 0.12), [-1.5, -1.0, -0.5, 0],
               lambda v: "0" if v == 0 else m(f"{v:.1f}"), lambda e: m(f"{e:.2f} points")),
              ("Relative change", "% of the 2-left rate", "RR_relative_reduction", (-52, 3.2), [-40, -20, 0],
               lambda v: "0" if v == 0 else m(f"{v:.0f}%"), lambda e: m(f"{e:.0f}%")))
    rows_y = {"Batting": 1.0, "Fielding": 0.0}
    for i, (name, unit, suffix, xl, ticks, tfmt, vfmt) in enumerate(panels):
        left = 2.05 + i * 4.55
        ax = F.axes(left, 1.88, 3.95, 2.38)
        clean(ax)
        ax.set_xlim(*xl)
        ax.set_ylim(-0.36, 1.62)
        for role, y in rows_y.items():
            e, lo, hi = D.p(f"Adjusted_full_role_{KEY[role]}_{suffix}")
            if suffix != "RD":                       # stored as % reduction; plot as % change
                e, lo, hi = -e, -hi, -lo
            c = ROLE[role][0]
            log("Fig5", f"{role} adjusted {name.lower()}", e, lo, hi,
                f"{SRC_P} Adjusted_full_role_{KEY[role]}_{suffix}", vfmt(e))
            ci_h(ax, lo, hi, y, c)
            role_marker(ax, e, y, role, True)
            ax.text(e, y + 0.27, vfmt(e), ha="center", va="bottom", fontsize=FS["value"],
                    fontweight="bold", color=INK)
            if i == 0:
                tp = F.data_top(ax, y)
                role_glyph_fig(F, 0.55, tp, role)
                F.text(0.8, tp, role, fs=FS["label"], weight="bold")
        ref_v(ax, 0)
        ax.set_yticks([])
        ax.set_xticks(ticks, [tfmt(t) for t in ticks])
        ax.grid(axis="x", color=GRID, lw=LW["grid"])
        ax.set_axisbelow(True)
        F.text(left, 1.28, name, fs=FS["label"], weight="bold")
        F.text(left, 1.62, unit, fs=FS["small"], color=INK2)
    d, dlo, dhi = D.p("Adjusted_full_role_RD_difference")
    log("Fig5", "Fielding minus batting absolute change (points)", d, dlo, dhi,
        f"{SRC_P} Adjusted_full_role_RD_difference", f"{d:+.2f} [{dlo:+.2f}, {dhi:+.2f}]")
    F.text(2.05, 4.95, m(f"Fielding minus batting, absolute change: {d:+.2f} points [{dlo:+.2f}, {dhi:+.2f}]"),
           fs=FS["small"], color=INK2)
    return F.save("05_Adjusted_Main_Result", "Fig5_Absolute_vs_Relative_Decline")


def role_glyph_fig(F, x_in, top_in, role, size=0.12):
    """Role glyph placed in figure inches (for row labels outside axes)."""
    ax = F.f.add_axes([0, 0, 1, 1], zorder=-1)
    ax.set_xlim(0, F.w)
    ax.set_ylim(0, F.h)
    ax.set_aspect("equal")
    ax.axis("off")
    role_glyph(ax, x_in, F.h - top_in, role, size)


# ======================================================================= 6. Reserved validation
def fig6():
    F = Fig(5.45, "The Finding Reappeared in Reserved Games",
            "Fielding ÷ batting inventory odds-ratio ratio · conditional model · 95% CIs")
    ax = F.axes(3.75, 1.15, 6.75, 3.25)
    clean(ax)
    ratio_axis(ax, 0.45, 1.32, (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2))
    ax.set_ylim(-0.62, 2.05)
    rows_ = (("dev", 1.12, "Development", "1,339 games, cleaned", NEUT),
             ("hold", 0.0, "483 reserved games", None, "white"))
    for key, y, lab, sub, fill in rows_:
        e, lo, hi, p = D.frozen(key)
        src = SRC_HV + ("development_comparator.csv" if key == "dev" else "holdout_primary.csv")
        log("Fig6", f"{lab} odds-ratio ratio", e, lo, hi, src, f"{e:.3f} [{lo:.3f}, {hi:.3f}]")
        ax.plot([lo, hi], [y, y], color=NEUT, lw=LW["ci"] + 1, solid_capstyle="butt", zorder=2)
        for v in (lo, hi):
            ax.plot([v, v], [y - CAP, y + CAP], color=NEUT, lw=LW["cap"] + 0.4, zorder=2)
        ax.scatter([e], [y], s=MS_D * 1.25, marker="D", color=fill, edgecolor=NEUT, lw=2.8, zorder=3)
        ax.text(e, y + 0.24, f"{e:.3f}", ha="center", va="bottom", fontsize=FS["value"] + 2,
                fontweight="bold", color=INK)
        ax.text(e, y - 0.22, f"[{lo:.3f}, {hi:.3f}]", ha="center", va="top", fontsize=FS["note"], color=INK2)
        tp = F.data_top(ax, y)
        F.text(0.42, tp - 0.17, lab, fs=FS["label"], weight="bold")
        if key == "hold":
            log("Fig6", "Reserved two-sided p", p, src=src + " p_two_sided", shown=f"p = {p:.3f}")
            sub = f"same season · p = {p:.3f}"
        F.text(0.42, tp + 0.19, sub, fs=FS["small"], color=INK2)
    ref_v(ax, 1.0)
    ax.text(0.985, 1.92, "← more decline when fielding", ha="right", va="center",
            fontsize=FS["small"], color=INK2)
    ax.text(1.015, 1.92, "no difference", ha="left", va="center", fontsize=FS["small"], color=INK2)
    ax.set_yticks([])
    ax.set_xlabel("Odds-ratio ratio (log scale)", fontsize=FS["note"], color=INK2, labelpad=8)
    return F.save("06_Holdout_Validation", "Fig6_Reserved_Game_Validation")


# ======================================================================= 7. Robustness (optional)
def fig7():
    F = Fig(7.0, "Sensitivity to Analysis Choices",
            "Fielding ÷ batting ratio · 95% CIs · log scale")
    groups = (
        ("Development · odds-ratio ratio", (
            ("p", "Historical_adjusted_primary", "Main model", True),
            ("rb", "ladder_OR_L0", "No context adjustment", False),
            ("rb", "fixed_specification_progression_context", "Added game-progression terms", False),
            ("rb", "identified_position_exclusion_exclude_240_identified_position_player_calls",
             "Stricter eligibility screen", False))),
        ("Reserved games · odds-ratio ratio", (
            ("hv", None, "Frozen primary test", True),
            ("rb", "holdout_auditor_multiway", "Auditor's wider uncertainty", False))),
    )
    L, AW = 3.95, 3.75                               # axes left / width (in)
    ax = F.axes(L, 1.3, AW, 3.55)
    clean(ax)
    lo_x, hi_x = 0.45, 1.25
    ratio_axis(ax, lo_x, hi_x, (0.5, 0.75, 1.0))
    y, labels = 0.0, []
    for g, items in groups:
        labels.append((y, g, "head"))
        y -= 0.78
        for kind, rid, lab, main in items:
            if kind == "p":
                e, lo, hi = D.p(rid); src = f"{SRC_P} {rid}"
            elif kind == "hv":
                e, lo, hi, _ = D.frozen("hold"); src = SRC_HV + "holdout_primary.csv"
            else:
                e, lo, hi = D.rb(rid); src = f"{SRC_R} {rid}"
            log("Fig7", lab + " (odds-ratio ratio)", e, lo, hi, src, f"{e:.3f} [{lo:.3f}, {hi:.3f}]")
            ci_h(ax, lo, hi, y, NEUT, lw=LW["ci"] if main else LW["ci"] - 1.0, cap=0.13)
            ax.scatter([e], [y], s=MS_D if main else MS_D * 0.65, marker="D", color=NEUT,
                       edgecolor=NEUT, lw=2, zorder=4)
            labels.append((y, lab, "main" if main else "row"))
            labels.append((y, f"{e:.3f}  [{lo:.3f}, {hi:.3f}]", "val" + ("m" if main else "")))
            y -= 0.62
        y -= 0.18
    ax.set_ylim(y + 0.45, 0.38)
    ax.set_yticks([])
    ref_v(ax, 1.0)
    for yy, s, kind in labels:
        tp = F.data_top(ax, yy)
        if kind == "head":
            F.text(0.42, tp, s, fs=FS["small"], weight="bold", color=INK3)
        elif kind.startswith("val"):
            F.text(L + AW + 0.18, tp, s, fs=FS["small"], weight="bold" if kind == "valm" else "normal",
                   color=INK if kind == "valm" else INK2)
        else:
            F.text(0.62, tp, s, fs=FS["note"], weight="bold" if kind == "main" else "normal")
    # ---- separate panel: different estimand, its own axis
    sep = 5.42
    F.f.lines.append(plt.Line2D([0.42 / W, 1 - 0.42 / W], [F.y(sep)] * 2, transform=F.f.transFigure,
                                color=LINE, lw=1.2))
    F.text(0.42, sep + 0.3, "Different estimand · risk-ratio ratio", fs=FS["small"], weight="bold", color=INK3)
    bx = F.axes(L, sep + 0.6, AW, 0.5)
    clean(bx)
    ratio_axis(bx, lo_x, hi_x, (0.5, 0.75, 1.0))
    bx.set_ylim(-0.5, 0.5)
    bx.set_yticks([])
    e, lo, hi = D.rb("historical_H1_original")
    p = D.p_value(D.robust, "historical_H1_original")
    log("Fig7", "Original empirical smoother H1 (risk-ratio ratio)", e, lo, hi,
        f"{SRC_R} historical_H1_original", f"{e:.3f} [{lo:.3f}, {hi:.3f}], p = {p:.3f}")
    bx.plot([lo, hi], [0, 0], color=INK2, lw=LW["ci"] - 1.0, ls=(0, (2.5, 1.5)), zorder=3)
    for v in (lo, hi):
        bx.plot([v, v], [-0.22, 0.22], color=INK2, lw=LW["cap"], zorder=3)
    bx.scatter([e], [0], s=MS_D * 0.65, marker="D", color="white", edgecolor=INK2, lw=2, zorder=4)
    ref_v(bx, 1.0)
    tp = F.data_top(bx, 0)
    F.text(0.62, tp, "Original empirical smoother", fs=FS["note"])
    F.text(L + AW + 0.18, tp - 0.13, f"{e:.3f}  [{lo:.3f}, {hi:.3f}]", fs=FS["small"], color=INK2)
    F.text(L + AW + 0.18, tp + 0.17, f"p = {p:.3f}, not significant", fs=FS["small"], weight="bold", color=INK2)
    return F.save("07_Robustness_Optional", "Fig7_Sensitivity_Optional")


ALL = [fig1, fig2, fig3, fig4, fig5, fig6, fig7]

if __name__ == "__main__":
    D.verify()
    for f in ALL:
        f()
    with open(OUT / "scripts" / "source_values.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["figure", "quantity", "value", "low", "high", "shown_as", "source"])
        w.writeheader()
        w.writerows(LOG)
    print("verified; wrote", len(LOG), "source values")
