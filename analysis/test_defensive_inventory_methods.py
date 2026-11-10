import json
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
import patsy
import statsmodels.api as sm
from scipy.special import expit
from defensive_inventory_methods import team_inventories, score_frozen_model, common_support, absorbed_wls
from exploration_methods import standardize


class DefensiveMethodsTests(unittest.TestCase):
    def test_defense_is_opposite_batting_inventory(self):
        p = pd.DataFrame(dict(inning_topbot=["Top", "Bot"], home_challenges_before=[0, 0], away_challenges_before=[2, 2]))
        d, b = team_inventories(p)
        self.assertEqual(d.tolist(), [0, 2])
        self.assertEqual(b.tolist(), [2, 0])

    def test_saved_basis_matches_explicit_patsy_basis(self):
        root = Path(__file__).resolve().parents[1]
        model = json.loads((root / "results/exploratory_directions/location_model.json").read_text())
        p = pd.DataFrame(dict(distance_inches=np.linspace(-10, 10, 20),
            sector=["bottom", "corner", "left", "right", "top"] * 4, stand=["L", "R"] * 10))
        p["d_clip"] = p.distance_inches.clip(-8, 8)
        for name in ["left", "right", "top", "corner"]:
            p["d_" + name] = p.d_clip * p.sector.eq(name)
        knots = model["spline_all_knots"][4:-4]
        formula = f"bs(d_clip, knots={knots}, degree=3, lower_bound=-8, upper_bound=8) + C(sector) + C(stand) + d_left + d_right + d_top + d_corner"
        x = patsy.dmatrix(formula, p)
        beta = np.array([model["coefficients"][name] for name in model["design_columns"]])
        self.assertTrue(np.allclose(score_frozen_model(p, model), expit(np.asarray(x) @ beta)))

    def test_balanced_weight_fit_equals_standardized_difference(self):
        rng = np.random.default_rng(51)
        p = pd.DataFrame([dict(game_pk=g, cell_kind=c, defense=d, swing=float(rng.random() < .2+.1*c+.05*d))
            for g in range(60) for c in range(3) for d in [0, 1] for repeat in range(1+c+d)])
        _, contrasts, _, _ = standardize(p, "defense", [1, 0], ["cell_kind"], ["swing"])
        f, _ = common_support(p, "defense", [1, 0], ["cell_kind"])
        f["zero"] = f.defense.eq(0).astype(float)
        results, _, _ = absorbed_wls(f, ["zero"], [], ["cell"], "test")
        self.assertAlmostEqual(results.iloc[0].estimate, contrasts.iloc[0].estimate)

    def test_two_additive_fixed_effects_recover_known_slope(self):
        p = pd.DataFrame([dict(game_pk=g, cell=g % 3, person=j, zero=float((g+j) % 4 == 0),
            swing=.25*float((g+j) % 4 == 0) + (g % 3)*.1 + j*.02, weight=1.)
            for g in range(50) for j in range(10)])
        result, _, _ = absorbed_wls(p, ["zero"], [], ["cell", "person"], "test")
        self.assertAlmostEqual(result.iloc[0].estimate, .25)

    def test_clustered_weighted_fit_matches_explicit_dummy_regression(self):
        rng = np.random.default_rng(514)
        p = pd.DataFrame([dict(game_pk=g, kind=c, defense=d, cov=rng.normal(),
            swing=float(rng.random() < .3+.1*d+.05*c))
            for g in range(45) for c in range(3) for d in [0,1] for rep in range(c+d+1)])
        f, _ = common_support(p, "defense", [1,0], ["kind"])
        f["zero"] = f.defense.eq(0).astype(float)
        ours, _, _ = absorbed_wls(f, ["zero"], ["cov"], ["cell"], "test")
        x = patsy.dmatrix("zero + cov + C(cell)", f, return_type="dataframe")
        reference = sm.WLS(f.swing, x, weights=f.weight).fit(cov_type="cluster", cov_kwds={"groups":f.game_pk})
        self.assertAlmostEqual(ours.iloc[0].estimate, reference.params["zero"], places=10)
        self.assertAlmostEqual(ours.iloc[0].se, reference.bse["zero"], places=10)


if __name__ == "__main__":
    unittest.main()
