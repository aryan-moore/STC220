"""Two Methods figures (no titles/captions; poster supplies text):
  Fig1_Uncertainty_Robustness  - game-clustered inference + robustness methods
  Fig2_Reserved_Validation     - development -> frozen analysis -> reserved sample
Sample sizes are copied from existing outputs (no data are read):
  development comparator 1,339 games / 188,046 opportunities  (HoldoutValidation/TA_INTERPRETATION.md)
  reserved sample 483 games / 67,743 opportunities             (HoldoutValidation/START_HERE.md)

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/TestingMethodsFigures/scripts/build_testing_figures.py
"""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ["MPLCONFIGDIR"] = str(HERE / ".mplconfig")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

plt.rcParams.update({"font.family": ["Avenir Next", "Helvetica Neue", "Arial"], "svg.fonttype": "none",
                     "pdf.fonttype": 42, "mathtext.fontset": "stix"})
INK, INK2, INK3, RULE = "#1a1a1a", "#555555", "#8a8a8a", "#cfcfcf"
SLATE, SLATE_LT, BRICK = "#34495e", "#a3b1bf", "#a23b3b"
OUT = HERE.parent


def canvas(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def save(fig, stem):
    for ext in ("svg", "pdf", "png"):
        fig.savefig(OUT / f"{stem}.{ext}", dpi=300, facecolor="white")
    plt.close(fig)
    print("wrote", stem)


def down_arrow(ax, x, y0, y1):
    ax.add_patch(FancyArrowPatch((x, y0), (x, y1), arrowstyle="-|>", mutation_scale=13, lw=1.3, color=INK3))


# ============================================================ Figure 1
# Process diagrams checked against ResearchSummary/STATISTICAL_METHODS_REPORT.md sections 7, 9, 10, 12.
from matplotlib.patches import Rectangle
NODE, BLOCK, TEAL = "#e9edf1", "#f4f4f2", "#2a7f78"


def node(ax, xc, yc, w, h, txt, fs=9.8, bold=False, fc=NODE, ha="center"):
    ax.add_patch(Rectangle((xc - w / 2, yc - h / 2), w, h, fc=fc, ec="none", zorder=1))
    ax.text(xc if ha == "center" else xc - w / 2 + 0.12, yc, txt, fontsize=fs, color=INK, ha=ha, va="center",
            fontweight="bold" if bold else "normal", zorder=2)


def arr(ax, p0, p1, ms=10, lw=1.1):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms, lw=lw, color=INK3,
                                 shrinkA=0, shrinkB=0, zorder=3))


def seg(ax, xs, ys):
    ax.plot(xs, ys, color=INK3, lw=1.1, zorder=0, solid_capstyle="butt")


fig, ax = canvas(11.6, 5.25)
# ---------------- left: how uncertainty was estimated
CX = 2.85
node(ax, CX, 4.9, 3.6, 0.42, r"Fitted logistic regression:  $\hat\theta = \log\hat R$", bold=False)
arr(ax, (CX, 4.69), (CX, 4.43))
node(ax, CX, 4.22, 4.1, 0.42, r"Pitch-level contribution to uncertainty, $a_i$")
arr(ax, (CX, 4.01), (CX, 3.8))
ax.add_patch(Rectangle((0.6, 2.22), 4.5, 1.58, fc=BLOCK, ec="none", zorder=0))
rows = [(3.5, "Game 1", r"$a_1 + a_2 + a_3 + \cdots$", r"$U_1$"),
        (3.08, "Game 2", r"$a_j + a_{j+1} + \cdots$", r"$U_2$"),
        (2.5, r"Game $G$", r"$\cdots + a_n$", r"$U_G$")]
for y, g, terms, u in rows:
    ax.text(0.8, y, g, fontsize=9.5, fontweight="bold", color=INK2, va="center")
    ax.text(1.75, y, terms, fontsize=12, color=SLATE, va="center")
    arr(ax, (3.75, y), (4.3, y), ms=9)
    ax.text(4.42, y, u, fontsize=12.5, color=INK, va="center")
ax.text(1.0, 2.8, r"$\vdots$", fontsize=12, color=INK3, ha="center", va="center")
ax.text(4.52, 2.8, r"$\vdots$", fontsize=12, color=INK3, ha="center", va="center")
arr(ax, (CX, 2.22), (CX, 2.03))
node(ax, CX, 1.8, 3.9, 0.46, r"Cluster-robust variance:  $V = \frac{G}{G-1}\,\sum_{g=1}^{G} U_g^{\,2}$")
# development: four clustering choices, keep the largest
leaves = [(0.95, "Game"), (2.22, "Game + team"), (3.52, "Game + catcher"), (4.8, "Game + pitcher")]
seg(ax, [CX, CX], [1.57, 1.42]); seg(ax, [leaves[0][0], leaves[-1][0]], [1.42, 1.42])
for lx, lab in leaves:
    arr(ax, (lx, 1.42), (lx, 1.27), ms=8)
    node(ax, lx, 1.1, 1.2, 0.34, lab, fs=8.8, fc="white")
    ax.add_patch(Rectangle((lx - 0.6, 0.93), 1.2, 0.34, fc="none", ec=INK3, lw=0.8, zorder=2))
    seg(ax, [lx, lx], [0.93, 0.8])
