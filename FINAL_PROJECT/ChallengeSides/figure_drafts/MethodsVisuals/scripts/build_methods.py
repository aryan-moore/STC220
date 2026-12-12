"""Build the five Methods visuals (A-E) and source_values.csv.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/MethodsVisuals/scripts/build_methods.py
Reads only saved, audited tables (via style.D). No model is fitted, no test is run, and the
consumed reserved sample is not reopened. Wording follows
ResearchSummary/STATISTICAL_METHODS_REPORT.md.
"""
import csv
import matplotlib.pyplot as plt
from style import *  # noqa: F401,F403

plt.rcParams.update({
    "mathtext.fontset": "custom", "mathtext.rm": "Avenir Next", "mathtext.it": "Avenir Next:italic",
    "mathtext.bf": "Avenir Next:bold", "mathtext.sf": "Avenir Next",
})

SRC_P = "ResearchSummary/DATA/primary_results.csv"
SRC_R = "ResearchSummary/DATA/robustness_results.csv"
SRC_M = "ResearchSummary/STATISTICAL_METHODS_REPORT.md"


# ------------------------------------------------------------------ helpers
def canvas_fig(w, hc, title, sub=None, top=None):
    top = top if top is not None else (1.0 if sub else 0.72)
    F = Fig(hc + top, title, sub, w=w)
    ax = F.canvas(top=top)
    return F, ax, (lambda t: hc - t)


def inv_mark(ax, x, y, filled, r=0.1, color=NEUT):
    ax.add_patch(Circle((x, y), r, fc=color if filled else "white", ec=color, lw=2.2, zorder=5))


def txt(ax, x, y, s, fs=None, w="normal", c=INK, ha="left", va="center", **kw):
    kw.setdefault("zorder", 6)
    return ax.text(x, y, s, fontsize=fs or FS["note"], fontweight=w, color=c, ha=ha, va=va, **kw)


def elbow(ax, pts, color=NEUT, lw=2.2):
    xs, ys = zip(*pts[:-1])
    ax.plot(xs, ys, color=color, lw=lw, zorder=1, solid_joinstyle="miter")
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ms=15)


# ======================================================================= A. workflow
def visA():
    gd, od, _ = D.totals("development_historical")
    gh, oh, _ = D.totals("holdout_frozen")
    log("A", "development games / opportunities", gd, od, "", "summary_statistics.csv development_historical")
    log("A", "reserved games / opportunities", gh, oh, "", "summary_statistics.csv holdout_frozen")
    F, ax, Y = canvas_fig(11.0, 5.45, "From MLB Pitches to Statistical Findings")
    cols = (0.2, 3.8, 7.4)
    cw, bh, gap = 3.4, 0.8, 0.3
    heads = (("Data preparation", "2026 regular season"),
             ("Analysis", f"{gd:,} games · {od:,} calls"),
             ("Validation", f"{gh:,} reserved games · {oh:,} calls"))
    for x, (h, s) in zip(cols, heads):
        txt(ax, x, Y(0.12), h, fs=FS["label"] - 1, w="bold")
        txt(ax, x, Y(0.45), s, fs=FS["small"] - 1, c=INK2)
        ax.plot([x, x + cw], [Y(0.68)] * 2, color=NEUT, lw=2.4)
    steps = (
        (0, ("Pitch-level data", "every tracked pitch")),
        (0, ("Eligible opportunities", "umpire calls against a side")),
        (0, ("Reconstruct inventory", "challenges left, each pitch")),
        (1, ("Calculate raw rates", "4 groups, unadjusted")),
        (1, ("Fit adjusted model", "logistic regression")),
        (1, ("Compare roles", "odds-ratio ratio, R")),
        (1, ("Test robustness", "alternative analyses")),
        (2, ("Freeze the analysis", "model + rule sealed")),
        (2, ("Validate once", "reserved games only")),
    )
    pos, row = [], {0: 0, 1: 0, 2: 0}
    t0 = 0.95
    for n, (c, (title, sub)) in enumerate(steps, 1):
        x = cols[c]
        t = t0 + row[c] * (bh + gap)
        row[c] += 1
        rbox(ax, x, Y(t + bh), cw, bh, fc="white", ls="-" if c < 2 else (0, (4, 2.5)), lw=2.0)
        ax.add_patch(Circle((x + 0.29, Y(t + bh / 2)), 0.16, fc=NEUT, ec=NEUT, zorder=4))
        txt(ax, x + 0.29, Y(t + bh / 2), str(n), fs=FS["small"], w="bold", c="white", ha="center")
        txt(ax, x + 0.56, Y(t + 0.27), title, fs=FS["note"], w="bold")
        txt(ax, x + 0.56, Y(t + 0.57), sub, fs=FS["small"], c=INK2)
        pos.append((x, t, c))
    for (x1, t1, c1), (x2, t2, c2) in zip(pos, pos[1:]):
        if c1 == c2:
            arrow(ax, (x1 + cw / 2, Y(t1 + bh) - 0.03), (x2 + cw / 2, Y(t2) + 0.03), lw=2.0, ms=14)
        else:
            xm = x1 + cw + (cols[c2] - x1 - cw) / 2
            elbow(ax, [(x1 + cw + 0.03, Y(t1 + bh / 2)), (xm, Y(t1 + bh / 2)), (xm, Y(t2 + bh / 2)),
                       (x2 - 0.03, Y(t2 + bh / 2))], lw=2.0)
    txt(ax, cols[2] + 0.05, Y(t0 + 2 * (bh + gap) + 0.02),
        "Same season. Kept out of all\ndevelopment model fits, but\nincluded in earlier full-season\nsummaries.",
        fs=FS["small"], c=INK2, va="top", linespacing=1.2)
    return F.save("A_Analysis_Workflow", "A_From_Pitches_to_Findings")


