"""Synthetic checks of scientific calculations and protected-game guards."""
import unittest
import numpy as np
import pandas as pd
from methods import demean,fit_fe,cluster_cov,match_events,event_contrasts,OUTCOMES,build_events
from prepare import whitelist,metrics
class MethodsTests(unittest.TestCase):
    def test_protected_guard(self):
        from prepare import ROOT
        s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
        bad=int(s.loc[s.split.eq('reserved_confirmation'),'game_pk'].iloc[0])
        with self.assertRaises(ValueError):whitelist(pd.DataFrame({'game_pk':[bad]}))
    def test_rounded_geometry(self):
        r=1.45
        f=pd.DataFrame(dict(plate_x=[(8.5+r)/12,(8.5+3)/12,0],plate_z=[2.5,2.5,2.5],sz_bot=[1.5]*3,sz_top=[3.5]*3))
        q=metrics(f);np.testing.assert_allclose(q.distance,[0,1.55,-9.95],atol=1e-12)
        self.assertEqual(q.outside2.tolist(),[0,1,0])
    def test_demean_and_explicit_FE(self):
        rng=np.random.default_rng(220);n=400;g=np.repeat(np.arange(20),20);z=rng.normal(size=(n,2));u=rng.normal(size=n)
        y=2*z[:,0]-.3*z[:,1]+g/10+u
        class D:
            def transform(self,q):return z,['zero_vs_one','two_vs_one']
        q=pd.DataFrame(dict(y=y,pitcher_game=g,pitcher=g%7,game_pk=g))
        r=fit_fe(q,D(),'pitcher_game',['y'])
        explicit=np.column_stack([z,pd.get_dummies(g,dtype=float).to_numpy()]);b=np.linalg.lstsq(explicit,y,rcond=None)[0]
        np.testing.assert_allclose(r.estimate,b[:2],atol=1e-10)
        v=demean(z,g);np.testing.assert_allclose(pd.DataFrame(v).groupby(g).mean(),0,atol=1e-12)
    def test_cluster_intersection(self):
        q=pd.DataFrame(dict(game_pk=[1,1,2,2],pitcher=[10,20,10,20]));v=np.array([[1.,0],[0,2],[-1,0],[0,-2]])
        both,game,person=cluster_cov(v,q)
        c=np.array([[1,2],[-1,-2]]);np.testing.assert_allclose(game,c.T@c*2)
        np.testing.assert_allclose(both,game+person-v.T@v*4/3)
    def test_control_reuse_preserved(self):
        e=pd.DataFrame(dict(event_id=['t1','t2','c1','c2'],event_type=['exhaustion','exhaustion','first_loss','first_loss'],game_pk=[1,2,3,4],pitcher=[11,12,13,14],phase=[1]*4,inning=[4]*4,balls=[0]*4,strikes=[1]*4,score_bin=[0]*4,starter=[1]*4,k=[5]*4))
        for o in OUTCOMES:e['pre_'+o]=0.;e['post_'+o]=[.3,.4,.1,.2]
        pairs=match_events(e,'first_loss');self.assertEqual(pairs.control.nunique(),1)
        r=event_contrasts(e,pairs,'first_loss');np.testing.assert_allclose(r.estimate,.25)
        self.assertEqual(r.unique_controls.iloc[0],1)
        self.assertTrue(np.isnan(r.ci_low.iloc[0]))
    def test_event_anchor_excluded_and_substitution_rejected(self):
        n=11;p=pd.DataFrame(dict(game_pk=[1]*n,order=np.arange(n),inning=[4]*n,delivered=[True]*n,half=['4Top']*n,pitcher=[10]*n,is_overturned=[np.nan]*n,challenging_player_type=[None]*n,bat_inventory=[1]*6+[0]*5,eligible=[True]*n,phase=[1]*n,balls=[0]*n,strikes=[1]*n,score_bin=[0]*n,starter=[1]*n,stand=['R']*n,pitcher_game=[1]*n,at_bat_number=[1]*n,pitch_number=np.arange(n)))
        p.loc[5,['is_overturned','challenging_player_type']]=[0,'batter']
        for o in OUTCOMES:p[o]=0.;p.loc[5,o]=100
        e,flow=build_events(p,p,5);self.assertEqual(len(e),1);self.assertEqual(e.post_outside2.iloc[0],0);self.assertEqual(e.pre_outside2.iloc[0],0)
        p.loc[7,'pitcher']=11;e,flow=build_events(p,p,5);self.assertTrue(e.empty);self.assertEqual(flow.reason.iloc[0],'pitcher_change')
if __name__=='__main__':unittest.main()