seg(ax, [leaves[0][0], leaves[-1][0]], [0.8, 0.8])
arr(ax, (CX, 0.8), (CX, 0.62))
node(ax, CX, 0.42, 4.3, 0.4, r"Largest variance  $\rightarrow$  95% CI  (development)", bold=True)

ax.plot([5.75, 5.75], [0.2, 5.1], color=RULE, lw=1.0)

# ---------------- right: how robustness was tested
X0, X1 = 6.45, 11.3                      # branch-node extent
node(ax, 7.75, 4.9, 3.1, 0.42, r"Main fitted model:  $\hat R = e^{\hat\gamma}$", bold=True)
ax.text(X1 - 0.12, 4.52, "Estimand", fontsize=8.2, color=INK2, ha="right", va="center", fontstyle="italic")
branches = [("Alternative regression specifications", "change context predictors or functional forms; refit", r"$R$", SLATE),
            ("Eligibility restrictions", "drop position-player pitching and count anomalies; refit", r"$R$", SLATE),
            ("Leave-one-team-out", "remove each of 30 teams in turn; refit 30 times", r"$R$", SLATE),
            ("Bayesian hierarchical model", "30 team-level contrasts pooled toward a common mean", r"$e^{\mu}$", TEAL),
            ("Empirical smoothing", "local request rates by margin and inning; probability ratio", r"$Q$", BRICK)]
ys = [4.12, 3.5, 2.88, 2.26, 1.64]
SP = 6.2
seg(ax, [SP, SP], [4.69, ys[-1]])
for (t, sub, est, c), y in zip(branches, ys):
    arr(ax, (SP, y), (X0, y), ms=8)
    ax.add_patch(Rectangle((X0, y - 0.26), X1 - X0, 0.52, fc=NODE, ec="none", zorder=1))
    ax.add_patch(Rectangle((X0, y - 0.26), 0.05, 0.52, fc=c, ec="none", zorder=2))
    ax.text(X0 + 0.17, y + 0.1, t, fontsize=9.8, fontweight="bold", color=INK, va="center", zorder=2)
    ax.text(X0 + 0.17, y - 0.13, sub, fontsize=8.6, color=INK2, va="center", zorder=2)
    ax.text(X1 - 0.12, y, est, fontsize=13, color=c, ha="right", va="center", zorder=2)
# converge: each branch feeds the comparison
SP2 = X1 + 0.12
for y in ys:
    seg(ax, [X1, SP2], [y, y])
seg(ax, [SP2, SP2], [ys[0], 0.95])
node(ax, (X0 + X1) / 2, 0.95, X1 - X0, 0.42, "Compare estimates across methods", bold=True)
arr(ax, (SP2, 0.95), (X1, 0.95), ms=9)
ax.text((X0 + X1) / 2, 0.42, r"$R$: conditional odds-ratio ratio     $e^{\mu}$: pooled team-level ratio     "
        r"$Q$: ratio of probability ratios", fontsize=8.5, color=INK2, ha="center", va="center")
save(fig, "Fig1_Uncertainty_Robustness")

# ============================================================ Figure 2
fig, ax = canvas(3.3, 4.15)
COND = r"$\mathrm{Upper\ bound\ of\ 95\%\ CI}\,(R) < 1$"
stages = [("Development sample", ["1,339 games", "188,046 cleaned opportunities"], SLATE),
          ("Frozen analysis", ["Model fixed", "Testing rule fixed", COND], INK3),
          ("Reserved sample", ["483 games", "67,743 opportunities", "One evaluation"], BRICK)]
top, LH, GAP = 3.95, 0.22, 0.5
for k, (name, items, c) in enumerate(stages):
    bottom = top - 0.3 - LH * len(items)
    ax.plot([0.3, 0.3], [top + 0.05, bottom], color=c, lw=3, solid_capstyle="butt")
    ax.text(0.48, top - 0.08, name, fontsize=11, fontweight="bold", color=INK, va="center")
    for j, it in enumerate(items):
        math = it.startswith("$")
        ax.text(0.48, top - 0.36 - LH * j - (0.04 if math else 0), it, fontsize=10.5 if math else 9.8,
                color=INK if math else INK2, va="center")
    if k < 2:
        down_arrow(ax, 0.3, bottom - 0.07, bottom - GAP + 0.1)
    top = bottom - GAP
save(fig, "Fig2_Reserved_Validation")
