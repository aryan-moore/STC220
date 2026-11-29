"""Same-specification precision check using ALL permitted games.

Added after the exploration fit to avoid rejecting feasibility solely because
603 authorized games were unused by that fit. No covariate, threshold, outcome
or support-rule search; the original primary result is retained unchanged.
Also audits how much challenge information the support rule removes.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from analyze import OUT,save,write,support,fit,interval

q=pd.read_pickle(OUT/'cohort_opportunities.pkl.gz')
co=pd.read_pickle(OUT/'early_first_loss_team_games.pkl.gz')
write('feasibility_addendum.json',{'timing':'After original exploration associations; before fitting the identical combined-sample model',
    'reason':'Assess precision using all authorized training/exploration games rather than reject feasibility from an unnecessarily smaller sample.',
    'unchanged':'Exposure, context, additive FE, margin/sector/inning support rule and two-way covariance. Original primary result preserved.',
    'not_confirmation':'All combined results are exploratory, not independent replication of the exploration fit.'})
rows=[];diagnostics=[];contrasts=[];info=[]
for sample in ['exploration','combined']:
    influences=[];frames=[];ests=[]
    for role,sign in [('Batter',1),('Defense',-1)]:
        f=q[q.supported&q.role.eq(role)&q.geometry_complete&~q.catcher_mismatch].copy()
        if sample=='exploration':f=f[f.split.eq('exploration')]
        kept,table,flow=support(f)
        info.append({'sample':sample,'role':role,**flow,'input_attempts':int(f.attempt.sum()),
            'retained_attempts':int(kept.attempt.sum()),'attempt_retention':kept.attempt.sum()/f.attempt.sum(),
            'input_robust_wrong':int(f.robust_wrong.sum()),'retained_robust_wrong':int(kept.robust_wrong.sum()),
            'wrong_retention':kept.robust_wrong.sum()/f.robust_wrong.sum(),
            'input_team_games':f[['game_pk','team']].drop_duplicates().shape[0],
            'retained_team_games':kept[['game_pk','team']].drop_duplicates().shape[0]})
        if sample=='exploration':continue
        result,inf,frame,diag=fit(kept,kept.attempt,['team','actor_id','pitcher'],True,'combined_'+role)
        result['subsequent_role']=role;rows.append(result);diagnostics.append(diag)
        ests.append(sign*float(result.loc[result.term.eq('early_batter'),'estimate'].iloc[0]))
        influences.append(sign*inf[(0,'early_batter')]);frames.append(frame[['game_pk','team']])
    if sample=='combined':
        result=interval(sum(ests),np.concatenate(influences),pd.concat(frames,ignore_index=True))
        result['mde80']=2.8*result['se'];result['sample']='combined_all_authorized'
        contrasts.append(result)
save('B_combined_adjusted_associations',pd.concat(rows,ignore_index=True))
save('B_combined_role_interaction',pd.DataFrame(contrasts))
save('support_information_retention',pd.DataFrame(info))
write('B_combined_diagnostics.json',diagnostics)

fixed=[]
for sample in ['training','exploration','combined']:
    f=q[q.first20].copy()
    if sample!='combined':f=f[f.split.eq(sample)]
    for role in ['Batter','Defense']:
        z=f[f.role.eq(role)]
        es=[];ins=[];fs=[]
        for group,sign in [('Batter',1),('Defense',-1)]:
            w=z[z.loss_group.eq(group)]
            mean=w.attempt.mean()
            es.append(sign*mean);ins.append(sign*(w.attempt.to_numpy()-mean)/len(w));fs.append(w[['game_pk','team']])
            fixed.append({'sample':sample,'first_loss_group':group,'subsequent_role':role,
                'calls':len(w),'attempts':int(w.attempt.sum()),'exhausted_calls':int(w.own_inventory.eq(0).sum()),'rate':mean})
        estimate=interval(sum(es),np.concatenate(ins),pd.concat(fs,ignore_index=True))
        fixed.append({'sample':sample,'first_loss_group':'Difference B minus D','subsequent_role':role,**estimate})
save('fixed20_raw_rate_comparison',pd.DataFrame(fixed))

# Allocation contrast keeps None as an outcome, never conditions on a next attempt.
out=[]
for sample in ['training','exploration','combined']:
    c=co if sample=='combined' else co[co.split.eq(sample)]
    for nxt in ['Batter','Catcher','Pitcher','None']:
        inf=[];ff=[];ests=[]
        for group,sign in [('Batter',1),('Defense',-1)]:
            z=c[c.loss_group.eq(group)];y=z.next_role.eq(nxt).astype(int)
            mean=y.mean();ests.append(sign*mean);inf.append(sign*(y.to_numpy()-mean)/len(z));ff.append(z[['game_pk','team']])
        row=interval(sum(ests),np.concatenate(inf),pd.concat(ff,ignore_index=True))
        row.update(sample=sample,next_role=nxt);out.append(row)
save('A_allocation_differences',pd.DataFrame(out))
print('COMBINED PRIMARY\n'+pd.DataFrame(contrasts).to_string(index=False))
print('INFORMATION RETENTION\n'+pd.DataFrame(info).to_string(index=False))
