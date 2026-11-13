"""Scientific calculation checks; synthetic inputs, no reserved records."""
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_cluster_2groups
from abs_candidates_methods import fixed_effects
from late_game_analyze import covariance,delete_cluster_coefficient
from late_game_prepare import geometry,sector_labels,allowed,ROOT

class LateGameTests(unittest.TestCase):
    def test_geometry_faces_corners_and_inside(self):
        f=pd.DataFrame(dict(plate_x=[0,8.5/12,9.5/12],plate_z=[2.5,2.5,3.5+1/12],sz_bot=[1.5]*3,sz_top=[3.5]*3))
        d=geometry(f)
        self.assertAlmostEqual(d[0],-9.95)
        self.assertAlmostEqual(d[1],-1.45)
        self.assertAlmostEqual(d[2],np.sqrt(2)-1.45)
        corner=pd.DataFrame(dict(plate_x=[9/12],plate_z=[3.5-.1/12],sz_bot=[1.5],sz_top=[3.5]))
        self.assertEqual(sector_labels(corner)[0],'right')
        self.assertEqual(sector_labels(corner,.25)[0],'corner')

    def test_geometric_robust_core_and_radius_limits(self):
        margin=np.array([-3,-1.01,1.01,3.])
        for offset in [-.5,.5]:
            self.assertTrue(np.array_equal(margin< -1,margin+offset< -.5))
            self.assertTrue(np.array_equal(margin>1,margin+offset>.5))
        self.assertTrue(9/(2*np.pi)<1.45<9.25/(2*np.pi))

    def test_fixed_effect_covariance_matches_explicit_dummies(self):
        rng=np.random.default_rng(22);n=700;actor=rng.integers(0,20,n);game=rng.integers(0,50,n)
        e=rng.normal(size=n);z=rng.normal(size=n);y=.3*e+.2*z+rng.normal(size=20)[actor]+rng.normal(size=n)
        frame=pd.DataFrame(dict(actor_id=actor,game_pk=game))
        r,d=fixed_effects(frame,y,e[:,None],['late'],z[:,None],['control'])
        x=np.column_stack([e,z,pd.get_dummies(actor,dtype=float)])
        m=sm.OLS(y,x).fit();v=cov_cluster_2groups(m,game,actor)[0]
        self.assertAlmostEqual(r.estimate.iloc[0],m.params[0],places=10)
        self.assertAlmostEqual(r.se.iloc[0],np.sqrt(v[0,0]),places=10)
        influence=(d['x']@d['bread'][:,0])*d['residual']*np.sqrt(d['correction'])
        self.assertAlmostEqual(covariance(influence,frame)[0,0],v[0,0],places=10)

    def test_exact_deletions_reabsorb_remaining_players(self):
        rng=np.random.default_rng(23);n=800;actors=rng.integers(0,25,n);games=rng.integers(0,45,n)
        x=rng.normal(size=(n,3));y=x@np.array([.3,.2,-.1])+rng.normal(size=25)[actors]+rng.normal(size=n)
        xc=x-pd.DataFrame(x).groupby(actors).transform('mean').to_numpy()
        yc=y-pd.Series(y).groupby(actors).transform('mean').to_numpy()
        for recenter,codes in [(True,games),(False,actors)]:
            idx=np.flatnonzero(codes==codes[0]);keep=np.ones(n,dtype=bool);keep[idx]=False
            estimate,rank=delete_cluster_coefficient(xc,yc,actors,idx,recenter)
            xx=x[keep]-pd.DataFrame(x[keep]).groupby(actors[keep]).transform('mean').to_numpy()
            yy=y[keep]-pd.Series(y[keep]).groupby(actors[keep]).transform('mean').to_numpy()
            self.assertAlmostEqual(estimate,np.linalg.lstsq(xx,yy,rcond=None)[0][0],places=10)

    def test_disappearing_nuisance_does_not_drop_estimable_primary(self):
        x=np.array([[-1.,1.],[1.,-1.],[-1.,0.],[1.,0.],[-1.,0.],[1.,0.]])
        actors=np.repeat([0,1,2],2);y=2*x[:,0]+3*x[:,1]
        estimate,rank=delete_cluster_coefficient(x,y,actors,[0,1],False)
        self.assertEqual(rank,1);self.assertAlmostEqual(estimate,2.)

    def test_reserved_identifier_rejected_before_any_query(self):
        split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
        identifier=split.loc[split.split.eq('reserved_confirmation'),'game_pk'].iloc[0]
        with self.assertRaises(AssertionError):allowed(pd.DataFrame({'game_pk':[identifier]}))

if __name__=='__main__':unittest.main()
