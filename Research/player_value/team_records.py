"""Derive team records from the fictional 2026 pitching totals.

Assumes complete team pitching coverage: each game has one starter and each
decided game has one pitcher win or loss. Ties are inferred, not explicit.
"""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent


def get_team_records():
    pitching = pd.read_excel(BASE.parents[1] / 'Data/FictionalSEC2026.xlsx', sheet_name='Pitching')
    pitching = pitching.loc[pitching.Season.eq(2026)].copy()
    for column in ['W', 'L', 'GS']:
        pitching[column] = pd.to_numeric(pitching[column], errors='raise').fillna(0)
        if (pitching[column] < 0).any() or (pitching[column] % 1 != 0).any():
            raise ValueError(f'Invalid {column} counts')
    records = pitching.groupby('Team')[['W', 'L', 'GS']].sum().astype(int)
    records = records.rename(columns={'W': 'Wins', 'L': 'Losses', 'GS': 'Games Played'})
    records['Ties'] = records['Games Played'] - records.Wins - records.Losses
    if records.Ties.lt(0).any() or records['Games Played'].le(0).any():
        raise ValueError('Team pitching totals do not support consistent records')
    for count, label in [('Wins', 'Win %'), ('Losses', 'Loss %'), ('Ties', 'Tie %')]:
        records[label] = (100 * records[count] / records['Games Played']).round(2)
    return records[['Games Played', 'Wins', 'Losses', 'Ties', 'Win %', 'Loss %', 'Tie %']]


if __name__ == '__main__':
    records = get_team_records()
    records.to_csv(BASE / 'team_records.csv')
    print('Fictional 2026 records; games = total pitching starts; ties inferred as games - wins - losses.\n')
    print(records.to_string())
