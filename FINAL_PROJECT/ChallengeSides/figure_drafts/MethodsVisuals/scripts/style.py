"""Shared visual system and verified data access (copy of PosterReadyFigures/scripts/style.py).

Presentation only. Every number is read from saved, audited research tables.
Nothing is fitted, tested or recomputed beyond unit conversion, sign flips
(reduction -> change), rounding and simple shares of saved counts.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent
OUT = HERE.parent                                  # MethodsVisuals/ (copied from PosterReadyFigures)
CS = OUT.parents[1]                                    # ChallengeSides/
RS = CS / "ResearchSummary" / "DATA"
HV = CS / "HoldoutValidation" / "tables"
TB = CS / "tables"

# ------------------------------------------------------------------ palette (unchanged)
BAT, FLD = "#2f6db5", "#e77500"     # batting = blue circle; fielding = Princeton orange square
BAT_LT, FLD_LT = "#dbe6f4", "#fbe4cc"
INK, INK2, INK3 = "#1a1a1a", "#555555", "#8a8a8a"
LINE, GRID, PANEL = "#b8b8b8", "#e6e6e6", "#f3f3f1"
NEUT = "#333333"
ROLE = {"Batting": (BAT, "o", BAT_LT), "Fielding": (FLD, "s", FLD_LT)}

# ------------------------------------------------------------------ print geometry
# Designed for a poster column ~11-12 in wide: every figure is 11 in wide and is
# meant to be placed at 100% (or slightly larger). Minimum text size 16 pt.
W = 11.0
DPI = 300
FS = dict(title=27, sub=18, label=21, tick=19, value=22, note=17, small=16)
LW = dict(ci=3.6, cap=2.4, conn=3.2, ref=1.8, box=2.0, grid=1.0)
MS = 300           # marker area (pt^2) for role markers
MS_D = 330         # diamond area for neutral ratio estimates
CAP = 0.11         # CI cap half-height in row units
MINUS = "−"

plt.rcParams.update({
    "font.family": ["Avenir Next", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": FS["tick"], "svg.fonttype": "none", "pdf.fonttype": 42,
    "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "figure.facecolor": "white", "axes.facecolor": "white", "axes.linewidth": 1.2,
})

LOG = []


def m(s):
    """Typographic minus."""
    return s.replace("-", MINUS)


# ------------------------------------------------------------------ data
def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pick(table, **kw):
    hits = [r for r in table if all(r[k] == v for k, v in kw.items())]
    assert len(hits) == 1, (kw, len(hits))
    return hits[0]


def near(v, target, tol, name):
    assert abs(v - target) <= tol, f"{name}: {v} vs {target}"
    return v


class D:
    primary = rows(RS / "primary_results.csv")
    robust = rows(RS / "robustness_results.csv")
    summary = rows(RS / "summary_statistics.csv")
    explain = rows(RS / "explanatory_details.csv")
    hv_dev = rows(HV / "development_comparator.csv")[0]
    hv_hold = rows(HV / "holdout_primary.csv")[0]
    fun_dev = rows(HV / "development_pipeline_funnel.csv")
    fun_hold = rows(HV / "holdout_funnel.csv")
    inning = rows(TB / "raw_inning_distribution.csv")

    @classmethod
    def p(cls, rid):
        r = pick(cls.primary, result_id=rid)
        f = lambda k: float(r[k]) if r[k] else float("nan")
        return f("estimate"), f("ci_low"), f("ci_high")

    @classmethod
    def p_value(cls, table, rid):
        return float(pick(table, result_id=rid)["p_value"])

    @classmethod
    def rb(cls, rid):
        r = pick(cls.robust, result_id=rid)
        f = lambda k: float(r[k]) if r[k] else float("nan")
        return f("estimate"), f("ci_low"), f("ci_high")

    @classmethod
    def frozen(cls, which):
        r = cls.hv_dev if which == "dev" else cls.hv_hold
        return tuple(float(r[k]) for k in ("OR_ratio", "low", "high", "p_two_sided"))

    @classmethod
    def counts(cls, sample):
        return {(r["role"], r["challenges_remaining"]): (int(r["opportunities"]), int(r["requests"]))
                for r in cls.summary if r["sample_id"] == sample}

    @classmethod
    def totals(cls, sample):
        r = next(r for r in cls.summary if r["sample_id"] == sample)
        return int(r["sample_games"]), int(r["sample_total_opportunities"]), int(r["sample_total_requests"])

    @classmethod
    def mean_inning(cls, role, bank):
        return float(pick(cls.explain, category="history_composition", role=role,
                          bank=bank, metric="mean_inning")["value"])

    @classmethod
    def inning_shares(cls, role, bank):
        rs = sorted((r for r in cls.inning if r["role"] == role and r["own_inventory"] == bank),
                    key=lambda r: int(r["inning"]))
        n = sum(int(r["opportunities"]) for r in rs)
        return [int(r["inning"]) for r in rs], [100 * int(r["opportunities"]) / n for r in rs], n

    @classmethod
    def verify(cls):
        """Stop the build if any headline value differs from the audited tables."""
        assert cls.totals("development_historical") == (1339, 188289, 5707)
        assert cls.totals("development_matched") == (1339, 188046, 5707)
        assert cls.totals("holdout_frozen") == (483, 67743, 2099)
        for rid, t in (("Raw_observed_bat_two", 4.409), ("Raw_observed_bat_one", 4.557),
                       ("Raw_observed_def_two", 2.549), ("Raw_observed_def_one", 1.999),
                       ("Adjusted_full_role_bat_two", 4.787), ("Adjusted_full_role_bat_one", 3.770),
                       ("Adjusted_full_role_def_two", 2.756), ("Adjusted_full_role_def_one", 1.645),
                       ("Adjusted_full_role_bat_RD", -1.017), ("Adjusted_full_role_def_RD", -1.112),
                       ("Raw_observed_bat_RD", 0.148), ("Raw_observed_def_RD", -0.550),
                       ("Adjusted_full_role_RD_difference", -0.095),
                       ("Historical_adjusted_primary", 0.643)):
            near(cls.p(rid)[0], t, 6e-4, rid)
        near(cls.p("Adjusted_full_role_bat_RR_relative_reduction")[0], 21.2, 0.1, "rel bat")
        near(cls.p("Adjusted_full_role_def_RR_relative_reduction")[0], 40.3, 0.1, "rel fld")
        for got, want in zip(cls.frozen("dev")[:3], (0.640, 0.538, 0.761)):
            near(got, want, 5e-4, "dev frozen")
        for got, want in zip(cls.frozen("hold"), (0.666, 0.502, 0.883, 0.0049)):
            near(got, want, 5e-4, "holdout frozen")
        near(cls.p_value(cls.robust, "historical_H1_original"), 0.144, 5e-4, "H1 p")
        c = cls.counts("development_historical")
        for role, key in (("Batter", "Batting"), ("Defense", "Fielding")):
            for bank in ("1.0", "2.0"):
                _, _, n = cls.inning_shares(role, bank)
                assert n == c[(key, bank[0])][0], (role, bank, n)
                rs = [r for r in cls.inning if r["role"] == role and r["own_inventory"] == bank]
                mean = sum(int(r["inning"]) * int(r["opportunities"]) for r in rs) / n
                near(mean, cls.mean_inning(role, bank), 1e-9, "mean inning")
        near(cls.mean_inning("Batter", "2.0"), 4.109, 5e-4, "bat mean inning 2")
        near(cls.mean_inning("Batter", "1.0"), 6.188, 5e-4, "bat mean inning 1")
        assert int(cls.fun_dev[4]["events"]) == 188289 and int(cls.fun_dev[-1]["events"]) == 188046
        assert int(cls.fun_hold[-1]["events"]) == 67743
        return True


def log(fig, qty, est, lo="", hi="", src="", shown=""):
    LOG.append(dict(figure=fig, quantity=qty, value=est, low=lo, high=hi, shown_as=shown, source=src))


# ------------------------------------------------------------------ layout in inches
class Fig:
    """Figure whose axes and text are positioned in inches from the top-left."""

    def __init__(self, h, title, sub=None, w=W):
        self.h, self.w = h, w
        self.f = plt.figure(figsize=(w, h))
        self.text(0.42, 0.40, title, fs=FS["title"], weight="bold", color=INK, va="baseline")
        if sub:
            self.text(0.42, 0.78, sub, fs=FS["sub"], color=INK2, va="baseline")

    def y(self, top_in):
        return 1 - top_in / self.h

    def text(self, x_in, top_in, s, fs=None, weight="normal", color=INK, ha="left", va="center", **kw):
        return self.f.text(x_in / self.w, self.y(top_in), s, fontsize=fs or FS["note"], fontweight=weight,
                           color=color, ha=ha, va=va, **kw)

    def axes(self, left, top, width, height):
        """Axes box given in inches: left edge, top edge (from figure top), width, height."""
        return self.f.add_axes([left / self.w, (self.h - top - height) / self.h, width / self.w, height / self.h])

    def canvas(self, left=0.0, top=1.0, width=None, height=None):
        width = width if width is not None else self.w
        """Diagram axes whose data units are inches (origin bottom-left of the box)."""
        height = height if height is not None else self.h - top
        ax = self.axes(left, top, width, height)
        ax.set_xlim(0, width)
        ax.set_ylim(0, height)
        ax.set_aspect("equal")
        ax.axis("off")
        return ax

    def data_top(self, ax, y):
        """Convert a data y of ax to inches from the figure top."""
        fy = self.f.transFigure.inverted().transform(ax.transData.transform((ax.get_xlim()[0], y)))[1]
        return (1 - fy) * self.h

    def save(self, folder, stem):
        out = OUT / folder
        out.mkdir(parents=True, exist_ok=True)
        for ext in ("svg", "pdf", "png"):
            self.f.savefig(out / f"{stem}.{ext}", dpi=DPI, facecolor="white")
        plt.close(self.f)
        print("wrote", folder, stem)
        return out / f"{stem}.png"


# ------------------------------------------------------------------ marks
def clean(ax, left=False, bottom=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)
    ax.spines["bottom"].set_color(INK3)
    ax.tick_params(length=0, labelsize=FS["tick"], pad=8, colors=INK2)


def role_marker(ax, x, y, role, filled, s=MS, z=5):
    c, mk, _ = ROLE[role]
    ax.scatter([x], [y], marker=mk, s=s if mk == "o" else s * 0.85, color=c if filled else "white",
               edgecolor=c, lw=2.6, zorder=z)


def ci_h(ax, lo, hi, y, color, lw=LW["ci"], cap=CAP, ls="-"):
    ax.plot([lo, hi], [y, y], color=color, lw=lw, solid_capstyle="butt", ls=ls, zorder=3)
    for v in (lo, hi):
        ax.plot([v, v], [y - cap, y + cap], color=color, lw=LW["cap"], zorder=3)


def ci_v(ax, lo, hi, x, color, lw=LW["ci"], cap=0.045):
    ax.plot([x, x], [lo, hi], color=color, lw=lw, solid_capstyle="butt", zorder=3)
    for v in (lo, hi):
        ax.plot([x - cap, x + cap], [v, v], color=color, lw=LW["cap"], zorder=3)


def ref_v(ax, x):
    ax.axvline(x, color=INK3, lw=LW["ref"], ls=(0, (4, 3)), zorder=1)


def pct_axis(axis, ticks, decimals=0):
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.{decimals}f}%"))


def ratio_axis(ax, lo, hi, ticks):
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.xaxis.set_major_locator(FixedLocator(list(ticks)))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.grid(axis="x", color=GRID, lw=LW["grid"])
    ax.set_axisbelow(True)


def rbox(ax, x, y, w, h, fc="white", ec=NEUT, lw=LW["box"], ls="-", r=0.08, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))


def arrow(ax, p, q, color=NEUT, lw=2.2, ms=18, z=1, ls="-"):
    ax.annotate("", xy=q, xytext=p, zorder=z,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls,
                                shrinkA=0, shrinkB=0, mutation_scale=ms))


def token(ax, x, y, r, used=False, color=NEUT):
    if used:
        ax.add_patch(Circle((x, y), r, fc="white", ec=INK3, lw=2.0, ls=(0, (2.2, 1.6)), zorder=4))
    else:
        ax.add_patch(Circle((x, y), r, fc=color, ec=color, lw=1.5, zorder=4))


def role_glyph(ax, x, y, role, size, filled=True):
    c, mk, _ = ROLE[role]
    if mk == "o":
        ax.add_patch(Circle((x, y), size, fc=c if filled else "white", ec=c, lw=2.4, zorder=5))
    else:
        s = size * 0.9
        ax.add_patch(Rectangle((x - s, y - s), 2 * s, 2 * s, fc=c if filled else "white", ec=c, lw=2.4, zorder=5))
