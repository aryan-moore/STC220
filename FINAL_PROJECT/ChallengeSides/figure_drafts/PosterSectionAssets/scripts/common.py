"""Shared style, verified data access and drawing helpers for the poster visual library.

Presentation only. Every number is read from saved research tables; nothing is fitted,
tested, or recomputed beyond unit conversion (proportion -> percent) and simple shares.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                   # PosterSectionAssets/
CS = ROOT.parents[1]                                     # ChallengeSides/
RS = CS / "ResearchSummary" / "DATA"
HV = CS / "HoldoutValidation" / "tables"
TB = CS / "tables"
AUD = CS.parent / "IndependentAudit" / "HoldoutReview" / "tables"

SECTIONS = {
    "01": "01_Background", "02": "02_Research_Question", "03": "03_Data_and_Study_Design",
    "04": "04_Methods", "05": "05_Results_Raw_Patterns", "06": "06_Results_Adjusted_Main_Finding",
    "07": "07_Validation_and_Robustness", "08": "08_Takeaways_Limitations_Future_Work",
}

# ------------------------------------------------------------------ palette (validated)
BAT, FLD = "#2f6db5", "#e77500"            # Batting = blue circle, Fielding = Princeton orange square
BAT_LT, FLD_LT = "#dbe6f4", "#fbe4cc"
BAT_MID, FLD_MID = "#93b4dd", "#f3b77f"
INK, INK2, INK3 = "#1a1a1a", "#5c5c5c", "#8a8a8a"
LINE, GRID, PANEL = "#b8b8b8", "#e7e7e7", "#f4f4f2"
NEUT = "#333333"                            # cross-role / sample-level quantities
ROLE = {"Batting": (BAT, "o", BAT_LT), "Fielding": (FLD, "s", FLD_LT)}

W, H, DPI = 10.0, 6.25, 300
FS = dict(kicker=12, title=23, sub=15.5, label=17, tick=15, note=14, small=13, big=40)

plt.rcParams.update({
    "font.family": ["Avenir Next", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
    "font.size": FS["tick"], "svg.fonttype": "none", "pdf.fonttype": 42,
    "axes.edgecolor": INK2, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
    "figure.facecolor": "white", "axes.facecolor": "white", "hatch.linewidth": 1.2,
})

LOG = []   # (figure, quantity, value, low, high, source) for source_values.csv


# ------------------------------------------------------------------ data
def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def pick(table, **m):
    hits = [r for r in table if all(r[k] == v for k, v in m.items())]
    assert len(hits) == 1, (m, len(hits))
    return hits[0]


def near(v, target, tol, name):
    assert abs(v - target) <= tol, f"{name}: {v} vs {target}"
    return v


class D:
    """Verified values. Asserts reproduce the facts stated in the production brief."""
    primary = rows(RS / "primary_results.csv")
    robust = rows(RS / "robustness_results.csv")
    holdout = rows(RS / "holdout_results.csv")
    summary = rows(RS / "summary_statistics.csv")
    explain = rows(RS / "explanatory_details.csv")
    hv_dev = rows(HV / "development_comparator.csv")[0]
    hv_hold = rows(HV / "holdout_primary.csv")[0]
    fun_dev = rows(HV / "development_pipeline_funnel.csv")
    fun_hold = rows(HV / "holdout_funnel.csv")
    inning = rows(TB / "raw_inning_distribution.csv")
    audit_cmp = rows(AUD / "holdout_comparison_summary.csv")

    @classmethod
    def p(cls, rid):
        r = pick(cls.primary, result_id=rid)
        return float(r["estimate"]), float(r["ci_low"] or "nan"), float(r["ci_high"] or "nan")

    @classmethod
    def rb(cls, rid):
        r = pick(cls.robust, result_id=rid)
        f = lambda k: float(r[k]) if r[k] else float("nan")
        return f("estimate"), f("ci_low"), f("ci_high")

    @classmethod
    def counts(cls, sample):
        out = {}
        for r in cls.summary:
            if r["sample_id"] == sample:
                out[(r["role"], r["challenges_remaining"])] = (int(r["opportunities"]), int(r["requests"]))
        return out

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
        rs = [r for r in cls.inning if r["role"] == role and r["own_inventory"] == bank]
        rs.sort(key=lambda r: int(r["inning"]))
        n = sum(int(r["opportunities"]) for r in rs)
        return [int(r["inning"]) for r in rs], [100 * int(r["opportunities"]) / n for r in rs], n

    @classmethod
    def verify(cls):
        assert cls.totals("development_historical") == (1339, 188289, 5707)
        assert cls.totals("development_matched") == (1339, 188046, 5707)
        assert cls.totals("holdout_frozen") == (483, 67743, 2099)
        near(cls.p("Raw_observed_bat_two")[0], 4.409, 5e-4, "raw bat2")
        near(cls.p("Raw_observed_bat_one")[0], 4.557, 5e-4, "raw bat1")
        near(cls.p("Adjusted_full_role_bat_two")[0], 4.787, 5e-4, "adj bat2")
        near(cls.p("Adjusted_full_role_bat_one")[0], 3.770, 5e-4, "adj bat1")
        near(cls.p("Adjusted_full_role_def_two")[0], 2.756, 5e-4, "adj fld2")
        near(cls.p("Adjusted_full_role_def_one")[0], 1.645, 5e-4, "adj fld1")
        near(cls.p("Adjusted_full_role_bat_RR_relative_reduction")[0], 21.2, 0.1, "rel bat")
        near(cls.p("Adjusted_full_role_def_RR_relative_reduction")[0], 40.3, 0.1, "rel fld")
        for k, t in (("OR_ratio", .640), ("low", .538), ("high", .761)):
            near(float(cls.hv_dev[k]), t, 5e-4, "dev " + k)
        for k, t in (("OR_ratio", .666), ("low", .502), ("high", .883), ("p_two_sided", .0049)):
            near(float(cls.hv_hold[k]), t, 5e-4, "hold " + k)
        h1 = pick(cls.robust, result_id="historical_H1_original")
        near(float(h1["p_value"]), 0.144, 5e-4, "H1 p")
        # inning table must reproduce the audited group counts and mean innings
        c = cls.counts("development_historical")
        for role, key in (("Batter", "Batting"), ("Defense", "Fielding")):
            for bank in ("1.0", "2.0"):
                inn, sh, n = cls.inning_shares(role, bank)
                assert n == c[(key, bank[0])][0], (role, bank, n)
                rs = [r for r in cls.inning if r["role"] == role and r["own_inventory"] == bank]
                m = sum(int(r["inning"]) * int(r["opportunities"]) for r in rs) / n
                near(m, cls.mean_inning(role, bank), 1e-9, "mean inning")
        # funnel endpoints must match the cohort totals
        assert int(cls.fun_dev[4]["events"]) == 188289 and int(cls.fun_dev[-1]["events"]) == 188046
        assert int(cls.fun_hold[-1]["events"]) == 67743
        return True


def log(fig, qty, est, lo="", hi="", src=""):
    LOG.append(dict(figure=fig, quantity=qty, value=est, low=lo, high=hi, source=src))


# ------------------------------------------------------------------ figure scaffolding
def new_fig(kicker, title, sub=None):
    fig = plt.figure(figsize=(W, H))
    fig.text(0.045, 0.958, kicker.upper(), fontsize=FS["kicker"], fontweight="bold",
             color=INK3, ha="left", va="center")
    fig.text(0.045, 0.902, title, fontsize=FS["title"], fontweight="bold", color=INK,
             ha="left", va="center")
    if sub:
        fig.text(0.045, 0.842, sub, fontsize=FS["sub"], color=INK2, ha="left", va="center")
    return fig


def canvas(fig, rect=(0, 0, 1, 0.80)):
    """Full-width diagram axes with data units: x 0..100, y 0..(100*H/W*height)."""
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * (H * rect[3]) / (W * rect[2]))
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def clean(ax, left=False, bottom=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(left)
    ax.spines["bottom"].set_visible(bottom)
    ax.tick_params(length=0, labelsize=FS["tick"], pad=7)


def save(fig, sec, stem):
    out = ROOT / SECTIONS[sec]
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "svg", "pdf"):
        fig.savefig(out / f"{stem}.{ext}", dpi=DPI, facecolor="white")
    plt.close(fig)
    print("wrote", SECTIONS[sec], stem)


def box(ax, x, y, w, h, text="", fc="white", ec=NEUT, lw=1.6, fs=None, weight="normal",
        color=INK, ls="-", r=1.2, ha="center", z=2, linespacing=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=z))
    if text:
        tx = x + w / 2 if ha == "center" else x + 1.6
        ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs or FS["note"],
                fontweight=weight, color=color, zorder=z + 1, linespacing=linespacing)


def arrow(ax, p, q, color=NEUT, lw=1.8, ls="-", ms=16, z=1, style="-|>"):
    ax.annotate("", xy=q, xytext=p, zorder=z,
                arrowprops=dict(arrowstyle=style, color=color, lw=lw, ls=ls,
                                shrinkA=0, shrinkB=0, mutation_scale=ms))


def token(ax, x, y, used=False, r=1.25, color=NEUT):
    if used:
        ax.add_patch(Circle((x, y), r, fc="white", ec=INK3, lw=1.5, ls=(0, (2, 1.5)), zorder=4))
    else:
        ax.add_patch(Circle((x, y), r, fc=color, ec=color, lw=1.5, zorder=4))


def role_mark(ax, x, y, role, size=1.1, fill=True):
    c, m, _ = ROLE[role]
    if m == "o":
        ax.add_patch(Circle((x, y), size, fc=c if fill else "white", ec=c, lw=2, zorder=5))
    else:
        ax.add_patch(Rectangle((x - size, y - size), 2 * size, 2 * size,
                               fc=c if fill else "white", ec=c, lw=2, zorder=5))


def pct_axis(axis, ticks, decimals=0):
    axis.set_major_locator(FixedLocator(ticks))
    axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.{decimals}f}%"))


def ratio_axis(ax, lo=0.42, hi=1.25, ticks=(0.5, 0.75, 1.0)):
    ax.set_xscale("log")
    ax.set_xlim(lo, hi)
    ax.xaxis.set_major_locator(FixedLocator(list(ticks)))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.grid(axis="x", color=GRID, lw=1)
    ax.set_axisbelow(True)


def null_line(ax, y_top, text="1 = no role difference"):
    ax.axvline(1.0, color=INK3, lw=1.8, ls=(0, (4, 3)), zorder=1)
    ax.text(1.0, y_top, text, ha="center", va="bottom", fontsize=FS["small"], color=INK2)


def fig_y(fig, ax, y):
    """Convert a data y in ax to figure fraction."""
    return fig.transFigure.inverted().transform(ax.transData.transform((ax.get_xlim()[0], y)))[1]
