"""Convert the printed top-player report to an Excel sheet for each team."""
from pathlib import Path
import re

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

BASE = Path(__file__).resolve().parent
OUTPUT = BASE.parent / 'outputs' / 'team_top18' / 'most_expensive_by_team.xlsx'
HEADERS = ['Rank', 'Player', 'Position', 'NIL Cost', 'AB', 'BA', 'OBP', 'SLG',
           'OPS', 'HR', 'RBI', 'Hitting Score', 'Hitting Status', 'IP', 'ERA',
           'WHIP', 'K', 'K/BB', 'Pitching Score', 'Pitching Status', 'Notes']


def main():
    teams = {}
    for line in (BASE / 'most_expensive_by_team.txt').read_text().splitlines():
        if line and not line.startswith(' ') and 'University' in line:
            team = line
            teams[team] = []
        match = re.match(r'(\d+)\. (.+) \((.+)\) — \$([\d,]+)$', line)
        if match:
            rank, name, position, cost = match.groups()
            player = dict(zip(HEADERS[:4], [int(rank), name, position, int(cost.replace(',', ''))]))
            teams[team].append(player)
        if line.startswith(('   Hitting:', '   Pitching:')):
            kind, values = line.strip().split(': ', 1)
            player[f'{kind} Status'] = 'Limited/unqualified' if '[limited/unqualified]' in values else 'Qualified'
            for entry in values.replace(' [limited/unqualified]', '').split(' | '):
                key, value = entry.split(' ')
                key = f'{kind} Score' if key == 'Score' else key
                player[key] = 'N/A' if value == 'N/A' else float(value)
        elif line.strip() == 'No current-season stats available.':
            player['Notes'] = line.strip()
    assert len(teams) == 16 and all(len(rows) == 18 for rows in teams.values())
    book = Workbook()
    book.remove(book.active)
    for index, (team, rows) in enumerate(teams.items(), 1):
        title = team.replace('University of ', '').replace(' University', '')
        sheet = book.create_sheet(title[:31])
        sheet.append([team + ' — Top 18 by NIL cost (2026)'])
        sheet.merge_cells('A1:U1')
        sheet.append(['Source: FictionalSEC2026.xlsx via most_expensive_by_team.txt; ties ordered by name.'])
        sheet.merge_cells('A2:U2')
        sheet.append(['Blank = no stat line; N/A = undefined/unavailable. IP uses baseball notation; scores are project heuristics (0–100).'])
        sheet.merge_cells('A3:U3')
        sheet.append(HEADERS)
        for row in rows:
            sheet.append([row.get(header) for header in HEADERS])
        table = Table(displayName=f'Team{index}Players', ref='A4:U22')
        table.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True)
        sheet.add_table(table)
        sheet.freeze_panes = 'E5'
        sheet.sheet_view.showGridLines = False
        for cell in sheet[1]:
            cell.fill = PatternFill('solid', fgColor='16324F')
            cell.font = Font(color='FFFFFF', bold=True, size=16)
        sheet.row_dimensions[1].height = 30
        sheet.row_dimensions[4].height = 32
        for cell in sheet[4]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='246582')
            cell.alignment = Alignment(wrap_text=True)
        for column in sheet.iter_cols(min_row=4, max_row=22):
            header = column[0].value
            width = 30 if header == 'Player' else 42 if header == 'Notes' else 24 if 'Status' in header else 16 if 'Score' in header else 14 if header == 'NIL Cost' else 10
            sheet.column_dimensions[column[0].column_letter].width = width
            fmt = '$#,##0' if header == 'NIL Cost' else '0.000' if header in ['BA', 'OBP', 'SLG', 'OPS'] else '0.00' if header in ['ERA', 'WHIP', 'K/BB'] else '0.0' if header == 'IP' or 'Score' in header else '0'
            for cell in column[1:]:
                if isinstance(cell.value, (float, int)):
                    cell.number_format = fmt
        assert all(rows[i]['NIL Cost'] >= rows[i+1]['NIL Cost'] for i in range(17))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    book.save(OUTPUT)
    check = load_workbook(OUTPUT, read_only=True)
    assert len(check.sheetnames) == 16
    assert all(sheet.max_row == 22 for sheet in check)
    check.close()
    print(f'Saved and verified 16 team sheets, 288 players: {OUTPUT}')


if __name__ == '__main__':
    main()