# ======================================================================= B. context adjustment
def visB():
    F, ax, Y = canvas_fig(11.0, 6.2, "Accounting for Game Context")
    lx, lw_ = 0.25, 4.65
    txt(ax, lx, Y(0.12), "Variables of interest", fs=FS["note"], w="bold")
    mt, mh = 0.38, 1.62
    rbox(ax, lx, Y(mt + mh), lw_, mh, fc="white", ec=NEUT, lw=2.8)
    r1, r2, r3 = mt + 0.33, mt + 0.8, mt + 1.27
    inv_mark(ax, lx + 0.3, Y(r1), False); inv_mark(ax, lx + 0.58, Y(r1), True)
    txt(ax, lx + 0.85, Y(r1), "Challenges left: 2 vs 1", fs=FS["note"])
    role_glyph(ax, lx + 0.3, Y(r2), "Batting", 0.1); role_glyph(ax, lx + 0.58, Y(r2), "Fielding", 0.1)
    txt(ax, lx + 0.85, Y(r2), "Role: batting vs fielding", fs=FS["note"])
    txt(ax, lx + 0.44, Y(r3), "×", fs=FS["label"], w="bold", ha="center")
    txt(ax, lx + 0.85, Y(r3), "Challenges left × role", fs=FS["note"], w="bold")
    ct = 2.3
    txt(ax, lx, Y(ct), "Game context adjusted for", fs=FS["note"], w="bold", c=INK2)
    chips = (("Pitch location", "distance to zone edge, height, side"),
             ("Ball–strike count", "all 12 counts"),
             ("Game situation", "inning, outs, runners, score, home, date"),
             ("Teams and players", "team, handedness, opponent's challenges"),
             ("Challenge history", "prior successes, opportunities, review gap"))
    chh, chg = 0.6, 0.12
    c0 = ct + 0.26
    for i, (h, d) in enumerate(chips):
        t = c0 + i * (chh + chg)
        rbox(ax, lx, Y(t + chh), lw_, chh, fc=PANEL, ec=LINE, lw=1.2, r=0.06)
        txt(ax, lx + 0.18, Y(t + 0.2), h, fs=FS["small"] + 1, w="bold")
        txt(ax, lx + 0.18, Y(t + 0.44), d, fs=FS["small"], c=INK2)
    cend = c0 + 5 * chh + 4 * chg
    bx = lx + lw_ + 0.12
    mx, mw = 5.55, 2.3
    my_t, my_h = 2.0, 1.9
    ym = Y(my_t + my_h / 2)
    for t_a, t_b, col, lwid, dy in ((mt, mt + mh, NEUT, 2.6, 0.35), (c0, cend, INK3, 2.0, -0.35)):
        ax.plot([bx, bx + 0.12, bx + 0.12, bx], [Y(t_a), Y(t_a), Y(t_b), Y(t_b)], color=col, lw=lwid)
        yb = Y((t_a + t_b) / 2)
        elbow(ax, [(bx + 0.12, yb), (bx + 0.3, yb), (bx + 0.3, ym + dy), (mx - 0.03, ym + dy)],
              color=col, lw=lwid)
    rbox(ax, mx, Y(my_t + my_h), mw, my_h, fc=PANEL, ec=NEUT, lw=2.8)
    txt(ax, mx + mw / 2, ym + 0.42, "Logistic\nregression", fs=FS["label"], w="bold", ha="center",
        linespacing=0.95)
    txt(ax, mx + mw / 2, ym - 0.42, "context terms fit\nseparately for\neach role", fs=FS["small"], c=INK2,
        ha="center", linespacing=1.05)
    txt(ax, mx + mw / 2, Y(my_t + my_h + 0.3), "Adjusts only for\nrecorded factors.\nNot proof of cause;\nother confounding\nmay remain.",
        fs=FS["small"], c=INK2, ha="center", va="top", linespacing=1.15)
    ox, ow_, oh = 8.35, 2.4, 1.25
    arrow(ax, (mx + mw + 0.03, ym), (ox - 0.03, ym), lw=2.4, ms=17)
    rbox(ax, ox, ym - oh / 2, ow_, oh, fc="white", ec=NEUT, lw=2.4)
    txt(ax, ox + ow_ / 2, ym + 0.2, "Estimated\nprobability", fs=FS["note"] + 1, w="bold", ha="center",
        linespacing=0.95)
    txt(ax, ox + ow_ / 2, ym - 0.38, "of a challenge request", fs=FS["small"], c=INK2, ha="center")
    ct2 = ym - oh / 2 - 0.42
    arrow(ax, (ox + ow_ / 2, ym - oh / 2 - 0.03), (ox + ow_ / 2, ct2 + 0.03), lw=2.4, ms=17)
    ch2 = 1.7
    rbox(ax, ox, ct2 - ch2, ow_, ch2, fc=NEUT, ec=NEUT, lw=2.4)
    txt(ax, ox + ow_ / 2, ct2 - 0.32, "Compare roles", fs=FS["note"] + 1, w="bold", c="white", ha="center")
    txt(ax, ox + ow_ / 2, ct2 - 0.62, "Does the 2 → 1\nassociation differ\nby role?",
        fs=FS["small"], c="white", ha="center", va="top", linespacing=1.1)
    return F.save("B_Context_Adjustment", "B_Accounting_for_Game_Context")


