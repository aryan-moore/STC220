// Companion renderer invoked by export_team_spreadsheet.py.
import fs from 'node:fs/promises';
import path from 'node:path';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

const [input, output, previewFlag] = process.argv.slice(2);
const data = JSON.parse(await fs.readFile(input, 'utf8'));
const book = Workbook.create();
const summary = book.worksheets.add('Summary');
const navy = '#16324F', teal = '#246582';
const col = n => {
  let s = '';
  for (n++; n; n = Math.floor((n - 1) / 26)) s = String.fromCharCode(65 + (n - 1) % 26) + s;
  return s;
};
const literal = value => typeof value === 'boolean' ? (value ? 'Yes' : 'No')
  : typeof value === 'string' && value.startsWith('=') ? "'" + value : value;
function band(sheet, range, text, fill = navy) {
  sheet.mergeCells(range);
  const r = sheet.getRange(range);
  r.values = [[text]];
  r.format = { fill, font: { bold: true, color: '#FFFFFF', size: 14 }, rowHeight: 30 };
}
function setup(sheet) {
  sheet.showGridLines = false;
  sheet.freezePanes.freezeRows(6);
  sheet.freezePanes.freezeColumns(2);
}
function table(sheet, headers, rows, name) {
  const end = rows.length + 6, last = col(headers.length - 1);
  sheet.getRange(`A6:${last}${end}`).values = [headers, ...rows].map(row => row.map(literal));
  sheet.tables.add(`A6:${last}${end}`, true, name);
  sheet.getRange(`A6:${last}6`).format = {
    fill: teal, font: { bold: true, color: '#FFFFFF' }, wrapText: true, rowHeight: 48,
  };
  sheet.getRange(`A7:${last}${end}`).format.rowHeight = 22;
  return end;
}
function numberFormat(header) {
  const h = header.split(': ').at(-1);
  if (h === 'NIL Cost') return '$#,##0';
  if (h.includes('%') || h === 'Reliability' || h === 'HR Rate') return '0.0%';
  if (['BA', 'OBP', 'SLG', 'OPS', 'ISO', 'Adjusted OPS'].includes(h)) return '0.000';
  if (['ERA', 'WHIP', 'K/BB', 'Adjusted ERA', 'Adjusted WHIP', 'Adjusted K/BB', 'IP/App', 'IP Decimal'].includes(h)) return '0.00';
  if (h.includes('Score') || h === 'Draft Value' || h === 'Innings Pitched') return '0.0';
  return '0';
}

setup(summary);
band(summary, 'A1:H1', 'SEC 2026 | Complete team rosters');
summary.mergeCells('A2:H2');
summary.getRange('A2').values = [['Source: ' + data.source]];
summary.mergeCells('A3:H3');
summary.getRange('A3').values = [['Calculated snapshot from quality_analysis.py; rerun Python to refresh statistics and scores.']];
summary.mergeCells('A4:H4');
summary.getRange('A4').values = [['NIL is fictional source data. Scores are project heuristics, not projections. See Research/player_value/RANKING_ALGORITHMS.md.']];
const sumHeaders = ['Team', 'Roster Players', 'Total NIL', 'Known NIL', 'Missing Stats', 'Qualified Hitters', 'Qualified Pitchers', 'Roster Tab'];
const sumRows = data.teams.map(t => [t.team, null, null, null, null, null, null, t.sheet]);
const sumEnd = table(summary, sumHeaders, sumRows, 'RosterSummary');
summary.getRange(`A6:A${sumEnd}`).format.columnWidth = 38;
summary.getRange(`B6:G${sumEnd}`).format.columnWidth = 18;
summary.getRange(`H6:H${sumEnd}`).format.columnWidth = 25;
summary.getRange(`C7:C${sumEnd}`).setNumberFormat('$#,##0');

