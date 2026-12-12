"""EXACT reproduction: import Codex's fitting code read-only, recompute headline numbers,
write ONLY to IndependentAudit/results. Also computes cluster-variance components that
Codex's interval() hides (it reports only the max), team-only clustering, and
sensitivity fits (low-speed exclusion, anomaly exclusion, no-history).
Run with PYTHONDONTWRITEBYTECODE=1 so no __pycache__ is written into Codex folders.
"""
import sys, os, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
os.environ['MPLCONFIGDIR'] = str(OUT / 'mplconfig')
sys.path.insert(0, str(ROOT / 'FINAL_PROJECT/ChallengeSides/code'))
import core  # noqa: E402  (defines only; no writes at import)
from core import prev, fit, weights_for, components
import numpy as np, pandas as pd
from scipy.stats import t as tdist

q = core.load()
f = fit(q)
j = f.d.names.index('role_last'); jl = f.d.names.index('last')
g = np.zeros(len(f.b)); g[j] = 1
a = f.influence(g)[:, 0]
cov = prev.covariances(a, q)
comp = {k: float(np.sqrt(max(v[0, 0], 0))) for k, v in cov.items()}
# Team-only one-way clustering (30 clusters), which Codex never reports separately.
comp['team_only'] = float(np.sqrt(prev.covariance(a, q, ['team'])[0, 0]))
comp['game_team_pair_only'] = float(np.sqrt(prev.covariance(a, q, ['game_pk', 'team'])[0, 0]))
comp['naive_iid'] = float(np.sqrt((a ** 2).sum()))
se_used = max(comp[k] for k in ['game', 'game_team', 'game_catcher', 'game_pitcher'])
crit = tdist.ppf(.975, 29)
res = dict(n=len(q), features=len(f.b), gradient=float(f.gradient),
           log_OR_ratio=float(f.b[j]), OR_ratio=float(np.exp(f.b[j])),
           CI_reported=[float(np.exp(f.b[j] - crit * se_used)), float(np.exp(f.b[j] + crit * se_used))],
           se_components=comp, se_used=se_used,
           batting_conditional_OR=float(np.exp(f.b[jl])), fielding_conditional_OR=float(np.exp(f.b[jl] + f.b[j])),
           CI_team_only_t29=[float(np.exp(f.b[j] - crit * comp['team_only'])), float(np.exp(f.b[j] + crit * comp['team_only']))],
           CI_naive_iid_z=[float(np.exp(f.b[j] - 1.96 * comp['naive_iid'])), float(np.exp(f.b[j] + 1.96 * comp['naive_iid']))])
# Batting conditional OR interval (game-two-way envelope)
gl = np.zeros(len(f.b)); gl[jl] = 1; rb = prev.interval(f.b[jl], f.influence(gl), q)
gd = gl.copy(); gd[j] = 1; rd = prev.interval(f.b[jl] + f.b[j], f.influence(gd), q)
res['batting_OR_CI'] = [float(np.exp(rb['low'])), float(np.exp(rb['high']))]
res['fielding_OR_CI'] = [float(np.exp(rd['low'])), float(np.exp(rd['high']))]
# Standardized probabilities on full-role target
names, vals, grads = components(f, weights_for(q))
res['standardized_full_role'] = dict(zip(names, map(float, vals)))
# Structural-positivity diagnostic: rows at bank 2 with NO prior team review.
nb2 = q.own_inventory.eq(2)
res['bank2_rows_no_prior_review_share'] = float((q.since_review_opportunities[nb2] < 0).mean())
res['bank1_rows_no_prior_review_share'] = float((q.since_review_opportunities[~nb2] < 0).mean())
(OUT / 'exact_reproduction.json').write_text(json.dumps(res, indent=2))
print(json.dumps(res, indent=2), flush=True)

# Sensitivities, each a fresh fit with the identical design code
ev = pd.read_pickle(ROOT / 'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz')[core.K + ['possible_position_pitching']]
z = q.merge(ev, on=core.K, how='left', validate='one_to_one')
lp = pd.read_csv(OUT / 'lowspeed_flagged_appearances.csv')
true_pos = set(map(tuple, lp.loc[lp.likely_position_player, ['game_pk', 'pitcher']].to_numpy()))
is_truepos = np.array([(g_, p_) in true_pos for g_, p_ in zip(q.game_pk, q.pitcher)])
anom = q.game_pk.eq(824212) & q.at_bat_number.eq(43)
rows = []
for label, mask in [('primary', np.ones(len(q), bool)),
                    ('drop_lowspeed_320', ~z.possible_position_pitching.to_numpy(bool)),
                    ('drop_verified_position_players_240', ~is_truepos),
                    ('drop_3_count_anomalies', ~anom.to_numpy()),
                    ('drop_both_320_and_anomalies', ~z.possible_position_pitching.to_numpy(bool) & ~anom.to_numpy())]:
    qq = q[mask].reset_index(drop=True); ff = fit(qq); jj = ff.d.names.index('role_last')
    gg = np.zeros(len(ff.b)); gg[jj] = 1; r = prev.interval(ff.b[jj], ff.influence(gg), qq)
    rows.append(dict(spec=label, n=len(qq), requests=int(qq.attempt.sum()), OR_ratio=float(np.exp(ff.b[jj])), low=float(np.exp(r['low'])), high=float(np.exp(r['high'])), p_working=r['p']))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(OUT / 'exact_sensitivity_eligibility.csv', index=False)
