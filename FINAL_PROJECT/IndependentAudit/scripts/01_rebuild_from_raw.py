"""Independent cohort rebuild from raw Data/MLB.sqlite (read-only).

Queries ONLY the 1,339 exploration games (never the 483 reserved games), replays
team challenge banks with independently written logic, builds batting/fielding
opportunities, and compares row-by-row to Codex's analytic cache.
Writes only to IndependentAudit/results/.
"""
import sqlite3, json, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
K = ['game_pk', 'at_bat_number', 'pitch_number']

split = pd.read_csv(ROOT / 'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv')
allow = sorted(split.loc[split.split.eq('exploration'), 'game_pk'].astype(int))
reserved = set(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'])
assert len(allow) == 1339 and len(reserved) == 483 and not set(allow) & reserved

cols = K + ['game_date', 'home_team', 'away_team', 'inning', 'inning_topbot', 'description', 'balls',
            'strikes', 'outs_when_up', 'plate_x', 'plate_z', 'sz_top', 'sz_bot', 'batter', 'pitcher',
            'fielder_2', 'pitch_type', 'release_speed', 'stand', 'p_throws', 'bat_score', 'fld_score',
            'player_name', 'pitcher_name']
con = sqlite3.connect((ROOT / 'Data/MLB.sqlite').as_uri() + '?mode=ro', uri=True)
con.execute('PRAGMA query_only=ON')
ph = ','.join('?' * len(allow))
p = pd.read_sql_query(f"SELECT {','.join(cols)} FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ({ph})", con, params=allow)
a = pd.read_sql_query(f"SELECT * FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ({ph})", con, params=allow)
con.close()
assert not set(p.game_pk) & reserved and not set(a.game_pk) & reserved
info = dict(raw_pitch_rows=len(p), raw_games=int(p.game_pk.nunique()), raw_challenges=len(a),
            dup_pitch_keys=int(p.duplicated(K).sum()), dup_challenge_keys=int(a.duplicated(K).sum()),
            challenges_in_progress=int(a.is_in_progress.ne(0).sum()))

p = p.sort_values(K).reset_index(drop=True)
# Ordering sanity: within a game, inning/half must be non-decreasing in at-bat order.
p['half_idx'] = 2 * (p.inning - 1) + p.inning_topbot.eq('Bot').astype(int)
info['half_order_violations'] = int((p.groupby('game_pk').half_idx.diff() < 0).sum())
# Count continuity: within a PA, balls/strikes for pitch n+1 should follow pitch n.
p['bat_team'] = np.where(p.inning_topbot.eq('Top'), p.away_team, p.home_team)
p['fld_team'] = np.where(p.inning_topbot.eq('Top'), p.home_team, p.away_team)

m = p.merge(a[K + ['challenge_team', 'challenging_player_type', 'original_call', 'final_call', 'is_overturned', 'is_in_progress']],
            on=K, how='left', validate='one_to_one', indicator=True)
info['challenges_unmatched_to_pitch'] = int(len(a) - (m._merge == 'both').sum())

# Independent bank replay (loop, not vectorized cumsum like upstream).
bat_bank = np.full(len(m), np.nan); def_bank = np.full(len(m), np.nan); issues = []
for g, idx in m.groupby('game_pk', sort=False).indices.items():
    z = m.iloc[idx]; home, away = z.home_team.iloc[0], z.away_team.iloc[0]; bank = {home: 2, away: 2}
    for i, r in zip(idx, z.itertuples(index=False)):
        if r.inning > 9:
            continue
        bat_bank[i] = bank[r.bat_team]; def_bank[i] = bank[r.fld_team]
        if isinstance(r.challenge_team, str):
            if bank[r.challenge_team] < 1:
                issues.append((g, r.at_bat_number, r.pitch_number, 'challenge_with_zero_bank'))
            exp_team = r.bat_team if r.challenging_player_type == 'batter' else r.fld_team
            if r.challenge_team != exp_team:
                issues.append((g, r.at_bat_number, r.pitch_number, 'team_role_mismatch'))
            if r.is_overturned == 0:
                bank[r.challenge_team] -= 1
m['bat_bank'] = bat_bank; m['def_bank'] = def_bank

CALLED = {'called_strike': 'S', 'ball': 'B', 'blocked_ball': 'B'}
m['human_call'] = m.original_call.where(m.original_call.notna(), m.description.map(CALLED))
m['geometry_valid'] = np.isfinite(m[['plate_x', 'plate_z', 'sz_top', 'sz_bot']]).all(axis=1) & (m.sz_top > m.sz_bot)
m['is_pitchout'] = m.pitch_type.eq('PO') | m.description.str.contains('pitchout', na=False)
m['auto'] = m.description.isin(['automatic_ball', 'automatic_strike'])
m['called'] = m.human_call.isin(['S', 'B'])
m['role'] = np.where(m.human_call.eq('S'), 'Batter', np.where(m.human_call.eq('B'), 'Defense', None))
m['team'] = np.where(m.role == 'Batter', m.bat_team, m.fld_team)
m['own_bank'] = np.where(m.role == 'Batter', m.bat_bank, m.def_bank)
m['other_bank'] = np.where(m.role == 'Batter', m.def_bank, m.bat_bank)
m['request'] = (m.challenge_team.notna() & (m.challenge_team == m.team)).astype(int)

# Funnel
f = []
def step(name, mask):
    f.append(dict(stage=name, pitches=int(mask.sum()), games=int(m.loc[mask, 'game_pk'].nunique()),
                  challenges=int((mask & m.challenge_team.notna()).sum())))
s0 = pd.Series(True, index=m.index); step('all raw pitches (exploration games)', s0)
s1 = s0 & m.inning.le(9); step('regulation innings 1-9', s1)
step('  extra-inning pitches removed', s0 & m.inning.gt(9))
s2 = s1 & m.called & ~m.auto; step('initial human called ball/strike (non-automatic)', s2)
s3 = s2 & ~m.is_pitchout; step('not pitchout', s3)
s4 = s3 & m.geometry_valid; step('valid plate/zone geometry', s4)
step('  called pitches lost to missing geometry', s3 & ~m.geometry_valid)
s5 = s4 & m.own_bank.ge(1); step('own bank >= 1 (analytic opportunities)', s5)
step('  zero-own-bank called pitches removed', s4 & m.own_bank.eq(0))
pd.DataFrame(f).to_csv(OUT / 'indep_funnel.csv', index=False)

mine = m[s5].copy()
mine.to_pickle(OUT / 'indep_cohort.pkl.gz')
counts = mine.groupby(['role', 'own_bank']).agg(opportunities=('request', 'size'), requests=('request', 'sum'),
        overturned=('is_overturned', lambda x: int((x == 1).sum())), failed=('is_overturned', lambda x: int((x == 0).sum())),
        games=('game_pk', 'nunique')).reset_index()
counts['raw_rate_pct'] = 100 * counts.requests / counts.opportunities
counts.to_csv(OUT / 'indep_counts.csv', index=False)

# Compare to Codex cache
q = pd.read_pickle(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz')
j = mine[K + ['role', 'team', 'own_bank', 'other_bank', 'request']].merge(
    q[K + ['role', 'team', 'own_inventory', 'other_inventory', 'attempt']], on=K, how='outer', indicator=True, suffixes=('_me', '_cx'))
both = j[j._merge == 'both']
cmp = dict(mine_rows=len(mine), codex_rows=len(q), only_mine=int((j._merge == 'left_only').sum()),
           only_codex=int((j._merge == 'right_only').sum()), matched=len(both),
           role_mismatch=int((both.role_me != both.role_cx).sum()), team_mismatch=int((both.team_me != both.team_cx).sum()),
           own_bank_mismatch=int((both.own_bank != both.own_inventory).sum()),
           other_bank_mismatch=int((both.other_bank != both.other_inventory).sum()),
           request_mismatch=int((both.request != both.attempt).sum()))
j[j._merge != 'both'].merge(m[K + ['inning', 'description', 'human_call', 'geometry_valid', 'own_bank', 'challenge_team']], on=K, how='left').to_csv(OUT / 'indep_vs_codex_unmatched.csv', index=False)
info['issues'] = issues
info['team_games'] = int(mine.groupby(['game_pk', 'team']).ngroups)
info['games'] = int(mine.game_pk.nunique())
info['date_min'] = str(mine.game_date.min()); info['date_max'] = str(mine.game_date.max())
info['regulation_challenges_total'] = int((m.inning.le(9) & m.challenge_team.notna()).sum())
info['regulation_overturned'] = int((m.inning.le(9) & m.is_overturned.eq(1)).sum())
info['regulation_failed'] = int((m.inning.le(9) & m.is_overturned.eq(0)).sum())
info['extra_inning_games'] = int(m.loc[m.inning > 9, 'game_pk'].nunique())
info['extra_inning_challenges'] = int((m.inning.gt(9) & m.challenge_team.notna()).sum())
info['challenges_by_player_type'] = {':'.join(map(str,k)):int(v) for k,v in mine.loc[mine.request.eq(1)].groupby(['role', 'challenging_player_type']).size().items()}
info['comparison'] = cmp
(OUT / 'indep_rebuild_summary.json').write_text(json.dumps(info, indent=2, default=str))
print(json.dumps(info, indent=2, default=str)); print(pd.DataFrame(f).to_string(index=False)); print(counts.to_string(index=False))
