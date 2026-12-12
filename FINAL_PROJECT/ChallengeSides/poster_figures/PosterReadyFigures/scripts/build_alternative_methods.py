"""Alternative statistical methods: compact side-by-side schematic. No fitting; nothing is re-estimated.

A. Bayesian partial pooling (SCHEMATIC positions, not fitted values). Structure as implemented in
   role_models.py / reconciliation.py: team contrasts b_j ~ N(theta_j, S), theta_j ~ N(mu, tau^2);
   estimand exp(mu), a pooled odds-ratio ratio. The 5 illustrative teams follow the normal-normal
   shrinkage rule theta_j = mu + (1 - B_j)(b_j - mu), B_j = se_j^2 / (se_j^2 + tau^2), so wider
   (less certain) estimates move further toward mu.
B. Empirical smoother (grids.py / reconciliation.py): Gaussian kernel over margin (SD 1 in) and inning
   (SD 1.5) within count x score strata; smoothed rates r_B2, r_B1, r_D2, r_D1;
   Q = (r_D1/r_D2)/(r_B1/r_B2), a ratio of probability ratios. No regression model.
"""
from style import plt, OUT, NEUT, GRID, DPI
from matplotlib.patches import Rectangle, Ellipse, FancyArrowPatch

plt.rcParams['mathtext.fontset'] = 'stixsans'
INK, INK2 = '#000000', '#333333'
W, H = 10.0, 3.0
f = plt.figure(figsize=(W, H), facecolor='white')
ax = f.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect('equal'); ax.axis('off')
HF, LF, SF = 14, 13, 12


def arrow(p, q, lw=1.2, ms=10, color=NEUT):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle='-|>', mutation_scale=ms, lw=lw, color=color,
                                 shrinkA=0, shrinkB=0, zorder=4))


ax.text(0.15, H - 0.24, 'Alternative Statistical Methods', fontsize=18, weight='bold', color=INK, va='center')

# ------------------------------------------------------------------ A. partial pooling (schematic)
hy = 2.36
ax.text(0.15, hy, 'A. Bayesian partial pooling', fontsize=HF, weight='bold', color=INK, va='center')
ax.text(2.82, hy, '(schematic)', fontsize=SF, color=INK2, va='center', style='italic')
x0, x1, mu_u = 1.45, 4.75, 0.0
X = lambda v: (x0 + x1) / 2 + v * (x1 - x0) / 4.0          # schematic units -2..2
tau = 0.7
teams = [(-1.8, .55), (-0.8, .20), (0.3, .50), (1.0, .20), (1.8, .50)]   # (team estimate, uncertainty)
yt, yb = 1.62, 0.86
ax.text(0.15, yt, '30 team\nestimates', fontsize=SF, color=INK, va='center', linespacing=1.05)
ax.text(0.15, yb, 'Partially\npooled', fontsize=SF, color=INK, va='center', linespacing=1.05)
xm = X(mu_u)
ax.plot([xm, xm], [yb - .2, yt + .3], color=INK, lw=1.3, ls=(0, (4, 3)), zorder=1)
ax.text(xm, yt + .42, r'MLB-wide estimate $\mu$', fontsize=SF, color=INK, ha='center', va='center')
for b, se in teams:
    B = se ** 2 / (se ** 2 + tau ** 2)
    th = mu_u + (1 - B) * (b - mu_u)
    h = .55 * se
    ax.plot([X(b - h), X(b + h)], [yt, yt], color=NEUT, lw=1.3, zorder=2)
    for e in (b - h, b + h):
        ax.plot([X(e)] * 2, [yt - .06, yt + .06], color=NEUT, lw=1.3, zorder=2)
    ax.scatter([X(b)], [yt], s=40, facecolor='white', edgecolor=NEUT, lw=1.4, zorder=3)
    arrow((X(b), yt - .1), (X(th), yb + .1), lw=.9, ms=7, color='#8a8a8a')
    ax.scatter([X(th)], [yb], s=40, color=NEUT, zorder=3)
