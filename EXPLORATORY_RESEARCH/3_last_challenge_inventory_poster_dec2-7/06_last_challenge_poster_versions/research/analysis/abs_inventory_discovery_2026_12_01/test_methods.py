"""Independent dummy-regression and three-way projection cross-checks."""
import unittest
import statsmodels.api as sm
from statsmodels.stats.sandwich_covariance import cov_cluster,cov_cluster_2groups
from common import *
from methods import *
class MethodTests(unittest.TestCase):
    def sample(self):
        r=np.random.default_rng(1901);n=2500
        q=pd.DataFrame(dict(game_pk=r.integers(0,40,n),actor=r.integers(0,35,n),other_actor=r.integers(0,25,n),catcher=r.integers(0,11,n),team=r.integers(0,30,n).astype(str),inning=r.integers(1,10,n),outs_when_up=r.integers(0,3,n),bases=r.integers(0,8,n),score=r.integers(-5,6,n),month=r.integers(4,10,n),stand=r.choice(['L','R'],n),p_throws=r.choice(['L','R'],n),count_stand=r.choice(['0-0:L','1-2:R','3-2:L'],n),starter=r.integers(0,2,n),workload=r.uniform(0,100,n),sz_top=3.5,sz_bot=1.5,pa_pitch=r.integers(1,8,n),own_inventory=r.integers(1,3,n),other_inventory=r.integers(0,3,n)))
        q['y']=q.own_inventory.eq(1)*.2+q.actor/200+q.other_actor/400+r.normal(0,.1,n)
        return q
    def explicit(self,q,groups):
        x,names,c,ne=design(q,'challenge',False,False)
        d=np.column_stack([x]+[pd.get_dummies(q[g]).to_numpy(float) for g in groups])
        return sm.OLS(q.y.to_numpy(),d).fit()
    def test_two_fe_coefficients_and_covariance(self):
        q=self.sample();r,_,diag=fit(q,['y'],'challenge',groups=('actor','other_actor'))
        m=self.explicit(q,['actor','other_actor']);row=r.iloc[0]
        self.assertAlmostEqual(row.estimate,m.params[0],places=8)
        _,vg,va=cov_cluster_2groups(m,q.game_pk,q.actor,use_correction=False)
        vi=cov_cluster(m,pd.factorize(pd.MultiIndex.from_frame(q[['game_pk','actor']]))[0],use_correction=False)
        n=len(q);g=q.game_pk.nunique();a=q.actor.nunique();i=q[['game_pk','actor']].drop_duplicates().shape[0]
        correction=(n-1)/(n-sum(diag['absorption']['fe_levels'])-diag['rank'])
        expected=(vg[0,0]*g/(g-1)+va[0,0]*a/(a-1)-vi[0,0]*i/(i-1))*correction
        self.assertAlmostEqual(row.se_two_way**2,max(expected,0),places=9)
    def test_three_fe_projection(self):
        q=self.sample();r,_,_=fit(q,['y'],'challenge',groups=('actor','other_actor','catcher'))
        x,_,_,_=design(q,'challenge',False,False)
        d=np.column_stack([x]+[pd.get_dummies(q[g]).to_numpy(float) for g in ['actor','other_actor','catcher']])
        # Explicit aliases must be discarded, not inverted at machine precision.
        beta=np.linalg.lstsq(d,q.y.to_numpy(),rcond=1e-10)[0]
        self.assertAlmostEqual(r.iloc[0].estimate,beta[0],places=8)
    def test_missing_zone_height_allowed_for_pa_start(self):
        q=self.sample();q.loc[:5,'sz_top']=np.nan
        x,_,_,_=design(q,'challenge',False,True)
        self.assertTrue(np.isfinite(x).all())
if __name__=='__main__':unittest.main()
