"""Reconstruct regulation pre-pitch inventories; never silently repair bad logs."""

import numpy as np
import pandas as pd

KEY = ["game_pk", "at_bat_number", "pitch_number"]
AUTOMATIC = {"automatic_ball", "automatic_strike"}
CALLED = {"ball", "blocked_ball", "called_strike"}


def reconstruct(pitches, challenges):
    """Return pitch events and issues. All regular-season events must be supplied.

    Team inventory is shared between offense and defense. A failed challenge
    changes inventory only AFTER its pitch. Extras have no assigned state here.
    Games with unmatched or inconsistent challenge records are quarantined.
    """
    if pitches[KEY].isna().any().any() or pitches.duplicated(KEY).any():
        raise ValueError("Null or duplicate pitch keys; reconstruction refused")
    if challenges[KEY].isna().any().any() or challenges.duplicated(KEY).any():
        raise ValueError("Null or duplicate challenge keys; reconstruction refused")
    p = pitches.sort_values(KEY).copy()
    p["batting_team"] = np.where(p.inning_topbot.eq("Top"), p.away_team, p.home_team)
    p["fielding_team"] = np.where(p.inning_topbot.eq("Top"), p.home_team, p.away_team)
    p["catcher"] = p.fielder_2
    cols = KEY + ["batting_team", "fielding_team", "inning", "batter", "pitcher", "catcher"]
    a = challenges.merge(p[cols], on=KEY, how="left", suffixes=("_abs", ""),
                         validate="one_to_one", indicator=True)
    issues = []
    def flag(mask, reason):
        for row in a.loc[mask, KEY].itertuples(index=False, name=None):
            issues.append(dict(zip(KEY, row), reason=reason))
    flag(a._merge.ne("both"), "unmatched_challenge")
    flag(~a.challenging_player_type.isin(["batter", "pitcher", "catcher"]), "unknown_challenger_role")
    expected_team = a.batting_team.where(a.challenging_player_type.eq("batter"), a.fielding_team)
    flag(a.challenge_team.ne(expected_team), "challenging_team_mismatch")
    expected_original = a.challenging_player_type.map({"batter": "S", "catcher": "B", "pitcher": "B"})
    flag(a.original_call.ne(expected_original), "call_inconsistent_with_challenger_role")
    flag(~a.is_overturned.isin([0, 1]) | a.is_in_progress.ne(0), "unresolved_challenge")
    flag(~a.original_call.isin(["B", "S"]) | ~a.final_call.isin(["B", "S"]) |
         a.original_call.ne(a.final_call).ne(a.is_overturned.eq(1)), "inconsistent_challenge_result")
    for field in ["batter", "pitcher"]:
        flag(a[field + "_abs"].ne(a[field]), field + "_mismatch")
    expected_player = a.batter_abs.where(a.challenging_player_type.eq("batter"),
                       a.pitcher_abs.where(a.challenging_player_type.eq("pitcher"), a.catcher_abs))
    flag(a.challenging_player_id.ne(expected_player), "challenger_id_mismatch")
    # Catcher mismatches are audited separately: they do not alter the team inventory.
    m = p.merge(challenges[KEY + ["challenge_team", "challenging_player_type", "original_call",
                 "final_call", "is_overturned", "is_in_progress"]], on=KEY, how="left", validate="one_to_one")
    failed = m.is_overturned.eq(0) & m.is_in_progress.eq(0) & m.inning.le(9)
    for side in ["home", "away"]:
        loss = (failed & m.challenge_team.eq(m[side + "_team"])).astype(int)
        # Subtract current loss so the challenge-triggering pitch keeps its OLD state.
        m[side + "_challenges_before"] = 2 - (loss.groupby(m.game_pk).cumsum() - loss)
        after = m[side + "_challenges_before"] - loss
        illegal = (m.inning.le(9) & m.challenge_team.eq(m[side + "_team"]) &
                   m[side + "_challenges_before"].le(0))
        for row in m.loc[illegal, KEY].itertuples(index=False, name=None):
            issues.append(dict(zip(KEY, row), reason="challenge_with_no_inventory"))
        for row in m.loc[m.inning.le(9) & after.lt(0), KEY].itertuples(index=False, name=None):
            issues.append(dict(zip(KEY, row), reason="inventory_below_zero"))
    invalid_context = (~m.inning_topbot.isin(["Top", "Bot"]) | m.home_team.isna() |
                       m.away_team.isna() | m.inning.isna() | m.inning.lt(1) |
                       m.at_bat_number.lt(1) | m.pitch_number.lt(1))
    for row in m.loc[invalid_context, KEY].itertuples(index=False, name=None):
        issues.append(dict(zip(KEY, row), reason="invalid_pitch_context"))
    for game, first in m.groupby("game_pk", sort=False).first().iterrows():
        if first.inning != 1 or first.at_bat_number != 1 or first.pitch_number != 1:
            issues.append(dict(game_pk=game, at_bat_number=first.at_bat_number,
                               pitch_number=first.pitch_number, reason="missing_game_start"))
    bad_games = {i["game_pk"] for i in issues}
    state = m.home_challenges_before.where(m.inning_topbot.eq("Bot"), m.away_challenges_before)
    m["batting_challenges_before"] = state.where(m.inning.le(9) & ~m.game_pk.isin(bad_games)).astype("Int64")
    for side in ["home", "away"]:
        field = side + "_challenges_before"
        m[field] = m[field].where(m.inning.le(9) & ~m.game_pk.isin(bad_games)).astype("Int64")
    m["is_delivered_pitch"] = ~m.description.isin(AUTOMATIC)
    m["is_called"] = m.description.isin(CALLED)
    # Statcast descriptions can reflect the final ABS ruling. Recover the initial human call.
    m["human_call"] = m.original_call.where(m.original_call.notna(),
                              m.description.map({"called_strike": "S", "ball": "B", "blocked_ball": "B"}))
    return m, pd.DataFrame(issues, columns=KEY + ["reason"]), a
