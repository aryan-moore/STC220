"""Plot the fitted-model location curves computed by compute_curves.py (reads ../curves.csv only).

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/ActualRegressionCurves/scripts/plot_curves.py

Title, subtitle and one-line footer added; chart content unchanged. Values, support range and bands are
exactly those in curves.csv. Tick labels show unsigned distance from the zone boundary; the
inside-zone half of each panel is tinted and labelled because the signed margin is oriented
toward the challenging side (outside for batting, inside for fielding).
"""
import os
from pathlib import Path
os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parent / ".mplconfig")
import pandas as pd
from style import *  # noqa: F401,F403

cur = pd.read_csv(OUT / "curves.csv")
# (colour, band opacity): dark solid = 2 left, lighter dashed = 1 left
SHADES = {"Batter": {2: ("#1b4a8a", 0.20), 1: ("#5f9ad8", 0.28)},
          "Defense": {2: ("#b95400", 0.20), 1: ("#f2a14d", 0.32)}}
XL, XR, YT = -5.0, 4.25, 70
W, H = 11.5, 7.62
F = Fig(H, "", None, w=W)
panels = (("Batter", "Batting", "after a called strike", 1.0, "left"),
          ("Defense", "Fielding", "after a called ball", 6.25, "right"))
PW, PT, PH = 4.95, 1.42, 4.35
for key, role, sub, left, inside_side in panels:
    sh = SHADES[key]
    ax = F.axes(left, PT, PW, PH)
    clean(ax, left=True)
    ax.set_xlim(XL, XR); ax.set_ylim(0, YT)
    ax.set_yticks(range(0, YT + 1, 10))
    ax.set_yticklabels([str(v) for v in range(0, YT + 1, 10)] if key == "Batter" else [])
    ax.set_xticks([-4, -2, 0, 2, 4])
    ax.set_xticklabels(["4", "2", "0", "2", "4"])
    ax.tick_params(labelsize=FS["tick"] - 1, colors=INK2, length=5, width=1.2)
    ax.grid(axis="y", color=GRID, lw=1.0); ax.set_axisbelow(True)
    # inside-zone half tinted; region labels make the mirrored orientation explicit
    ax.axvspan(*((XL, 0) if inside_side == "left" else (0, XR)), color=PANEL, lw=0, zorder=0)
    lab_l, lab_r = ("Inside zone", "Outside zone") if inside_side == "left" else ("Outside zone", "Inside zone")
    for xs, lab, ha in ((-0.25, "← " + lab_l, "right"), (0.25, lab_r + " →", "left")):
        ax.text((xs - XL) / (XR - XL), -0.135, lab, transform=ax.transAxes, clip_on=False, fontsize=FS["small"],
                fontweight="bold", color=INK2, va="top", ha=ha)
    ax.axvline(0, color=INK3, lw=1.9, ls=(0, (4, 3)), zorder=1)
    ax.text(-0.17, 40, "Zone boundary", rotation=90, fontsize=FS["small"] - 2, color=INK2, ha="right", va="center")
    ends = {}
    for left_n, ls in ((2, "-"), (1, (0, (5, 2.4)))):
        c, fa = sh[left_n]
        z = cur[(cur.role == key) & (cur.challenges_left == left_n) & cur.supported].sort_values("margin_in")
        x, yv = z.margin_in.to_numpy(), 100 * z.predicted.to_numpy()
        lo, hi = 100 * z.low.to_numpy(), 100 * z.high.to_numpy()
        ax.fill_between(x, lo, hi, color=c, alpha=fa, lw=0, zorder=2)
        for edge in (lo, hi):
            ax.plot(x, edge, color=c, lw=1.3, ls="-" if left_n == 2 else (0, (2.5, 1.8)), alpha=0.9, zorder=3)
        ax.plot(x, yv, color=c, lw=3.8, ls=ls, zorder=5 if left_n == 2 else 4, dash_capstyle="butt")
        ends[left_n] = (x[-1], yv[-1], c)
    (x2, y2, c2), (x1, y1, c1) = ends[2], ends[1]
    gap = max(0, 5.4 - (y2 - y1))
    for (xe, ye, c), lab, dy in (((x2, y2, c2), "2 left", gap / 2), ((x1, y1, c1), "1 left", -gap / 2)):
        ax.text(xe + 0.15, ye + dy, lab, fontsize=FS["small"] + 1, fontweight="bold", color=c, va="center")
    F.text(left, PT - 0.32, role, fs=FS["label"], weight="bold", color=sh[2][0])
    F.text(left + (1.3 if role == "Batting" else 1.36), PT - 0.32, "— " + sub, fs=FS["small"] + 1, color=INK2)
F.text(0.3, PT + PH / 2, "Predicted challenge probability (%)", fs=FS["small"], color=INK, rotation=90, ha="center")
F.text(1.0 + (6.25 + PW - 1.0) / 2, PT + PH + 1.2, "Distance from strike-zone boundary (inches)",
       fs=FS["small"] + 1, color=INK, ha="center")
F.text(0.3, 0.32, "Pitch Location Relates to Challenge Decisions", fs=FS["title"] - 4, weight="bold", color=INK)
F.text(0.3, 0.70, "Predicted challenge-request probabilities from the fitted logistic regression", fs=FS["small"], color=INK2)
F.text(0.3, PT + PH + 1.60, "Lines show fitted probabilities; shaded bands show 95% confidence intervals.",
       fs=FS["small"] - 2, color="#000000")
F.save(".", "Fitted_Location_Curves")
