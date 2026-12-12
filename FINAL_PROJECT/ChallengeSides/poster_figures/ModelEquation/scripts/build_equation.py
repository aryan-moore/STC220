"""Compact model-equation figure: the primary logistic regression with a short variable key underneath.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ModelEquation/scripts/build_equation.py
"""
import os
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ["MPLCONFIGDIR"] = str(HERE / ".mplconfig")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": ["Avenir Next", "Helvetica Neue", "Arial"], "svg.fonttype": "none",
                     "pdf.fonttype": 42, "mathtext.fontset": "stix"})
INK, INK2, GRID = "#1a1a1a", "#555555", "#dddddd"
C = {"a": "#34495e", "f": "#2a7f78", "b": "#7b4f8c", "g": "#a23b3b"}
W, H = 8.35, 1.9
KEY_TOP = 1.05
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
r = fig.canvas.get_renderer()

# equation, centred, each term coloured to match the key
parts = [(r"$\mathrm{logit}\,(p_i)$", INK), (r"$\,=\,$", INK2), (r"$\alpha_{r_i}$", C["a"]), (r"$\,+\,$", INK2),
         (r"$f_{r_i}(X_i)$", C["f"]), (r"$\,+\,$", INK2), (r"$\beta L_i$", C["b"]), (r"$\,+\,$", INK2),
         (r"$\gamma L_i D_i$", C["g"])]
FS, Y = 24, 1.55
texts = [ax.text(0, Y, s, fontsize=FS, color=c, va="baseline") for s, c in parts]
widths = [t.get_window_extent(r).transformed(ax.transData.inverted()).width for t in texts]
x = (W - sum(widths)) / 2
for t, w in zip(texts, widths):
    t.set_x(x); x += w

ax.plot([0.3, W - 0.3], [1.28, 1.28], color=GRID, lw=0.9)

# variable key: two columns, one line per symbol -> type, then plain-language meaning
cols = [[(INK, r"$p_i$", "Outcome", "chance the team challenges the call"),
         (INK, r"$r_i$", "Role", "batting team or fielding team"),
         (INK, r"$X_i$", "Predictors", "pitch location and game situation"),
         (INK, r"$L_i$", "Dummy variable", "1 if one challenge left, 0 if two left"),
         (INK, r"$D_i$", "Dummy variable", "1 if fielding team, 0 if batting team")],
        [(C["a"], r"$\alpha_{r_i}$", "Intercept", "baseline, separate for each role"),
         (C["f"], r"$f_{r_i}(X_i)$", "Function", "effect of location and situation, by role"),
         (C["b"], r"$\beta$", "Coefficient", "change with one left (batting team)"),
         (C["g"], r"$\gamma$", "Coefficient", "extra change with one left (fielding team)")]]
y0, dy = KEY_TOP, 0.205
for col, x0 in zip(cols, (0.3, 4.3)):
    for k, (c, sym, kind, desc) in enumerate(col):
        y = y0 - k * dy
        ax.text(x0, y, sym, fontsize=11, color=c, va="center")
        ax.text(x0 + 0.5, y, kind, fontsize=8.8, color=c, fontweight="bold", va="center")
        ax.text(x0 + (1.6 if x0 < 1 else 1.4), y, desc, fontsize=8.8, color=INK2, va="center")

out = HERE.parent
for ext in ("svg", "pdf", "png"):
    fig.savefig(out / f"Model_Equation.{ext}", dpi=300, facecolor="white")
print("wrote", out)
