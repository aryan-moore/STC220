"""Independent explicit-dummy validation of absorption and clustered inference."""
import unittest
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_cluster_2groups,cov_cluster
from methods import absorb,fit,make_design

class MethodsTests(unittest.TestCase):
    def test_disconnected_unbalanced_absorption(self):
        rng=np.random.default_rng(22)
        g=np.r_[rng.integers(0,25,500),[30,30,31,32,32]]
        h=np.r_[rng.integers(0,8,500),[10,11,11,12,12]]
        y=rng.normal(size=(len(g),4))+g[:,None]*20+h[:,None]*5
        d=np.column_stack([pd.get_dummies(g).to_numpy(float),pd.get_dummies(h).to_numpy(float)])
        expected=y-d@np.linalg.lstsq(d,y,rcond=1e-12)[0]
        got,diag=absorb(y,[g,h])
        np.testing.assert_allclose(got,expected,atol=1e-9)
        self.assertLess(diag['error'],1e-8)
    def test_coefficients_and_two_way_scores(self):
        rng=np.random.default_rng(2233);n=2500
        q=pd.DataFrame(dict(game_pk=rng.integers(0,25,n),pitcher=rng.integers(0,8,n),batter=rng.integers(0,15,n),bat_inventory=rng.integers(0,3,n),def_inventory=rng.integers(0,3,n),count_stand=rng.choice(['0-0:R','1-2:L','2-2:R'],n),inning=rng.integers(1,4,n),outs_when_up=0,bases=0,score=0,month=6,batting_team='A',stand='R',starter=0,workload=rng.uniform(0,90,n),pa_pitch=rng.integers(1,6,n),sz_top=3.5,sz_bot=1.5))
        q['pitcher_game']=q.game_pk*10+q.pitcher
        q['speed']=2*q.bat_inventory.eq(0)+q.def_inventory.eq(2)+q.pitcher_game/100+q.batter/10+rng.normal(size=n)
        r,_,diag,_=fit(q,['speed'],['pitcher_game','batter'],label='test')
        x,names=make_design(q)
        d=np.column_stack([x,pd.get_dummies(q.pitcher_game).to_numpy(float),pd.get_dummies(q.batter).to_numpy(float)])
        model=sm.OLS(q.speed.to_numpy(),d).fit()
        j=names.index('bat_0_vs_1');row=r[r.contrast.eq('bat_0_vs_1')].iloc[0]
        self.assertAlmostEqual(row.estimate,model.params[j],places=7)
        v,vg,vp=cov_cluster_2groups(model,q.game_pk,q.pitcher,use_correction=False)
        # Reproduce our conservative CR1 using the independent explicit fit's raw scores.
        ng=q.game_pk.nunique();npit=q.pitcher.nunique();ni=q.pitcher_game.nunique()
        vi=cov_cluster(model,q.pitcher_game,use_correction=False)
        correction=(n-1)/(n-diag['df_fe']-diag['rank'])
        expected=(vg[j,j]*ng/(ng-1)+vp[j,j]*npit/(npit-1)-vi[j,j]*ni/(ni-1))*correction
        self.assertAlmostEqual(row.se_two_way**2,expected,places=8)
    def test_constant_outcome_has_no_inventory_association(self):
        rng=np.random.default_rng(8);g=rng.integers(0,20,1000);h=rng.integers(0,10,1000)
        y=np.ones((len(g),1))*3
        z,_=absorb(y,[g,h]);np.testing.assert_allclose(z,0,atol=1e-12)
if __name__=='__main__':unittest.main()
