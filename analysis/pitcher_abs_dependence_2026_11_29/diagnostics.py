"""Measurement/calibration/support audits; does not revise any fitted model."""
from pathlib import Path
import sys,json,sqlite3
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/pitcher_abs_dependence_2026_11_29'
sys.path.insert(0,str(Path(__file__).parent))
from prepare import allowed,audit,write,snapshot,sha

def main():
    before=json.loads((OUT/'preservation_before.json').read_text());assert snapshot()==before
    split,ids,no=allowed(pd.DataFrame({'game_pk':[]}));ids=sorted(ids)
    cols=['game_pk','batter','pitcher','fielder_2','umpire','plate_x','plate_z','sz_top','sz_bot']
    sql='SELECT '+','.join(cols)+" FROM pitches WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+") AND description IN ('ball','blocked_ball','called_strike')"
    with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON');raw=pd.read_sql_query(sql,c,params=ids)
    allowed(raw)
    audits=[audit(pd.read_pickle(OUT/f'history_{y}.pkl.gz'),y) for y in [2024,2025]]+[audit(raw,2026)]
    pd.DataFrame(audits).to_csv(OUT/'raw_called_pitch_schema_audit.csv',index=False)
    write('schema_audit_query.json',dict(sql=sql,permitted_ids=ids,returned_rows=len(raw),reserved_records_accessed=False))
    f=pd.read_pickle(OUT/'historical_scored_takes.pkl.gz')
    cal=[]
    for y in [2024,2025]:
        q=f[f.year.eq(y)];o=q[q.outside]
        cal.append(dict(year=y,takes=len(q),outside_takes=len(o),observed_exterior_strikes=int(o.called.sum()),
            predicted_exterior_strikes=float(o.p_expected.sum()),observed_exterior_rate=float(o.called.mean()),
            expected_exterior_rate=float(o.p_expected.mean()),residual_per100_all_takes=float(100*(o.called-o.p_expected).sum()/len(q))))
    pd.DataFrame(cal).to_csv(OUT/'historical_exterior_calibration.csv',index=False)
    p=pd.read_pickle(OUT/'authorized_2026_takes.pkl.gz');allowed(p)
    h=pd.read_csv(OUT/'historical_profile_2024_2025.csv');kept=h[h.n.ge(200)]
    p=p[p.split.eq('exploration')&p.pitcher.isin(kept.pitcher)]
    oldpairs=set(zip(f.pitcher,f.fielder_2))
    p['seen_pair']=[(a,b) in oldpairs for a,b in zip(p.pitcher,p.fielder_2)]
    exposure=[]
    for col in ['pitch_type','count']:
        old=f.groupby(['pitcher',col]).size().unstack(fill_value=0)
        if col=='count':p['count']=p.balls.astype(str)+'-'+p.strikes.astype(str)
        new=p.groupby(['pitcher',col]).size().unstack(fill_value=0)
        old,new=old.align(new,axis=1,join='outer',fill_value=0)
        old=old.div(old.sum(axis=1),axis=0);new=new.div(new.sum(axis=1),axis=0)
        tv=.5*(new-old.reindex(new.index)).abs().sum(axis=1)
        exposure.append(dict(composition=col,median_total_variation=float(tv.median()),p90_total_variation=float(tv.quantile(.9))))
    pd.DataFrame(exposure).to_csv(OUT/'opportunity_composition_shift.csv',index=False)
    counts=f.groupby(['pitcher','fielder_2']).size().rename('n').reset_index()
    ncatch=counts.groupby('pitcher').size();largest=counts.groupby('pitcher').n.max()/counts.groupby('pitcher').n.sum()
    write('diagnostic_summary.json',dict(historical_takes=len(f),historical_pitchers=f.pitcher.nunique(),
        historical_pitchers_ge200=len(kept),median_historical_catchers=float(ncatch.reindex(kept.pitcher).median()),
        median_primary_catcher_share=float(largest.reindex(kept.pitcher).median()),
        new_catcher_pair_share=float(1-p.seen_pair.mean()),matched_take_share=float(len(p)/len(pd.read_pickle(OUT/'authorized_2026_takes.pkl.gz').query("split=='exploration'"))),
        unmatched_2026_pitchers_include_rookies_or_insufficient_history=True,
        tracking='Hawk-Eye family across eras; no serial-number, park calibration, technical-failure flag or historical registered ABS height available. No geometric transport or common-zone counterfactual attempted.',
        exterior_nuisance_calibration_imperfect=True,model_revised_after_evaluation=False))
    assert snapshot()==before
    print(pd.DataFrame(cal).to_string(index=False));print(pd.DataFrame(exposure).to_string(index=False))

if __name__=='__main__':main()
