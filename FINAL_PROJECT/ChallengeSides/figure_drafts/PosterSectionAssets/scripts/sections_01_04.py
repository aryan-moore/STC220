"""Sections 01-04: background, research question, data/design, methods."""
from matplotlib.patches import Rectangle, Polygon, Circle, FancyBboxPatch
from common import *  # noqa: F401,F403


# =============================================================== 01 BACKGROUND
def s01A():
    fig = new_fig("Conceptual diagram · ABS challenge rules",
                  "How one ball/strike challenge works")
    ax = canvas(fig)
    # level 1-2
    box(ax, 30, 40, 40, 7.5, "Umpire calls a ball or a strike", fs=FS["label"] - 1, weight="bold")
    arrow(ax, (50, 40), (50, 35.5))
    box(ax, 16, 27.5, 68, 8, "Does the disadvantaged player request a review?",
        fc=PANEL, fs=FS["label"] - 1, weight="bold")
    # No branch
    arrow(ax, (30, 27.5), (17, 19.5))
    ax.text(21.5, 24.6, "No", fontsize=FS["note"], color=INK2, ha="right", fontweight="bold")
    box(ax, 2, 9.5, 28, 9.5, "Call stands\nbank unchanged", fs=FS["note"])
    # Yes branch
    arrow(ax, (70, 27.5), (70, 21))
    ax.text(71.5, 23.8, "Yes", fontsize=FS["note"], color=INK2, ha="left", fontweight="bold")
    box(ax, 52, 14, 36, 7, "ABS checks the tracked pitch", fs=FS["note"], weight="bold")
    arrow(ax, (62, 14), (55, 9.6))
    arrow(ax, (78, 14), (85, 9.6))
    box(ax, 38, -0.5, 30, 10.1, "", fs=FS["note"])
    ax.text(53, 6.4, "Call overturned", ha="center", fontsize=FS["note"], fontweight="bold", color=INK)
    ax.text(53, 3.6, "challenge kept", ha="center", fontsize=FS["note"], color=INK2)
    box(ax, 70, -0.5, 30, 10.1, "")
    ax.text(85, 6.4, "Call confirmed", ha="center", fontsize=FS["note"], fontweight="bold", color=INK)
    ax.text(85, 3.6, "one challenge used", ha="center", fontsize=FS["note"], color=INK2)
    # token states: before -> after
    for cx, used in ((49.6, False), (52.4, False)):
        pass
    token(ax, 51.6, 1.2, r=0.9); token(ax, 54.4, 1.2, r=0.9)
    token(ax, 83.6, 1.2, r=0.9); token(ax, 86.4, 1.2, used=True, r=0.9)
    ax.set_ylim(-2, ax.get_ylim()[1])
    token(ax, 4, 4.2, r=0.9); ax.text(6, 4.2, "available", fontsize=FS["small"], color=INK2, va="center")
    token(ax, 18, 4.2, used=True, r=0.9); ax.text(20, 4.2, "used", fontsize=FS["small"], color=INK2, va="center")
    save(fig, "01", "01A_ABS_Review_Decision_Flowchart")


def _unused_zone(ax, pitch, call, role, who):
    c, m, lt = ROLE[role]
    ax.set_xlim(-17, 17)
    ax.set_ylim(4, 50)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-8.5, 18), 17, 24, fc="#fafafa", ec=NEUT, lw=2.2, zorder=1))
    for x in (-8.5 + 17 / 3, -8.5 + 34 / 3):
        ax.plot([x, x], [18, 42], color=GRID, lw=1.2, zorder=1)
    for z in (26, 34):
        ax.plot([-8.5, 8.5], [z, z], color=GRID, lw=1.2, zorder=1)
    ax.add_patch(Polygon([(-8.5, 9), (8.5, 9), (8.5, 7.6), (0, 6.2), (-8.5, 7.6)],
                         closed=True, fc="white", ec=INK2, lw=1.6))
    ax.text(0, 43.2, "strike zone", ha="center", va="bottom", fontsize=FS["small"], color=INK3)
    px, pz = pitch
    ax.add_patch(Circle((px, pz), 1.45, fc="white", ec=INK, lw=2.2, zorder=4))
    ax.plot([px - 0.7, px + 0.7], [pz + 0.5, pz + 0.5], color="#c0392b", lw=0.9, zorder=5)
    ax.plot([px - 0.7, px + 0.7], [pz - 0.5, pz - 0.5], color="#c0392b", lw=0.9, zorder=5)
    return ax


