"""Numerical approximation checks; no additional hypothesis or model selection."""
from common import *

def main():
    future=module('verify_future','ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/scripts/03_future.py')
    q=pd.read_pickle(D/'calibrated_probabilities.pkl.gz')
    auth(q)
    tr=q[q.split.eq('training')&q.complete_proxy]
    half=pd.read_csv(D/'half_innings.csv')
    a,_=future.build(tr,half,'p_iso0',steps=32)
    b,_=future.build(tr,half,'p_iso0',steps=64)
    original=future.marks
    def uncompressed(q,pcol,benefit='B_run',weights=None):
        if not len(q):return np.array([0.]),np.array([1.]),np.array([1.])
        p=q[pcol].to_numpy();w=np.ones(len(q)) if weights is None else np.asarray(weights)
        return p*q[benefit].to_numpy(),1-p,w/w.sum()
    future.marks=uncompressed
    c,_=future.build(tr,half,'p_iso0',steps=32)
    future.marks=original
    keys=['stage','home','band','outs']
    out=a[keys+['C1','C2']].copy()
    for name,frame in [('steps64',b),('uncompressed',c)]:
        assert frame[keys].equals(a[keys])
        for col in ['C1','C2']:
            out[name+'_'+col]=frame[col]
            out[name+'_minus_primary_'+col]=frame[col]-a[col]
    save('future_mark_compression_check',out)
    d=pd.read_csv(R/'calibrated_decision_summary.csv')
    assert (d.positive_challenged+d.positive_unchallenged==d.positive).all()
    assert (d.positive_challenged+d.nonpositive_challenged==d.requests).all()
    assert (d.positive_challenged+d.positive_unchallenged+d.nonpositive_challenged+d.nonpositive_unchallenged==d.n).all()
    decisions=pd.read_csv(R/'calibrated_primary_decisions.csv.gz')
    auth(decisions)
    assert len(decisions)==188169 and decisions.game_pk.nunique()==1338
    assert not decisions.duplicated(KEY).any()
    ev=decisions.p*decisions.B_run-(1-decisions.p)*decisions.C
    assert np.allclose(ev,decisions.EV,atol=1e-12)
    expected=decisions.C/(decisions.B_run+decisions.C).replace(0,np.nan)
    assert np.allclose(expected,decisions.threshold,equal_nan=True)
    result=dict(passed=True,primary_calls=len(decisions),evaluation_games=decisions.game_pk.nunique(),protected_games_excluded=483,duplicate_primary_keys=0,four_decision_categories_sum_correctly=True,ev_and_threshold_identities=True,calibrated_max_C_difference_steps32_vs64=float(abs(b[['C1','C2']]-a[['C1','C2']]).to_numpy().max()),calibrated_max_C_difference_compressed_vs_all_marks=float(abs(c[['C1','C2']]-a[['C1','C2']]).to_numpy().max()),units='run-equivalents',scope='Numerical checks only; not identification or uncertainty coverage.')
    dump('final_numerical_verification',result)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