for (const [index, team] of data.teams.entries()) {
  const sheet = book.worksheets.add(team.sheet);
  setup(sheet);
  band(sheet, 'A1:M1', `${team.team} | Full roster · 2026`);
  sheet.mergeCells('A2:M2');
  sheet.getRange('A2').values = [[`${team.rows.length} players · Sorted by NIL descending, then name · Filters on every column`]];
  sheet.mergeCells('A3:M3');
  sheet.getRange('A3').values = [['Blank = no stat line or undefined metric; zero = recorded/calculated zero. IP uses baseball notation (.1/.2 = outs).']];
  sheet.mergeCells('A4:M4');
  sheet.getRange('A4').values = [['Quality = stronger discipline; both retained below. Qualification: 100 AB / 30 innings plus complete inputs. Ranks use the full league.']];
  const end = table(sheet, data.headers, team.rows, `Team${index + 1}Roster`);
  const hitStart = data.headers.findIndex(h => h.startsWith('Hitting:'));
  const pitchStart = data.headers.findIndex(h => h.startsWith('Pitching:'));
  band(sheet, `A5:${col(hitStart - 1)}5`, 'ROSTER · NIL · OVERALL QUALITY', teal);
  band(sheet, `${col(hitStart)}5:${col(pitchStart - 1)}5`, 'HITTING · STATS · QUALITY · VALUE', teal);
  band(sheet, `${col(pitchStart)}5:${col(data.headers.length - 1)}5`, 'PITCHING · STATS · QUALITY · VALUE', teal);
  for (const [j, header] of data.headers.entries()) {
    const range = sheet.getRange(`${col(j)}6:${col(j)}${end}`);
    range.format.columnWidth = header.includes('Stats Team') || header.includes('Tier') ? 32
      : header === 'Player Name' ? 27 : header === 'Positions Played' || header === 'Cut Review' ? 46
      : header.includes(':') || header.includes('Score') ? 18 : 14;
    sheet.getRange(`${col(j)}7:${col(j)}${end}`).setNumberFormat(numberFormat(header));
  }
  const ref = "'" + team.sheet.replaceAll("'", "''") + "'!";
  const field = header => `${ref}${col(data.headers.indexOf(header))}7:${col(data.headers.indexOf(header))}${end}`;
  const row = index + 7;
  summary.getRange(`B${row}:G${row}`).formulas = [[
    `=COUNTA(${field('Player Name')})`, `=SUM(${field('NIL Cost')})`,
    `=COUNT(${field('NIL Cost')})`, `=COUNTIF(${field('Stats Available')},"No")`,
    `=COUNTIF(${field('Hitting: Qualified')},"Yes")`, `=COUNTIF(${field('Pitching: Qualified')},"Yes")`,
  ]];
}

// Compact source/model notes remain in the workbook for interpretation.
const notesRow = sumEnd + 3;
summary.mergeCells(`A${notesRow}:H${notesRow}`);
summary.getRange(`A${notesRow}`).values = [['Two-way players count in both qualified categories. Missing/undefined metrics stay blank; missing NIL is excluded from totals.']];
summary.mergeCells(`A${notesRow + 1}:H${notesRow + 1}`);
summary.getRange(`A${notesRow + 1}`).values = [['Quality and draft value are fixed outputs of the existing model; summary totals update when roster cells change.']];
const chart = summary.charts.add('bar', { from: { row: 5, col: 9 }, extent: { widthPx: 850, heightPx: 550 } });
chart.title = 'Total roster NIL by team';
chart.setPosition('J6', 'U29');
const series = chart.series.add('Total NIL');
series.categoryFormula = `'Summary'!$A$7:$A$${sumEnd}`;
series.formula = `'Summary'!$C$7:$C$${sumEnd}`;
chart.hasLegend = false;
chart.barOptions.direction = 'bar';

for (const [i, team] of data.teams.entries()) {
  const values = header => team.rows.map(row => row[data.headers.indexOf(header)]);
  const expected = [team.rows.length,
    values('NIL Cost').reduce((a, b) => a + (b ?? 0), 0),
    values('NIL Cost').filter(v => typeof v === 'number').length,
    values('Stats Available').filter(v => v === false).length,
    values('Hitting: Qualified').filter(v => v === true).length,
    values('Pitching: Qualified').filter(v => v === true).length];
  const actual = summary.getRange(`B${i + 7}:G${i + 7}`).values[0];
  if (actual.some((v, j) => Math.abs(v - expected[j]) > 1e-6 || v === null)) {
    throw new Error(`Summary mismatch for ${team.team}: ${actual} vs ${expected}`);
  }
}

const errors = await book.inspect({ kind: 'match', searchTerm: '#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A', options: { useRegex: true, maxResults: 20 } });
console.log(errors.ndjson);
console.log((await book.inspect({ kind: 'table', range: 'Summary!A6:H9', include: 'values,formulas', tableMaxRows: 4, tableMaxCols: 8 })).ndjson);
if (previewFlag === '--previews') {
  const dir = path.join(path.dirname(output), 'previews');
  await fs.mkdir(dir, { recursive: true });
  for (const name of ['Summary', ...data.teams.map(t => t.sheet)]) {
    const preview = await book.render({ sheetName: name, range: name === 'Summary' ? 'A1:U29' : 'A1:M12', scale: 1, format: 'png' });
    await fs.writeFile(path.join(dir, name + '.png'), new Uint8Array(await preview.arrayBuffer()));
  }
}
const file = await SpreadsheetFile.exportXlsx(book);
await file.save(output);
