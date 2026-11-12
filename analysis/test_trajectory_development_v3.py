"""Synthetic leakage, grouping, nesting and selection checks for v3."""
import unittest
import numpy as np
import pandas as pd
from scipy import sparse
from test_trajectory_audit_v2 import synthetic
from trajectory_models import RidgeLogit
from trajectory_development_models import (DevelopmentFeatures,PolynomialDirection,NuisanceBundle,
    fit_logit,group_fold,support)
from develop_trajectory_v3 import choose,observed_pairs


def frame():
    f=synthetic(500)
    rng=np.random.default_rng(992)
    f['plate_z']=rng.uniform(1.7,3.4,len(f));f['sz_bot']=1.6;f['sz_top']=3.5
    f['support_cell']='left|0|1|L|R';f['attempt']=rng.binomial(1,.12,len(f))
    f['at_bat_number']=np.arange(len(f))+1;f['pitch_number']=1
    return f


class DevelopmentTests(unittest.TestCase):
    def test_groups_are_stable_even_after_bootstrap_duplication(self):
        f=frame();dup=pd.concat([f,f.iloc[:80]],ignore_index=True)
        dup['fold']=dup.game_pk.map(lambda g:group_fold(g,'test',3))
        self.assertTrue(dup.groupby('game_pk').fold.nunique().eq(1).all())
        for fold in range(3):
            self.assertTrue(set(dup.loc[dup.fold.ne(fold),'game_pk']).isdisjoint(set(dup.loc[dup.fold.eq(fold),'game_pk'])))

    def test_support_ignores_validation_counts_and_labels(self):
        f=frame();tr,_,cells=support(f,f.iloc[:3])
        changed=pd.concat([f,f,f],ignore_index=True);changed.attempt=1
        _,_,other=support(f,changed)
        self.assertEqual(cells,other)
        self.assertEqual(len(tr),len(f))

    def test_mean_likelihood_penalty_matches_existing_sum_framework(self):
        f=frame();x=np.column_stack([np.ones(len(f)),f.plate_x,f.z_norm]);y=f.attempt
        new=fit_logit(x,y,.01,3)
        old=RidgeLogit(sparse.csr_matrix(x),y,f.game_pk,['Intercept','x','z'],lam=.01*len(f))
        self.assertTrue(np.allclose(new.beta,old.beta,atol=2e-5))

    def test_baseline_block_and_penalties_identical_when_adding_direction(self):
        f=frame();builder=DevelopmentFeatures(f,'sector')
        self.assertTrue(np.array_equal(builder.x_train,builder.c_train[:,:-1]))
        x=builder.baseline(f);c=builder.augmented(f)
        self.assertTrue(np.array_equal(x,c[:,:-1]))
        b=fit_logit(builder.x_train,f.attempt,.01,builder.extra_start,10)
        a=fit_logit(builder.c_train,f.attempt,.01,builder.extra_start,10)
        self.assertTrue(np.array_equal(b.penalty,a.penalty[:-1]))
        self.assertAlmostEqual(a.penalty[-1],.1)

    def test_conventional_surrogate_does_not_consume_validation_direction_or_kinematics(self):
        f=frame();g=PolynomialDirection(f);a=g.predict(f)
        changed=f.copy();changed['approach_out']=1e12;changed['vx0']=1e20;changed['attempt']=1
        self.assertTrue(np.array_equal(a,g.predict(changed)))
        bundle=NuisanceBundle(f)
        for split in bundle.fold_audit:self.assertTrue(set(split['fit_games']).isdisjoint(split['held_games']))

    def test_transform_is_invariant_to_outcomes_and_other_evaluation_rows(self):
        f=frame();builder=DevelopmentFeatures(f,'spline');a=builder.augmented(f)
        changed=f.copy();changed['attempt']=1;changed['final_call']='B';changed['post_bat_score']=500
        self.assertTrue(np.array_equal(a,builder.augmented(changed)))
        changed.loc[1:,'pfx_x']=1000
        self.assertTrue(np.array_equal(a[0],builder.augmented(changed)[0]))

    def test_tie_break_prefers_predeclared_simpler_family_and_stronger_penalty(self):
        rows=[]
        for family,alpha,mult,loss in [('linear',.01,1,.300004),('linear',.1,10,.300009),('spline',.01,1,.3)]:
            rows.append(dict(kind='B',family=family,alpha=alpha,multiplier=mult,loss_sum=loss*100,n=100,train_loss_sum=20,train_n=100))
        selection,_=choose(pd.DataFrame(rows),'B')
        self.assertEqual(selection['family'],'linear');self.assertEqual(selection['alpha'],.1)

    def test_observed_matching_honors_calipers_without_reading_outcomes(self):
        train=frame();pred=pd.concat([train.iloc[[0]],train.iloc[[0]]],ignore_index=True)
        pred['game_pk']=[10001,10002];pred['g_residual']=[.1,-.1];pred['training_residual_median']=0
        pred['B_selected']=[.1,.2];pred['tangent']=.2
        one=observed_pairs(train,pred,0,0)
        self.assertEqual(len(one),1)
        changed=pred.copy();changed['attempt']=1-changed.attempt
        two=observed_pairs(train,changed,0,0)
        self.assertEqual(one[0]['high_game'],two[0]['high_game'])
        changed.loc[1,'pfx_x']+=100
        self.assertEqual(observed_pairs(train,changed,0,0),[])


if __name__=='__main__':unittest.main()
