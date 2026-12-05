from common import *
import sqlite3
p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');auth(p)
con=sqlite3.connect(f'file:{ROOT}/Data/MLB.sqlite?mode=ro',uri=True);con.execute('PRAGMA query_only=ON')
schema={t:[x[1] for x in con.execute(f'PRAGMA table_info({t})')] for t in ['pitches','games']}
dump('results/schema.json',schema)
# Explicit whitelist in every outcome query, using a read-only connection and bound identifiers.
ids=sorted(auth()[0]);q=','.join('?' for _ in ids)
cols=[x for x in ['game_pk','at_bat_number','pitch_number','bat_speed','swing_length','attack_angle','attack_direction','swing_path_tilt','intercept_ball_minus_batter_pos_x_inches','intercept_ball_minus_batter_pos_y_inches','launch_speed','launch_angle','events','estimated_woba_using_speedangle','woba_value','woba_denom','bb_type','hc_x','hc_y','if_fielding_alignment','of_fielding_alignment','delta_run_exp','n_thruorder_pitcher'] if x in schema['pitches']]
extra=pd.read_sql_query(f'SELECT {",".join(cols)} FROM pitches WHERE game_pk IN ({q})',con,params=ids);auth(extra)
assert not extra.duplicated(KEY).any()
p=p.merge(extra,on=KEY,how='left',validate='one_to_one',suffixes=('','_db'))
meta=pd.read_sql_query(f'SELECT * FROM games WHERE game_pk IN ({q})',con,params=ids);auth(meta);save('results/permitted_game_metadata.csv',meta)
years=pd.read_sql_query(f'SELECT game_year,COUNT(*) AS rows,COUNT(DISTINCT game_pk) AS games FROM pitches WHERE game_year<2026 OR game_pk IN ({q}) GROUP BY game_year',con,params=ids)
save('results/permitted_year_coverage.csv',years);con.close()
p=p.sort_values(KEY).reset_index(drop=True);p.game_date=pd.to_datetime(p.game_date)
dump('results/data_summary.json',dict(rows=len(p),games=p.game_pk.nunique(),batters=p.batter.nunique(),pitchers=p.pitcher.nunique(),dates=[str(p.game_date.min().date()),str(p.game_date.max().date())],columns=list(p.columns),prior_files=preserve()))
save('results/column_coverage.csv',pd.DataFrame([dict(column=c,nonmissing=int(p[c].notna().sum()),missing_fraction=float(p[c].isna().mean())) for c in p]))
swing=p.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play','foul_bunt','missed_bunt','bunt_foul_tip'])
save('results/swing_tracking_coverage.csv',p.assign(swing=swing).groupby(['month','swing']).agg(rows=('game_pk','size'),bat_speed=('bat_speed','count'),swing_length=('swing_length','count'),attack_angle=('attack_angle','count'),arm_angle=('arm_angle','count')).reset_index())
# September rows remain only in availability audit, not in any new response analysis.
p.to_pickle(OUT/'results/permitted_features.pkl.gz')
print(years.to_string(index=False));print('Available tracking on swings',p.loc[swing,['bat_speed','swing_length','attack_angle','swing_path_tilt']].notna().sum().to_dict());print('Preserved',preserve())
