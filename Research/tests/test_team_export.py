"""Coverage, identity and model-preservation checks for roster exports."""
from pathlib import Path
import sys
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import export_team_spreadsheet as export
import quality_analysis as quality


class TeamExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.players = export.build_rosters()
        cls.roster, cls.hitters, cls.pitchers = quality.load_analysis()

    def test_every_roster_player_once_and_nil_unchanged(self):
        self.assertEqual(set(self.players['Name Key']), set(self.roster['Name Key']))
        self.assertFalse(self.players['Name Key'].duplicated().any())
        actual = self.players.set_index('Name Key')['NIL Cost'].sort_index()
        expected = self.roster.set_index('Name Key')['NIL'].sort_index()
        pd.testing.assert_series_equal(actual, expected, check_names=False)
        self.assertTrue(self.players.groupby('Team').size().eq(36).all())

    def test_both_disciplines_preserved_including_two_way_players(self):
        indexed = self.players.set_index('Name Key')
        for prefix, frame in [('Hitting', self.hitters), ('Pitching', self.pitchers)]:
            source = frame.set_index('Name Key')
            keys = indexed.index.intersection(source.index)
            for column in source:
                target = f'{prefix}: {column}'
                if target in indexed:
                    pd.testing.assert_series_equal(indexed.loc[keys, target], source.loc[keys, column],
                                                   check_names=False, check_dtype=False)
        two_way = set(self.hitters['Name Key']) & set(self.pitchers['Name Key']) & set(indexed.index)
        self.assertTrue(two_way)
        for key in two_way:
            self.assertTrue(pd.notna(indexed.loc[key, 'Hitting: Hitter Score']))
            self.assertTrue(pd.notna(indexed.loc[key, 'Pitching: Pitcher Score']))

    def test_missing_stats_players_remain_visible(self):
        missing = self.players.loc[~self.players['Stats Available']]
        self.assertTrue(missing['Quality Tier'].eq('No Current Stats').all())
        self.assertTrue(missing['Hitting: Hitter Score'].isna().all())
        self.assertTrue(missing['Pitching: Pitcher Score'].isna().all())

    def test_team_selection_preserves_league_scores(self):
        subset = export.select_team(self.players, ' alABama ')
        expected = self.players.loc[self.players.Team.eq('University of Alabama')]
        pd.testing.assert_frame_equal(subset, expected)
        for invalid in ['Mississippi', 'Texas', 'Unknown', '']:
            with self.assertRaises(ValueError):
                export.select_team(self.players, invalid)

    def test_sheet_names_are_legal_unique_and_bounded(self):
        names = export.sheet_names(['A'*40, 'A'*39+'B', 'Summary', 'a/b', 'A:B'])
        self.assertEqual(len(set(n.casefold() for n in names.values())), 5)
        for name in names.values():
            self.assertLessEqual(len(name), 31)
            self.assertNotRegex(name, r'[\\/*?:\[\]]')


if __name__ == '__main__':
    unittest.main()
