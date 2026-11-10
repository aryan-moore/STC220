import unittest
import numpy as np
import pandas as pd
from compare_research_directions import feedback_windows


class WindowTests(unittest.TestCase):
    def fixture(self, n=12, anchors=(5,)):
        p = pd.DataFrame([dict(game_pk=1, at_bat_number=i+1, pitch_number=1, pitcher=20, fielder_2=30,
            batter=10, inning=2, inning_phase=0, inning_topbot="Top", balls=1, strikes=1, count="1-1", stand="R",
            split="exploration", challenged=i in anchors, ambiguous=False, catcher_discrepancy=False,
            challenging_player_type="batter" if i in anchors else None, is_overturned=1 if i in anchors else np.nan,
            original_call="S" if i in anchors else None, final_call="B" if i in anchors else None,
            z_norm=float(i), abs_x=float(i), fastball=float(i % 2), z_norm_residual=float(i),
            abs_x_residual=float(i), fastball_residual=float(i % 2), pitch_family="Fastball") for i in range(n)])
        return p

    def test_anchor_is_excluded(self):
        p = self.fixture()
        p.loc[5, ["z_norm", "z_norm_residual"]] = 10000.
        w, _ = feedback_windows(p, 3)
        self.assertEqual(len(w), 1)
        self.assertEqual(w.iloc[0].delta_z_norm, 4)

    def test_window_cannot_cross_substitution_or_half_inning(self):
        for column, value in [("pitcher", 21), ("inning_topbot", "Bot")]:
            p = self.fixture()
            p.loc[6:, column] = value
            w, _ = feedback_windows(p, 3)
            self.assertTrue(w.empty)

    def test_contaminating_review_is_excluded(self):
        w, _ = feedback_windows(self.fixture(anchors=(5, 7)), 3)
        self.assertTrue(w.empty)

    def test_overlapping_windows_are_not_reused(self):
        w, flow = feedback_windows(self.fixture(anchors=(3, 6)), 2)
        self.assertEqual(len(w), 1)
        self.assertEqual(flow.set_index("reason").loc["overlapping_window", "anchors"], 1)


if __name__ == "__main__":
    unittest.main()
