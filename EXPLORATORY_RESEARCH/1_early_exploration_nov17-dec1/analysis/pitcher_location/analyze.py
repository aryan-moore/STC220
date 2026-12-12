"""All fixed exploratory specifications; no specification chosen by results."""
import json,gc
import numpy as np
import pandas as pd
from prepare import OUT,ROOT,KEY,metrics,save,jsave,protect,whitelist,sha
from methods import OUTCOMES,CELL,Design,support,fit_fe,raw_effects,build_events,match_events,event_contrasts
def overlap(q):
    rows=[]
    for group in ['game_pk','pitcher','pitcher_game']:
        c=q.groupby([group,'bat_inventory']).size().unstack(fill_value=0).reindex(columns=[0.,1.,2.],fill_value=0)
        for higher in [1.,2.]:
            both=c[0].gt(0)&c[higher].gt(0)
            rows.append(dict(identifier=group,comparison=f'0vs{int(higher)}',identities=len(c),both_states=int(both.sum()),at_least5_each=int((c[0].ge(5)&c[higher].ge(5)).sum()),at_least10_each=int((c[0].ge(10)&c[higher].ge(10)).sum()),zero_pitches_in_shared=int(c.loc[both,0].sum()),other_pitches_in_shared=int(c.loc[both,higher].sum())))
    return pd.DataFrame(rows)
def descriptive(q):
    group=q.groupby('bat_inventory')
    d=group.agg(n=('game_pk','size'),games=('game_pk','nunique'),pitchers=('pitcher','nunique'),mean_inning=('inning','mean'),mean_workload=('workload','mean'),starter_share=('starter','mean'),mean_score=('score','mean'))
    d=d.join(group[OUTCOMES].mean())
    for quantile in [.1,.25,.5,.75,.9]:d[f'distance_q{quantile}']=group.distance.quantile(quantile)
    return d.reset_index()
def composition(q):
    rows=[]
    for variable in ['inning','count','pitch_type','family','stand','score_bin','starter','def_inventory','pitcher']:
        c=pd.crosstab(q[variable].fillna('Missing').astype(str),q.bat_inventory,normalize='columns').reindex(columns=[0.,1.,2.],fill_value=0)
        for name,r in c.iterrows():rows.append(dict(variable=variable,level=name,share0=r[0],share1=r[1],share2=r[2],diff0minus1=r[0]-r[1]))
    return pd.DataFrame(rows)
def onset_audit(p):
    rows=[]
    for game,s in p[p.inning.le(9)].groupby('game_pk',sort=False):
        failed=s[s.is_overturned.eq(0)]
        for team,losses in failed.groupby('challenge_team'):
            if len(losses)<2:continue
            assert len(losses)==2
            anchor=losses.iloc[1];bat=s[s.batting_team.eq(team)&s.eligible]
            pre=bat[bat.order.lt(anchor.order)];post=bat[bat.order.gt(anchor.order)]
            last=pre.iloc[-1] if len(pre) else None;first=post.iloc[0] if len(post) else None
            shared=set(pre.pitcher)&set(post.pitcher)
            rows.append(dict(game_pk=game,team=team,split=anchor.split,role=anchor.challenging_player_type,inning=anchor.inning,pre_pitches=len(pre),post_pitches=len(post),pre_ge5=len(pre)>=5,post_ge5=len(post)>=5,same_pitcher_first_post_as_anchor=bool(first is not None and first.pitcher==anchor.pitcher),same_pitcher_last_pre_first_post=bool(first is not None and last is not None and first.pitcher==last.pitcher),pitchers_both_sides=len(shared),any_post=first is not None))
    return pd.DataFrame(rows)
