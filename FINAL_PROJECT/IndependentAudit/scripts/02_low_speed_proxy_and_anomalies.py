"""Audit the low-speed position-pitching proxy and the documented count anomalies.

Independent position check: a pitcher who takes many plate appearances as a BATTER in
2026 permitted games (exploration+training only; never the 483 reserved games) is
almost certainly a position player (universal DH era). Read-only SQLite.
"""
import sqlite3, json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[3]; OUT = ROOT / 'FINAL_PROJECT/IndependentAudit/results'
K = ['game_pk', 'at_bat_number', 'pitch_number']
split = pd.read_csv(ROOT / 'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv')
permitted = sorted(split.loc[split.split.isin(['exploration', 'training']), 'game_pk'].astype(int))
reserved = set(split.loc[split.split.eq('reserved_confirmation'), 'game_pk']); assert not set(permitted) & reserved

q = pd.read_pickle(ROOT / 'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/analysis_cache.pkl.gz')
ev = pd.read_pickle(ROOT / 'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz')
ev = ev[ev.game_pk.isin(set(q.game_pk))]
# Recompute proxy independently: appearance median release speed < 75 mph (all pitches incl. non-called).
med = ev.groupby(['game_pk', 'pitcher']).release_speed.median().rename('app_median_speed').reset_index()
flag_app = med[med.app_median_speed < 75]
z = q.merge(med, on=['game_pk', 'pitcher'], how='left')
z['lowspeed'] = z.app_median_speed < 75
chk = q.merge(ev[K + ['possible_position_pitching']], on=K, validate='one_to_one')
res = dict(codex_flag_rows=int(chk.possible_position_pitching.sum()), my_flag_rows=int(z.lowspeed.sum()),
           agree=bool((chk.possible_position_pitching.values == z.lowspeed.values).all()),
           flagged_requests=int(z.loc[z.lowspeed, 'attempt'].sum()),
           flagged_by_role_bank=z[z.lowspeed].groupby(['role', 'own_inventory']).attempt.agg(['size', 'sum']).reset_index().to_dict('records'),
           flagged_games=int(z.loc[z.lowspeed, 'game_pk'].nunique()), flagged_pitchers=int(z.loc[z.lowspeed, 'pitcher'].nunique()))

# Batter PA counts in permitted games
con = sqlite3.connect((ROOT / 'Data/MLB.sqlite').as_uri() + '?mode=ro', uri=True); con.execute('PRAGMA query_only=ON')
pids = sorted(set(z.loc[z.lowspeed, 'pitcher'].astype(int)))
ph = ','.join('?' * len(permitted)); pp = ','.join('?' * len(pids))
bat = pd.read_sql_query(f"SELECT batter AS pitcher, COUNT(DISTINCT game_pk||'-'||at_bat_number) AS pa, COUNT(DISTINCT game_pk) AS games_batting FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ({ph}) AND batter IN ({pp}) GROUP BY batter", con, params=permitted + pids)
pit = pd.read_sql_query(f"SELECT pitcher, pitcher_name, COUNT(DISTINCT game_pk) AS games_pitched, COUNT(*) AS pitches, AVG(release_speed) AS mean_speed FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ({ph}) AND pitcher IN ({pp}) GROUP BY pitcher, pitcher_name", con, params=permitted + pids)
# Count anomaly game pitches for context
anom = pd.read_sql_query("SELECT game_pk, at_bat_number, pitch_number, inning, inning_topbot, balls, strikes, description, events, batter, pitcher, outs_when_up FROM pitches WHERE game_pk=824212 AND at_bat_number BETWEEN 41 AND 45 ORDER BY at_bat_number, pitch_number", con)
con.close()
tab = z[z.lowspeed].groupby(['game_pk', 'pitcher', 'team', 'role']).agg(calls=('attempt', 'size'), requests=('attempt', 'sum'), bank1=('last', 'sum'), inning_min=('inning', 'min'), app_median_speed=('app_median_speed', 'first')).reset_index()
tab = tab.merge(pit, on='pitcher', how='left').merge(bat, on='pitcher', how='left').fillna({'pa': 0, 'games_batting': 0})
tab['likely_position_player'] = tab.pa >= 10
tab.to_csv(OUT / 'lowspeed_flagged_appearances.csv', index=False)
per_pitcher = tab.groupby(['pitcher', 'pitcher_name']).agg(calls=('calls', 'sum'), pa=('pa', 'first'), games_pitched=('games_pitched', 'first'), mean_speed=('mean_speed', 'first')).reset_index().sort_values('calls', ascending=False)
per_pitcher.to_csv(OUT / 'lowspeed_flagged_pitchers.csv', index=False)
res['flagged_calls_by_likely_position_player'] = int(tab.loc[tab.likely_position_player, 'calls'].sum())
res['flagged_calls_by_likely_pitcher'] = int(tab.loc[~tab.likely_position_player, 'calls'].sum())
res['flagged_team_distribution'] = z[z.lowspeed].groupby('team').size().sort_values(ascending=False).to_dict()
res['flagged_inning_distribution'] = z[z.lowspeed].inning.value_counts().sort_index().to_dict()
# How many already-excluded (same-game fielder rule) appearances would the speed rule catch? context only
# Speed distribution near threshold for ordinary pitchers
res['appearances_median_speed_75_to_80'] = int(((med.app_median_speed >= 75) & (med.app_median_speed < 80)).sum())

# Count anomalies
a_rows = q[q.game_pk.eq(824212) & q.at_bat_number.eq(43)][K + ['inning', 'inning_topbot', 'balls', 'strikes', 'role', 'own_inventory', 'other_inventory', 'attempt', 'team']]
a_rows.to_csv(OUT / 'count_anomaly_rows.csv', index=False)
anom.to_csv(OUT / 'count_anomaly_context_raw.csv', index=False)
res['count_anomaly_rows'] = a_rows.to_dict('records')
(OUT / 'lowspeed_and_anomaly_summary.json').write_text(json.dumps(res, indent=2, default=str))
print(json.dumps(res, indent=2, default=str)); print(per_pitcher.to_string(index=False)); print(anom.to_string(index=False))
