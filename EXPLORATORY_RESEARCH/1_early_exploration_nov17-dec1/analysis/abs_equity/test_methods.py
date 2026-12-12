import unittest
import numpy as np
import pandas as pd
from common import allowed,ROOT,classify
from methods import component_cov,ratio,logistic_standardization,Design

class EquityTests(unittest.TestCase):
    def test_reserved_id_rejected(self):
        split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
        bad=split.loc[split.split.eq('reserved_confirmation'),'game_pk'].iloc[0]
        with self.assertRaises(AssertionError):allowed(pd.DataFrame({'game_pk':[bad]}))
        with self.assertRaises(AssertionError):allowed(pd.DataFrame({'game_pk':[-1]}))
    def test_relative_sides_and_rounded_corner(self):
        f=pd.DataFrame(dict(plate_x=[-.9,-.9,.9,.9,.8],plate_z=[2.5,2.5,2.5,2.5,3.6],sz_bot=1.5,sz_top=3.5,stand=['R','L','R','L','R'],human_call='S',challenging_player_type=None,is_overturned=np.nan,bat_inventory=1,bases=0,outs_when_up=0,balls=0,strikes=0))
        q=classify(f,buffer=0)
        self.assertEqual(q.boundary.tolist(),['Inside','Outside','Outside','Inside','Corner'])
        self.assertAlmostEqual(q.distance.iloc[-1],12*np.hypot(.8-17/24,.1)-1.45)
    def test_buffer_is_unresolved_not_correct(self):
        f=pd.DataFrame(dict(plate_x=[(8.5+1.45+.5)/12,(8.5+1.45+.6)/12],plate_z=2.5,sz_bot=1.5,sz_top=3.5,stand='R',human_call='S',challenging_player_type=None,is_overturned=np.nan,bat_inventory=0,bases=0,outs_when_up=0,balls=0,strikes=0))
        q=classify(f,buffer=.5000001)
        self.assertEqual(q.certain.tolist(),[False,True]);self.assertEqual(q.adverse.tolist(),[0,1]);self.assertTrue(q.available.eq(0).all())
    def test_multiway_intersection_not_independent_pitches(self):
        q=pd.DataFrame(dict(game_pk=[1,1,1,2,2,2],batter=[1,1,2,1,2,2]))
        score=np.array([1.,-2.,4.,-1.,3.,-5.]);cov,vg,vb=component_cov(score,q)
        def expected(keys):
            s=q.assign(score=score).groupby(keys).score.sum();return (s@s)*len(s)/(len(s)-1)
        self.assertAlmostEqual(cov[0,0],expected(['game_pk'])+expected(['batter'])-expected(['game_pk','batter']))
    def test_ratio_all_errors_differs_from_inventory_errors(self):
        q=pd.DataFrame(dict(game_pk=[1,2,3,4],batter=[1,2,1,2]))
        numerator=np.array([1,0,0,0]);all_den=np.ones(4);available_den=np.array([1,1,0,0])
        a,_=ratio(q,numerator,all_den);b,_=ratio(q,numerator,available_den)
        self.assertEqual(a['estimate'],.25);self.assertEqual(b['estimate'],.5)

if __name__=='__main__':unittest.main()
