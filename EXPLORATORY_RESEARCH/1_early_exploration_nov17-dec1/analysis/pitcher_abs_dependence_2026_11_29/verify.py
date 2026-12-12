"""Independent saved-result checks, including actual challenge-event linkage."""
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/pitcher_abs_dependence_2026_11_29'
sys.path.insert(0,str(Path(__file__).parent))
from prepare import sha,write,snapshot,allowed,KEY
import numpy as np
import pandas as pd

def main():
    before=json.loads((OUT/'preservation_before.json').read_text());assert snapshot()==before
    p=pd.read_pickle(OUT/'authorized_2026_takes.pkl.gz');split,yes,no=allowed(p)
    a=pd.read_pickle(ROOT/'results/abs_swing_insurance_2026_11_28/authorized_challenges.pkl.gz');allowed(a)
    assert not a.duplicated(KEY).any() and not p.duplicated(KEY).any()
    raw=a[a.original_call.eq('S')&a.final_call.eq('B')&a.is_overturned.eq(1)&a.challenging_player_type.eq('batter')]
    j=raw.merge(p[KEY+['loss','pitcher','batter']],on=KEY,suffixes=('_a','_p'),validate='one_to_one')
    assert len(j)==int(p.loss.sum()) and j.loss.eq(1).all()
    assert j.pitcher_a.eq(j.pitcher_p).all() and j.batter_a.eq(j.batter_p).all()
    train=pd.read_csv(OUT/'training_pitcher_games.csv');test=pd.read_csv(OUT/'exploration_pitcher_games.csv')
    allowed(train);allowed(test)
    assert set(train.game_pk)<=set(split.loc[split.split.eq('training'),'game_pk'])
    assert set(test.game_pk)<=set(split.loc[split.split.eq('exploration'),'game_pk'])
    assert not set(train.game_pk)&set(test.game_pk)
    pred=pd.read_csv(OUT/'exploration_predictions.csv');perf=pd.read_csv(OUT/'exploration_performance.csv')
    for r in perf.itertuples():
        pr=pred['p_'+r.model];y=pred.y;n=pred.n
        ll=float((-y*np.log(pr)-(n-y)*np.log1p(-pr)).sum()/n.sum())
        bs=float((y*(1-pr)**2+(n-y)*pr**2).sum()/n.sum())
        assert np.isclose(ll,r.logloss,atol=1e-14) and np.isclose(bs,r.brier,atol=1e-14)
        assert int(y.sum())==r.events and int(n.sum())==r.takes
        base=pred['p_Simple combined'];gain=float(((-y*np.log(base)-(n-y)*np.log1p(-base)).sum()-ll*n.sum())/n.sum())
        assert np.isclose(gain,r.logloss_gain,atol=1e-14)
        pg=pred[['pitcher','n','y']].copy();pg['e']=pred.n*pr
        pg=pg.groupby('pitcher')[['n','y','e']].sum()
        rmse=np.sqrt(np.average((1000*(pg.y-pg.e)/pg.n)**2,weights=pg.n))
        assert np.isclose(rmse,r.pitcher_rmse_per1000,atol=1e-11)
    # Recompute primary paired percentile intervals without importing modeling code.
    p0=pred['p_Simple combined'];p1=pred['p_Simple + adjusted'];y=pred.y;n=pred.n
    ll0=-y*np.log(p0)-(n-y)*np.log1p(-p0)
    ll1=-y*np.log(p1)-(n-y)*np.log1p(-p1)
    interval_checks={}
    for cluster in ['pitcher','game_pk']:
        z=pd.DataFrame({cluster:pred[cluster],'gain':ll0-ll1,'base':ll0}).groupby(cluster)[['gain','base']].sum()
        rng=np.random.default_rng(2201129);draw=rng.integers(0,len(z),(2000,len(z)))
        gain_pct=100*z.gain.to_numpy()[draw].sum(axis=1)/z.base.to_numpy()[draw].sum(axis=1)
        lo,hi=np.quantile(gain_pct,[.025,.975]);row=perf.set_index('model').loc['Simple + adjusted']
        label='game' if cluster=='game_pk' else 'pitcher'
        assert np.isclose(lo,row['relative_'+label+'_lo'],atol=1e-10)
        assert np.isclose(hi,row['relative_'+label+'_hi'],atol=1e-10)
        interval_checks[cluster]=[float(lo),float(hi)]
    h=pd.read_csv(OUT/'historical_profile_2024_2025.csv')
    assert set(test.pitcher)<=set(h.loc[h.n.ge(200),'pitcher'])
    assert h.reliability.between(0,1).all()
    priors=json.loads((OUT/'shrinkage_priors.json').read_text());prior=[v for v in priors if v['label']=='2024_2025'][0]
    check=prior['mu']+h.reliability*(h.unshrunk-prior['mu'])
    assert np.allclose(check,h.adjusted,atol=1e-14)
    d=json.loads((OUT/'decision.json').read_text());assert d['frozen_models_sha256']==sha(OUT/'frozen_2026_models.json')
    manifest=json.loads((OUT/'source_manifest.json').read_text());st=(ROOT/'Data/MLB.sqlite').stat()
    assert st.st_size==manifest['database_size'] and st.st_mtime_ns==manifest['database_mtime_ns']
    # Descriptive event attrition: untracked/ambiguous/position/pitchout/extras rows
    # are excluded by the inherited cache. Do not infer absent events are errors.
    write('verification.json',dict(passed=True,earlier_files_unchanged=len(before),
        source_unchanged=True,reserved_records_accessed=False,reserved_ids_excluded=len(no),
        authorized_raw_batter_strike_to_ball_events=len(raw),events_in_eligible_takes=len(j),events_outside_eligible_cache=len(raw)-len(j),
        training_games=train.game_pk.nunique(),exploration_games=test.game_pk.nunique(),game_overlap=0,
        independent_losses_recomputed=True,challenge_players_matched=True,shrinkage_recomputed=True,
        pitcher_rate_rmse_recomputed=True,primary_cluster_intervals_independently_recomputed=interval_checks,
        frozen_model_fingerprint_matches=True))
    print((OUT/'verification.json').read_text())

if __name__=='__main__':main()
