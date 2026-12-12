import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from prepare import walk,stakes,allowed,ROOT
from analyze import schur_solve,covariance,independent_columns

class LongitudinalTests(unittest.TestCase):
    def test_walk_forces_only_required_runners(self):
        expected=[(1,0),(3,0),(3,0),(7,0),(5,0),(7,0),(7,0),(7,1)]
        self.assertEqual([walk(b) for b in range(8)],expected)
    def test_call_values_include_terminal_out_and_forced_run(self):
        re=np.full(288,.5);t=stakes(re)
        full=t.query('bases == 7 and outs == 2 and balls == 3 and strikes == 2').iloc[0]
        self.assertAlmostEqual(full.ball_value,1.5);self.assertAlmostEqual(full.strike_value,0)
        ordinary=t.query('bases == 0 and outs == 0 and balls == 0 and strikes == 0').iloc[0]
        self.assertAlmostEqual(ordinary.stake,0)
    def test_schur_multivariate_fit_matches_independent_svd(self):
        rng=np.random.default_rng(220);z=rng.normal(size=(1000,15));w=rng.normal(size=(1000,3));x=np.column_stack([z,w]);y=x@rng.normal(size=(18,2))+rng.normal(size=(1000,2))
        actual=schur_solve(z,w,y)
        self.assertTrue(np.allclose(actual,np.linalg.lstsq(x,y,rcond=None)[0],atol=1e-10))
        duplicated=np.column_stack([w[:,0],w[:,0],w[:,1]])
        self.assertEqual(independent_columns(duplicated),[0,2])
    def test_ratio_change_gradient(self):
        mu=np.r_[np.linspace(.03,.04,6),np.linspace(.003,.0045,6)]
        gradient=np.zeros(12);gradient[5]=-mu[11]/mu[5]**2;gradient[0]=mu[6]/mu[0]**2;gradient[11]=1/mu[5];gradient[6]=-1/mu[0]
        def value(x):return x[11]/x[5]-x[6]/x[0]
        numeric=[]
        for j in range(12):
            d=np.zeros(12);d[j]=1e-7;numeric.append((value(mu+d)-value(mu-d))/2e-7)
        self.assertTrue(np.allclose(gradient,numeric,atol=1e-6))
    def test_joint_covariance_keeps_cross_moment_dependence(self):
        rng=np.random.default_rng(220);f=pd.DataFrame(dict(game_pk=np.repeat(np.arange(40),10),actor_id=np.tile(np.arange(10),40)))
        a=rng.normal(size=400);v=np.column_stack([a,2*a]);c=covariance(v,f)
        self.assertAlmostEqual(c[1,1],4*c[0,0]);self.assertAlmostEqual(c[0,1],2*c[0,0])
    def test_reserved_identifier_guard(self):
        split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');identifier=split.loc[split.split.eq('reserved_confirmation'),'game_pk'].iloc[0]
        with self.assertRaises(AssertionError):allowed(pd.DataFrame({'game_pk':[identifier]}))

if __name__=='__main__':unittest.main()