def s01B():
    fig = new_fig("Conceptual diagram · who challenges which calls",
                  "Batters challenge strikes; fielders challenge balls",
                  "Schematic catcher's-eye view of two adverse calls")
    panels = (("Batting", (12.2, 31), "Called STRIKE", "Pitch outside the zone", "Batter may challenge"),
              ("Fielding", (5.0, 21.5), "Called BALL", "Pitch inside the zone", "Catcher or pitcher may challenge"))
    for i, (role, pitch, call, where, who) in enumerate(panels):
        c, m, lt = ROLE[role]
        x0 = 0.05 + i * 0.48
        ax = fig.add_axes([x0, 0.17, 0.42, 0.50])
        ax.set_xlim(-24, 24); ax.set_ylim(5, 45); ax.set_aspect("equal"); ax.axis("off")
        ax.add_patch(Rectangle((-8.5, 18), 17, 24, fc="#fafafa", ec=NEUT, lw=2.2, zorder=1))
        for x in (-8.5 + 17 / 3, -8.5 + 34 / 3):
            ax.plot([x, x], [18, 42], color=GRID, lw=1.2, zorder=1)
        for z in (26, 34):
            ax.plot([-8.5, 8.5], [z, z], color=GRID, lw=1.2, zorder=1)
        ax.add_patch(Polygon([(-8.5, 9), (8.5, 9), (8.5, 7.6), (0, 6.2), (-8.5, 7.6)],
                             closed=True, fc="white", ec=INK2, lw=1.6))
        ax.text(-9.5, 41, "strike\nzone", ha="right", va="top", fontsize=FS["small"], color=INK3)
        ax.text(10.5, 7.6, "plate", ha="left", va="center", fontsize=FS["small"], color=INK3)
        px, pz = pitch
        ax.add_patch(Circle((px, pz), 1.45, fc="white", ec=INK, lw=2.2, zorder=4))
        ax.text(15 if i == 0 else 10.8, pz + (5 if i == 0 else -5.5), call, ha="left", va="center",
                fontsize=FS["label"], fontweight="bold", color=INK)
        ax.plot([px + 0.9, 15.6 if i == 0 else 11.8], [pz + 1.2, pz + 3.8] if i == 0 else [pz - 1.2, pz - 4.2],
                color=INK2, lw=1.2)
        # header with role color bar
        fig.text(x0 + 0.21, 0.735, role, ha="center", va="center", fontsize=FS["label"] + 3,
                 fontweight="bold", color=INK)
        fig.lines.append(plt.Line2D([x0 + 0.16, x0 + 0.26], [0.70, 0.70], transform=fig.transFigure,
                                    color=c, lw=5, solid_capstyle="round"))
        fig.text(x0 + 0.21, 0.115, where, ha="center", va="center", fontsize=FS["note"], color=INK2)
        fig.text(x0 + 0.21, 0.06, who, ha="center", va="center", fontsize=FS["note"] + 1,
                 fontweight="bold", color=INK)
    save(fig, "01", "01B_Batting_vs_Fielding_Strike_Zone")