def main():
    protect();f=pd.read_pickle(OUT/'location_sample.pkl.gz');p=pd.read_pickle(OUT/'permitted_pitch_events.pkl.gz');whitelist(f);whitelist(p)
    tr=f[f.split.eq('training')];q=f[f.split.eq('exploration')].copy()
    design=Design(tr);save('descriptive_metrics',descriptive(q));save('composition_by_inventory',composition(q));save('identity_overlap',overlap(q))
    save('location_by_type_count',q.groupby(['bat_inventory','pitch_type','count']).agg(n=('game_pk','size'),games=('game_pk','nunique'),outside2=('outside2','mean'),edge2=('edge2','mean'),distance=('distance','mean'),abs_x_inches=('abs_x_inches','mean'),z_norm=('z_norm','mean')).reset_index())
    context,flow=support(q,False);strong,strongflow=support(q,True)
    save('context_support_iterations',flow);save('strict_support_iterations',strongflow)
    support_rows=[]
    for name,s in [('all',q),('context_support',context),('same_pitcher_game_and_context',strong)]:
        for state,a in s.groupby('bat_inventory'):support_rows.append(dict(sample=name,inventory=state,pitches=len(a),games=a.game_pk.nunique(),pitchers=a.pitcher.nunique(),pitcher_games=a.pitcher_game.nunique()))
    save('support_samples',pd.DataFrame(support_rows))
    allfits=[]
    r=raw_effects(q);r['model']='Raw';allfits.append(r)
    for name,s,group,d in [('Pitcher FE + context',q,'pitcher',design),('Pitcher-game FE + context',q,'pitcher_game',design),('Pitcher-game FE; comparable sample',strong,'pitcher_game',design),('Pitcher-game FE; no pitch-type adjustment',q,'pitcher_game',Design(tr,True))]:
        if len(s)<100:continue
        print('Fitting',name,len(s),flush=True)
        r=fit_fe(s,d,group);r['model']=name;allfits.append(r);gc.collect()
    # This support-driven diagnostic is retained even if it disagrees with the
    # full-data estimates. It does not replace the empty strict restriction.
    jsave('support_diagnostic_note',dict(reason='Planned joint iterative context/pitcher-game support collapses to zero. Show context-only FE fit as a labeled extrapolation diagnostic, not a replacement winning specification.',strict_sample_pitches=len(strong),context_only_pitches=len(context),selection_based_on_outcomes=False))
    if len(context)>100:
        r=fit_fe(context,design,'pitcher_game');r['model']='Pitcher-game FE; context support only';allfits.append(r)
    save('adjusted_effects',pd.concat(allfits,ignore_index=True))
    # All fixed geometry sensitivities share strongest common samples, no winner.
    sensitivity=[]
    # If the planned joint restriction is empty, retain that failure and label
    # the less restrictive context-only sensitivity population explicitly.
    sensitivity_sample=strong if len(strong)>100 else context
    for radius in [9/(2*np.pi),1.45,9.25/(2*np.pi)]:
        a=metrics(sensitivity_sample,radius)
        r=fit_fe(a,design,'pitcher_game',['outside1','outside2','outside3','edge1','edge2','edge3']);r['radius']=radius;sensitivity.append(r)
    sensitivities=pd.concat(sensitivity,ignore_index=True);sensitivities['sample']='strict' if len(strong)>100 else 'context-only; planned strict sample empty'
    save('geometry_sensitivities',sensitivities)
    # Only sufficiently populated fixed families; never selected by effect.
    families=[]
    for family,s in sensitivity_sample.groupby('family'):
        if s.bat_inventory.eq(0).sum()<200 or s.bat_inventory.eq(1).sum()<200:continue
        r=fit_fe(s,design,'pitcher_game',['outside2']);r['family']=family;families.append(r)
    save('family_effects',pd.concat(families,ignore_index=True) if families else pd.DataFrame())
    onset=onset_audit(p);save('exhaustion_onsets',onset)
    save('onset_summary',onset.groupby(['split','role']).agg(events=('game_pk','size'),games=('game_pk','nunique'),has_post=('any_post','sum'),pre_ge5=('pre_ge5','sum'),post_ge5=('post_ge5','sum'),same_last_pre_first_post=('same_pitcher_last_pre_first_post','sum'),same_anchor_first_post=('same_pitcher_first_post_as_anchor','sum')).reset_index())
    print('Preparing balanced event windows',flush=True)
    # Metrics on raw rows preserve delivered slot spacing; missing tracking rejects a whole window.
    pe=metrics(p[p.split.eq('exploration')].copy());all_events=[];all_flows=[];effects=[];match_summary=[];event_balance=[]
    for k in [5,10]:
        e,fl=build_events(pe,q,k);all_events.append(e);all_flows.append(fl)
        save(f'event_windows_{k}',e)
        for control in ['first_loss','success_one']:
            pairs=match_events(e,control);save(f'event_matches_{k}_{control}',pairs)
            match_summary.append(dict(k=k,control=control,eligible_exhaustion=int(e.event_type.eq('exhaustion').sum()) if len(e) else 0,eligible_control=int(e.event_type.eq(control).sum()) if len(e) else 0,pairs=len(pairs),unique_controls=pairs.control.nunique() if len(pairs) else 0,max_control_reuse=int(pairs.control.value_counts().max()) if len(pairs) else 0))
            if len(pairs):effects.append(event_contrasts(e,pairs,control))
            if len(pairs):
                ee=e.set_index('event_id');tt=ee.loc[pairs.treated];cc=ee.loc[pairs.control]
                for variable in ['two_strike','high_balls','fastball','stand_left']:
                    a=(tt['post_context_'+variable]-tt['pre_context_'+variable]).mean();b=(cc['post_context_'+variable]-cc['pre_context_'+variable]).mean()
                    event_balance.append(dict(k=k,control=control,variable=variable,treated_change=a,control_change=b,difference=a-b))
    save('event_window_flow',pd.concat(all_flows).groupby(['k','event_type','reason']).size().rename('events').reset_index())
    save('event_match_summary',pd.DataFrame(match_summary));save('event_effects',pd.concat(effects,ignore_index=True) if effects else pd.DataFrame())
    save('event_context_changes',pd.DataFrame(event_balance))
    all_e=pd.concat(all_events,ignore_index=True)
    save('event_raw_changes',all_e.assign(delta_outside2=all_e.post_outside2-all_e.pre_outside2).groupby(['k','event_type']).agg(events=('game_pk','size'),games=('game_pk','nunique'),pitchers=('pitcher','nunique'),before=('pre_outside2','mean'),after=('post_outside2','mean'),change=('delta_outside2','mean')).reset_index())
    # Data quality: selected challenge rulings only, reported as validation, never used to tune bands.
    challenge=f[f.is_overturned.notna()].copy();actual=challenge.final_call.eq('S');predict=challenge.distance.le(0)
    quality=dict(exploration_missing_geometry=int((p.split.eq('exploration')&p.inning.le(9)&p.delivered&~p.geometry_valid).sum()),geometry_review_n=len(challenge),geometry_review_disagreements=int(actual.ne(predict).sum()),geometry_disagreements_beyond_half_inch=int((actual.ne(predict)&challenge.distance.abs().gt(.5)).sum()),missing_pitch_type=int(f.pitch_type.isna().sum()),missing_stand=int(f.stand.isna().sum()),missing_pitcher=int(f.pitcher.isna().sum()),hbp_included=int(f.description.eq('hit_by_pitch').sum()),legal_position_player_flag_unavailable=True,tracking_target_not_observed=True)
    jsave('quality_checks',quality)
    jsave('analysis_manifest',dict(reserved_records_accessed=False,final_evaluation_executed=False,primary_outcome='outside2',primary_contrast='zero_vs_one',exploration_games=q.game_pk.nunique(),exploration_pitches=len(q),code_hashes={str(x.relative_to(ROOT)):sha(x) for x in (ROOT/'analysis/pitcher_location').glob('*.py')}))
    protect();print(pd.read_csv(OUT/'adjusted_effects.csv').query("outcome=='outside2' and term=='zero_vs_one'").to_string(index=False),flush=True)
    print(pd.read_csv(OUT/'event_match_summary.csv').to_string(index=False),flush=True)
if __name__=='__main__':main()
