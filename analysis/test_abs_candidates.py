"""Synthetic scientific-method and protected-data guard checks."""
import unittest
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_cluster_2groups
from abs_candidates_methods import beta_binomial,posterior,fixed_effects,Context
from analyze_abs_candidates import person_opportunities
from fetch_abs_candidates_sources import validate


class CandidateTests(unittest.TestCase):
    def test_beta_binomial_recovers_simulated_heterogeneity(self):
        rng=np.random.default_rng(220);n=np.full(200,40);theta=rng.beta(3,2,200);k=rng.binomial(n,theta)
        fit=beta_binomial(k,n)
        self.assertTrue(fit['optimization_success'])
        self.assertTrue(.5<fit['mu']<.7);self.assertTrue(2<fit['kappa']<10)

    def test_sparse_and_homogeneous_records_are_not_claimed_precise(self):
        sparse=beta_binomial([0,1,0,1,1],[1]*5)
        self.assertFalse(sparse['identified'])
        homogeneous=beta_binomial([10]*50,[20]*50)
        self.assertTrue(homogeneous['near_binomial_limit'])

    def test_posterior_shrinkage_and_reliability(self):
        prior=dict(alpha=4.,beta=6.,kappa=10.)
        p=posterior(np.array([0,5,10]),np.array([0,10,10]),prior)
        self.assertAlmostEqual(p['mean'][0],.4)
        self.assertTrue(.4<p['mean'][1]<.5);self.assertTrue(.4<p['mean'][2]<1)
        self.assertTrue(np.all((p['low']>=0)&(p['high']<=1)))

    def test_two_way_FE_matches_explicit_dummy_model(self):
        rng=np.random.default_rng(13);n=1000
        actors=rng.integers(0,25,n);games=rng.integers(0,60,n)
        exposure=rng.normal(size=n);control=rng.normal(size=n)
        y=.2*exposure-.1*control+rng.normal(size=25)[actors]+rng.normal(size=60)[games]+rng.normal(size=n)
        frame=pd.DataFrame(dict(actor_id=actors,game_pk=games))
        result,fit=fixed_effects(frame,y,exposure[:,None],['exposure'],control[:,None],['control'])
        dummies=pd.get_dummies(actors,dtype=float).to_numpy()
        x=np.column_stack([exposure,control,dummies]);expected=sm.OLS(y,x).fit()
        covariance=cov_cluster_2groups(expected,games,actors)[0]
        self.assertAlmostEqual(result.estimate.iloc[0],expected.params[0],places=9)
        self.assertTrue(np.allclose(fit['covariance'],covariance[:2,:2],rtol=1e-8,atol=1e-10))

    def test_actual_challenger_id_overrides_bad_receiver_identifier(self):
        f=pd.DataFrame(dict(game_pk=[1],split=['training'],half=['early'],date=['2026-04-01'],month=[4],
            role=['Defense'],batter=[5],catcher=[7],pitcher=[8],attempt=[1],person_role=['Catcher'],success=[1],challenging_player_id=[77]))
        result=person_opportunities(f)
        actual=result[result.role_attempt.eq(1)]
        self.assertEqual(actual.person_id.iloc[0],77)
        self.assertEqual(actual.analysis_role.iloc[0],'Catcher')

    def test_public_downloader_refuses_2026_MLB_and_combined_dataset(self):
        with self.assertRaises(AssertionError):validate('https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=mlb&year=2026','data')
        with self.assertRaises(AssertionError):validate('https://raw.githubusercontent.com/x/y/main/abs_aaa2025_to_mlb2026.csv','metadata')
        validate('https://baseballsavant.mlb.com/leaderboard/abs-challenges?level=aaa&year=2025','data')


if __name__=='__main__':unittest.main()
