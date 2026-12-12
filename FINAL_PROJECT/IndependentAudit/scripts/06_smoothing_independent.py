"""Independent re-implementation of the empirical smoothing point estimate (Grid 'A').

Uses Codex's saved RAW count arrays (opportunities/requests by group x stratum x inning x
margin bin) and support mask, but my own kernel code. Then a DIAGNOSTIC (not a new
headline, no selection) varying the inning kernel to test whether smoothing across
innings - the confounder that drives the adjusted within-role declines - explains why the
smoother is weaker than the regression. Mask is held fixed so the target is unchanged.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
A = np.load(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/grid_A_primary_arrays.npz')
N, Y, mask = A['raw_opportunities'], A['raw_requests'], A['common_mask']  # (4,36,9,37); groups: 0 bat bank2,1 bat bank1,2 def bank2,3 def bank1

def kern(sd_bins):
    if sd_bins <= 0: return np.array([1.0])
    h = int(np.ceil(2.5 * sd_bins)); k = np.arange(-h, h + 1); w = np.exp(-.5 * (k / sd_bins) ** 2); return w / w.sum()
def conv(x, k, axis):
    x = np.moveaxis(x, axis, -1); pad = len(k) // 2
    out = np.zeros_like(x)
    for i, w in enumerate(k):
        s = i - pad  # out[j] += w * x[j+s], zero ('constant') boundary
        lo, hi = max(0, -s), x.shape[-1] - max(0, s)
        out[..., lo:hi] += w * x[..., lo + s:hi + s]
    return np.moveaxis(out, -1, axis)
def smooth(x, inning_sd, margin_sd_bins):
    return conv(conv(x, kern(inning_sd), -2), kern(margin_sd_bins), -1)
def estimate(inning_sd=1.5, margin_inches=1.0):
    ms = margin_inches / .5
    p = smooth(Y, inning_sd, ms) / np.maximum(smooth(N, inning_sd, ms), 1e-20)
    target = N.sum(0) * mask; w = target / target.sum()
    r = (p * w[None]).sum(axis=(1, 2, 3))
    return dict(bat_two=r[0], bat_one=r[1], def_two=r[2], def_one=r[3], bat_RR=r[1] / r[0], def_RR=r[3] / r[2], RR_ratio=(r[3] / r[2]) / (r[1] / r[0]))
rows = []
for isd, mi, label in [(1.5, 1.0, 'Codex primary (inning sd 1.5, margin 1in)'), (1.5, .75, 'Codex bw .75'), (1.5, 1.25, 'Codex bw 1.25'),
                       (0.75, 1.0, 'diagnostic: inning sd 0.75'), (0.0, 1.0, 'diagnostic: exact inning (no inning smoothing)'),
                       (0.0, 0.5, 'diagnostic: exact inning, margin .5in')]:
    r = estimate(isd, mi); rows.append(dict(setting=label, **{k: float(v) for k, v in r.items()})); print(rows[-1])
pd.DataFrame(rows).to_csv(OUT / 'indep_smoothing.csv', index=False)
# Compare with Codex's tables
g = pd.read_csv(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/grid_results.csv')
cx = g[(g.direction == 'A') & (g.quantity == 'contrast')][['bandwidth', 'estimate', 'low', 'high', 'p']]
cx['ratio'] = np.exp(cx.estimate); cx['ratio_low'] = np.exp(cx.low); cx['ratio_high'] = np.exp(cx.high)
print(cx.to_string(index=False)); cx.to_csv(OUT / 'codex_grid_contrast.csv', index=False)
# Support: how much of each group's requests is retained by the mask, by inning
ret = []
for gi, name in enumerate(['bat2', 'bat1', 'def2', 'def1']):
    for inn in range(9):
        ret.append(dict(group=name, inning=inn + 1, n=float(N[gi, :, inn].sum()), retained_n=float((N[gi, :, inn] * mask[:, inn]).sum()),
                        req=float(Y[gi, :, inn].sum()), retained_req=float((Y[gi, :, inn] * mask[:, inn]).sum())))
pd.DataFrame(ret).to_csv(OUT / 'smoothing_support_by_inning.csv', index=False)
# Inning distribution of bank-1 vs bank-2 opportunities (the confounding structure)
inn = pd.DataFrame({name: N[gi].sum(axis=(0, 2)) / N[gi].sum() for gi, name in enumerate(['bat2', 'bat1', 'def2', 'def1'])}, index=range(1, 10))
rate = pd.DataFrame({name: Y[gi].sum(axis=(0, 2)) / np.maximum(N[gi].sum(axis=(0, 2)), 1) for gi, name in enumerate(['bat2', 'bat1', 'def2', 'def1'])}, index=range(1, 10))
inn.to_csv(OUT / 'inning_share_by_group.csv'); rate.to_csv(OUT / 'raw_rate_by_inning_group.csv')
print(inn.round(3).to_string()); print((100 * rate).round(2).to_string())
