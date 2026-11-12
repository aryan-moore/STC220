"""Behavioral checks for the new controls and leakage safeguards; synthetic only."""
import unittest
import numpy as np
import pandas as pd
from scipy.special import expit
from trajectory_models import Features, RidgeLogit
from trajectory_audit_models import AuditFeatures, CONVENTIONAL, discrimination
from trajectory_features import abs_geometry, flight_time, trajectory, PLATE_Y


def synthetic(n=500):
    rng=np.random.default_rng(220)
    f=pd.DataFrame(dict(plate_x=rng.uniform(-1.1,1.1,n),z_norm=rng.uniform(0,1,n),
        distance_inches=rng.uniform(-2,2,n),release_speed=rng.uniform(80,99,n),
        approach_out=rng.normal(size=n),sector=rng.choice(['left','right','top','bottom'],n),
        pitch_type=rng.choice(['FF','SL'],n),balls=rng.integers(0,4,n),strikes=rng.integers(0,3,n),
        own_inventory=rng.integers(1,3,n),phase=rng.integers(0,3,n),
        def_inventory=rng.integers(0,3,n),bat_inventory=rng.integers(0,3,n),
        stand=rng.choice(['L','R'],n),p_throws=rng.choice(['L','R'],n),role='Batter',
        score_diff=rng.integers(-5,6,n),outs_when_up=rng.integers(0,3,n),
        runners=rng.integers(0,4,n),season_day=rng.uniform(0,3,n),inning=rng.integers(1,10,n),
        game_pk=np.repeat(np.arange(n//5),5)))
    for field in CONVENTIONAL:f[field]=rng.normal(size=n)
    f.loc[0,'release_extension']=np.nan
    return f


class AuditTests(unittest.TestCase):
    def test_A_and_B_block_are_identical_in_nested_model(self):
        f=synthetic();a=Features(f);b=AuditFeatures(f)
        old=a.transform(f,trajectory=False).toarray()
        baseline=b.transform(f,trajectory=False).toarray()
        c=b.transform(f).toarray()
        self.assertTrue(np.array_equal(old,baseline[:,:old.shape[1]]))
        self.assertTrue(np.array_equal(baseline,c[:,:-1]))
        self.assertTrue(np.isfinite(c).all())

    def test_transform_does_not_look_at_evaluation_labels_or_other_rows(self):
        train=synthetic();test=synthetic(100);b=AuditFeatures(train)
        original=b.transform(test).toarray()
        test['attempt']=np.ones(len(test));test['final_call']='S'
        test['post_bat_score']=999;test['pitcher_days_until_next_game']=-100
        self.assertTrue(np.array_equal(original,b.transform(test).toarray()))
        test.loc[1:,CONVENTIONAL]=1e8
        self.assertTrue(np.array_equal(original[0],b.transform(test).toarray()[0]))

    def test_missing_imputation_and_clipping_are_training_fixed(self):
        train=synthetic();b=AuditFeatures(train);test=train.iloc[:10].copy()
        test['release_extension']=np.nan
        transformed=b.transform(test).toarray()
        self.assertTrue(np.isfinite(transformed).all())
        median=b.specs['release_extension']['median']
        test.loc[0,'release_extension']=1e100
        b.transform(test)
        self.assertEqual(median,b.specs['release_extension']['median'])

    def test_counterfactual_changes_only_direction_column(self):
        f=synthetic();b=AuditFeatures(f)
        low=b.transform(f,override=f.approach_out-.1).toarray()
        high=b.transform(f,override=f.approach_out+.1).toarray()
        self.assertTrue(np.array_equal(low[:,:-1],high[:,:-1]))
        self.assertTrue(np.allclose(high[:,-1]-low[:,-1],.2/b.motion_scale))

    def test_tie_correct_discrimination(self):
        y=[0,1,0,1]
        tied=discrimination(y,[.5]*4)
        self.assertAlmostEqual(tied['roc_auc'],.5)
        self.assertAlmostEqual(tied['average_precision'],.5)
        perfect=discrimination(y,[.1,.9,.2,.8])
        self.assertAlmostEqual(perfect['roc_auc'],1)
        self.assertAlmostEqual(perfect['average_precision'],1)

    def test_linear_vertical_flight_and_negative_x_normal(self):
        f=pd.DataFrame(dict(vx0=[-3.],vy0=[-130.],vz0=[-5.],ax=[0.],ay=[0.],az=[0.],
            release_pos_y=[54.],nx=[-1.],nz=[0.]))
        tr=flight_time(f.vy0,f.ay,f.release_pos_y);tp=flight_time(f.vy0,f.ay,PLATE_Y)
        f['release_pos_x']=f.vx0*tr;f['release_pos_z']=6+f.vz0*tr
        f['plate_x']=f.vx0*tp;f['plate_z']=6+f.vz0*tp
        out=trajectory(f)
        self.assertAlmostEqual(out.position_error_inches.iloc[0],0,places=10)
        self.assertGreater(out.approach_out.iloc[0],0)


if __name__=='__main__':unittest.main()
