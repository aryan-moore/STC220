"""Build M2_Logistic_Regression_Actual: how logistic regression turns inputs into a probability.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/FinalMethodsFigures/scripts/build_m2_logistic.py

Conceptual Methods figure. The sigmoid is the textbook function p = 1/(1+e^-z) drawn on a generic
score axis; it is NOT fitted to, and contains no values from, the baseball data. No model is run.
Variable groups follow ResearchSummary/STATISTICAL_METHODS_REPORT.md section 4.
"""
import numpy as np
import matplotlib.pyplot as plt
from style import *  # noqa: F401,F403

plt.rcParams.update({
    "mathtext.fontset": "custom", "mathtext.rm": "Avenir Next", "mathtext.it": "Avenir Next:italic",
    "mathtext.bf": "Avenir Next:bold",
})

W, HC, TOP = 11.0, 5.05, 0.68


def txt(ax, x, y, s, fs=None, w="normal", c=INK, ha="left", va="center", **kw):
    kw.setdefault("zorder", 6)
    return ax.text(x, y, s, fontsize=fs or FS["note"], fontweight=w, color=c, ha=ha, va=va, **kw)


def inv_mark(ax, x, y, filled, r=0.085):
    ax.add_patch(Circle((x, y), r, fc=NEUT if filled else "white", ec=NEUT, lw=2.2, zorder=5))


