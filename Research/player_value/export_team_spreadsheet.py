"""Export full 2026 rosters using the project's existing statistics and scores.

python3 Research/player_value/export_team_spreadsheet.py
python3 Research/player_value/export_team_spreadsheet.py --team Alabama --output alabama.xlsx
python3 Research/player_value/export_team_spreadsheet.py --list-teams

Requires pandas, numpy, openpyxl (reading), Node.js and @oai/artifact-tool.
Detects the Codex runtime; elsewhere install the JS package locally or set
ARTIFACT_NODE_MODULES to the directory containing @oai/artifact-tool.
"""
from pathlib import Path
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile

import quality_analysis as quality

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / 'outputs' / 'team_rosters_2026' / 'all_team_rosters.xlsx'


def build_rosters(source=quality.SOURCE):
    """One row per roster player, retaining both disciplines and league scores."""
    roster, hitters, pitchers = quality.load_analysis(source)
    players = quality.team_players(roster, hitters, pitchers)
    columns = ['Name Key', 'Team', 'Player Name', 'Position', 'Positions Played',
               'NIL Cost', 'Player Quality Score', 'Team Rank', 'League Rank',
               'Quality Tier', 'Stats Available', 'Cut Review']
    result = players[columns].merge(
        roster[['Name Key', 'Year', 'Bats', 'Throws']],
        on='Name Key', how='left', validate='one_to_one')
    first = ['Name Key', 'Team', 'Player Name', 'Position', 'Year', 'Bats', 'Throws',
             'NIL Cost', 'Player Quality Score', 'Team Rank', 'League Rank',
             'Quality Tier', 'Stats Available', 'Positions Played', 'Cut Review']
    result = result[first]
    excluded = {'Name Key', 'Player Name', 'Team', 'On Current Roster',
                'NIL Cost', 'Positions Played'}
    for prefix, frame in [('Hitting', hitters), ('Pitching', pitchers)]:
        cols = [c for c in frame if c not in excluded]
        stats = frame[['Name Key', *cols]].rename(columns={c: f'{prefix}: {c}' for c in cols})
        result = result.merge(stats, on='Name Key', how='left', validate='one_to_one')
    if len(result) != len(roster):
        raise ValueError('Roster join changed the number of players')
    return result.sort_values(['Team', 'NIL Cost', 'Player Name'],
                              ascending=[True, False, True], na_position='last')


def select_team(players, team):
    """Accept a case-insensitive full name or an unambiguous short name."""
    teams = sorted(players['Team'].dropna().unique())
    query = team.strip().casefold()
    exact = [t for t in teams if t.casefold() == query]
    matches = exact or [t for t in teams if query and query in t.casefold()]
    if len(matches) != 1:
        reason = 'Ambiguous team' if matches else 'Unknown team'
        raise ValueError(f'{reason} {team!r}. Choose from: {", ".join(matches or teams)}')
    return players.loc[players['Team'].eq(matches[0])].copy()


def sheet_names(teams):
    used = {'summary'}
    names = {}
    for team in teams:
        stem = re.sub(r'[\\/*?:\[\]]', '-', team.replace('University of ', '').replace(' University', '')).strip("'") or 'Team'
        name, counter = stem[:31], 2
        while name.casefold() in used:
            suffix = f' ({counter})'
            name = stem[:31-len(suffix)] + suffix
            counter += 1
        used.add(name.casefold())
        names[team] = name
    return names


def export_workbook(players, output, source=quality.SOURCE, previews=False):
    """Write a formatted workbook and return its absolute path."""
    if players.empty:
        raise ValueError('No roster players to export')
    output = Path(output).resolve()
    if output.suffix.lower() != '.xlsx':
        raise ValueError('Output must have an .xlsx extension')
    if output == Path(source).resolve():
        raise ValueError('Output must not overwrite the source workbook')
    runtime = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies'
    candidates = [Path(os.environ['ARTIFACT_NODE_MODULES'])] if os.environ.get('ARTIFACT_NODE_MODULES') else []
    candidates += [BASE / 'node_modules', BASE.parent / 'node_modules', runtime / 'node/node_modules']
    modules = next((p for p in candidates if (p / '@oai/artifact-tool').is_dir()), None)
    if modules is None:
        raise RuntimeError('Install @oai/artifact-tool locally or set ARTIFACT_NODE_MODULES; see the script docstring.')
    node = runtime / 'node/bin/node'
    node = str(node) if node.exists() else shutil.which('node')
    if not node:
        raise RuntimeError('Node.js is required to render the workbook')
    names = sheet_names(sorted(players.Team.unique()))
    headers = [c for c in players if c not in ('Name Key', 'Team')]
    payload = {'source': str(Path(source).resolve()), 'headers': headers, 'teams': []}
    for team, group in players.groupby('Team', sort=True):
        payload['teams'].append({'team': team, 'sheet': names[team],
                                'rows': json.loads(group[headers].to_json(orient='values', double_precision=15))})
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='team-roster-') as temp:
        temp = Path(temp)
        (temp / 'node_modules').symlink_to(modules.resolve(), target_is_directory=True)
        builder = temp / 'render_team_workbook.mjs'
        shutil.copy2(BASE / builder.name, builder)
        data = temp / 'rosters.json'
        data.write_text(json.dumps(payload), encoding='utf-8')
        subprocess.run([node, str(builder), str(data), str(output), *(['--previews'] if previews else [])], check=True)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--team', help='Full team name or unique fragment; omit for all teams')
    parser.add_argument('--source', type=Path, default=quality.SOURCE)
    parser.add_argument('--output', type=Path, help='Destination .xlsx file')
    parser.add_argument('--list-teams', action='store_true')
    parser.add_argument('--previews', action='store_true', help='Render a preview of every sheet')
    args = parser.parse_args()
    try:
        players = build_rosters(args.source)
        if args.list_teams:
            print('\n'.join(sorted(players.Team.unique())))
            return
        if args.team:
            players = select_team(players, args.team)
        default = OUTPUT
        if args.team:
            short = next(iter(sheet_names(players.Team.unique()).values()))
            default = OUTPUT.with_name(re.sub(r'[^\w-]+', '_', short).lower() + '_roster.xlsx')
        output = export_workbook(players, args.output or default, args.source, args.previews)
        print(f'Saved {players.Team.nunique()} team rosters, {len(players)} players: {output}')
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
