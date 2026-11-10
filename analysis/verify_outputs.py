"""Independently replay raw challenges and verify delivered output counts.

Uses an explicit sequential state machine instead of reconstruction's cumulative
sum implementation. No writes to the database or generated artifacts.
"""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = pd.read_csv(ROOT / "results" / "pitch_inventory_audit.csv.gz")
    counts = pd.read_csv(ROOT / "results" / "challenge_state_sample_counts.csv")
    with sqlite3.connect((ROOT / "Data" / "MLB.sqlite").as_uri() + "?mode=ro", uri=True) as con:
        a = pd.read_sql_query("SELECT game_pk,at_bat_number,pitch_number,challenge_team,is_overturned "
                              "FROM abs_challenges WHERE year=2026 AND game_type='R'", con)
    lookup = {(r.game_pk, r.at_bat_number, r.pitch_number): (r.challenge_team, r.is_overturned)
              for r in a.itertuples(index=False)}
    checked = 0
    for game, group in p.groupby("game_pk", sort=False):
        teams = set(group.batting_team) | set(group.fielding_team)
        remaining = {team: 2 for team in teams}
        for row in group.sort_values(["at_bat_number", "pitch_number"]).itertuples(index=False):
            if row.inning > 9:
                assert pd.isna(row.batting_challenges_before)
                assert pd.isna(row.home_challenges_before) and pd.isna(row.away_challenges_before)
                continue
            if pd.notna(row.batting_challenges_before):
                assert row.batting_challenges_before == remaining[row.batting_team], (game, row.at_bat_number)
                checked += 1
            event = lookup.get((game, row.at_bat_number, row.pitch_number))
            if event is not None:
                team, overturned = event
                assert remaining[team] > 0
                if not overturned:
                    remaining[team] -= 1
    s = p[p.exclusion_reason.eq("included")]
    for r in counts.itertuples(index=False):
        state = s[s.batting_challenges_before.eq(r.batting_challenges_before)]
        assert len(state) == r.total_pitches
        assert state.game_pk.nunique() == r.unique_games
        assert state.pitcher.nunique() == r.unique_pitchers
        assert state.catcher.nunique() == r.unique_catchers
        assert state.description.isin(["ball", "blocked_ball", "called_strike"]).sum() == r.called_pitches
    assert counts.total_pitches.sum() == len(s)
    assert not s.description.isin(["automatic_ball", "automatic_strike"]).any()
    assert s.inning.between(1, 9).all() and s.has_abs.eq(1).all()
    print(f"Independent raw-challenge replay agrees on {checked:,} regulation event states.")
    print(f"All three sample-count rows agree with {len(s):,} retained pitch-audit records.")


if __name__ == "__main__":
    main()
