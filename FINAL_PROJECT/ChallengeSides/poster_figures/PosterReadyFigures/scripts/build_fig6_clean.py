"""Fig 6 (cleaned): development vs reserved-game odds-ratio ratio with 95% CIs.

Same frozen estimates/CIs as fig6() in build_figures.py (HoldoutValidation tables via style.D.frozen); title,
subtitle, bracketed CI text and extra ticks removed; colour added (slate = development, orange = reserved).

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_fig6_clean.py
"""
import sys
sys.dont_write_bytecode = True
from build_figures import *  # noqa: F401,F403

DEV_C, HOLD_C, TINT = "#34495e", "#e77500", "#f6f1ea"


def fig6_clean():
    F = Fig(3.1, "", None, w=9.0)
    ax = F.axes(2.68, 0.2, 6.05, 2.0)
    clean(ax)
    ratio_axis(ax, 0.45, 1.22, (0.5, 0.6, 0.7, 0.8, 1.0))
    ax.set_ylim(-0.4, 1.75)
    ax.axvspan(0.45, 1.0, color=TINT, lw=0, zorder=0)
    ax.text(0.465, 1.58, "Fielding declines more", fontsize=FS["small"] - 2, color=INK2, va="center",
            fontstyle="italic")
    ref_v(ax, 1.0)
    ax.text(1.012, 1.5, "No\ndifference", fontsize=FS["small"] - 3, color=INK2, va="center", linespacing=0.95)
    for key, y, lab, c in (("dev", 1.0, "Development", DEV_C), ("hold", 0.0, "Reserved games", HOLD_C)):
        e, lo, hi, p = D.frozen(key)
        ax.plot([lo, hi], [y, y], color=c, lw=LW["ci"] + 1.5, solid_capstyle="butt", zorder=2)
        for v in (lo, hi):
            ax.plot([v, v], [y - CAP, y + CAP], color=c, lw=LW["cap"] + 0.6, zorder=2)
        ax.scatter([e], [y], s=MS_D * 1.3, marker="D", color=c, edgecolor="white", lw=1.5, zorder=3)
        ax.text(hi * 1.015, y, f"{e:.2f}", ha="left", va="center", fontsize=FS["value"] - 5,
                fontweight="bold", color=c)
        tp = F.data_top(ax, y)
        sub = "1,339 games" if key == "dev" else f"483 games · p = {p:.3f}"
        F.text(0.3, tp - 0.15, lab, fs=FS["label"] - 1, weight="bold", color=c)
        F.text(0.3, tp + 0.18, sub, fs=FS["small"] - 1, color=INK2)
    ax.set_yticks([])
    ax.tick_params(labelsize=FS["tick"] - 2)
    ax.set_xlabel("Fielding ÷ batting odds-ratio ratio (95% CI, log scale)", fontsize=FS["small"],
                  color=INK, labelpad=6)
    from header import add_header
    add_header(F.f, "The Finding Held in Reserved Games",
               "The frozen fielding-vs-batting comparison, run once on 483 reserved games from the same season, "
               "closely matched the development estimate (0.67 vs. 0.64; p = 0.005).")
    return F.save("06_Holdout_Validation", "Fig6_Reserved_Game_Validation")


if __name__ == "__main__":
    fig6_clean()