# ======================================================================= C. odds-ratio ratio
def visC():
    ob, obl, obh = D.p("scale_Batter")
    od, odl, odh = D.p("scale_Defense")
    r, rl, rh = D.p("Historical_adjusted_primary")
    near(od / ob, r, 5e-4, "OR_D/OR_B = R")
    log("C", "Batting conditional inventory OR", ob, obl, obh, f"{SRC_P} scale_Batter", f"{ob:.3f}")
    log("C", "Fielding conditional inventory OR", od, odl, odh, f"{SRC_P} scale_Defense", f"{od:.3f}")
    log("C", "Conditional OR ratio R", r, rl, rh, f"{SRC_P} Historical_adjusted_primary", f"{r:.3f}")
    F, ax, Y = canvas_fig(11.0, 5.25, "Comparing Inventory Effects Across Roles",
                          "Main model, development games")
    gx, cw, chh, cg = 1.75, 1.35, 0.95, 0.12
    xs = (gx, gx + cw + cg)
    t_hdr, rows_t = 0.1, (0.55, 0.55 + chh + cg)
    for x, lab, filled in ((xs[0], "2 left", False), (xs[1], "1 left", True)):
        inv_mark(ax, x + cw / 2 - 0.42, Y(t_hdr + 0.12), filled, r=0.09)
        txt(ax, x + cw / 2 - 0.25, Y(t_hdr + 0.12), lab, fs=FS["note"], w="bold")
    for (role, t) in zip(("Batting", "Fielding"), rows_t):
        c = ROLE[role][0]
        role_glyph(ax, 0.42, Y(t + chh / 2), role, 0.12)
        txt(ax, 0.65, Y(t + chh / 2), role, fs=FS["note"] + 1, w="bold")
        for x, filled in zip(xs, (False, True)):
            rbox(ax, x, Y(t + chh), cw, chh, fc=ROLE[role][2] if filled else "white", ec=c, lw=2.2, r=0.08)
            txt(ax, x + cw / 2, Y(t + 0.36), "odds of", fs=FS["small"], c=INK2, ha="center")
            txt(ax, x + cw / 2, Y(t + 0.64), "a request", fs=FS["small"], c=INK2, ha="center")
    ox, ow_ = xs[1] + cw + 0.45, 2.9
    for role, t, val, sym in (("Batting", rows_t[0], ob, r"$OR_{\mathrm{batting}}$"),
                              ("Fielding", rows_t[1], od, r"$OR_{\mathrm{fielding}}$")):
        c = ROLE[role][0]
        yc = Y(t + chh / 2)
        arrow(ax, (xs[1] + cw + 0.06, yc), (ox - 0.06, yc), color=c, lw=2.4, ms=16)
        rbox(ax, ox, yc - chh / 2, ow_, chh, fc="white", ec=c, lw=2.4)
        txt(ax, ox + 0.2, yc + 0.18, sym + f" = {val:.3f}", fs=FS["note"] + 1, w="bold")
        txt(ax, ox + 0.2, yc - 0.22, "odds 1 left ÷ odds 2 left", fs=FS["small"] - 1, c=INK2)
    rx = ox + ow_ + 0.4
    rw = 11.0 - 0.25 - rx
    t_top, t_bot = rows_t[0], rows_t[1] + chh
    yb_, yf_ = Y(rows_t[0] + chh / 2), Y(rows_t[1] + chh / 2)
    ax.plot([ox + ow_ + 0.06, ox + ow_ + 0.18, ox + ow_ + 0.18, ox + ow_ + 0.06], [yb_, yb_, yf_, yf_],
            color=NEUT, lw=2.2)
    arrow(ax, (ox + ow_ + 0.18, (yb_ + yf_) / 2), (rx - 0.05, (yb_ + yf_) / 2), lw=2.2, ms=15)
    rbox(ax, rx, Y(t_bot), rw, t_bot - t_top, fc=NEUT, ec=NEUT, lw=2.4)
    ymid = (yb_ + yf_) / 2
    txt(ax, rx + rw / 2, ymid + 0.48, r"$R = \dfrac{OR_{\mathrm{fielding}}}{OR_{\mathrm{batting}}}$",
        fs=FS["label"], c="white", ha="center")
    txt(ax, rx + rw / 2, ymid - 0.28, f"= {od:.3f} ÷ {ob:.3f}", fs=FS["small"], c="#dddddd", ha="center")
    txt(ax, rx + rw / 2, ymid - 0.72, f"= {r:.3f}", fs=FS["value"] + 4, w="bold", c="white", ha="center")
    lt = 2.95
    nl = F.axes(1.75, 1.0 + lt + 0.1, 9.0, 0.62)
    clean(nl)
    ratio_axis(nl, 0.42, 1.6, (0.5, 0.75, 1.0, 1.5))
    nl.grid(False)
    nl.set_ylim(-0.6, 0.6)
    nl.set_yticks([])
    nl.axvspan(0.42, 1.0, color=FLD_LT, alpha=0.55, lw=0, zorder=0)
    ref_v(nl, 1.0)
    nl.plot([rl, rh], [0, 0], color=NEUT, lw=LW["ci"], solid_capstyle="butt", zorder=3)
    for v in (rl, rh):
        nl.plot([v, v], [-0.22, 0.22], color=NEUT, lw=LW["cap"], zorder=3)
    nl.scatter([r], [0], marker="D", s=MS_D, color=NEUT, zorder=4)
    F.text(0.42, 1.0 + lt + 0.33, "Reading R", fs=FS["note"], weight="bold")
    F.text(0.42, 1.0 + lt + 0.6, "with 95% CI", fs=FS["small"] - 1, color=INK2)
    F.text(1.75 + 9.0 * 0.03, 1.0 + lt - 0.08, "R < 1: inventory association more negative for fielding",
           fs=FS["small"], color=INK)
    F.text(1.75 + 9.0 * 0.735, 1.0 + lt - 0.08, "R = 1: no difference", fs=FS["small"], color=INK)
    dt = 1.0 + lt + 1.58
    F.text(0.42, dt, r"odds $= p\,/\,(1-p)$.   Model:  logit$(p) = \alpha_{\mathrm{role}} + f_{\mathrm{role}}(\mathrm{context})"
           r" + \beta L + \gamma\, L \cdot \mathrm{Fielding}$,   so  $R = e^{\gamma}$.", fs=FS["small"] + 1, color=INK)
    F.text(0.42, dt + 0.38, "R compares odds within the same game context. It is not the −21% vs −40% average-probability change.",
           fs=FS["small"] - 1, color=INK2)
    return F.save("C_Odds_Ratio_Ratio", "C_Comparing_Inventory_Effects")


