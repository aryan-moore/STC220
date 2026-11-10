import unittest
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit
import statsmodels.api as sm
from trajectory_features import abs_geometry,trajectory,flight_time,PLATE_Y
from exploration_methods import boundary_distance
from trajectory_models import RidgeLogit,paired_metrics


class TrajectoryTests(unittest.TestCase):
    def test_rounded_geometry_agrees_with_previous_validated_distance(self):
        rng=np.random.default_rng(220)
        x,z=rng.uniform(-2,2,1000),rng.uniform(0,5,1000)
        bot,top=np.full(1000,1.6),np.full(1000,3.3)
        g=abs_geometry(x,z,bot,top)
        self.assertTrue(np.allclose(g.distance_inches,boundary_distance(x,z,bot,top)))
        self.assertTrue(np.allclose(g.nx**2+g.nz**2,1))
        self.assertTrue(np.allclose(x-g.boundary_x,g.nx*g.distance_inches/12))
        self.assertTrue(np.allclose(z-g.boundary_z,g.nz*g.distance_inches/12))

    def test_normal_matches_distance_gradient_away_from_ties(self):
        x,z=np.array([.9,-.9,.2,.9]),np.array([2,2,3.5,3.5])
        bot,top=np.full(4,1.6),np.full(4,3.3)
        g=abs_geometry(x,z,bot,top);eps=1e-6
        dx=(abs_geometry(x+eps,z,bot,top).distance_inches-abs_geometry(x-eps,z,bot,top).distance_inches)/(24*eps)
        dz=(abs_geometry(x,z+eps,bot,top).distance_inches-abs_geometry(x,z-eps,bot,top).distance_inches)/(24*eps)
        self.assertTrue(np.allclose(dx,g.nx,atol=1e-6));self.assertTrue(np.allclose(dz,g.nz,atol=1e-6))

    def test_flight_and_release_reconstruction_and_sign(self):
        p=pd.DataFrame(dict(vx0=[3.,-3.],vy0=[-130.,-130.],vz0=[-4.,-4.],ax=[0.,0.],ay=[25.,25.],az=[-20.,-20.],
            release_pos_y=[54.,54.],nx=[1.,-1.],nz=[0.,0.]))
        tr=flight_time(p.vy0,p.ay,p.release_pos_y);tp=flight_time(p.vy0,p.ay,PLATE_Y)
        p['release_pos_x']=1+p.vx0*tr
        p['release_pos_z']=6+p.vz0*tr+.5*p.az*tr**2
        p['plate_x']=1+p.vx0*tp
        p['plate_z']=6+p.vz0*tp+.5*p.az*tp**2
        t=trajectory(p)
        self.assertTrue(np.all(t.position_error_inches<1e-10))
        self.assertTrue(np.all(t.approach_out>0))
        self.assertTrue(np.allclose(50+p.vy0*tp+.5*p.ay*tp**2,PLATE_Y))

    def test_ridge_fit_matches_statsmodels_penalty(self):
        rng=np.random.default_rng(220)
        x=np.column_stack([np.ones(1000),rng.normal(size=(1000,2))]);y=rng.binomial(1,expit(x@np.array([-2.,.3,-.2])))
        fit=RidgeLogit(sparse.csr_matrix(x),y,np.arange(1000)//10,['Intercept','a','b'],lam=10)
        expected=sm.GLM(y,x,family=sm.families.Binomial()).fit_regularized(alpha=np.array([0.,.01,.01]),L1_wt=0)
        self.assertTrue(np.allclose(fit.beta,expected.params,atol=2e-4))
        influence=fit.influence(np.array([0.,1.,0.]))
        self.assertEqual(len(influence),100)
        self.assertTrue(np.isfinite(influence).all())

    def test_paired_prediction_metrics_use_same_observations(self):
        f=pd.DataFrame(dict(game_pk=np.repeat(np.arange(35),4),attempt=np.tile([0,0,0,1],35)))
        baseline=np.full(len(f),.5);better=np.where(f.attempt.eq(1),.7,.1)
        m=paired_metrics(f,baseline,better)
        self.assertGreater(m['logloss_gain'],0)
        self.assertGreater(m['brier_gain'],0)
        self.assertEqual(m['pitches'],len(f))


if __name__=='__main__':unittest.main()
