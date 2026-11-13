"""Bounded exploratory analysis; all grids and model families retained."""
import json
import numpy as np
import pandas as pd
from common import *
from methods import *

def main():
    protect();f=pd.read_pickle(OUT/'called_sample.pkl.gz');allowed(f)
    tr=f[f.split.eq('training')].copy();e=f[f.split.eq('exploration')].copy()
    q=e[e.certain].copy().reset_index(drop=True)
    for s,v in [('training',tr),('exploration',e)]:
        save('classification_counts_'+s,v.groupby('height_group').agg(n=('adverse','size'),gray=('certain',lambda a:int((~a).sum())),classifiable=('certain','sum'),adverse=('adverse','sum'),all_errors=('error','sum'),batters=('batter','nunique'),games=('game_pk','nunique')).reset_index())
    rates,contrast=summarize(q);save('group_rates',rates);save('raw_contrasts',contrast)
    hr,hc=summarize(q,'stand');save('handedness_rates',hr);save('handedness_contrasts',hc)
    dec,adverse=decompose(q);save('error_decomposition',dec)
    player=adverse.groupby('batter').agg(errors=('adverse','size'),attempts=('attempt','sum'),corrections=('corrected','sum'),games=('game_pk','nunique'),zone_min=('zone_inches','min'),zone_max=('zone_inches','max'))
    # Support counts only; never publish unstable player rankings.
    bins=pd.cut(player.errors,[0,4,9,19,49,99,np.inf],include_lowest=True).rename('errors_per_batter')
    save('player_support_distribution',player.groupby(bins,observed=False).agg(batters=('errors','size'),errors=('errors','sum'),corrections=('corrections','sum')).reset_index())
    save('group_support',adverse.groupby('height_group').agg(errors=('adverse','size'),inventory_supported=('available','sum'),attempts=('attempt','sum'),corrections=('corrected','sum'),games=('game_pk','nunique'),batters=('batter','nunique'),pitchers=('pitcher','nunique'),negative_stakes=('run_stake_signed',lambda a:int(a.lt(0).sum()))).reset_index())
    boundary=[];family=[]
    for name,g in q.groupby('boundary'):
        r,c=summarize(g);r['boundary']=name;boundary.append(r)
    for name,g in q.groupby('family'):
        r,c=summarize(g);r['family']=name;family.append(r)
    save('boundary_rates',pd.concat(boundary,ignore_index=True));save('pitch_family_rates',pd.concat(family,ignore_index=True))
    # Fixed-grid descriptive and adjusted robustness, all variants reported.
    design=Design(tr);sens=[];adjusted_sens=[]
    for radius in [9/(2*np.pi),1.45,9.25/(2*np.pi)]:
        for buffer in [0,.25,.5,1.]:
            z=classify(e,radius,buffer);z=z[z.certain].copy().reset_index(drop=True)
            r,c=summarize(z)
            c['radius']=radius;c['buffer']=buffer;sens.append(c)
            v=z[z.adverse.eq(1)].copy()
            b=fit(v,design,'corrected',target='group',model='Context',inventory=False)
            b['radius']=radius;b['buffer']=buffer;adjusted_sens.append(b)
    save('geometry_sensitivity_contrasts',pd.concat(sens,ignore_index=True));save('geometry_adjusted_sensitivities',pd.concat(adjusted_sens,ignore_index=True))
    samples=[('Exposure',q,'adverse',False),('Attempt given inventory',adverse[adverse.available.eq(1)],'attempt',True),('Realized correction',adverse,'corrected',False),('Correction holding inventory',adverse,'corrected',True),('Correction given inventory',adverse[adverse.available.eq(1)],'corrected',True)]
    models=[];composition=[]
    for stage,v,y,inv in samples:
        for target in ['group','height']:
            for model,fe,raw in [('Raw',False,True),('Context',False,False),('Context + pitcher FE',True,False)]:
                r=fit(v,design,y,target,inv,model,fe,raw);r['stage']=stage;models.append(r)
        r=fit(v,design,y,'hand',inv,'Context',False,False);r['stage']=stage;models.append(r)
        print(stage,len(v),'rows',int(v[y].sum()),'events',flush=True)
    save('adjusted_models',pd.concat(models,ignore_index=True))
    sr,sc,st,kept=common_standardization(q)
    save('common_support_rates',sr);save('common_support_contrast',sc);save('common_support_cells',st)
    support=adverse.groupby('height_group').size().rename('all_errors').to_frame()
    support['retained']=kept.groupby('height_group').size();support=support.fillna(0).reset_index();save('common_support_retention',support)
    if len(kept):
        # Same retained sample before/after weighting makes composition comparisons meaningful.
        kr,kc=summarize(kept);save('common_support_raw_rates',kr);save('common_support_raw_contrasts',kc)
    for level,g in adverse.groupby('height_group'):
        for variable in ['boundary','family','count','phase','bat_inventory','stand','p_throws','score_bin']:
            n=g[variable].value_counts(dropna=False)
            for v,num in n.items():composition.append(dict(group=level,variable=variable,value=str(v),n=num,share=num/len(g)))
        for variable in ['distance','release_speed','z_norm','x_in','zone_inches']:
            composition.append(dict(group=level,variable=variable,value='mean',n=len(g),share=float(g[variable].mean())))
    save('opportunity_composition',pd.DataFrame(composition))
    jsave('analysis_manifest',dict(exploration_classifiable=len(q),exploration_gray=int((~e.certain).sum()),exploration_adverse=len(adverse),attempts=int(adverse.attempt.sum()),corrections=int(adverse.corrected.sum()),zero_inventory=int(adverse.available.eq(0).sum()),new_exploration_batters=int((~e.batter.isin(tr.batter)).groupby(e.batter).any().sum()),player_batters=len(player),players_under20_errors=int(player.errors.lt(20).sum()),players_zero_corrections=int(player.corrections.eq(0).sum()),common_cells=int(st.retained.sum()),common_retained=len(kept),conditional_training_uncertainty=True,reserved_records_accessed=False))
    protect();print('Analysis complete.',flush=True)
if __name__=='__main__': main()
