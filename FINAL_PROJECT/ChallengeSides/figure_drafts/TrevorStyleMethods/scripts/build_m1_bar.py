"""M1 (revised): development-sample opportunities in the four analysis groups, as a horizontal grouped bar chart.

Reads exact counts from ChallengeSides/tables/cohort_counts.csv (no analysis is rerun) and overwrites only
TrevorStyleMethods/M1_Comparison_Groups/M1_Four_Comparison_Groups.{svg,pdf,png}.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/figure_drafts/TrevorStyleMethods/scripts/build_m1_bar.py
"""
import os, sys
from pathlib import Path
sys.dont_write_bytecode = True
os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parent / ".mplconfig")
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from style import OUT, CS, DPI, INK, INK2, GRID  # fonts / rcParams only; no role colours used

counts = pd.read_csv(CS / "tables" / "cohort_counts.csv")
n = {(r.role, int(r.own_inventory)): int(r.opportunities) for r in counts.itertuples()}
expected = {("Batter", 2): 41936, ("Batter", 1): 16567, ("Defense", 2): 92465, ("Defense", 1): 37321}
assert n == expected, n

TWO, ONE = "#34495e", "#a3b1bf"          # neutral slate: dark = 2 left, light = 1 left
rows = [("Batting", "Batter", 2, 4.6), ("Batting", "Batter", 1, 3.8),
        ("Fielding", "Defense", 2, 1.8), ("Fielding", "Defense", 1, 1.0)]

fig = plt.figure(figsize=(6.0, 3.25))
ax = fig.add_axes([0.175, 0.225, 0.775, 0.765])
for _, key, k, y in rows:
    v = n[(key, k)]
    ax.barh(y, v, height=0.68, color=TWO if k == 2 else ONE, lw=0, zorder=3)
    ax.text(v + 1200, y, f"{v:,}", va="center", ha="left", fontsize=13, color=INK)
ax.set_yticks([y for *_, y in rows])
ax.set_yticklabels([f"{k} left" for _, _, k, _ in rows], fontsize=13, color=INK2)
for role, yh in (("Batting", 5.3), ("Fielding", 2.5)):
    ax.text(-0.155, yh, role, transform=ax.get_yaxis_transform(), ha="left", va="center",
            fontsize=14, fontweight="bold", color=INK)
ax.set_xlim(0, 110000); ax.set_ylim(0.5, 5.6)
ax.set_xticks(range(0, 100001, 25000))
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{int(x):,}"))
ax.tick_params(axis="x", labelsize=12, colors=INK2, length=0, pad=6)
ax.tick_params(axis="y", length=0, pad=8)
ax.grid(axis="x", color=GRID, lw=0.9, zorder=0)
for s in ("top", "right", "bottom", "left"):
    ax.spines[s].set_visible(False)
ax.vlines([0, 0], [3.4, 0.6], [5.0, 2.2], color=INK2, lw=1.0, zorder=4)
ax.set_xlabel("Opportunities (development sample)", fontsize=13, color=INK, labelpad=8)

out = OUT / "M1_Comparison_Groups"
for ext in ("svg", "pdf", "png"):
    fig.savefig(out / f"M1_Four_Comparison_Groups.{ext}", dpi=DPI, facecolor="white")
print("wrote", out)
