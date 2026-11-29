"""Print the highest-NIL roster players by team with current-season stats."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from quality_analysis import SOURCE, load_analysis


def report(source=SOURCE, top=5):
    roster, hitters, pitchers = load_analysis(source)
    roster = roster.copy()
    roster['Cost'] = pd.to_numeric(
        roster.NIL.astype('string').str.replace(r'[$,]', '', regex=True), errors='coerce')
    valid = np.isfinite(roster.Cost) & roster.Cost.ge(0)
    hitters = hitters.set_index('Name Key')
    pitchers = pitchers.set_index('Name Key')
    lines = [f'TOP {top} MOST EXPENSIVE PLAYERS PER TEAM — 2026',
             f'Source: {Path(source).name}',
             'Ranked by NIL cost; ties ordered by name. N/A = unavailable/undefined.',
             'IP uses baseball notation. Scores are existing project heuristics (0–100).',
             f'Players excluded for invalid/missing cost: {(~valid).sum()}']

    def stats(row, fields):
        return ' | '.join(f'{label} {row[col]:.{digits}f}' if pd.notna(row[col])
                          else f'{label} N/A' for label, col, digits in fields)

    batting = [('AB', 'At Bats', 0), ('BA', 'BA', 3), ('OBP', 'OBP', 3),
               ('SLG', 'SLG', 3), ('OPS', 'OPS', 3), ('HR', 'Home Runs', 0),
               ('RBI', 'RBIs', 0), ('Score', 'Hitter Score', 1)]
    pitching = [('IP', 'Innings Pitched', 1), ('ERA', 'ERA', 2), ('WHIP', 'WHIP', 2),
                ('K', 'Strikeouts', 0), ('K/BB', 'K/BB', 2), ('Score', 'Pitcher Score', 1)]
    for team, players in roster.groupby('Team', sort=True):
        selected = players.loc[valid].sort_values(
            ['Cost', 'NCAAName'], ascending=[False, True]).head(top)
        lines.append(f'\n{team}')
        for rank, (_, player) in enumerate(selected.iterrows(), 1):
            lines.append(f'{rank}. {player.NCAAName} ({player.RosterPosition}) — ${player.Cost:,.0f}')
            key = player['Name Key']
            for frame, label, fields in [(hitters, 'Hitting', batting), (pitchers, 'Pitching', pitching)]:
                if key in frame.index:
                    row = frame.loc[key]
                    limited = '' if row.Qualified else ' [limited/unqualified]'
                    lines.append(f'   {label}: {stats(row, fields)}{limited}')
            if key not in hitters.index and key not in pitchers.index:
                lines.append('   No current-season stats available.')
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--top', type=int, default=5)
    parser.add_argument('--output', type=Path, help='Also save the printed report as text')
    args = parser.parse_args()
    if args.top < 1:
        parser.error('--top must be positive')
    result = report(args.source, args.top)
    if args.output:
        args.output.write_text(result, encoding='utf-8')
    print(result, end='')
