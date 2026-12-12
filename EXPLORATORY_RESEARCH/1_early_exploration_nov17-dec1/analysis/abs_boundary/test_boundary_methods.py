"""Numerical checks of decomposition derivatives and fixed-effect algebra."""
import unittest
import numpy as np
import pandas as pd
from boundary_methods import decomposition, covariance, absorb


class MethodsTests(unittest.TestCase):
    def sample(self):
        rows = []
        for group, cells in [('Small', [(8, 2), (6, 3)]), ('Large', [(5, 2), (9, 6)])]:
            for boundary, (n, wins) in zip(['Upper', 'Lower'], cells):
                for j in range(n):
                    rows.append(dict(height_group=group, boundary=boundary, corrected=int(j < wins),
                                     game_pk=j % 4, batter=j % 5))
        return pd.DataFrame(rows)

    def test_exact_additivity_and_group_reversal(self):
        q = self.sample(); result, _ = decomposition(q)
        totals = result[result.cell.eq('TOTAL')].set_index('component')
        self.assertAlmostEqual(totals.loc['Location composition', 'estimate']+totals.loc['Within location', 'estimate'],
                               totals.loc['Raw gap', 'estimate'], places=13)
        q['height_group'] = q.height_group.map({'Small': 'Large', 'Large': 'Small'})
        reverse, _ = decomposition(q)
        np.testing.assert_allclose(reverse[reverse.cell.eq('TOTAL')].estimate, -totals.estimate, atol=1e-13)

    def test_component_delta_variance_against_numerical_derivatives(self):
        q = self.sample()
        def weighted_value(w):
            params = {}
            for g in ['Small', 'Large']:
                mask = q.height_group.eq(g).to_numpy()
                for c in ['Upper', 'Lower']:
                    cell = mask&q.boundary.eq(c).to_numpy()
                    params[g, c] = (w[cell].sum()/w[mask].sum(), (w[cell]*q.corrected[cell]).sum()/w[cell].sum())
            comp = within = 0.
            for c in ['Upper', 'Lower']:
                ps, rs = params['Small', c]; pl, rl = params['Large', c]
                comp += (pl-ps)*(rl+rs)/2; within += (pl+ps)*(rl-rs)/2
            return np.array([comp, within])
        eps = 1e-5; jac = []
        for j in range(len(q)):
            plus = np.ones(len(q)); minus = plus.copy(); plus[j] += eps; minus[j] -= eps
            jac.append((weighted_value(plus)-weighted_value(minus))/(2*eps))
        vt, vg, vb = covariance(jac, q)
        numeric_se = np.sqrt(np.maximum.reduce([np.diag(vt), np.diag(vg), np.diag(vb), np.zeros(2)]))
        result, _ = decomposition(q)
        totals = result[result.cell.eq('TOTAL')].set_index('component')
        np.testing.assert_allclose(numeric_se, totals.loc[['Location composition', 'Within location'], 'se'], rtol=1e-8)

    def test_absorption_matches_explicit_projection(self):
        rng = np.random.default_rng(3); n = 90
        q = pd.DataFrame(dict(batter=rng.integers(0, 8, n), pitcher=rng.integers(0, 9, n)))
        x = np.column_stack([np.ones(n), rng.normal(size=(n, 3))]); y = rng.normal(size=n)
        xd, yd, nfe, iterations = absorb(x, y, q, ('batter', 'pitcher'))
        dummy = np.column_stack([pd.get_dummies(q[k]).to_numpy(float) for k in ['batter', 'pitcher']])
        xy = np.column_stack([x, y]); explicit = xy-dummy@np.linalg.lstsq(dummy, xy, rcond=None)[0]
        np.testing.assert_allclose(np.column_stack([xd, yd]), explicit, atol=2e-10)
        self.assertEqual(nfe, np.linalg.matrix_rank(dummy))
        self.assertGreater(iterations, 1)

    def test_missing_common_support_refused(self):
        q = self.sample(); q = q[~(q.height_group.eq('Large')&q.boundary.eq('Upper'))]
        with self.assertRaises(ValueError):
            decomposition(q)


if __name__ == '__main__':
    unittest.main()
