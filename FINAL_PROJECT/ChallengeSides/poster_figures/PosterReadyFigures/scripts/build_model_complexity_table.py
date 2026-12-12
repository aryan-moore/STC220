"""Table version of the model-complexity result: same model_complexity_cv.csv values as the chart. No fitting here."""
import csv
from style import plt, OUT, DPI, m

BLACK = '#000000'
RULE = '#000000'
HERE = OUT / 'scripts'
R = list(csv.DictReader(open(HERE / 'model_complexity_cv.csv')))
terms = [int(r['features']) for r in R]
ll = [float(r['oof_logloss']) for r in R]
assert terms == [4, 54, 112, 190]

COLS = ['Base', '+ Location', '+ Game state', '+ Other context']
rows = [('Terms', [str(t) for t in terms], False),
        ('Out-of-fold log loss', [f'{v:.4f}' for v in ll], True)]
d, ci = ['—'], ['—']
for r in R[1:]:
    e, lo, hi = (float(r[c]) for c in ('step_change', 'step_low', 'step_high'))
    nd = 3 if abs(e) > .01 else 4
    d.append(m(f'{e:.{nd}f}'))
    ci.append(m(f'[{lo:.{nd}f}, {hi:.{nd}f}]'))
rows += [('Change from previous', d, False), ('95% CI for change', ci, 'ci')]

W = 10.0
title_h, cap_h, ctx_h = .30, .74, 1.06       # text centres (in from top)
t0 = 1.32                                     # top rule
hdr, rh = .46, .40                            # header height, row height
H = t0 + hdr + rh * len(rows) + .16
f = plt.figure(figsize=(W, H))
fy = lambda inch: 1 - inch / H
fx = lambda inch: inch / W

f.text(fx(.12), fy(title_h), 'Pitch Location Drives Most of the Improvement in Model Fit', fontsize=19.5,
       weight='bold', color=BLACK, va='center')
f.text(fx(.12), fy(cap_h), 'Pitch location accounted for 82% of the total improvement in cross-validated log loss.',
       fontsize=14, color=BLACK, va='center')
f.text(fx(.12), fy(ctx_h), '5-fold cross-validation · Development games', fontsize=12.5, color=BLACK, va='center')

x0, x1 = .12, W - .12                         # table extent
lab_w = 2.2                                  # row-label column
cw = (x1 - x0 - lab_w) / 4
cx = [x0 + lab_w + cw * (i + .5) for i in range(4)]

def rule(y, lw):
    f.add_artist(plt.Line2D([fx(x0), fx(x1)], [fy(y)] * 2, color=RULE, lw=lw))

rule(t0, 1.6)
for i, c in enumerate(COLS):
    f.text(fx(cx[i]), fy(t0 + hdr / 2), c, fontsize=15.5, weight='bold', color=BLACK, ha='center', va='center')
rule(t0 + hdr, 0.9)
for k, (lab, vals, bold) in enumerate(rows):
    y = t0 + hdr + rh * (k + .5)
    f.text(fx(x0), fy(y), lab, fontsize=14.5, color=BLACK, va='center', weight='bold' if bold is True else 'normal')
    for i, v in enumerate(vals):
        f.text(fx(cx[i]), fy(y), v, fontsize=15.5 if bold is True else (13.5 if bold == 'ci' else 14.5),
               weight='bold' if bold is True else 'normal',
               color=BLACK, ha='center', va='center')
rule(t0 + hdr + rh * len(rows), 1.6)

out = OUT / 'Model_Complexity'
for ext in ('svg', 'pdf', 'png'):
    f.savefig(out / f'Model_Complexity_CV_LogLoss_Table.{ext}', dpi=DPI, facecolor='white')
print('wrote', out)
