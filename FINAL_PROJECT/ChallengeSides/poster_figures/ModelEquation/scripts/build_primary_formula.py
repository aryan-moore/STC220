"""Small figure: role-specific inventory odds ratios and the boxed primary comparison R = e^gamma.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ModelEquation/scripts/build_primary_formula.py
"""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ["MPLCONFIGDIR"] = str(HERE / ".mplconfig")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({"font.family": ["Avenir Next", "Helvetica Neue", "Arial"], "svg.fonttype": "none",
                     "pdf.fonttype": 42, "mathtext.fontset": "stix"})
INK = "#1a1a1a"
B, G = "#7b4f8c", "#a23b3b"            # same beta / gamma colours as Model_Equation
W, H = 3.4, 1.38
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
r = fig.canvas.get_renderer()


def row(y, parts, fs):
    """Lay coloured math pieces out left to right, centred; return their combined bounding box."""
    ts = [ax.text(0, y, s, fontsize=fs, color=c, va="baseline") for s, c in parts]
    bbs = [t.get_window_extent(r).transformed(ax.transData.inverted()) for t in ts]
    x = (W - sum(b.width for b in bbs)) / 2
    x0 = x
    for t, b in zip(ts, bbs):
        t.set_x(x); x += b.width
    return x0, x, min(b.y0 for b in bbs), max(b.y1 for b in bbs)


row(1.05, [(r"$OR_{\mathrm{Batting}} = e^{\beta}\qquad OR_{\mathrm{Fielding}} = e^{\beta+\gamma}$", INK)], 12)
x0, x1, y0, y1 = row(0.42, [(r"$R = \dfrac{OR_{\mathrm{Fielding}}}{OR_{\mathrm{Batting}}} = e^{\gamma}$", INK)], 13)
pad = 0.07
ax.add_patch(FancyBboxPatch((x0 - pad, y0 - pad), x1 - x0 + 2 * pad, y1 - y0 + 2 * pad,
                            boxstyle="square,pad=0", fc="none", ec=INK, lw=1.1))

out = HERE.parent
for ext in ("svg", "pdf", "png"):
    fig.savefig(out / f"Primary_Formula.{ext}", dpi=300, facecolor="white")
print("wrote", out)