def s01C():
    fig = new_fig("Conceptual diagram · shared resource",
                  "Batting and fielding draw on the same team challenge bank")
    ax = canvas(fig)
    # roles
    for role, x, l1, l2 in (("Batting", 2, "When batting", "challenge a called strike"),
                            ("Fielding", 70, "When fielding", "challenge a called ball")):
        c, m, lt = ROLE[role]
        box(ax, x, 30, 28, 13, "", fc=lt, ec=c, lw=2.2)
        role_mark(ax, x + 3.5, 39.2, role, size=1.1)
        ax.text(x + 6, 39.2, role, fontsize=FS["label"], fontweight="bold", va="center", color=INK)
        ax.text(x + 2.5, 34.6, l1, fontsize=FS["note"], color=INK, va="center")
        ax.text(x + 2.5, 31.9, l2, fontsize=FS["small"], color=INK2, va="center")
    box(ax, 38, 28, 24, 17, "", fc="white", ec=NEUT, lw=2.4)
    ax.text(50, 41.2, "One team bank", ha="center", fontsize=FS["label"], fontweight="bold", color=INK)
    token(ax, 46.5, 34.5, r=2.0); token(ax, 53.5, 34.5, r=2.0)
    ax.text(50, 29.8, "2 challenges to start", ha="center", fontsize=FS["small"], color=INK2)
    arrow(ax, (30, 36.5), (37.6, 36.5), lw=2.4)
    arrow(ax, (70, 36.5), (62.4, 36.5), lw=2.4)
    # illustrative sequence
    ax.text(2, 21, "Illustrative sequence (not data)", fontsize=FS["note"], color=INK2, fontweight="bold")
    ax.plot([2, 98], [11, 11], color=LINE, lw=2, zorder=0)
    steps = [(8, "Start", (False, False), None),
             (33, "Fielding challenge\nfails", (False, True), "Fielding"),
             (63, "Batting challenge\nsucceeds", (False, True), "Batting"),
             (90, "Next failed\nchallenge", (True, True), None)]
    for x, lab, used, role in steps:
        token(ax, x - 2.2, 11, used=used[0], r=1.5); token(ax, x + 2.2, 11, used=used[1], r=1.5)
        ax.text(x, 15.2, lab, ha="center", va="bottom", fontsize=FS["small"], color=INK, linespacing=1.1)
    ax.text(63, 6.4, "bank kept", ha="center", fontsize=FS["small"], color=INK2)
    ax.text(33, 6.4, "one used", ha="center", fontsize=FS["small"], color=INK2)
    ax.text(90, 6.4, "none left", ha="center", fontsize=FS["small"], color=INK2)
    save(fig, "01", "01C_Shared_Challenge_Bank")


# =============================================================== 02 RESEARCH QUESTION
def s02A():
    c = D.counts("development_historical")
    fig = new_fig("Study design · four comparison groups",
                  "Each adverse call falls into one role × inventory cell")
    ax = canvas(fig)
    x0, cw, ch, gap = 22, 26, 13, 3
    ax.text(x0 + cw / 2, 45, "2 challenges left", ha="center", fontsize=FS["label"], fontweight="bold", color=INK)
    ax.text(x0 + cw + gap + cw / 2, 45, "1 challenge left", ha="center", fontsize=FS["label"], fontweight="bold", color=INK)
    for j, (role, key, y) in enumerate((("Batting", "Batting", 26), ("Fielding", "Fielding", 8))):
        col, m, lt = ROLE[role]
        role_mark(ax, 3.2, y + ch / 2, role, size=1.1)
        ax.text(5.6, y + ch / 2 + 1.2, role, fontsize=FS["label"], fontweight="bold", va="center", color=INK)
        ax.text(5.6, y + ch / 2 - 2.0, "called strikes" if role == "Batting" else "called balls",
                fontsize=FS["small"], color=INK2, va="center")
        for k, bank in enumerate(("2", "1")):
            x = x0 + k * (cw + gap)
            n, req = c[(key, bank)]
            box(ax, x, y, cw, ch, "", fc=lt if bank == "2" else "white", ec=col, lw=2.2)
            ax.text(x + cw / 2, y + ch / 2 + 1.6, f"{n:,}", ha="center", fontsize=FS["label"] + 2,
                    fontweight="bold", color=INK)
            ax.text(x + cw / 2, y + ch / 2 - 2.4, "opportunities", ha="center", fontsize=FS["small"], color=INK2)
            log("02A", f"{key} bank{bank} opportunities", n, src="ResearchSummary/DATA/summary_statistics.csv (development_historical)")
        arrow(ax, (x0 + cw + 0.4, y + ch / 2), (x0 + cw + gap - 0.4, y + ch / 2), lw=2, ms=13)
    # bracket to the right
    bx = x0 + 2 * cw + gap + 3
    ax.plot([bx, bx + 2, bx + 2, bx], [32.5, 32.5, 14.5, 14.5], color=NEUT, lw=2)
    arrow(ax, (bx + 2, 23.5), (bx + 5, 23.5), lw=2, ms=13)
    ax.text(bx + 6, 26.0, "Within-role\nchange,", fontsize=FS["note"], color=INK, va="center", linespacing=1.1)
    ax.text(bx + 6, 20.6, "compared\nacross roles", fontsize=FS["note"], color=INK, va="center",
            linespacing=1.1, fontweight="bold")
    ax.text(x0, 2.2, "Counts: development sample, 1,339 games", fontsize=FS["small"], color=INK2)
    save(fig, "02", "02A_Role_by_Inventory_Matrix")


