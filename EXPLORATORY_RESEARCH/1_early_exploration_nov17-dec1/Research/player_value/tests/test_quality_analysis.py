"""Behavioral checks for sample size, scoring, prices, identity and stress tests."""
from pathlib import Path
import sys
import unittest
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import quality_analysis as q


class QualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster, cls.hitters, cls.pitchers = q.load_analysis()

    def test_small_sample_hitter_is_not_elite(self):
        frame = pd.DataFrame({
            'Player Name':['Tiny','Established','Weak'], 'Position':['OF']*3,
            'At Bats':[6,200,150], 'OPS':[1.5,1.1,.5], 'OBP':[.6,.45,.2],
            'SLG':[.9,.65,.3], 'K%':[.05,.1,.3], 'Home Runs':[1,20,1],
            'RBIs':[2,60,10], 'NIL Cost':[0,100000,20000]})
        scored = q.score_hitters(frame).set_index('Player Name')
        self.assertFalse(scored.loc['Tiny','Qualified'])
        self.assertGreater(scored.loc['Established','Hitter Score'], scored.loc['Tiny','Hitter Score'])

    def test_workload_pitcher_beats_short_outlier(self):
        frame = pd.DataFrame({'IP Decimal':[8,80,40], 'ERA':[1,3.5,8], 'WHIP':[.8,1.1,2],
            'Strikeouts':[8,90,20], 'Walks':[0,20,30], 'K%':[.3,.3,.1],
            'Role':['Reliever','Starter','Starter'], 'NIL Cost':[0,100000,10000]})
        scored = q.score_pitchers(frame)
        self.assertFalse(scored.loc[0,'Qualified'])
        self.assertGreater(scored.loc[1,'Pitcher Score'], scored.loc[0,'Pitcher Score'])
        self.assertTrue(np.isfinite(scored['Adjusted K/BB']).all())

    def test_improving_pitcher_metrics_never_hurts(self):
        baseline = self.pitchers.copy().reset_index(drop=True)
        target = baseline[baseline.Qualified].index[len(baseline[baseline.Qualified]) // 2]
        before = q.score_pitchers(baseline).loc[target,'Pitcher Score']
        for metric, multiplier in [('ERA',.5),('WHIP',.5),('Strikeouts',2)]:
            with self.subTest(metric=metric):
                improved = baseline.copy()
                improved.loc[target,metric] *= multiplier
                after = q.score_pitchers(improved).loc[target,'Pitcher Score']
                self.assertGreaterEqual(after, before)

    def test_improving_ops_never_hurts(self):
        frame = self.hitters.copy().reset_index(drop=True)
        target = frame[frame.Qualified].index[20]
        before = q.score_hitters(frame).loc[target,'Hitter Score']
        frame.loc[target,'OPS'] += .3
        self.assertGreaterEqual(q.score_hitters(frame).loc[target,'Hitter Score'], before)

    def test_prices_do_not_affect_quality(self):
        for frame, score, function in [(self.hitters,'Hitter Score',q.score_hitters),
                                        (self.pitchers,'Pitcher Score',q.score_pitchers)]:
            changed = frame.copy()
            changed['NIL Cost'] = 0
            pd.testing.assert_series_equal(function(changed)[score], function(frame)[score])
        values = q.draft_value(pd.Series([5,80,80,80,80]), pd.Series([0,100000,0,None,-1]))
        self.assertGreater(values.iloc[1],values.iloc[0])
        self.assertTrue(np.isfinite(values.iloc[:3]).all())
        self.assertTrue(values.iloc[3:].isna().all())

    def test_real_qualification_and_baseball_innings(self):
        self.assertTrue(self.hitters.loc[self.hitters.Qualified,'At Bats'].ge(100).all())
        self.assertTrue(self.pitchers.loc[self.pitchers.Qualified,'IP Decimal'].ge(30).all())
        alex = self.pitchers.set_index('Player Name').loc['Alex Petrovic']
        self.assertAlmostEqual(alex['IP Decimal'],92+2/3)
        for frame, score in [(self.hitters,'Hitter Score'),(self.pitchers,'Pitcher Score')]:
            self.assertTrue(np.isfinite(frame[score]).all())
            self.assertTrue(frame.sort_values(score,ascending=False).head(20).Qualified.all())

    def test_roster_integrity_and_simulation_reproducibility(self):
        players = q.team_players(self.roster,self.hitters,self.pitchers)
        self.assertTrue(players.groupby('Team').size().eq(36).all())
        self.assertEqual(players['Name Key'].nunique(),576)
        self.assertTrue(players.loc[~players['Stats Available'],'Player Quality Score'].eq(0).all())
        first, _ = q.roster_analysis(players,simulations=30)
        second, _ = q.roster_analysis(players,simulations=30)
        pd.testing.assert_frame_equal(first,second)
        self.assertTrue(first['Remaining Players'].eq(18).all())
        self.assertTrue((first['Quality After Top 5 Loss'] >= first['Quality After Top 10 Loss']).all())
        self.assertTrue((first['Quality After 8 Cuts'] >= first['Simulated Retained Quality']).all())
        self.assertTrue((first['Simulated Retained Quality'] >= first['Worst Core After 8 Cuts + Top 10 Loss']-1e-8).all())


if __name__ == '__main__':
    unittest.main()
