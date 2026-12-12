"""Fig 5 (original design, minimal cleanup): absolute vs relative change from 2 to 1 challenge left, with 95% CIs.

Same two panels, estimates, CIs and chart type as fig5() in build_figures.py; only titles/captions removed,
units folded into panel headers, relative-change labels emphasized, and width reduced for a poster column.
Values are read from saved results (ResearchSummary/DATA/primary_results.csv); nothing is refitted.

Run from STC220/:
    .venv/bin/python FINAL_PROJECT/ChallengeSides/poster_figures/PosterReadyFigures/scripts/build_fig5_clean.py
"""
import sys
sys.dont_write_bytecode = True
from build_figures import *  # noqa: F401,F403  (style helpers, D, KEY)


def fig5_clean():
    F = Fig(3.3, "", None, w=9.0)
    panels = (("Absolute change", "percentage points", "RD", (-1.62, 0.12), [-1.5, -1.0, -0.5, 0],
               lambda v: "0" if v == 0 else m(f"{v:.1f}"), lambda e: m(f"{e:.2f}"), FS["value"] - 3, "normal"),
              ("Relative change", "% of the 2-left rate", "RR_relative_reduction", (-52, 3.2), [-40, -20, 0],
               lambda v: "0" if v == 0 else m(f"{v:.0f}%"), lambda e: m(f"{e:.0f}%"), FS["value"] + 3, "bold"))
    rows_y = {"Batting": 1.0, "Fielding": 0.0}
    PT, PH, PW = 0.76, 1.7, 3.3
    for i, (name, unit, suffix, xl, ticks, tfmt, vfmt, vfs, vw) in enumerate(panels):
        left = 1.85 + i * 3.75
        ax = F.axes(left, PT, PW, PH)
        clean(ax)
        ax.set_xlim(*xl)
        ax.set_ylim(-0.32, 1.72)
        for role, y in rows_y.items():
            e, lo, hi = D.p(f"Adjusted_full_role_{KEY[role]}_{suffix}")
            if suffix != "RD":                       # stored as % reduction; plot as % change
                e, lo, hi = -e, -hi, -lo
            c = ROLE[role][0]
            ci_h(ax, lo, hi, y, c)
            role_marker(ax, e, y, role, True)
            ax.text(e, y + 0.2, vfmt(e), ha="center", va="bottom", fontsize=vfs, fontweight=vw, color=INK)
            if i == 0:
                tp = F.data_top(ax, y)
                role_glyph_fig(F, 0.35, tp, role)
                F.text(0.6, tp, role, fs=FS["label"] - 1, weight="bold")
        ref_v(ax, 0)
        ax.set_yticks([])
        ax.set_xticks(ticks, [tfmt(t) for t in ticks])
        ax.tick_params(labelsize=FS["tick"] - 2)
        ax.grid(axis="x", color=GRID, lw=LW["grid"])
        ax.set_axisbelow(True)
        F.text(left, 0.22, name, fs=FS["label"] - 1, weight="bold")
        F.text(left, 0.5, unit, fs=FS["small"] - 3, color=INK2)
    d, dlo, dhi = D.p("Adjusted_full_role_RD_difference")
    F.text(1.85, 3.14, m(f"Fielding − batting: {d:+.2f} points [{dlo:+.2f}, {dhi:+.2f}]"),
           fs=FS["small"] - 2, color=INK2)
    from header import add_header
    assert dlo < 0 < dhi  # caption states the absolute difference is not significant
    add_header(F.f, "Larger Relative Decline on Defense, Similar Absolute Changes",
               "Because defensive challenges are less frequent to begin with, similar absolute declines produce a "
               "larger relative decrease on defense. The difference in absolute percentage-point declines between "
               "batting and fielding was not statistically significant.", title_fs=19)
    return F.save("05_Adjusted_Main_Result", "Fig5_Absolute_vs_Relative_Decline")


if __name__ == "__main__":
    fig5_clean()