def s02B():
    fig = new_fig("Conceptual diagram · the contrast we estimate",
                  "Two within-role changes, one between-role comparison")
    ax = canvas(fig)
    for role, y in (("Batting", 30), ("Fielding", 8)):
        c, m, lt = ROLE[role]
        box(ax, 2, y, 30, 12, "", fc=lt, ec=c, lw=2.2)
        role_mark(ax, 5.5, y + 8.2, role, size=1.0)
        ax.text(8, y + 8.2, role, fontsize=FS["label"], fontweight="bold", va="center", color=INK)
        ax.text(4, y + 3.4, "1 left vs. 2 left", fontsize=FS["note"], va="center", color=INK)
        arrow(ax, (32.4, y + 6), (39.5, 25 + (3 if role == "Batting" else -3)), lw=2.2)
    box(ax, 40, 17, 30, 16, "", fc=PANEL, ec=NEUT, lw=2.2)
    ax.text(55, 28.6, "Between-role", ha="center", fontsize=FS["label"], fontweight="bold", color=INK)
    ax.text(55, 25.2, "comparison", ha="center", fontsize=FS["label"], fontweight="bold", color=INK)
    ax.text(55, 20.4, "fielding ÷ batting change", ha="center", fontsize=FS["small"], color=INK2)
    arrow(ax, (70.4, 28), (74.5, 34), lw=2)
    arrow(ax, (70.4, 22), (74.5, 16), lw=2)
    box(ax, 75, 30, 24.5, 9, "", ec=INK3, lw=1.6)
    ax.text(76.5, 36.2, "Ratio = 1", fontsize=FS["note"], fontweight="bold", color=INK, va="center")
    ax.text(76.5, 32.6, "same association", fontsize=FS["small"], color=INK2, va="center")
    box(ax, 75, 11, 24.5, 9, "", ec=INK3, lw=1.6)
    ax.text(76.5, 17.2, "Ratio < 1", fontsize=FS["note"], fontweight="bold", color=INK, va="center")
    ax.text(76.5, 13.6, "more decline in fielding", fontsize=FS["small"], color=INK2, va="center")
    ax.text(2, 2.0, "Estimated on the odds scale, after adjusting for game context",
            fontsize=FS["small"], color=INK2)
    save(fig, "02", "02B_Contrast_Schematic")


def s02C():
    fig = new_fig("Research question", "One resource, two roles, one question")
    ax = canvas(fig)
    box(ax, 2, 19, 17, 15, "", ec=NEUT, lw=2.2)
    ax.text(10.5, 29.4, "Team bank", ha="center", fontsize=FS["label"], fontweight="bold", color=INK)
    token(ax, 8, 23.6, r=1.6); token(ax, 13, 23.6, r=1.6)
    for role, y, lab in (("Batting", 37, "called strike"), ("Fielding", 13, "called ball")):
        c, m, lt = ROLE[role]
        ax.plot([19.2, 24, 24, 52], [26.5, 26.5, y, y], color=c, lw=3, solid_joinstyle="round", zorder=1)
        role_mark(ax, 28, y, role, size=1.2)
        ax.text(30.5, y + 2.6, f"{role}: {lab}", fontsize=FS["note"], va="center", color=INK)
        box(ax, 52, y - 3.5, 13, 7, "request?", fs=FS["note"], ec=c, lw=2)
        ax.plot([65, 70, 70], [y, y, 26.5], color=c, lw=3, zorder=1)
    arrow(ax, (70, 26.5), (73.5, 26.5), lw=2.4)
    box(ax, 74, 12, 25, 29, "", fc=PANEL, ec=NEUT, lw=2.2)
    ax.text(86.5, 36, "Does having", ha="center", fontsize=FS["label"], color=INK)
    ax.text(86.5, 31.6, "1 vs. 2 left", ha="center", fontsize=FS["label"] + 2, fontweight="bold", color=INK)
    ax.text(86.5, 27.2, "relate differently", ha="center", fontsize=FS["label"], color=INK)
    ax.text(86.5, 23.0, "to requests", ha="center", fontsize=FS["label"], color=INK)
    ax.text(86.5, 18.6, "in each role?", ha="center", fontsize=FS["label"], color=INK)
    save(fig, "02", "02C_Research_Question_Diagram")


