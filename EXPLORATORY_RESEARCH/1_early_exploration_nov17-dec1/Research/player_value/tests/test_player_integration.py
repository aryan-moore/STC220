"""Workbook-backed regressions: python3 -m unittest discover -s Research/player_value/tests -v."""
import contextlib
import io
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import player_stats
import value_players
import team_stats
import summarize_team_stats
import rank_all_players
import analyze_all_teams


class PlayerValueTests(unittest.TestCase):
    def test_unavailable_value_scores(self):
        for cost in (-100, None, 'N/A', 'invalid', float('nan'), float('inf')):
            with self.subTest(cost=cost):
                self.assertTrue(math.isnan(rank_all_players.safe_value_score(0.8, cost)))
        self.assertTrue(0 < rank_all_players.safe_value_score(80, '$100,000') < 80)

    def test_free_players_do_not_displace_paid_players(self):
        players = pd.DataFrame([
            {'Player Name': name, 'Team': 'Test', 'Position': 'H',
             'OPS': ops, 'BA': 0.2, 'ERA': era, 'WHIP': 1.2, 'NIL Cost': cost}
            for name, ops, era, cost in [
                ('Free weak', 0.1, 12, 0), ('Free strong', 1.2, 1, 0),
                ('Missing', 0.9, 3, None), ('Paid', 0.8, 4, 100000),
                ('Paid weak', 0.2, 11, 100000)]
        ])
        players["Hitter Score"] = [5, 90, 80, 75, 20]
        players["Pitcher Score"] = [5, 90, 80, 75, 20]
        for rank in (rank_all_players.rank_hitters_by_value,
                     rank_all_players.rank_pitchers_by_value):
            result = rank(players)
            self.assertEqual(result['Player Name'].tolist(), ['Free strong', 'Paid', 'Paid weak', 'Free weak'])
            self.assertEqual(result['Rank'].tolist(), [1, 2, 3, 4])
            self.assertTrue(all(math.isfinite(v) for v in result['Value Score']))
            self.assertTrue(rank(players.iloc[2:3]).empty)


class PlayerIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Cache real workbook reads only in this test harness to keep full-league
        # integration tests fast. All lookup/calculation code remains unmocked.
        cls.read_excel = pd.read_excel
        cls.sheets = {s: pd.read_excel(player_stats.EXCEL_PATH, sheet_name=s)
                      for s in ('All2026', 'Hitting', 'Pitching')}
        def read(path, sheet_name=0, **kwargs):
            if Path(path).resolve() == player_stats.EXCEL_PATH:
                return {name: cls.sheets[name].copy() for name in sheet_name} if isinstance(sheet_name, list) else cls.sheets[sheet_name].copy()
            return cls.read_excel(path, sheet_name=sheet_name, **kwargs)
        cls.reader = patch.object(pd, 'read_excel', side_effect=read)
        cls.reader.start()
        cls.addClassCleanup(cls.reader.stop)

    def test_named_nil_and_normalization(self):
        for name, salary in [('Andreas Alvarez', 85000), ('Alex Petrovic', 405000), ('LJ Cormier', 120000)]:
            with self.subTest(name=name), contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(value_players.get_player_salary(name), salary)
                self.assertEqual(value_players.get_player_salary('  ' + name.swapcase() + '  '), salary)
                self.assertEqual(team_stats.get_player_type(name), 'Pitcher')
                self.assertNotIn('not found', out.getvalue())

    def test_exact_matching_and_absent_names(self):
        for name in ('Alex', '.*', 'Unknown Player'):
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertIsNone(value_players.get_player_salary(name))
                self.assertIsNone(player_stats.get_all_pitching_stats(name))
                self.assertEqual(team_stats.get_player_type(name), 'Unknown')

    def test_all_roster_nil_values(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            for row in self.sheets['All2026'].itertuples():
                actual = value_players.get_player_salary(row.NCAAName)
                if pd.isna(row.NIL):
                    self.assertIsNone(actual)
                else:
                    self.assertEqual(actual, row.NIL, row.NCAAName)
        self.assertNotIn('not found', out.getvalue())

    def test_hitter_and_pitcher_calculations(self):
        hitter = player_stats.get_all_batting_stats('  brandon mccraine ')
        self.assertEqual(hitter['batting_average'], round(68 / 212, 3))
        pitching = self.sheets['Pitching']
        for name in ('Andreas Alvarez', 'Alex Petrovic', 'LJ Cormier'):
            row = pitching[(pitching.Season == 2026) & (pitching.NCAAName == name)].iloc[0]
            stats = player_stats.get_all_pitching_stats(name.swapcase())
            innings = int(row.IP) + round((row.IP % 1) * 10) / 3
            for key, expected in {
                'appearances': row.App, 'earned_run_average': row.ERA,
                'whip': round((row.H + row.BB) / innings, 2),
                'k_bb_ratio': round(row.SO / row.BB, 2),
                'strikeout_rate': round(row.SO / row.BF, 3),
                'walk_rate': round(row.BB / row.BF, 3),
                'home_run_rate': round(row['HR-A'] / row.BF, 3),
                'innings_per_appearance': round(innings / row.App, 2),
            }.items():
                self.assertEqual(stats[key], expected, (name, key))

    def test_team_rows_and_zero_values(self):
        with contextlib.redirect_stdout(io.StringIO()):
            table = team_stats.get_team_stats_table('Auburn University').set_index('Player Name')
        self.assertEqual(table.loc['Alex Petrovic', 'ERA'], '3.21')
        self.assertEqual(table.loc['Alex Petrovic', 'K/BB'], '3.83')
        self.assertEqual(table.loc['Alex Petrovic', 'GP'], 17)
        with patch.object(team_stats, 'get_team_players', return_value=['Zero Player']), \
             patch.object(team_stats, 'get_player_type', return_value='Pitcher'), \
             patch.object(value_players, 'get_player_salary', return_value=0), \
             patch.object(player_stats, 'get_all_pitching_stats', return_value={
                 'earned_run_average': 0, 'whip': 0, 'k_bb_ratio': 0}):
            row = team_stats.get_team_stats_table('Test').iloc[0]
            self.assertEqual(row['ERA'], '0.00')
            self.assertEqual(row['WHIP'], '0.000')
            self.assertEqual(row['NIL Cost'], '$0.00')

    def test_current_rosters_and_all_summaries(self):
        with contextlib.redirect_stdout(io.StringIO()):
            for team in rank_all_players.get_all_teams():
                expected = set()
                for sheet in ('Hitting', 'Pitching'):
                    df = self.sheets[sheet]
                    expected.update(df.loc[(df.Season == 2026) & (df.Team == team), 'NCAAName'])
                self.assertEqual(set(team_stats.get_team_players(team)), expected)
                summary = summarize_team_stats.get_team_summary_stats(team)
                self.assertGreater(summary['pitchers'], 0)
                self.assertGreater(summary['avg_era'], 0)
                self.assertGreater(summary['avg_whip'], 0)
                self.assertGreater(summary['avg_k_bb'], 0)
            summarize_team_stats.display_team_summary('Auburn University')

    def test_full_rankings_and_export(self):
        with contextlib.redirect_stdout(io.StringIO()), tempfile.TemporaryDirectory() as temp:
            hitters = rank_all_players.create_hitter_rankings()
            pitchers = rank_all_players.create_pitcher_rankings()
            self.assertFalse(hitters.empty)
            for name in ('Andreas Alvarez', 'Alex Petrovic', 'LJ Cormier'):
                row = pitchers.set_index('Player Name').loc[name]
                stats = player_stats.get_all_pitching_stats(name)
                for column, key in [('ERA', 'earned_run_average'), ('WHIP', 'whip'),
                                    ('K/BB', 'k_bb_ratio'), ('K%', 'strikeout_rate'),
                                    ('BB%', 'walk_rate'), ('HR Rate', 'home_run_rate'),
                                    ('Games Played', 'appearances')]:
                    self.assertEqual(row[column], stats[key])
            target = Path(temp) / 'rankings.xlsx'
            self.assertTrue(rank_all_players.export_player_rankings(str(target)))
            with pd.ExcelFile(target) as book:
                self.assertEqual(len(book.sheet_names), 22)
                self.assertIn('Team Management Rankings', book.sheet_names)
                self.assertIn('Pitchers by K-BB', book.sheet_names)
            self.assertTrue(analyze_all_teams.export_all_teams_analysis(str(Path(temp) / 'teams.xlsx')))


if __name__ == '__main__':
    unittest.main()
