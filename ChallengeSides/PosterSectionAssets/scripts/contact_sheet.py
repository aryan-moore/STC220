"""Thumbnail contact sheet of all candidate visuals (and ad-hoc review sheets)."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from common import ROOT, SECTIONS, INK, INK2

plt.rcParams["font.family"] = ["Avenir Next", "Helvetica Neue", "Arial"]


def pngs(sec):
    return sorted((ROOT / SECTIONS[sec]).glob("0*[ABC]_*.png"))


def sheet(files, out, cols=3, thumb_w=4.0, labels=None, title=None):
    n = len(files)
    rows = (n + cols - 1) // cols
    th = thumb_w * 0.625
    top = 0.7 if title else 0.15
    fig = plt.figure(figsize=(cols * (thumb_w + 0.25) + 0.25, rows * (th + 0.5) + top))
    if title:
        fig.text(0.02, 1 - 0.35 / fig.get_figheight(), title, fontsize=18, fontweight="bold", color=INK, va="center")
    for i, f in enumerate(files):
        r, c = divmod(i, cols)
        x = (0.25 + c * (thumb_w + 0.25)) / fig.get_figwidth()
        y = 1 - (top + (r + 1) * (th + 0.5) - 0.1) / fig.get_figheight()
        ax = fig.add_axes([x, y, thumb_w / fig.get_figwidth(), th / fig.get_figheight()])
        ax.imshow(mpimg.imread(f)); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#cccccc"); s.set_linewidth(0.8)
        fig.text(x, y + (th + 0.08) / fig.get_figheight(), labels[i] if labels else f.stem.replace("_", " "),
                 fontsize=9.5, color=INK2, va="bottom", fontweight="bold")
    fig.savefig(out, dpi=150, facecolor="white")
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    if len(sys.argv) > 2:          # review mode: contact_sheet.py OUT.png sec sec ...
        files = [f for s in sys.argv[2:] for f in pngs(s)]
        sheet(files, Path(sys.argv[1]), cols=2, thumb_w=6.5)
    else:
        files = [f for s in SECTIONS for f in pngs(s)]
        sheet(files, ROOT / "VISUAL_CATALOG_contact_sheet.png", cols=3,
              title="ChallengeSides — poster visual library (24 candidates)")