# =============================================================== 03 DATA AND DESIGN
def s03A():
    fd, fh = D.fun_dev, D.fun_hold
    idx = {r["stage"]: i for i, r in enumerate(fd)}
    stages = [("all_events", "All pitches", ""),
              ("regulation", "Regulation", "innings 1–9"),
              ("ordinary_original_calls", "Umpire-called", "balls & strikes"),
              ("ordinary_geometry_valid", "Usable pitch", "location"),
              ("positive_inventory_historical", "Team had ≥1", "challenge left"),
              ("final_known_count_keys_removed", "Final cohort", "screens applied")]
    fig = new_fig("Data pipeline · observed counts", "From every pitch to the analysis cohorts")
    ax = canvas(fig)
    w, gap, y = 14.6, 2.1, 25
    ax.text(1, y + 17.5, "Pitches", fontsize=FS["small"], color=INK2, fontweight="bold")
    for i, (key, l1, l2) in enumerate(stages):
        x = 1 + i * (w + gap)
        d, h = int(fd[idx[key]]["events"]), int(fh[idx[key]]["events"])
        log("03A", f"funnel {key} dev/holdout", d, h, "", "HoldoutValidation/tables/*_funnel.csv")
        box(ax, x, y, w, 15, "", fc="white", ec=NEUT, lw=1.6)
        ax.text(x + w / 2, y + 12.3, l1, ha="center", fontsize=FS["small"], fontweight="bold", color=INK)
        ax.text(x + w / 2, y + 9.9, l2, ha="center", fontsize=FS["small"] - 1, color=INK2)
        ax.text(x + w / 2, y + 5.6, f"{d:,}", ha="center", fontsize=FS["note"], fontweight="bold", color=INK)
        ax.text(x + w / 2, y + 2.2, f"{h:,}", ha="center", fontsize=FS["note"], color=INK2)
        if i:
            arrow(ax, (x - gap + 0.2, y + 7.5), (x - 0.2, y + 7.5), lw=1.6, ms=11)
    ax.text(1, y - 2.6, "Bold = development (1,339 games)     Gray = reserved (483 games)",
            fontsize=FS["small"], color=INK2, va="top")
    # labeling and split
    ylab = 3
    box(ax, 18, ylab, 30, 12, "", fc=PANEL, ec=NEUT, lw=1.6)
    ax.text(33, ylab + 8.6, "Role & inventory labels", ha="center", fontsize=FS["note"], fontweight="bold", color=INK)
    ax.text(33, ylab + 5.2, "strike → batting · ball → fielding", ha="center", fontsize=FS["small"], color=INK2)
    ax.text(33, ylab + 2.2, "2 or 1 challenge left", ha="center", fontsize=FS["small"], color=INK2)
    ax.plot([92.6, 92.6, 33, 33], [y, y - 6, y - 6, ylab + 12.2], color=NEUT, lw=1.6, zorder=0)
    arrow(ax, (33, y - 6), (33, ylab + 12.2), lw=1.6, ms=11)
    box(ax, 56, ylab + 6.4, 43, 6.4, "", fc=NEUT, ec=NEUT)
    ax.text(58, ylab + 9.6, "Model development", fontsize=FS["note"], fontweight="bold", color="white", va="center")
    ax.text(97, ylab + 9.6, "1,339 games", fontsize=FS["small"], color="white", va="center", ha="right")
    box(ax, 56, ylab - 0.6, 43, 6.4, "", fc="white", ec=NEUT, lw=1.8, ls=(0, (4, 2)))
    ax.text(58, ylab + 2.6, "Frozen reserved validation", fontsize=FS["note"], fontweight="bold", color=INK, va="center")
    ax.text(97, ylab + 2.6, "483 games", fontsize=FS["small"], color=INK2, va="center", ha="right")
    arrow(ax, (48.2, ylab + 9.6), (55.6, ylab + 9.6), lw=1.6, ms=11)
    arrow(ax, (48.2, ylab + 2.6), (55.6, ylab + 2.6), lw=1.6, ms=11)
    save(fig, "03", "03A_Data_Pipeline_with_Counts")


