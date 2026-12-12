"""Model fit vs. complexity: plots model_complexity_cv.csv (from model_complexity_cv.py). No fitting here."""
import csv
from style import plt, OUT, INK, INK2, INK3, NEUT, DPI, m
from matplotlib.ticker import FixedLocator, FuncFormatter

HERE = OUT / 'scripts'
R = list(csv.DictReader(open(HERE / 'model_complexity_cv.csv')))
terms = [int(r['features']) for r in R]
ll = [float(r['oof_logloss']) for r in R]
assert terms == [4, 54, 112, 190]

INK = "#000000"                     # pure black text
ACC = NEUT                          # single colour throughout
GRIDC = '#ededed'
NAMES = ['Base', '+ Location', '+ Game state', '+ Other context']
x = range(4)

W, H = 10.0, 4.83
f = plt.figure(figsize=(W, H))
L, Wd = 1.25, 8.45                  # axes left / width (in)
top, ph = 1.30, 2.00                # axes top / height (in)
ax = f.add_axes([L / W, (H - top - ph) / H, Wd / W, ph / H])

# line segments, then points
ax.plot([0, 1], ll[:2], color=ACC, lw=3.0, solid_capstyle='round', zorder=2)
ax.plot([1, 2, 3], ll[1:], color=NEUT, lw=3.0, solid_capstyle='round', zorder=2)
for i in x:
    c = ACC if i == 1 else NEUT
    ax.scatter([i], [ll[i]], s=190, color=c, edgecolor='white', lw=1.8, zorder=3)
    if i in (0, 1):
        ax.text(i + .1, ll[i] + (.0038 if i else 0), f'{ll[i]:.4f}', fontsize=17, weight='bold', color=INK,
                ha='left', va='bottom' if i else 'center')
    else:
        ax.text(i, ll[i] + .0042, f'{ll[i]:.4f}', fontsize=17, weight='bold', color=INK,
                ha='center', va='bottom')

ax.set_xlim(-.38, 3.38)
ax.set_ylim(.068, .140)
ax.xaxis.set_major_locator(FixedLocator(list(x)))
ax.set_xticklabels([])
ax.yaxis.set_major_locator(FixedLocator([.07, .09, .11, .13]))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:.2f}'))
ax.grid(axis='y', color=GRIDC, lw=1.0)
ax.set_axisbelow(True)
for s in ('top', 'right', 'left'):
    ax.spines[s].set_visible(False)
ax.spines['bottom'].set_color(INK3)
ax.spines['bottom'].set_linewidth(1.2)
ax.tick_params(axis='y', length=0, labelsize=15, pad=8, colors=INK)
ax.tick_params(axis='x', length=0)
ax.set_ylabel('Out-of-fold log loss', fontsize=16, color=INK, labelpad=12)
ax.text(1.0, .97, 'Lower is better', transform=ax.transAxes, fontsize=14, color=INK,
        style='italic', ha='right', va='top')

f.text(.12 / W, 1 - .30 / H, 'Pitch Location Drives Most of the Improvement in Model Fit', fontsize=19.5, weight='bold', color=INK, va='center')
f.text(.12 / W, 1 - .74 / H, 'Pitch location accounted for 82% of the total improvement in cross-validated log loss.',
       fontsize=14, color=INK, va='center')
f.text(.12 / W, 1 - 1.06 / H, '5-fold cross-validation · Development games', fontsize=12.5, color=INK, va='center')

# model labels and annotation strip, aligned to the four columns (figure inches from top)
def fx(i):
    return (L + Wd * (i + .38) / 3.76) / W

def fy(inch):
    return 1 - inch / H

base = top + ph
for i in x:
    f.text(fx(i), fy(base + .30), NAMES[i], fontsize=16, color=INK, ha='center', va='center')
    f.text(fx(i), fy(base + .60), f'{terms[i]} terms', fontsize=14.5, color=INK, ha='center', va='center')
rule = base + .66
f.text(fx(0), fy(rule + .30), 'Change from', fontsize=13, color=INK, ha='center', va='center')
f.text(fx(0), fy(rule + .58), 'previous (95% CI)', fontsize=13, color=INK, ha='center', va='center')
for i in (1, 2, 3):
    r = R[i]
    d, lo, hi = (float(r[c]) for c in ('step_change', 'step_low', 'step_high'))
    nd = 3 if abs(d) > .01 else 4
    f.text(fx(i), fy(rule + .30), m(f'Δ {d:.{nd}f}'), fontsize=14,
           color=INK, ha='center', va='center')
    f.text(fx(i), fy(rule + .60), m(f'[{lo:.{nd}f}, {hi:.{nd}f}]'), fontsize=13, color=INK,
           ha='center', va='center')

out = OUT / 'Model_Complexity'
for ext in ('svg', 'pdf', 'png'):
    f.savefig(out / f'Model_Complexity_CV_LogLoss.{ext}', dpi=DPI, facecolor='white')
print('wrote', out)
