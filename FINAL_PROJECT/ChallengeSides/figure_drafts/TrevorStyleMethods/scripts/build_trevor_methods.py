"""Build the Trevor-style Methods figures M1-M4 (+ optional M5).

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/TrevorStyleMethods/scripts/build_trevor_methods.py

Concept diagrams only. No fitted values, intervals, or p-values appear (those belong in Results).
The one number shown, 483 reserved games, is read from the saved summary table. Wording follows
ResearchSummary/STATISTICAL_METHODS_REPORT.md. No model is fitted and the reserve is not reopened.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from style import *  # noqa: F401,F403

plt.rcParams.update({
    "mathtext.fontset": "custom", "mathtext.rm": "Avenir Next", "mathtext.it": "Avenir Next:italic",
    "mathtext.bf": "Avenir Next:bold", "mathtext.sf": "Avenir Next",
})


def canvas_fig(w, hc, title, sub=None):
    top = 0.95 if sub else 0.68
    F = Fig(hc + top, title, sub, w=w)
    ax = F.canvas(top=top)
    return F, ax, (lambda t: hc - t)


def txt(ax, x, y, s, fs=None, w="normal", c=INK, ha="left", va="center", **kw):
    kw.setdefault("zorder", 6)
    return ax.text(x, y, s, fontsize=fs or FS["note"], fontweight=w, color=c, ha=ha, va=va, **kw)


def inv_mark(ax, x, y, filled, r=0.1, color=NEUT):
    ax.add_patch(Circle((x, y), r, fc=color if filled else "white", ec=color, lw=2.4, zorder=5))


def elbow(ax, pts, color=NEUT, lw=2.2):
    xs, ys = zip(*pts[:-1])
    ax.plot(xs, ys, color=color, lw=lw, zorder=1)
    arrow(ax, pts[-2], pts[-1], color=color, lw=lw, ms=15)


def step_no(ax, x, y, n, r=0.17):
    ax.add_patch(Circle((x, y), r, fc=NEUT, ec=NEUT, zorder=5))
    txt(ax, x, y, str(n), fs=FS["small"], w="bold", c="white", ha="center")


# ======================================================================= M1
def m1():
    F, ax, Y = canvas_fig(6.6, 3.85, "Four Comparison Groups",
                          "Umpire calls against a side that could challenge")
    x0, cw, ch, g = 2.25, 2.0, 0.95, 0.12
    xs = (x0, x0 + cw + g)
    for x, filled, lab in ((xs[0], False, "2 left"), (xs[1], True, "1 left")):
        inv_mark(ax, x + 0.42, Y(0.2), filled, r=0.11)
        txt(ax, x + 0.65, Y(0.2), lab, fs=FS["label"] - 1, w="bold")
        txt(ax, x + cw / 2, Y(0.5), "challenges remaining", fs=FS["small"] - 2, c=INK2, ha="center")
    rows = (("Batting", "called strike", 0.75), ("Fielding", "called ball", 0.75 + ch + g))
    for role, sub, t in rows:
        c, _, lt = ROLE[role]
        role_glyph(ax, 0.32, Y(t + ch / 2), role, 0.12)
        txt(ax, 0.58, Y(t + 0.33), role, fs=FS["label"] - 1, w="bold")
        txt(ax, 0.58, Y(t + 0.66), sub, fs=FS["small"], c=INK2)
        for x, filled in zip(xs, (False, True)):
            rbox(ax, x, Y(t + ch), cw, ch, fc=lt if filled else "white", ec=c, lw=2.4, r=0.08)
            role_glyph(ax, x + cw / 2, Y(t + ch / 2), role, 0.17, filled=filled)
    bt = 0.75 + 2 * ch + g + 0.35
    bh = 0.62
    arrow(ax, (x0 + cw + g / 2, Y(bt - 0.33)), (x0 + cw + g / 2, Y(bt) + 0.02), lw=2.2, ms=15)
    rbox(ax, 0.2, Y(bt + bh), 6.2, bh, fc=NEUT, ec=NEUT, r=0.08)
    txt(ax, 3.3, Y(bt + bh / 2), "Outcome: did the team request a challenge?  yes / no",
        fs=FS["small"], w="bold", c="white", ha="center")
    return F.save("M1_Comparison_Groups", "M1_Four_Comparison_Groups")


# ======================================================================= M2
def m2():
    F, ax, Y = canvas_fig(10.5, 4.45, "How the Model Works")
    lx, lw_ = 0.2, 3.55
    # primary comparison
    pt, ph = 0.05, 1.7
    rbox(ax, lx, Y(pt + ph), lw_, ph, fc="white", ec=NEUT, lw=3.0)
    txt(ax, lx + 0.22, Y(pt + 0.3), "Primary comparison", fs=FS["note"] + 1, w="bold")
    r1, r2, r3 = pt + 0.73, pt + 1.1, pt + 1.47
    role_glyph(ax, lx + 0.33, Y(r1), "Batting", 0.09); role_glyph(ax, lx + 0.6, Y(r1), "Fielding", 0.09)
    txt(ax, lx + 0.85, Y(r1), "Batting or fielding", fs=FS["small"] + 1)
    inv_mark(ax, lx + 0.33, Y(r2), False, r=0.09); inv_mark(ax, lx + 0.6, Y(r2), True, r=0.09)
    txt(ax, lx + 0.85, Y(r2), "2 or 1 challenges left", fs=FS["small"] + 1)
    txt(ax, lx + 0.465, Y(r3), "×", fs=FS["label"], w="bold", ha="center")
    txt(ax, lx + 0.85, Y(r3), "Their interaction", fs=FS["small"] + 1, w="bold")
    # game context
    ctt, cth = 2.0, 2.1
    rbox(ax, lx, Y(ctt + cth), lw_, cth, fc=PANEL, ec=LINE, lw=1.6)
    txt(ax, lx + 0.22, Y(ctt + 0.3), "Game context", fs=FS["note"] + 1, w="bold", c=INK2)
    for i, s in enumerate(("Pitch location", "Ball–strike count", "Inning and game situation",
                           "Team and challenge history")):
        txt(ax, lx + 0.3, Y(ctt + 0.72 + i * 0.36), "–  " + s, fs=FS["small"] + 1, c=INK2)
    # model
    mx, mw, mt, mh = 4.5, 2.55, 0.65, 2.75
    ym = Y(mt + mh / 2)
    for t_a, t_b, col, lwid, dy in ((pt, pt + ph, NEUT, 2.6, 0.45), (ctt, ctt + cth, INK3, 2.0, -0.45)):
        yb = Y((t_a + t_b) / 2)
        elbow(ax, [(lx + lw_ + 0.03, yb), (lx + lw_ + 0.37, yb), (lx + lw_ + 0.37, ym + dy), (mx - 0.03, ym + dy)],
              color=col, lw=lwid)
    rbox(ax, mx, Y(mt + mh), mw, mh, fc="white", ec=NEUT, lw=3.0)
    txt(ax, mx + mw / 2, Y(mt + 0.38), "Logistic regression", fs=FS["note"] + 1, w="bold", ha="center")
    # S-curve illustration
    px0, px1 = mx + 0.55, mx + mw - 0.3
    py0, py1 = Y(mt + mh - 0.45), Y(mt + 0.85)
    ax.plot([px0, px0, px1], [py1 + 0.08, py0, py0], color=INK3, lw=1.6, zorder=3)
    for yy in (py0, py1):
        ax.plot([px0, px1], [yy, yy] if yy == py1 else [yy, yy], color=GRID if yy == py1 else INK3,
                lw=1.2, ls=(0, (3, 2)) if yy == py1 else "-", zorder=2)
    zz = np.linspace(-5, 5, 200)
    ax.plot(px0 + (zz + 5) / 10 * (px1 - px0), py0 + (1 / (1 + np.exp(-1.1 * zz))) * (py1 - py0),
            color=NEUT, lw=3.2, zorder=4)
    txt(ax, px0 - 0.1, py1, "1", fs=FS["small"], c=INK2, ha="right")
    txt(ax, px0 - 0.1, py0, "0", fs=FS["small"], c=INK2, ha="right")
    txt(ax, mx + mw / 2 + 0.12, py0 - 0.26, "probability stays 0 to 1", fs=FS["small"] - 2, c=INK2, ha="center")
    txt(ax, mx + mw / 2, Y(mt + mh + 0.32), "accounts for recorded\ndifferences only",
        fs=FS["small"] - 1, c=INK2, ha="center", va="top", linespacing=1.1)
    # outputs
    ox, ow_ = 7.7, 2.65
    o1t, o1h = 0.65, 1.15
    yo1 = Y(o1t + o1h / 2)
    arrow(ax, (mx + mw + 0.03, yo1), (ox - 0.03, yo1), lw=2.4, ms=17)
    rbox(ax, ox, Y(o1t + o1h), ow_, o1h, fc="white", ec=NEUT, lw=2.4)
    txt(ax, ox + ow_ / 2, yo1 + 0.17, "Estimated probability", fs=FS["small"], w="bold", ha="center")
    txt(ax, ox + ow_ / 2, yo1 - 0.2, "of a challenge request", fs=FS["small"], c=INK2, ha="center")
    o2t, o2h = o1t + o1h + 0.45, 1.45
    arrow(ax, (ox + ow_ / 2, Y(o1t + o1h) - 0.03), (ox + ow_ / 2, Y(o2t) + 0.03), lw=2.4, ms=17)
    rbox(ax, ox, Y(o2t + o2h), ow_, o2h, fc=NEUT, ec=NEUT, lw=2.4)
    yo2 = Y(o2t + o2h / 2)
    txt(ax, ox + ow_ / 2, yo2 + 0.38, "Compare roles", fs=FS["small"] + 1, w="bold", c="white", ha="center")
    txt(ax, ox + ow_ / 2, yo2 + 0.08, "2 → 1 association:\nfielding vs batting", fs=FS["small"] - 1,
        c="white", ha="center", va="top", linespacing=1.1)
    return F.save("M2_Statistical_Model", "M2_How_the_Model_Works")


# ======================================================================= M3
def m3():
    F, ax, Y = canvas_fig(7.6, 3.8, "Primary Comparison")
    W = 7.6
    txt(ax, W / 2, Y(0.62), r"$R\ =\ \dfrac{\mathrm{Fielding\ inventory\ odds\ ratio}}{\mathrm{Batting\ inventory\ odds\ ratio}}$",
        fs=FS["label"] + 1, ha="center")
    txt(ax, W / 2, Y(1.42), "Each odds ratio: odds of a request with 1 vs 2 challenges left, same context",
        fs=FS["small"] - 1, c=INK2, ha="center")
    # interpretation scale
    ly = Y(2.05)
    xl, xr, xc = 0.45, W - 0.45, W / 2
    ax.add_patch(Rectangle((xl, ly - 0.09), xc - xl, 0.18, fc=FLD_LT, ec="none", zorder=1))
    ax.plot([xl, xr], [ly, ly], color=NEUT, lw=2.4, zorder=2)
    for p, q in (((xl + 0.3, ly), (xl - 0.02, ly)), ((xr - 0.3, ly), (xr + 0.02, ly))):
        arrow(ax, p, q, lw=2.4, ms=15, z=2)
    ax.plot([xc, xc], [ly - 0.22, ly + 0.22], color=NEUT, lw=2.8, zorder=3)
    for x, head, body, ha in ((xl + 0.05, "R < 1", "fielding odds ratio smaller:\nstronger downward\nassociation for fielding", "left"),
                              (xc, "R = 1", "no difference\nbetween roles", "center"),
                              (xr - 0.05, "R > 1", "fielding odds ratio larger:\nstronger upward\nassociation for fielding", "right")):
        txt(ax, x, ly - 0.42, head, fs=FS["note"], w="bold", ha=ha)
        txt(ax, x, ly - 0.66, body, fs=FS["small"] - 2, c=INK2, ha=ha, va="top", linespacing=1.1)
    return F.save("M3_Primary_Comparison", "M3_Primary_Comparison")


# ======================================================================= M4
def m4():
    gh, oh, _ = D.totals("holdout_frozen")
    log("M4", "reserved games", gh, src="DATA/summary_statistics.csv holdout_frozen")
    F, ax, Y = canvas_fig(10.5, 4.45, "How We Tested the Findings")
    # development container
    dx, dw = 0.15, 6.85
    rbox(ax, dx, Y(4.4), dw, 4.35, fc="white", ec=INK3, lw=1.6, r=0.12)
    txt(ax, dx + 0.2, Y(0.3), "Development games", fs=FS["small"] + 1, w="bold", c=INK2)
    # stage 1
    s1x, s1w, st, sh = dx + 0.2, 2.95, 0.6, 3.6
    rbox(ax, s1x, Y(st + sh), s1w, sh, fc=PANEL, ec=NEUT, lw=2.2)
    step_no(ax, s1x + 0.33, Y(st + 0.36), 1)
    txt(ax, s1x + 0.6, Y(st + 0.36), "Measure uncertainty", fs=FS["small"], w="bold")
    rng = np.random.default_rng(7)
    for i, (ex, ey) in enumerate(((s1x + 0.72, Y(st + 1.55)), (s1x + 1.4, Y(st + 1.35)), (s1x + 2.05, Y(st + 1.6)))):
        ax.add_patch(Ellipse((ex, ey), 0.62, 0.95, angle=[-15, 10, -5][i], fc="white", ec=NEUT, lw=1.8, zorder=3))
        for _ in range(5):
            ax.add_patch(Circle((ex + rng.uniform(-0.15, 0.15), ey + rng.uniform(-0.3, 0.3)), 0.045,
                                fc=NEUT, ec="none", zorder=4))
    txt(ax, s1x + s1w / 2, Y(st + 2.3), "pitches grouped by game", fs=FS["small"] - 2, c=INK2, ha="center")
    txt(ax, s1x + s1w / 2, Y(st + 2.85), "Clustered 95%\nconfidence intervals", fs=FS["small"], w="bold",
        ha="center", linespacing=1.05)
    # stage 2
    s2x, s2w = s1x + s1w + 0.4, 2.95
    arrow(ax, (s1x + s1w + 0.03, Y(st + sh / 2)), (s2x - 0.03, Y(st + sh / 2)), lw=2.2, ms=15)
    rbox(ax, s2x, Y(st + sh), s2w, sh, fc=PANEL, ec=NEUT, lw=2.2)
    step_no(ax, s2x + 0.33, Y(st + 0.36), 2)
    txt(ax, s2x + 0.6, Y(st + 0.36), "Check alternatives", fs=FS["small"], w="bold")
    for i, s in enumerate(("Model specifications", "Leave one team out", "Eligibility rules",
                           "Bayesian team model", "Original smoother")):
        t = st + 0.85 + i * 0.53
        rbox(ax, s2x + 0.2, Y(t + 0.42), s2w - 0.4, 0.42, fc="white", ec=LINE, lw=1.2, r=0.06)
        txt(ax, s2x + 0.35, Y(t + 0.21), s, fs=FS["small"] - 1)
    # freeze arrow
    rx, rw = 7.8, 2.55
    ya = Y(st + sh / 2)
    arrow(ax, (dx + dw + 0.03, ya), (rx - 0.03, ya), lw=2.6, ms=18)
    txt(ax, (dx + dw + rx) / 2, ya + 0.25, "freeze", fs=FS["small"] - 2, w="bold", c=INK2, ha="center")
    # reserved container
    rbox(ax, rx, Y(4.4), rw, 4.35, fc="white", ec=NEUT, lw=2.4, ls=(0, (4, 2.5)), r=0.12)
    txt(ax, rx + 0.2, Y(0.3), f"{gh} reserved games", fs=FS["small"], w="bold", c=INK2)
    step_no(ax, rx + 0.38, Y(st + 0.36), 3)
    txt(ax, rx + 0.65, Y(st + 0.36), "Validate once", fs=FS["small"], w="bold")
    for i, (s, b) in enumerate((("Frozen primary\nprocedure", True), ("Pre-set rule:\n95% CI for R\nentirely below 1", False),
                                ("Same season,\nseparate games", False))):
        t = (st + 0.95, st + 1.95, st + 3.05)[i]
        txt(ax, rx + rw / 2, Y(t), s, fs=FS["small"] - (0 if b else 1), w="bold" if b else "normal",
            c=INK if b else INK2, ha="center", va="center", linespacing=1.1)
    return F.save("M4_Testing_Findings", "M4_How_We_Tested")


# ======================================================================= M5 (optional)
def m5():
    F, ax, Y = canvas_fig(10.5, 2.45, "Challenges Left Before Each Call")
    cols = ((False, "no request", None), (False, "requests;\ncall stands", "−1"), (True, "no request", None),
            (True, "requests;\ncall overturned", "kept"), (True, "no request", None))
    bw, gap, x0, t, bh = 1.6, 0.52, 0.2, 0.15, 1.75
    ax.plot([x0, x0 + 5 * bw + 4 * gap], [Y(t + bh + 0.35)] * 2, color=LINE, lw=1.4)
    for i, (filled, act, step) in enumerate(cols):
        x = x0 + i * (bw + gap)
        req = act.startswith("requests")
        rbox(ax, x, Y(t + bh), bw, bh, fc="white", ec=NEUT, lw=2.6 if req else 1.6)
        inv_mark(ax, x + 0.42, Y(t + 0.42), filled, r=0.12)
        txt(ax, x + 0.66, Y(t + 0.42), "2 left" if not filled else "1 left", fs=FS["note"], w="bold")
        txt(ax, x + bw / 2, Y(t + 1.17), act, fs=FS["small"] - 2.5, c=INK if req else INK2, ha="center",
            w="bold" if req else "normal", linespacing=1.05)
        txt(ax, x + bw / 2, Y(t + bh + 0.35), f"call {i + 1}", fs=FS["small"] - 2, c=INK2, ha="center",
            bbox=dict(fc="white", ec="none", pad=2))
        if i < 4:
            xa = x + bw
            arrow(ax, (xa + 0.04, Y(t + bh / 2)), (xa + gap - 0.04, Y(t + bh / 2)), lw=2.0, ms=14)
            if step:
                txt(ax, xa + gap / 2, Y(t + bh / 2) - 0.25, step, fs=FS["small"] - 2, w="bold", c=INK2, ha="center")
    return F.save("M5_Optional_Inventory_Timeline", "M5_Challenges_Left_Before_Each_Call")


if __name__ == "__main__":
    for f in (m1, m2, m3, m4, m5):
        f()
    print("done")