# ======================================================================= D. reliability
def visD():
    specs = [r for r in D.robust if r["result_id"].startswith("fixed_specification_")]
    assert len(specs) == 10
    sv = [float(r["estimate"]) for r in specs]
    assert all(float(r["ci_high"]) < 1 for r in specs)
    teams = [float(r["estimate"]) for r in D.robust if r["result_id"].startswith("delete_team_")]
    assert len(teams) == 30
    elig = D.rb("identified_position_exclusion_exclude_240_identified_position_player_calls")
    bay = D.rb("bayesian_hierarchy_same_data")
    sm = D.rb("historical_H1_original")
    smp = D.p_value(D.robust, "historical_H1_original")
    he, hl, hh, hp = D.frozen("hold")
    gh, oh, _ = D.totals("holdout_frozen")
    for q, v in (("10 fixed specifications min/max", (min(sv), max(sv))), ("30 team deletions min/max", (min(teams), max(teams)))):
        log("D", q, v[0], v[1], "", f"{SRC_R} fixed_specification_* / delete_team_*")
    log("D", "240-call eligibility exclusion", *elig, f"{SRC_R} identified_position_exclusion_*")
    log("D", "Bayesian team hierarchy (exp mean log contrast)", *bay, f"{SRC_R} bayesian_hierarchy_same_data")
    log("D", "Original smoother H1 RR ratio", *sm, f"{SRC_R} historical_H1_original", f"p = {smp:.3f}")
    log("D", "Reserved frozen OR ratio", he, hl, hh, "HoldoutValidation/tables/holdout_primary.csv", f"p = {hp:.4f}")
    log("D", "Wild cluster sign test p", 0.00025, src=f"{SRC_M} §11 (3,999 draws, 0 exceedances)")
    cols = (
        ("Statistical uncertainty", "how precise is R?", "-", (
            ("Clustered 95% CIs", "pitches in one game are\nnot independent"),
            ("Development CIs", "widest of game-only and\ngame + team / catcher /\npitcher clustering"),
            ("Reserved-test CIs", "clustered by game;\nset before access"),
            ("Cluster sign-flip test", "3,999 draws: p = 0.00025,\nthe smallest possible"))),
        ("Robustness", "same development games", "-", (
            ("10 alternative models", f"R from {min(sv):.3f} to {max(sv):.3f};\nall CIs below 1"),
            ("Stricter eligibility", f"240 calls removed:\nR = {elig[0]:.3f}"),
            ("Leave one team out", f"30 refits: R from\n{min(teams):.3f} to {max(teams):.3f}"),
            ("Bayesian team model", f"{bay[0]:.3f} [{bay[1]:.3f}, {bay[2]:.3f}]"),
            ("Original smoother", f"risk-ratio ratio {sm[0]:.3f};\np = {smp:.3f}, not significant"))),
        ("Reserved validation", f"{gh} games · {oh:,} calls", (0, (4, 2.5)), (
            ("Frozen procedure", "model and rule sealed\nbefore access; run once"),
            ("Decision rule", "entire 95% CI for R\nbelow 1"),
            ("Result: met", f"R = {he:.3f} [{hl:.3f}, {hh:.3f}]"),
            ("Scope", "tests R only, not the\n−21% / −40% changes"),
            ("Limits", "same season and teams;\nself-sealed protocol"))),
    )
    lh = 0.305
    def item_h(d):
        return 0.36 + lh * (d.count("\n") + 1) + 0.2
    H = 1.0 + max(sum(item_h(d) for _, d in c[3]) for c in cols) + 0.1
    foot = 0.45
    F, ax, Y = canvas_fig(11.0, H + foot, "Testing the Reliability of Our Findings")
    cx0, cw, cgap = 0.25, 3.43, 0.13
    for i, (head, sub, ls, items) in enumerate(cols):
        x = cx0 + i * (cw + cgap)
        rbox(ax, x, Y(H), cw, H - 0.05, fc="white", ec=NEUT, lw=2.2, ls=ls, r=0.1)
        txt(ax, x + 0.22, Y(0.38), head, fs=FS["note"] + 2, w="bold")
        txt(ax, x + 0.22, Y(0.7), sub, fs=FS["small"], c=INK2)
        ax.plot([x + 0.2, x + cw - 0.2], [Y(0.95)] * 2, color=LINE, lw=1.2)
        t = 1.12
        for title, detail in items:
            hilite = title == "Original smoother"
            txt(ax, x + 0.22, Y(t + 0.13), title, fs=FS["small"] + 1, w="bold")
            txt(ax, x + 0.22, Y(t + 0.3), detail, fs=FS["small"], c=INK if hilite else INK2, va="top",
                linespacing=1.15, w="bold" if hilite else "normal")
            t += item_h(detail)
    txt(ax, cx0, Y(H + 0.25), "Robustness and Bayesian checks reuse the development games: supporting evidence, not new samples.",
        fs=FS["small"] - 1, c=INK2)
    return F.save("D_Reliability_Checks", "D_Testing_Reliability")