def s03B():
    gd, od, rd = D.totals("development_historical")
    gh, oh, rh = D.totals("holdout_frozen")
    fig = new_fig("Dataset overview · 2026 regular season",
                  "Two samples from one season",
                  "Development games built the model; reserved games tested it once")
    # top: game split
    a = fig.add_axes([0.045, 0.60, 0.91, 0.11])
    a.set_xlim(0, 2425); a.set_ylim(0, 1); a.axis("off")
    segs = [(0, 1339, NEUT, "white", "1,339 development", None),
            (1339, 603, "#d9d9d9", INK, "603 not used here", None),
            (1942, 483, "white", INK, "483 reserved", "///")]
    for x, wd, fc, tc, lab, hatch in segs:
        a.add_patch(Rectangle((x + 4, 0), wd - 8, 1, fc=fc, ec=NEUT, lw=1.6, hatch=hatch))
        a.text(x + wd / 2, 0.5, lab, ha="center", va="center", fontsize=FS["note"], color=tc,
               fontweight="bold", bbox=dict(fc="white", ec="none", pad=1.5) if hatch else None)
    fig.text(0.045, 0.745, "Games (2,425 total)", fontsize=FS["note"], color=INK2, fontweight="bold")
    # bottom: paired bars per metric
    metrics = [("Opportunities", od, oh, "adverse called pitches"), ("Requests", rd, rh, "challenges sought")]
    for i, (name, dv, hv, sub) in enumerate(metrics):
        ax = fig.add_axes([0.30, 0.31 - i * 0.24, 0.50, 0.17])
        ax.set_xlim(0, dv * 1.0); ax.set_ylim(-0.6, 1.6); ax.axis("off")
        ax.barh(1, dv, height=0.75, color=NEUT)
        ax.barh(0, hv, height=0.75, color="white", edgecolor=NEUT, lw=1.6, hatch="///")
        ax.text(dv * 1.02, 1, f"{dv:,}", va="center", fontsize=FS["label"], fontweight="bold", color=INK, clip_on=False)
        ax.text(hv + dv * 0.02, 0, f"{hv:,}", va="center", fontsize=FS["label"], color=INK, clip_on=False)
        fig.text(0.045, 0.31 - i * 0.24 + 0.105, name, fontsize=FS["label"], fontweight="bold", color=INK, va="center")
        fig.text(0.045, 0.31 - i * 0.24 + 0.055, sub, fontsize=FS["small"], color=INK2, va="center")
        log("03B", name + " dev/holdout", dv, hv, "", "ResearchSummary/DATA/summary_statistics.csv")
    fig.text(0.30, 0.035, "■ Development    ▨ Reserved validation", fontsize=FS["small"], color=INK2)
    save(fig, "03", "03B_Dataset_Overview")


def s03C():
    cd, ch = D.counts("development_matched"), D.counts("holdout_frozen")
    td, th = sum(v[0] for v in cd.values()), sum(v[0] for v in ch.values())
    fig = new_fig("Observed counts · opportunity mix",
                  "Share of each sample's opportunities, by role and inventory")
    ax = fig.add_axes([0.30, 0.11, 0.56, 0.62])
    clean(ax, bottom=True)
    ax.set_xlim(0, 62); ax.set_ylim(-0.55, 4.2)
    groups = [("Batting", "2"), ("Batting", "1"), ("Fielding", "2"), ("Fielding", "1")]
    ys = [3.3, 2.3, 1.0, 0.0]
    for (role, bank), y in zip(groups, ys):
        c, m, lt = ROLE[role]
        nd, nh = cd[(role, bank)][0], ch[(role, bank)][0]
        sd, sh = 100 * nd / td, 100 * nh / th
        ax.barh(y + 0.2, sd, height=0.36, color=c, edgecolor=c)
        ax.barh(y - 0.2, sh, height=0.36, color="white", edgecolor=c, lw=1.6, hatch="///")
        ax.text(sd + 0.8, y + 0.2, f"{sd:.0f}%  ({nd:,})", va="center", fontsize=FS["small"], color=INK)
        ax.text(sh + 0.8, y - 0.2, f"{sh:.0f}%  ({nh:,})", va="center", fontsize=FS["small"], color=INK2)
        lab = "2 challenges left" if bank == "2" else "1 challenge left"
        fig.text(0.045 + 0.02, fig_y(fig, ax, y), lab, fontsize=FS["note"], color=INK, va="center")
        log("03C", f"{role} bank{bank} opportunities dev_matched/holdout", nd, nh, "", "summary_statistics.csv")
    for role, y in (("Batting", 2.8), ("Fielding", 0.5)):
        c, m, _ = ROLE[role]
        fig.text(0.045, fig_y(fig, ax, y + 0.95), ("● " if m == "o" else "■ ") + role,
                 fontsize=FS["label"], fontweight="bold", color=INK, va="center")
    ax.set_xlim(0, 62); ax.set_ylim(-0.55, 4.2)
    pct_axis(ax.xaxis, [0, 20, 40, 60])
    ax.set_yticks([])
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    fig.text(0.30, 0.025, "Solid = development (188,046)    Hatched = reserved (67,743)",
             fontsize=FS["small"], color=INK2)
    save(fig, "03", "03C_Opportunity_Composition")