def build():
    F = Fig(HC + TOP, "How the Model Works", None, w=W)
    ax = F.canvas(top=TOP)
    Y = lambda t: HC - t  # noqa: E731  (distance from canvas top -> data y)

    # ---------------------------------------------------------------- Panel 1: inputs
    ix, iw, bt, bb = 0.15, 3.65, 0.05, 5.0
    rbox(ax, ix, Y(bb), iw, bb - bt, fc="white", ec=NEUT, lw=2.4, r=0.1)
    txt(ax, ix + 0.22, Y(0.38), "Inputs", fs=FS["label"], w="bold")
    txt(ax, ix + 0.22, Y(0.86), "Main predictors", fs=FS["small"] + 1, w="bold")
    rows = ((1.28, "role", "Role: batting vs fielding"),
            (1.68, "inv", "Challenges left: 2 vs 1"),
            (2.08, "x", "Role × challenges left"))
    for t, kind, s in rows:
        y, gx = Y(t), ix + 0.38
        if kind == "role":
            role_glyph(ax, gx, y, "Batting", 0.085); role_glyph(ax, gx + 0.25, y, "Fielding", 0.085)
        elif kind == "inv":
            inv_mark(ax, gx, y, False); inv_mark(ax, gx + 0.25, y, True)
        else:
            txt(ax, gx + 0.125, y, "×", fs=FS["label"], w="bold", ha="center")
        txt(ax, ix + 0.8, y, s, fs=FS["small"] + 1, w="bold" if kind == "x" else "normal")
    ax.plot([ix + 0.22, ix + iw - 0.22], [Y(2.5)] * 2, color=LINE, lw=1.4)
    txt(ax, ix + 0.22, Y(2.9), "Game context", fs=FS["small"] + 1, w="bold", c=INK2)
    for i, s in enumerate(("Pitch location", "Ball–strike count", "Inning and game situation",
                           "Team and prior challenges")):
        txt(ax, ix + 0.38, Y(3.33 + i * 0.4), "–  " + s, fs=FS["small"] + 1, c=INK2)

    # ---------------------------------------------------------------- Panel 2: logistic regression
    lx, lw_ = 4.3, 3.45
    rbox(ax, lx, Y(bb), lw_, bb - bt, fc=PANEL, ec=NEUT, lw=2.8, r=0.1)
    txt(ax, lx + lw_ / 2, Y(0.38), "Logistic regression", fs=FS["label"], w="bold", ha="center")
    txt(ax, lx + lw_ / 2, Y(0.84), r"$p\ =\ \dfrac{1}{1 + e^{-z}}$", fs=FS["label"], ha="center")
    # sigmoid in real axes (figure-inch placement)
    pa = F.axes(lx + 0.75, TOP + 1.62, 2.45, 1.55)
    z = np.linspace(-6, 6, 300)
    pa.plot(z, 1 / (1 + np.exp(-z)), color=NEUT, lw=3.6, solid_capstyle="round", zorder=3)
    for v in (0, 1):
        pa.axhline(v, color=INK3, lw=1.1, ls=(0, (3, 2.5)), zorder=1)
    pa.set_xlim(-6, 6); pa.set_ylim(-0.06, 1.06)
    pa.set_yticks([0, 0.5, 1]); pa.set_yticklabels(["0", "0.5", "1"])
    pa.set_xticks([])
    for s in ("top", "right"):
        pa.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        pa.spines[s].set_color(INK3); pa.spines[s].set_linewidth(1.6)
    pa.tick_params(axis="y", labelsize=FS["small"] - 1, colors=INK2, length=5, width=1.4)
    pa.set_facecolor("none")
    pa.set_xlabel("Combined model score, z", fontsize=FS["small"] - 1, color=INK, labelpad=6)
    txt(ax, lx + 0.4, Y(1.45), "Estimated probability", fs=FS["small"] - 1)
    txt(ax, lx + lw_ / 2, Y(3.92), "Illustration only, not fitted to our data",
        fs=FS["small"] - 2.5, c=INK2, ha="center", style="italic")
    txt(ax, lx + lw_ / 2, Y(4.42), "Used because the outcome\nis yes / no: request or not",
        fs=FS["small"] - 1, w="bold", ha="center", linespacing=1.05)

    # inputs -> model arrow, labelled with the combined score
    ya = Y(2.5)
    arrow(ax, (ix + iw + 0.04, ya), (lx - 0.04, ya), lw=2.6, ms=18)
    txt(ax, (ix + iw + lx) / 2, ya + 0.26, "z", fs=FS["note"], w="bold", c=INK2, ha="center",
        style="italic")

    # ---------------------------------------------------------------- Panel 3: output + comparison
    ox, ow_ = 8.2, 2.65
    o1t, o1h = 0.75, 1.3
    yo = Y(o1t + o1h / 2)
    arrow(ax, (lx + lw_ + 0.04, yo), (ox - 0.04, yo), lw=2.6, ms=18)
    txt(ax, (lx + lw_ + ox) / 2, yo + 0.26, "p", fs=FS["note"], w="bold", c=INK2, ha="center",
        style="italic")
    rbox(ax, ox, Y(o1t + o1h), ow_, o1h, fc="white", ec=NEUT, lw=2.4, r=0.1)
    txt(ax, ox + ow_ / 2, yo + 0.22, "Predicted probability", fs=FS["small"], w="bold", ha="center")
    txt(ax, ox + ow_ / 2, yo - 0.2, "of a challenge request", fs=FS["small"], c=INK2, ha="center")
    o2t = o1t + o1h + 0.5
    arrow(ax, (ox + ow_ / 2, Y(o1t + o1h) - 0.04), (ox + ow_ / 2, Y(o2t) + 0.04), lw=2.6, ms=18)
    rbox(ax, ox, Y(bb), ow_, bb - o2t, fc=NEUT, ec=NEUT, lw=2.4, r=0.1)
    cx = ox + ow_ / 2
    txt(ax, cx, Y(o2t + 0.36), "Compare roles", fs=FS["note"] + 1, w="bold", c="white", ha="center")
    gy = Y(o2t + 0.82)
    for dx, role in ((-1.02, "Batting"), (0.17, "Fielding")):
        role_glyph(ax, cx + dx, gy, role, 0.1)
    txt(ax, cx - 0.85, gy, "batting", fs=FS["small"] - 1, c="white")
    txt(ax, cx + 0.34, gy, "fielding", fs=FS["small"] - 1, c="white")
    txt(ax, cx, Y(o2t + 1.22), "Is the 2 → 1 challenges-left\nassociation different\nfor the two roles?",
        fs=FS["small"] - 2, c="white", ha="center", va="top", linespacing=1.12)

    return F.save(".", "M2_Logistic_Regression_Actual")


if __name__ == "__main__":
    build()
