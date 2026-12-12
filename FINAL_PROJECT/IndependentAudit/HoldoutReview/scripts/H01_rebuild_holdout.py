"""Independent rebuild of the 483-game holdout cohort from raw Data/MLB.sqlite (read-only).

Run only AFTER Codex's single sealed holdout execution (unlock 2026-12-09T01:37:51Z).
My own loop-based bank replay, role/outcome labeling, position-player policy, and history
variables; then a row-by-row comparison with Codex's holdout_analysis_rows.pkl.gz.
Writes only to IndependentAudit/HoldoutReview/tables/.
"""
import sqlite3, json
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[4]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/HoldoutReview/tables'
HV = ROOT / 'FINAL_PROJECT/ChallengeSides/HoldoutValidation'
K = ['game_pk', 'at_bat_number', 'pitch_number']
split = pd.read_csv(ROOT / 'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv')
hold = sorted(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'].astype(int)); assert len(hold) == 483
pos_ids = set(json.loads((HV / 'pre_analysis/position_player_policy_ids.json').read_text()))

cols = K + ['game_date', 'home_team', 'away_team', 'inning', 'inning_topbot', 'description', 'balls', 'strikes',
            'plate_x', 'plate_z', 'sz_top', 'sz_bot', 'batter', 'pitcher', 'pitch_type'] + [f'fielder_{j}' for j in range(2, 10)]
con = sqlite3.connect((ROOT / 'Data/MLB.sqlite').as_uri() + '?mode=ro', uri=True); con.execute('PRAGMA query_only=ON')
ph = ','.join('?' * len(hold))
p = pd.read_sql_query(f"SELECT {','.join(cols)} FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ({ph})", con, params=hold)
a = pd.read_sql_query(f"SELECT * FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ({ph})", con, params=hold)
g = pd.read_sql_query(f"SELECT * FROM abs_games WHERE game_pk IN ({ph})", con, params=hold); con.close()
info = dict(raw_pitches=len(p), games=int(p.game_pk.nunique()), reviews=len(a), abs_games=len(g), has_abs_all=bool(g.has_abs.eq(1).all()),
            review_totals_match=bool((a.groupby('game_pk').size().reindex(g.game_pk, fill_value=0).values == g.n_challenges.values).all()),
            dup_pitch=int(p.duplicated(K).sum()), dup_review=int(a.duplicated(K).sum()), in_progress=int(a.is_in_progress.ne(0).sum()))
p = p.sort_values(K).reset_index(drop=True)
p['half'] = 2 * (p.inning - 1) + p.inning_topbot.eq('Bot').astype(int)
info['chronology_reversals'] = int((p.groupby('game_pk').half.diff() < 0).sum())
p['bat_team'] = np.where(p.inning_topbot.eq('Top'), p.away_team, p.home_team)
p['fld_team'] = np.where(p.inning_topbot.eq('Top'), p.home_team, p.away_team)
m = p.merge(a[K + ['challenge_team', 'challenging_player_type', 'original_call', 'is_overturned']], on=K, how='left', validate='one_to_one', indicator=True)
info['unmatched_reviews'] = int(len(a) - (m._merge == 'both').sum())
bb = np.full(len(m), np.nan); fb = np.full(len(m), np.nan); bad = []
for gid, idx in m.groupby('game_pk', sort=False).indices.items():
    z = m.iloc[idx]; bank = {z.home_team.iloc[0]: 2, z.away_team.iloc[0]: 2}
    for i, r in zip(idx, z.itertuples(index=False)):
        if r.inning > 9: continue
        bb[i] = bank[r.bat_team]; fb[i] = bank[r.fld_team]
        if isinstance(r.challenge_team, str):
            exp = r.bat_team if r.challenging_player_type == 'batter' else r.fld_team
            if r.challenge_team != exp or bank[r.challenge_team] < 1: bad.append((gid, r.at_bat_number, r.pitch_number))
            if r.is_overturned == 0: bank[r.challenge_team] -= 1
info['inventory_issues'] = bad
m['bat_bank'] = bb; m['fld_bank'] = fb
m['human_call'] = m.original_call.where(m.original_call.notna(), m.description.map({'called_strike': 'S', 'ball': 'B', 'blocked_ball': 'B'}))
m['ordinary_desc'] = m.description.isin(['ball', 'blocked_ball', 'called_strike'])
m['geo_ok'] = np.isfinite(m[['plate_x', 'plate_z', 'sz_top', 'sz_bot']]).all(axis=1) & (m.sz_top > m.sz_bot)
fielders = m.melt(id_vars=['game_pk'], value_vars=[f'fielder_{j}' for j in range(2, 10)]).dropna()
fset = set(zip(fielders.game_pk, fielders.value.astype(int)))
m['samegame_fielder'] = [(gp, pi) in fset for gp, pi in zip(m.game_pk, m.pitcher)]
m['role'] = np.where(m.human_call.eq('S'), 'Batter', np.where(m.human_call.eq('B'), 'Defense', None))
m['team'] = np.where(m.role == 'Batter', m.bat_team, m.fld_team)
m['own'] = np.where(m.role == 'Batter', m.bat_bank, m.fld_bank); m['other'] = np.where(m.role == 'Batter', m.fld_bank, m.bat_bank)
m['request'] = (m.challenge_team.notna() & (m.challenge_team == m.team)).astype(int)
reg = m.inning.le(9); orig = reg & m.ordinary_desc & m.human_call.isin(['S', 'B']) & m.pitch_type.ne('PO')
hist = orig & m.geo_ok & ~m.samegame_fielder & m.own.ge(1)
funnel = [dict(stage=s, n=int(k.sum()), requests=int(m.loc[k, 'request'].sum())) for s, k in
          [('regulation', reg), ('ordinary original calls (pre fielder rule)', orig), ('+geometry valid', orig & m.geo_ok),
           ('+same-game fielder rule', orig & m.geo_ok & ~m.samegame_fielder), ('+own bank>=1 (historical)', hist),
           ('+30 frozen position IDs excluded (final)', hist & ~m.pitcher.isin(pos_ids))]]
info['funnel'] = funnel
# Histories, computed on the 'historical' cohort (before 30-ID exclusion), per protocol
h = m[hist].copy(); h['ord'] = h.at_bat_number * 1000 + h.pitch_number
rv = m[reg & m.challenge_team.notna()].copy(); rv['ord'] = rv.at_bat_number * 1000 + rv.pitch_number
h['opp_team'] = np.where(h.team == h.home_team, h.away_team, h.home_team)
osu = np.zeros(len(h)); psu = np.zeros(len(h)); ob = np.zeros(len(h)); sr = np.zeros(len(h))
h = h.sort_values(K).reset_index(drop=True)
for (gid, tm), ix in h.groupby(['game_pk', 'team']).indices.items():
    cur = h.ord.values[ix]; opp = h.opp_team.values[ix[0]]; r = rv[rv.game_pk.eq(gid)]
    mine = np.sort(r[r.challenge_team.eq(tm)].ord.values); win = np.sort(r[r.challenge_team.eq(tm) & r.is_overturned.eq(1)].ord.values)
    owin = np.sort(r[r.challenge_team.eq(opp) & r.is_overturned.eq(1)].ord.values)
    for k, (i, o) in enumerate(zip(ix, cur)):
        osu[i] = (win < o).sum(); psu[i] = (owin < o).sum(); ob[i] = k
        prev_rev = mine[mine < o]
        sr[i] = -1 if len(prev_rev) == 0 else k - (cur <= prev_rev[-1]).sum() + 1
h['own_successes'] = osu; h['opp_successes'] = psu; h['opportunities_before'] = ob; h['since_review_opportunities'] = sr
final = h[~h.pitcher.isin(pos_ids)].drop(columns=['_merge']).copy()
final.to_pickle(OUT / 'indep_holdout_cohort.pkl.gz')
cx = pd.read_pickle(HV / 'audit/holdout_analysis_rows.pkl.gz')
j = final.merge(cx, on=K, how='outer', indicator=True, suffixes=('_me', '_cx')); b = j[j._merge == 'both']
cmp = dict(mine=len(final), codex=len(cx), only_mine=int((j._merge == 'left_only').sum()), only_codex=int((j._merge == 'right_only').sum()))
for mine_c, cx_c in [('role_me', 'role_cx'), ('team_me', 'team_cx'), ('own', 'own_inventory'), ('other', 'other_inventory'), ('request', 'attempt'),
                     ('own_successes_me', 'own_successes_cx'), ('opp_successes_me', 'opp_successes_cx'),
                     ('opportunities_before_me', 'opportunities_before_cx'), ('since_review_opportunities_me', 'since_review_opportunities_cx')]:
    x, y = b[mine_c], b[cx_c]
    cmp['mismatch_' + cx_c] = int((x.astype(str).values != y.astype(str).values).sum()) if x.dtype == object or str(x.dtype).startswith('str') else int((x.astype(float).values != y.astype(float).values).sum())
info['comparison'] = cmp
cnt = final.groupby(['role', 'own']).agg(opportunities=('request', 'size'), requests=('request', 'sum'), games=('game_pk', 'nunique')).reset_index()
cnt['raw_rate_pct'] = 100 * cnt.requests / cnt.opportunities; cnt.to_csv(OUT / 'indep_holdout_counts.csv', index=False)
info['team_games'] = int(final.groupby(['game_pk', 'team']).ngroups); info['contributing_games'] = int(final.game_pk.nunique())
info['excluded_by_30_ids'] = dict(n=int(h.pitcher.isin(pos_ids).sum()), requests=int(h.loc[h.pitcher.isin(pos_ids), 'request'].sum()))
info['samegame_fielder_rows'] = dict(n=int((orig & m.geo_ok & m.samegame_fielder & m.own.ge(1)).sum()))
# Low-speed screen in holdout (descriptive only; NOT applied, per frozen protocol)
(OUT / 'indep_holdout_rebuild.json').write_text(json.dumps(info, indent=2, default=str))
print(json.dumps(info, indent=2, default=str)); print(cnt.to_string(index=False))
