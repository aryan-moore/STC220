import unittest
import numpy as np
import pandas as pd
from exploration_methods import boundary_distance, standardize


class MethodsTests(unittest.TestCase):
    def test_radius_and_rounded_corner(self):
        half = 17 / 24
        r = 1.45 / 12
        d = boundary_distance([half + r, half, half + r], [2, 2, 3 + r], [1, 1, 1], [3, 3, 3])
        self.assertAlmostEqual(d[0], 0)
        self.assertAlmostEqual(d[1], -1.45)
        self.assertGreater(d[2], 0)  # A corner of a square expansion is outside the rounded boundary.

    def test_standardization_and_paired_game_covariance(self):
        f = pd.DataFrame([dict(game_pk=g, state=s, inning=i, y=(g % 3) + i + 2 * s)
                          for g in range(12) for s in [0, 1] for i in [1, 2]])
        means, contrasts, support, kept = standardize(f, "state", [0, 1], ["inning"], ["y"], 3, 3)
        self.assertTrue(support.retained.all())
        self.assertEqual(len(kept), len(f))
        self.assertAlmostEqual(contrasts.iloc[0].estimate, 2)
        self.assertLess(contrasts.iloc[0].se, 1e-12)  # Identical game shock cancels between groups.

    def test_sparse_game_support_is_excluded(self):
        f = pd.DataFrame([dict(game_pk=1 if s else g, state=s, inning=1, y=g)
                          for s in [0, 1] for g in range(8)])
        means, contrasts, support, kept = standardize(f, "state", [0, 1], ["inning"], ["y"], 3, 3)
        self.assertFalse(support.retained.any())
        self.assertTrue(means.empty)

    def test_count_composition_difference_disappears_when_standardized(self):
        rows = []
        for state in [0, 1]:
            for inning in [1, 2]:
                n = 100 if state == inning - 1 else 10
                rows.extend(dict(game_pk=g % 10, state=state, inning=inning, y=float(inning == 2)) for g in range(n))
        f = pd.DataFrame(rows)
        self.assertGreater(abs(f.groupby("state").y.mean().diff().iloc[1]), .5)
        means, contrasts, _, _ = standardize(f, "state", [0, 1], ["inning"], ["y"], 3, 3)
        self.assertTrue(np.allclose(means.estimate, .5))
        self.assertAlmostEqual(contrasts.iloc[0].estimate, 0)


if __name__ == "__main__":
    unittest.main()
