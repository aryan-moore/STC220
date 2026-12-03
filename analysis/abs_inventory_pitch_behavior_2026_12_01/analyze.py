"""All declared pooled models; retain every outcome/specification."""
import gc,pickle
from common import *
from methods import *

def describe(q):
    rows=[]
    for exposure in ['bat_inventory','def_inventory']:
        for state,s in q.groupby(exposure):
            r=dict(exposure=exposure,inventory=state,pitches=len(s),games=s.game_pk.nunique(),pitchers=s.pitcher.nunique(),mean_inning=s.inning.mean(),starter_share=s.starter.mean(),mean_workload=s.workload.mean(),position_proxy=s.possible_position_pitching.mean())
            r.update(s[ALL].mean().to_dict());rows.append(r)
    return pd.DataFrame(rows)
def overlap(q):
    rows=[]
    for exposure in ['bat_inventory','def_inventory']:
        for group in ['game_pk','pitcher','pitcher_game','game_half']:
            c=q.groupby([group,exposure]).size().unstack(fill_value=0).reindex(columns=[0.,1.,2.],fill_value=0)
            for a,b in [(0,1),(1,2),(0,2)]:
                both=c[a].gt(0)&c[b].gt(0)
                rows.append(dict(exposure=exposure,group=group,contrast=f'{a}vs{b}',groups_both=int(both.sum()),groups_ge3_each=int((c[[a,b]].min(axis=1)>=3).sum()),groups_ge5_each=int((c[[a,b]].min(axis=1)>=5).sum()),pitches_a_shared=int(c.loc[both,a].sum()),pitches_b_shared=int(c.loc[both,b].sum())))
    return pd.DataFrame(rows)
def main():
    preserve();f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');auth(f)
    q=f[f.split.eq('exploration')].copy()
    dump('outcome_availability_gate',dict(arm_angle_missing_fraction=float(q.arm_angle.isna().mean()),arm_angle_excluded_from_models=True,reason='Arm angle is missing on approximately 95% of pitches. Requiring complete arm angle for every other outcome would discard most pitches. Gate is based solely on field availability before inspecting its effects; no arm-angle effect is estimated.',main_outcomes=ALL))
    q['pitcher_half']=q.pitcher_game.astype(str)+':'+q.half
    save('descriptive',describe(q));save('identity_overlap',overlap(q))
    models=[('Pitcher FE',['pitcher','batter'],False,q,ALL),('Main',['pitcher_game','batter'],False,q,ALL),('Within type',['pitcher_game','batter'],True,q,LOCATION+PHYSICAL),('Local half',['pitcher_half','batter'],False,q,ALL),('Exclude reviews',['pitcher_game','batter'],False,q[~q.review_or_next3],ALL),('Exclude slow appearances',['pitcher_game','batter'],False,q[~q.possible_position_pitching],ALL),('Appearance by type',['pitcher_game_type','batter'],True,q,LOCATION+PHYSICAL)]
    results=[];info=[];diags=[]
    for name,groups,typ,s,outs in models:
        # All outcomes in a model use the same complete physical set; missingness is reported.
        print('Fitting',name,len(s),flush=True)
        r,i,d,details=fit(s,outs,groups,typ,name,keep_scores=name=='Main')
        if name in ['Main','Within type']:
            r=holm(r,r.contrast.isin(['bat_0_vs_1','bat_1_vs_2','def_0_vs_1','def_1_vs_2']))
        save('model_'+name.lower().replace(' ','_'),r)
        results.append(r);info.append(i);diags.append(dict(model=name,**d))
        if details:
            with (OUT/'main_cluster_scores.pkl').open('wb') as w:pickle.dump(details,w)
        save('all_models',pd.concat(results,ignore_index=True));save('information',pd.concat(info,ignore_index=True));dump('model_diagnostics',diags)
        print(r[r.outcome.isin(['outside2','speed','fastball'])&r.contrast.eq('bat_0_vs_1')][['outcome','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
        gc.collect()
    # Unadjusted associations and clustered uncertainty, on pair-specific full outcome-complete sets.
    raw=[]
    for exposure,role in [('bat_inventory','bat'),('def_inventory','def')]:
        for a,b in [(0,1),(1,2),(0,2)]:
            s=q[q[exposure].isin([a,b])].dropna(subset=ALL).copy()
            z=s[exposure].eq(a).to_numpy();y=s[ALL].to_numpy(float)
            ma=y[z].mean(axis=0);mb=y[~z].mean(axis=0)
            scores=np.where(z[:,None],(y-ma)/z.sum(),-(y-mb)/(~z).sum())
            cov,vg,vp,_=clustered(scores,s)
            se=np.sqrt(np.maximum.reduce([np.diag(cov),np.diag(vg),np.diag(vp)]));df=min(s.game_pk.nunique(),s.pitcher.nunique())-1;cr=t.ppf(.975,df)
            for j,o in enumerate(ALL):raw.append(dict(model='Raw',contrast=f'{role}_{a}_vs_{b}',outcome=o,estimate=ma[j]-mb[j],se=se[j],ci_low=ma[j]-mb[j]-cr*se[j],ci_high=ma[j]-mb[j]+cr*se[j],pitches=len(s),games=s.game_pk.nunique(),pitchers=s.pitcher.nunique()))
    save('raw_effects',pd.DataFrame(raw));preserve()
if __name__=='__main__':main()