# ======================================================================= E. observation variables
def visE():
    x1, x2, x3, xr = 0.25, 3.2, 8.95, 10.75
    groups = (
        ("Outcome", NEUT, (
            ("Challenge requested", "Side asked for an ABS review (successful or not)", "yes / no"),)),
        ("Main predictors", NEUT, (
            ("Role", "Called strike → batting side; called ball → fielding side", "role"),
            ("Challenges left", "Team's challenges remaining just before this pitch", "inv"),
            ("Challenges left × role", "Lets the 2 → 1 association differ by role", "interaction"))),
        ("Context covariates", INK3, (
            ("Pitch location", "Distance to zone edge, height, side, nearest edge", "splines + groups"),
            ("Count", "Balls and strikes", "categories"),
            ("Game situation", "Inning, outs, runners, score margin, home team, date", "mixed"),
            ("Teams and players", "Team, batter/pitcher hand, opponent's challenges left", "categories"),
            ("Challenge history", "Earlier successes, prior opportunities, gap since review", "log counts"))),
    )
    rh, gh_ = 0.46, 0.5
    H = sum(gh_ + rh * len(g[2]) + 0.12 for g in groups) + 0.45
    F, ax, Y = canvas_fig(11.0, H, "What We Measured for Each Pitch",
                          "One row = one umpire call against a side with ≥ 1 challenge left (innings 1–9)")
    t = 0.05
    for gname, gcol, rows_ in groups:
        txt(ax, x1, Y(t + 0.17), gname, fs=FS["note"], w="bold", c=gcol)
        ax.plot([x1, xr], [Y(t + 0.4)] * 2, color=gcol, lw=2.2)
        t += gh_
        for j, (var, defin, code) in enumerate(rows_):
            if j % 2 == 0:
                ax.add_patch(Rectangle((x1, Y(t + rh)), xr - x1, rh, fc=PANEL, ec="none", zorder=0))
            ym = Y(t + rh / 2)
            txt(ax, x1 + 0.15, ym, var, fs=FS["small"] + 1, w="bold")
            txt(ax, x2, ym, defin, fs=FS["small"])
            if code == "role":
                role_glyph(ax, x3 + 0.15, ym, "Batting", 0.1)
                txt(ax, x3 + 0.42, ym, "/", fs=FS["small"], c=INK2, ha="center")
                role_glyph(ax, x3 + 0.68, ym, "Fielding", 0.1)
            elif code == "inv":
                inv_mark(ax, x3 + 0.15, ym, False)
                txt(ax, x3 + 0.42, ym, "/", fs=FS["small"], c=INK2, ha="center")
                inv_mark(ax, x3 + 0.68, ym, True)
            else:
                txt(ax, x3, ym, code, fs=FS["small"], c=INK2)
            t += rh
        t += 0.12
    txt(ax, x1, Y(t + 0.2), "Context terms are estimated separately for batting and fielding.",
        fs=FS["small"], c=INK2)
    return F.save("E_Observation_Variables", "E_What_We_Measured")


ALL = [visA, visB, visC, visD, visE]

if __name__ == "__main__":
    D.verify()
    for f in ALL:
        f()
    with open(OUT / "scripts" / "source_values.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["figure", "quantity", "value", "low", "high", "shown_as", "source"])
        w.writeheader()
        w.writerows(LOG)
    print("verified; wrote", len(LOG), "source values")