# =============================================================== 04 METHODS
def s04A():
    fig = new_fig("Analysis workflow", "Four steps, with the specification frozen before validation")
    ax = canvas(fig)
    steps = [("1", "Observed rates", "requests ÷\nopportunities", "rates by group"),
             ("2", "Context adjustment", "logistic regression\nby role", "adjusted probabilities"),
             ("3", "Role × inventory", "fielding change\nvs. batting change", "odds-ratio ratio"),
             ("4", "Frozen validation", "483 reserved games,\nrun once", "pass: upper 95% < 1")]
    w, gap, y = 21.0, 4.3, 22
    for i, (n, t, d, out) in enumerate(steps):
        x = 1.5 + i * (w + gap)
        dashed = i == 3
        box(ax, x, y, w, 19, "", fc=PANEL if not dashed else "white", ec=NEUT, lw=2, ls=(0, (4, 2)) if dashed else "-")
        ax.add_patch(Circle((x + w / 2, y + 19), 2.0, fc=NEUT, ec=NEUT, zorder=4))
        ax.text(x + w / 2, y + 18.9, n, ha="center", va="center", color="white", fontsize=FS["note"], fontweight="bold", zorder=5)
        ax.text(x + w / 2, y + 14.2, t, ha="center", va="center", fontsize=FS["note"], fontweight="bold", color=INK)
        ax.text(x + w / 2, y + 9.4, d, ha="center", va="center", fontsize=FS["small"], color=INK, linespacing=1.15)
        ax.plot([x + 1.6, x + w - 1.6], [y + 5.4, y + 5.4], color=LINE, lw=1)
        ax.text(x + w / 2, y + 2.7, out, ha="center", va="center", fontsize=FS["small"], color=INK2)
        if i:
            arrow(ax, (x - gap + 0.4, y + 9.5), (x - 0.4, y + 9.5), lw=2, ms=13)
    fx = 1.5 + 3 * (w + gap) - gap / 2
    ax.plot([fx, fx], [y - 3, y + 22], color=INK, lw=2, ls=(0, (2, 2)))
    ax.text(fx, y + 23, "specification frozen", ha="center", fontsize=FS["small"], fontweight="bold", color=INK)
    # smoother branch (original designated primary test)
    sx = 1.5 + (w + gap)
    ax.plot([sx + w / 2, sx + w / 2], [y, 14.5], color=INK3, lw=1.6, ls=(0, (3, 2)))
    box(ax, sx - 10, 3, w + 20, 11.5, "", fc="white", ec=INK3, lw=1.6, ls=(0, (3, 2)))
    ax.text(sx + w / 2, 10.8, "Original designated test: empirical smoother", ha="center", fontsize=FS["small"], fontweight="bold", color=INK)
    p = float(pick(D.robust, result_id="historical_H1_original")["p_value"])
    ax.text(sx + w / 2, 6.6, f"not significant (p = {p:.3f})", ha="center", fontsize=FS["small"], color=INK2)
    log("04A", "Smoother H1 p", p, src="robustness_results.csv historical_H1_original")
    save(fig, "04", "04A_Analysis_Workflow")


