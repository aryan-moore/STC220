"""Add a title and caption above an existing figure without moving or resizing any of its content.

The canvas grows at the top; every axes, figure text and legend keeps its absolute position (inches from the
bottom), so the plotted content is unchanged.
"""
import textwrap

INK, INK2 = "#1a1a1a", "#555555"


def add_header(fig, title, caption, title_fs=22, cap_fs=15, left_in=0.15, top_in=0.14, gap_in=0.10, after_in=0.0):
    w, h = fig.get_size_inches()
    anchors = [(lg, lg.get_bbox_to_anchor().transformed(fig.transFigure.inverted())) for lg in fig.legends]
    chars = int((w - 2 * left_in) * 72 / (cap_fs * 0.455))
    lines = textwrap.wrap(caption, chars)
    th, lh = title_fs / 72 * 1.2, cap_fs / 72 * 1.38
    extra = top_in + th + gap_in + len(lines) * lh + after_in
    H = h + extra
    s = h / H
    for ax in fig.axes:
        p = ax.get_position()
        ax.set_position([p.x0, p.y0 * s, p.width, p.height * s])
    for t in fig.texts:
        x, y = t.get_position()
        t.set_position((x, y * s))
    for lg, bb in anchors:
        lg.set_bbox_to_anchor((bb.x0, bb.y0 * s, bb.width, bb.height * s), transform=fig.transFigure)
    fig.set_size_inches(w, H)
    fig.text(left_in / w, 1 - (top_in + th / 2) / H, title, fontsize=title_fs, fontweight="bold", color=INK,
             ha="left", va="center")
    for i, line in enumerate(lines):
        fig.text(left_in / w, 1 - (top_in + th + gap_in + (i + .5) * lh) / H, line, fontsize=cap_fs, color=INK2,
                 ha="left", va="center")
    return H
