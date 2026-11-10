"""Small synthetic tests for the consequential state reconstruction rules."""
import unittest
import pandas as pd
from abs_inventory import reconstruct


class InventoryTests(unittest.TestCase):
    def fixture(self):
        p = pd.DataFrame([
            dict(game_pk=1, at_bat_number=i, pitch_number=1, inning=1 if i < 6 else 10,
                 inning_topbot="Top" if i != 2 else "Bot", home_team="H", away_team="A",
                 batter=10, pitcher=20, fielder_2=30, description="called_strike")
            for i in range(1, 7)])
        a = pd.DataFrame([
            dict(game_pk=1, at_bat_number=i, pitch_number=1, challenge_team="A",
                 challenging_player_type=role, original_call=original, final_call=final,
                 is_overturned=overturned, is_in_progress=0, batter=10, pitcher=20, catcher=30,
                 challenging_player_id=player)
            for i, role, original, final, overturned, player in [
                (1, "batter", "S", "B", 1, 10),
                (2, "catcher", "B", "B", 0, 30),
                (3, "batter", "S", "S", 0, 10)]])
        return p, a

    def test_retention_defense_and_pre_pitch_timing(self):
        p, a = self.fixture()
        p.loc[0, "description"] = "ball"  # Final ABS outcome differs from initial human call.
        m, issues, _ = reconstruct(p, a)
        self.assertTrue(issues.empty)
        self.assertEqual(m.batting_challenges_before.iloc[:5].tolist(), [2, 2, 1, 0, 0])
        self.assertTrue(pd.isna(m.batting_challenges_before.iloc[5]))
        self.assertTrue(pd.isna(m.away_challenges_before.iloc[5]))
        self.assertEqual(m.human_call.iloc[0], "S")

    def test_pitcher_challenge_uses_fielding_inventory(self):
        p, a = self.fixture()
        a.loc[1, ["challenging_player_type", "challenging_player_id"]] = ["pitcher", 20]
        m, issues, _ = reconstruct(p, a)
        self.assertTrue(issues.empty)
        self.assertEqual(m.batting_challenges_before.iloc[2], 1)

    def test_successful_challenge_with_zero_inventory_is_invalid(self):
        p, a = self.fixture()
        a.loc[0, ["final_call", "is_overturned"]] = ["S", 0]
        a.loc[2, ["final_call", "is_overturned"]] = ["B", 1]
        # First two challenges fail; third would be successful but cannot be made.
        m, issues, _ = reconstruct(p, a)
        self.assertIn("challenge_with_no_inventory", issues.reason.tolist())
        self.assertTrue(m.batting_challenges_before.isna().all())

    def test_unmatched_event_quarantines_game(self):
        p, a = self.fixture()
        a.loc[0, "at_bat_number"] = 99
        m, issues, _ = reconstruct(p, a)
        self.assertIn("unmatched_challenge", issues.reason.tolist())
        self.assertTrue(m.batting_challenges_before.isna().all())

    def test_third_failure_quarantines_game(self):
        p, a = self.fixture()
        a.loc[0, ["final_call", "is_overturned"]] = ["S", 0]
        m, issues, _ = reconstruct(p, a)
        self.assertIn("inventory_below_zero", issues.reason.tolist())
        self.assertTrue(m.batting_challenges_before.isna().all())

    def test_duplicate_pitch_refused(self):
        p, a = self.fixture()
        with self.assertRaises(ValueError):
            reconstruct(pd.concat([p, p.iloc[:1]]), a)


if __name__ == "__main__":
    unittest.main()