def s04B():
    fig = new_fig("Methods · context adjustment",
                  "Which game situations enter the role-specific model")
    ax = canvas(fig)
    chips = ["Pitch location & distance to zone edge", "Ball–strike count", "Inning, outs, runners on base",
             "Score margin", "Team, handedness, home, date", "Opponent's challenges left", "Prior review history"]
    y0 = 43
    for i, c in enumerate(chips):
        y = y0 - i * 6.2
        box(ax, 1, y, 39, 4.9, c, fc=PANEL, ec=LINE, lw=1.2, fs=FS["small"], ha="left", r=0.9)
        ax.plot([40.2, 44, 47.5], [y + 2.45, y + 2.45, 25], color=LINE, lw=1.4, zorder=0)
    ax.text(1, 48.8, "Game context (adjusted for)", fontsize=FS["note"], fontweight="bold", color=INK2)
    box(ax, 48, 16, 24, 18, "", fc="white", ec=NEUT, lw=2.4)
    ax.text(60, 28.8, "Logistic regression", ha="center", fontsize=FS["note"], fontweight="bold", color=INK)
    ax.text(60, 25.2, "fit separately", ha="center", fontsize=FS["small"], color=INK2)
    ax.text(60, 22.2, "for each role", ha="center", fontsize=FS["small"], color=INK2)
    for x, role in ((55.5, "Batting"), (64.5, "Fielding")):
        role_mark(ax, x, 18.6, role, size=1.0)
    box(ax, 48, 40, 24, 7, "Inventory: 1 vs. 2 left", fc="white", ec=NEUT, lw=1.6, fs=FS["small"], weight="bold")
    arrow(ax, (60, 40), (60, 34.4), lw=2)
    arrow(ax, (72.4, 25), (77.6, 25), lw=2.2)
    box(ax, 78, 17, 21, 16, "", fc=PANEL, ec=NEUT, lw=2)
    ax.text(88.5, 28.4, "Output", ha="center", fontsize=FS["small"], color=INK2)
    ax.text(88.5, 24.8, "conditional", ha="center", fontsize=FS["note"], fontweight="bold", color=INK)
    ax.text(88.5, 21.4, "inventory association", ha="center", fontsize=FS["small"], color=INK)
    ax.text(48, 6.5, "Compares requests in similar situations.", fontsize=FS["note"], color=INK)
    ax.text(48, 2.6, "It does not establish cause.", fontsize=FS["note"], color=INK, fontweight="bold")
    save(fig, "04", "04B_Context_Adjustment_Schematic")


def s04C():
    fig = new_fig("Observed counts · inning composition",
                  "Opportunities with 1 challenge left come later in games",
                  "Share of each group's opportunities by inning · outlined = 2 left, filled = 1 left")
    for i, (role, key) in enumerate((("Batting", "Batter"), ("Fielding", "Defense"))):
        c, m, lt = ROLE[role]
        ax = fig.add_axes([0.08 + i * 0.47, 0.13, 0.40, 0.55])
        clean(ax, bottom=True)
        inn2, s2, n2 = D.inning_shares(key, "2.0")
        inn1, s1, n1 = D.inning_shares(key, "1.0")
        ax.bar([x - 0.2 for x in inn2], s2, width=0.4, color="white", edgecolor=c, lw=1.6)
        ax.bar([x + 0.2 for x in inn1], s1, width=0.4, color=c, edgecolor=c)
        m2, m1 = D.mean_inning(key, "2.0"), D.mean_inning(key, "1.0")
        ax.set_ylim(0, 27)
        for mval, lab, yy in ((m2, "2 left", 25.2), (m1, "1 left", 25.2)):
            ax.plot([mval, mval], [0, 22.5], color=INK, lw=1.4, ls=(0, (3, 2)), zorder=3)
        ax.text(m2 - 0.15, 23.2, f"mean {m2:.1f}", ha="right", va="bottom", fontsize=FS["small"], color=INK2)
        ax.text(m1 + 0.15, 23.2, f"mean {m1:.1f}", ha="left", va="bottom", fontsize=FS["small"], color=INK)
        ax.set_xticks(range(1, 10))
        ax.set_xlabel("Inning", fontsize=FS["tick"], labelpad=6)
        pct_axis(ax.yaxis, [0, 10, 20])
        ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
        if i:
            ax.tick_params(labelleft=False)
        fig.text(0.08 + i * 0.47, 0.755, ("● " if m == "o" else "■ ") + role, fontsize=FS["label"] + 1,
                 fontweight="bold", color=INK, va="center")
        log("04C", f"{role} mean inning 2/1", m2, m1, "", "explanatory_details.csv history_composition; shares from ChallengeSides/tables/raw_inning_distribution.csv")
    # shared key
    save(fig, "04", "04C_Inning_Composition")


ALL = [s01A, s01B, s01C, s02A, s02B, s02C, s03A, s03B, s03C, s04A, s04B, s04C]