ax.text(X(-0.35), yt + .02, '…', fontsize=SF, color=INK2, ha='center', va='center')
ax.text(0.15, 0.34, r'Less certain teams (wider bars) move further toward $\mu$', fontsize=SF, color=INK2,
        va='center')
ax.text(0.15, 0.10, r'Estimates $e^{\mu}$, a pooled odds-ratio ratio', fontsize=SF, color=INK2, va='center')

# ------------------------------------------------------------------ B. empirical smoothing
ox = 5.15
ax.text(ox, hy, 'B. Empirical smoothing', fontsize=HF, weight='bold', color=INK, va='center')
gx, gy, gw, gh, nc, nr = 5.45, 0.80, 1.40, 1.10, 18, 9
cw, ch = gw / nc, gh / nr
for i in range(nr + 1):
    ax.plot([gx, gx + gw], [gy + i * ch] * 2, color=GRID, lw=.6, zorder=1)
for j in range(nc + 1):
    ax.plot([gx + j * cw] * 2, [gy, gy + gh], color=GRID, lw=.6, zorder=1)
ax.add_patch(Rectangle((gx, gy), gw, gh, fc='none', ec=INK2, lw=1.0, zorder=2))
cx, cy = 10, 4
ex, ey = gx + (cx + .5) * cw, gy + (cy + .5) * ch
for a, al in [(3.0, .14), (2.0, .30), (1.0, .65)]:        # 1-3 SD contours: SD 1 in x 1.5 innings
    ax.add_patch(Ellipse((ex, ey), 2 * a * cw, 2 * a * 1.5 * ch, fc=NEUT, alpha=al, ec='none', zorder=2))
ax.add_patch(Rectangle((gx + cx * cw, gy + cy * ch), cw, ch, fc=INK, ec='none', zorder=3))
ax.text(gx + gw / 2, gy - .14, 'pitch location', fontsize=SF, color=INK2, ha='center', va='center')
ax.text(gx - .08, gy + gh / 2, 'inning', fontsize=SF, color=INK2, ha='right', va='center', rotation=90)
ax.text(ox, 0.34, 'Nearby pitches get more weight,', fontsize=SF, color=INK, va='center')
ax.text(ox, 0.10, 'within count × score groups', fontsize=SF, color=INK2, va='center')

arrow((gx + gw + .08, gy + gh / 2), (7.18, gy + gh / 2))
c1, c2, rl = 8.08, 8.50, 7.85
ax.text((c1 + c2) / 2, 2.02, 'Smoothed rates', fontsize=SF, color=INK, ha='center', va='center')
ax.text(c1, 1.72, '2 left', fontsize=SF - 1, color=INK2, ha='center', va='center')
ax.text(c2, 1.72, '1 left', fontsize=SF - 1, color=INK2, ha='center', va='center')
for yy, role, k in [(1.42, 'Batting', 'B'), (1.08, 'Fielding', 'D')]:
    ax.text(rl, yy, role, fontsize=SF, color=INK, ha='right', va='center')
    ax.text(c1, yy, rf'$r_{{\mathrm{{{k}2}}}}$', fontsize=LF + 1, color=INK, ha='center', va='center')
    ax.text(c2, yy, rf'$r_{{\mathrm{{{k}1}}}}$', fontsize=LF + 1, color=INK, ha='center', va='center')

arrow((c2 + .2, gy + gh / 2), (c2 + .4, gy + gh / 2))
ax.text(9.85, gy + gh / 2 + .02,
        r'$Q=\dfrac{r_{\mathrm{D1}}/r_{\mathrm{D2}}}{r_{\mathrm{B1}}/r_{\mathrm{B2}}}$',
        fontsize=LF, color=INK, ha='right', va='center')
ax.text(9.85, 0.34, 'Ratio of probability ratios,', fontsize=SF, color=INK, ha='right', va='center')
ax.text(9.85, 0.10, 'not odds ratios', fontsize=SF, color=INK2, ha='right', va='center')

out = OUT / 'Alternative_Methods'
for ext in ('svg', 'pdf', 'png'):
    f.savefig(out / f'Alternative_Methods_Hierarchy_vs_Smoothing.{ext}', dpi=DPI, facecolor='white')
print('wrote', out)
