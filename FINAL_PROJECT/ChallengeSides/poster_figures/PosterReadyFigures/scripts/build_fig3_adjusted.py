"""Fig 3 (revised): observed request rates vs model-adjusted request probabilities, 2 -> 1 challenge left, by role.

All values and 95% intervals are read from ResearchSummary/DATA/primary_results.csv:
  Raw_observed_{bat,def}_{two,one}        empirical rates with saved 95% working CIs
  Adjusted_full_role_{bat,def}_{two,one}  standardized predictions from the fitted logistic regression,
                                          saved 95% working CIs (development clustered envelope)
Nothing is refitted. Overwrites only 03_Raw_Challenge_Behavior/Fig3_Observed_Challenge_Rates.{svg,pdf,png}.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_fig3_adjusted.py
"""
import os, csv
from pathlib import Path
HERE = Path(__file__).resolve().parent
os.environ.setdefault("MPLCONFIGDIR", str(HERE / ".mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

CS = HERE.parents[2]
OUT = CS / "poster_figures" / "PosterReadyFigures" / "03_Raw_Challenge_Behavior"
R = {r["result_id"]: r for r in csv.DictReader(open(CS / "ResearchSummary" / "DATA" / "primary_results.csv"))}
val = lambda k: tuple(float(R[k][c]) for c in ("estimate", "ci_low", "ci_high"))

plt.rcParams.update({"font.family": ["Avenir Next", "Helvetica Neue", "Arial"], "svg.fonttype": "none",
                     "pdf.fonttype": 42})
INK, INK2, GRID = "#1a1a1a", "#555555", "#e6e6e6"
OBS, ADJ = "#d1603d", "#1b4a8a"          # observed = terracotta solid, adjusted = dark blue dashed
SERIES = (("Raw_observed", OBS, "-", "o", -0.05), ("Adjusted_full_role", ADJ, (0, (4, 2.2)), "D", 0.05))

W, H = 8.0, 3.0
fig = plt.figure(figsize=(W, H))
axes = [fig.add_axes([0.1, 0.14, 0.4, 0.64]), fig.add_axes([0.585, 0.14, 0.4, 0.64])]
for ax, (key, role) in zip(axes, (("bat", "Batting"), ("def", "Fielding"))):
    for prefix, c, ls, mk, dx in SERIES:
        pts = [(x, *val(f"{prefix}_{key}_{b}")) for x, b in ((0, "two"), (1, "one"))]
        ax.plot([p[0] + dx for p in pts], [p[1] for p in pts], color=c, lw=2.6, ls=ls, zorder=2,
                dash_capstyle="butt")
        for x, e, lo, hi in pts:
            ax.plot([x + dx] * 2, [lo, hi], color=c, lw=1.8, zorder=3, solid_capstyle="butt")
            for v in (lo, hi):
                ax.plot([x + dx - 0.035, x + dx + 0.035], [v, v], color=c, lw=1.6, zorder=3)
            ax.scatter([x + dx], [e], s=48, marker=mk, color=c, edgecolor="white", lw=1.0, zorder=4)
    # value labels beside each point, nudged apart where the two estimates are close
    for x in (0, 1):
        ests = sorted([(val(f"{p}_{key}_{'two' if x == 0 else 'one'}")[0], c) for p, c, *_ in SERIES])
        ys = [e for e, _ in ests]
        if ys[1] - ys[0] < 0.46:
            mid = sum(ys) / 2
            ys = [mid - 0.23, mid + 0.23]
        for (e, c), y in zip(ests, ys):
            ax.text(-0.17 if x == 0 else 1.17, y, f"{e:.2f}%", ha="right" if x == 0 else "left", va="center",
                    fontsize=12, fontweight="bold", color=c)
    ax.set_xlim(-0.62, 1.62); ax.set_ylim(1, 5.2)
    ax.set_xticks([0, 1], ["2 left", "1 left"], fontsize=12.5, color=INK)
    ax.set_yticks([1, 2, 3, 4, 5], [f"{v}%" for v in (1, 2, 3, 4, 5)] if key == "bat" else [])
    ax.tick_params(axis="y", labelsize=12, colors=INK2, length=0)
    ax.tick_params(axis="x", length=0, pad=6)
    ax.grid(axis="y", color=GRID, lw=0.9); ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(INK2)
    ax.set_title(role, fontsize=14, fontweight="bold", color=INK, loc="left", pad=4)
axes[0].set_ylabel("Challenge probability", fontsize=12, color=INK2, labelpad=8)
handles = [Line2D([], [], color=OBS, lw=2.6, marker="o", ms=7, mec="white", label="Observed rate (95% CI)"),
           Line2D([], [], color=ADJ, lw=2.6, ls=(0, (4, 2.2)), marker="D", ms=6.5, mec="white",
                  label="Model-adjusted probability (95% CI)")]
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.54, 1.01), ncol=2, frameon=False,
           fontsize=11.5, handlelength=2.8, columnspacing=1.8)

from header import add_header
add_header(fig, "Observed vs. Model-Adjusted Challenge Rates",
           "With one challenge remaining, raw batting challenge rates increased slightly, but decreased after "
           "adjusting for pitch characteristics and game context.", title_fs=18, cap_fs=13)

for ext in ("svg", "pdf", "png"):
    fig.savefig(OUT / f"Fig3_Observed_Challenge_Rates.{ext}", dpi=300, facecolor="white")
print("wrote", OUT)
