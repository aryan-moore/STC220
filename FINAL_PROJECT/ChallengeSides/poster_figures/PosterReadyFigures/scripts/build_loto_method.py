"""Methods diagram: leave-one-team-out robustness (exclude one team -> refit -> repeat x30).
No results shown. Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_loto_method.py
"""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/claude-501/s/871723521904/scratchpad/mpl")
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

plt.rcParams.update({"font.family": "Avenir Next", "svg.fonttype": "none", "pdf.fonttype": 42,
                     "mathtext.fontset": "stix"})
INK, INK2, SLATE, RED, FILL = "#1a1a1a", "#555555", "#34495e", "#b03a2e", "#e9edf2"
OUT = HERE.parent / "Leave_One_Team_Out_Method"
W, H = 5.9, 2.12
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")

# --- 30-team grid (6 x 5), one team excluded -------------------------------------------
S, G, X0, Y0, NC, NR, EX = 0.25, 0.045, 0.08, 0.36, 6, 5, 9      # EX = excluded team index
for k in range(30):
    c, r = k % NC, k // NC
    x, y = X0 + c * (S + G), Y0 + (NR - 1 - r) * (S + G)
    ex = k == EX
    ax.add_patch(Rectangle((x, y), S, S, fc="white" if ex else FILL,
                           ec=RED if ex else "#b7c0ca", lw=1.4 if ex else 0.6))
    if ex:
        ax.plot([x + 0.04, x + S - 0.04], [y + 0.04, y + S - 0.04], color=RED, lw=1.1)
        ax.plot([x + 0.04, x + S - 0.04], [y + S - 0.04, y + 0.04], color=RED, lw=1.1)
    else:
        ax.text(x + S / 2, y + S / 2, str(k + 1), ha="center", va="center", fontsize=7, color=SLATE)
gx1 = X0 + NC * (S + G) - G
gtop = Y0 + NR * (S + G) - G
ax.text(X0, gtop + 0.07, "30 teams", ha="left", va="bottom", fontsize=10.5,
        fontweight="bold", color=INK)

def arrow(x0, x1, y):
    ax.add_patch(FancyArrowPatch((x0, y), (x1, y), arrowstyle="-|>", mutation_scale=11,
                                 lw=1.1, color=INK2, shrinkA=0, shrinkB=0))

ymid = Y0 + (NR * (S + G) - G) / 2
# --- arrow: exclude team t -------------------------------------------------------------
arrow(gx1 + 0.1, 2.62, ymid)
ax.text((gx1 + 2.62) / 2 + 0.02, ymid + 0.08, "Drop team $t$", ha="center", va="bottom",
        fontsize=9.5, color=RED)

# --- refit box with a small logistic-curve glyph ---------------------------------------
bx, bw, bh = 2.68, 1.85, 0.8
by = ymid - bh / 2
ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0,rounding_size=0.08",
                            fc="white", ec=SLATE, lw=1.1))
z = np.linspace(-1, 1, 60)
gx, gy, gw, gh = bx + 0.13, by + 0.15, 0.4, 0.5
ax.plot([gx, gx, gx + gw], [gy + gh, gy, gy], color="#b7c0ca", lw=0.7)
ax.plot(gx + (z + 1) / 2 * gw, gy + 0.04 + (gh - 0.08) / (1 + np.exp(-6 * z)), color=SLATE, lw=1.4)
ax.text(bx + 0.64, ymid + 0.11, "Refit regression", ha="left", va="center", fontsize=9.5, color=INK)
ax.text(bx + 0.64, ymid - 0.13, "without team $t$", ha="left", va="center", fontsize=9.5, color=INK)

# --- arrow to the estimate -------------------------------------------------------------
arrow(bx + bw + 0.08, 5.0, ymid)
ax.text(5.06, ymid, r"$R_{(-t)}$", ha="left", va="center", fontsize=19, color=INK)

# --- repeat loop back to the grid ------------------------------------------------------
rx, ly, gcx = 5.36, 0.13, (X0 + gx1) / 2
ax.plot([rx, rx, gcx, gcx], [ymid - 0.27, ly, ly, ly + 0.08], color=INK2, lw=1.0,
        linestyle=(0, (3, 2)), solid_capstyle="butt")
ax.add_patch(FancyArrowPatch((gcx, ly + 0.07), (gcx, Y0 - 0.03), arrowstyle="-|>",
                             mutation_scale=10, lw=1.0, color=INK2, shrinkA=0, shrinkB=0))
ax.text(3.6, ly + 0.05, r"Repeat for $t = 1, \ldots, 30$", ha="center", va="bottom",
        fontsize=9.5, color=INK2)

for ext in ("svg", "pdf", "png"):
    fig.savefig(OUT / f"Leave_One_Team_Out_Method.{ext}", dpi=300, facecolor="white")
print("wrote", OUT)
