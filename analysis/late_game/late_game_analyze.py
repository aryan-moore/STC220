"""Fixed-model validation and explicitly prespecified exploratory diagnostics."""
import json,pickle
from pathlib import Path
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import logit
from abs_candidates_methods import Context,fixed_effects
from trajectory_models import RidgeLogit
from support_abs_candidates import PhaseFeatures
from late_game_prepare import ROOT,OUT,OLD,KEY,sha,save,jsave,protect,allowed,geometry,sector_labels


def covariance(influence,frame):
    """Independent two-way cluster implementation for influence vectors."""
    v=np.asarray(influence)
    if v.ndim==1:v=v[:,None]
    data=pd.DataFrame(v);data['game']=frame.game_pk.to_numpy();data['actor']=frame.actor_id.to_numpy()
    mats=[]
    for groups in [['game'],['actor'],['game','actor']]:
        s=data.groupby(groups)[list(range(v.shape[1]))].sum().to_numpy();g=len(s)
        if g<2:raise ValueError('Fewer than two clusters')
        mats.append(s.T@s*g/(g-1))
    return mats[0]+mats[1]-mats[2]

def fit(tr,te,columns=None,extras=None,exposure=None,terms=None):
    builder=Context(tr,geometry=True,phase=False,month=True)
    x=builder.transform(te);names=builder.names.copy()
    if columns is not None:
        choose=[i for i,n in enumerate(names) if columns(n)];x=x[:,choose];names=[names[i] for i in choose]
    if extras:
        for field in extras:x=np.column_stack([x,te[field].to_numpy()]);names.append(field)
    if exposure is None:exposure=te.late.to_numpy(dtype=float)[:,None]
    if terms is None:terms=['late_minus_early']
    result,details=fixed_effects(te,te.attempt,exposure,terms,x,names)
    details['builder']=builder
    return result,details

def if_beta(details,frame,term=0):
    return (details['x']@details['bread'][:,term])*details['residual']*np.sqrt(details['correction'])

def delete_cluster_coefficient(x,y,actors,idx,recenter,g=None,b=None):
    """Exact normal-equation deletion; reabsorb actors when deleting games."""
    if g is None:g=x.T@x
    if b is None:b=x.T@y
    idx=np.asarray(idx);xd=x[idx];yd=y[idx]
    gg=g-xd.T@xd;bb=b-xd.T@yd
    if recenter:
        counts=pd.Series(actors).value_counts();d=pd.DataFrame(xd);d['y']=yd;d['actor']=actors[idx]
        sums=d.groupby('actor').sum();ng=d.groupby('actor').size();remaining=counts.reindex(sums.index)-ng
        good=remaining.gt(0);ss=sums.loc[good,list(range(x.shape[1]))].to_numpy();sy=sums.loc[good,'y'].to_numpy();nn=remaining[good].to_numpy()
        gg-=(ss.T/nn)@ss;bb-=ss.T@(sy/nn)
    rank=np.linalg.matrix_rank(gg)
    if rank==len(g):estimate=float(np.linalg.solve(gg,bb)[0])
    else:
        inverse=np.linalg.pinv(gg,rcond=1e-12);target=np.zeros(len(g));target[0]=1
        # A nuisance indicator can vanish on deletion. Keep the refit if the
        # primary coefficient remains uniquely estimable; never omit its result.
        estimate=float((inverse@bb)[0]) if np.allclose(inverse@gg@target,target,atol=1e-7) else np.nan
    return estimate,rank

def raw_rates(f):
    rates=[];contrasts=[]
    for role in ['Batter','Defense']:
        base=f[f.split.eq('exploration')&f.role.eq(role)&~f.geometry_missing&f.oriented_margin.abs().gt(.5)&(f.inning.le(3)|f.inning.ge(7))].copy()
        influences=[];values=[];labels=[]
        for truth,sign in [('estimated_correct',-1),('estimated_wrong',1)]:
            for late in [0,1]:
                select=base.oriented_margin.mul(sign).gt(.5)&base.late.eq(late)
                n=select.sum();rate=base.loc[select,'attempt'].mean();v=np.where(select,(base.attempt-rate)/n,0.)
                influences.append(v);values.append(rate);labels.append((truth,late))
                rates.append(dict(role=role,geometric_call=truth,period='late' if late else 'early',n=int(n),challenges=int(base.loc[select,'attempt'].sum()),rate=rate))
        cov=covariance(np.column_stack(influences),base);rates_role=rates[-4:]
        for i,r in enumerate(rates_role):
            se=np.sqrt(cov[i,i]);r.update(se=se,ci_low=r['rate']-1.96*se,ci_high=r['rate']+1.96*se)
        vectors={'correct_late_minus_early':[-1,1,0,0],'wrong_late_minus_early':[0,0,-1,1],
            'early_wrong_minus_correct':[-1,0,1,0],'late_wrong_minus_correct':[0,-1,0,1],
            'change_wrong_minus_correct_gap':[1,-1,-1,1]}
        for label,vector in vectors.items():
            w=np.asarray(vector);est=w@values;se=np.sqrt(w@cov@w)
            contrasts.append(dict(role=role,contrast=label,scale='probability',estimate=est,se=se,ci_low=est-1.96*se,ci_high=est+1.96*se))
        v=np.asarray(values);w=np.array([1,-1,-1,1]);est=w@logit(v)
        grad=w/(v*(1-v));se=np.sqrt(grad@cov@grad)
        contrasts.append(dict(role=role,contrast='change_log_odds_separation_wrong_vs_correct',scale='log odds',estimate=est,se=se,ci_low=est-1.96*se,ci_high=est+1.96*se))
    save('four_selection_rates',pd.DataFrame(rates));save('selection_changes',pd.DataFrame(contrasts))

def independent_audit(te,details,result):
    # Independently center the original retained design and response with pandas,
    # then use SVD/pseudoinverse rather than the primary normal-equation bread.
    x=details['x'];y=te.attempt.to_numpy(dtype=float)-te.groupby('actor_id').attempt.transform('mean').to_numpy()
    pinv=np.linalg.pinv(x,rcond=1e-12);coef=pinv@y;res=y-x@coef
    influence=pinv[0]*res*np.sqrt((len(te)-1)/(len(te)-x.shape[1]-te.actor_id.nunique()))
    se=np.sqrt(covariance(influence,te)[0,0])
    assert np.allclose(coef[0],result.estimate.iloc[0],atol=1e-10)
    assert np.allclose(se,result.se.iloc[0],atol=1e-10)
    return dict(independent_estimate=float(coef[0]),independent_se=float(se),max_centered_actor_mean=float(pd.DataFrame(x).groupby(te.actor_id.to_numpy()).mean().abs().max().max()),
        max_OLS_score=float(np.abs(x.T@res).max()),rank=int(np.linalg.matrix_rank(x)),condition_number=float(np.linalg.cond(x)))

def support_and_influence(te,details):
    x=details['x'];y=te.attempt.to_numpy(dtype=float)-te.groupby('actor_id').attempt.transform('mean').to_numpy()
    n=len(te);actors=te.actor_id.to_numpy();games=te.game_pk.to_numpy();beta=details['beta'];g=x.T@x;b=x.T@y
    counts=te.groupby('actor_id').size();leverage=(x@details['bread'][:,0])**2
    # Concentration of identifying late variation; normalized squared residual.
    weights=leverage/leverage.sum();s=pd.DataFrame(dict(actor=actors,game=games,w=weights))
    wa=s.groupby('actor').w.sum();wg=s.groupby('game').w.sum()
    records=[]
    for field,codes in [('player','actor_id'),('game','game_pk')]:
        for identifier,idx in te.groupby(codes,sort=False).indices.items():
            idx=np.asarray(idx)
            coef,rank=delete_cluster_coefficient(x,y,actors,idx,field=='game',g,b)
            records.append(dict(unit=field,identifier=int(identifier),removed_n=len(idx),removed_challenges=int(te.iloc[idx].attempt.sum()),
                exact_refit_estimate=coef,change_from_full=coef-beta[0],rank=rank))
    save('leave_one_cluster_refits',pd.DataFrame(records))
    summaries=[]
    for unit,sub in pd.DataFrame(records).groupby('unit'):
        summaries.append(dict(unit=unit,refits=len(sub),failed_rank=int(sub.exact_refit_estimate.isna().sum()),
            nuisance_rank_reductions=int(sub['rank'].lt(x.shape[1]).sum()),
            estimate_min=float(sub.exact_refit_estimate.min()),estimate_max=float(sub.exact_refit_estimate.max()),
            largest_absolute_change=float(sub.change_from_full.abs().max())))
    save('influence_summary',pd.DataFrame(summaries))
    per=te.groupby('actor_id').agg(opportunities=('attempt','size'),challenges=('attempt','sum'),early_opportunities=('late',lambda x:int(x.eq(0).sum())),late_opportunities=('late','sum'))
    challenges=te[te.attempt.eq(1)].groupby(['actor_id','late']).size().unstack(fill_value=0).reindex(columns=[0,1],fill_value=0)
    per=per.join(challenges.rename(columns={0:'early_challenges',1:'late_challenges'})).fillna(0)
    per['both_periods']=per.early_opportunities.gt(0)&per.late_opportunities.gt(0)
    per['FWL_variation_share']=wa.reindex(per.index);save('primary_player_support',per.reset_index())
    return dict(players=len(per),both_period_players=int(per.both_periods.sum()),
        opportunities_both_period_players=int(per.loc[per.both_periods,'opportunities'].sum()),
        challenges_both_period_players=int(per.loc[per.both_periods,'challenges'].sum()),
        players_with5opps_per_period=int((per.early_opportunities.ge(5)&per.late_opportunities.ge(5)).sum()),
        median_opportunities=float(per.opportunities.median()),median_challenges=float(per.challenges.median()),
        zero_challenge_players=int(per.challenges.eq(0).sum()),effective_player_concentration=float(1/np.square(wa).sum()),
        effective_game_concentration=float(1/np.square(wg).sum()),max_player_variation_share=float(wa.max()),max_game_variation_share=float(wg.max()),
        caveat='Inverse concentration of squared partialled-late design variation is a diagnostic, not an independent-observation effective sample size.')

def main_models(f):
    effects=[];audit={};contexts={};joint=[];models={}
    for role in ['Batter','Defense']:
        fits=[];frames=[];rs=[]
        for truth,sign in [('estimated_correct',-1),('estimated_wrong',1)]:
            source=f[f.role.eq(role)&~f.geometry_missing&f.oriented_margin.mul(sign).gt(.5)]
            tr=source[source.split.eq('training')];te=source[source.split.eq('exploration')&(source.inning.le(3)|source.inning.ge(7))].copy().reset_index(drop=True)
            r,d=fit(tr,te);r['role']=role;r['geometric_call']=truth;effects.append(r)
            audit[role+'_'+truth]=dict(**independent_audit(te,d,r),n=len(te),events=int(te.attempt.sum()),
                out_of_range=d['outside_probability_range'],out_of_range_fraction=d['outside_probability_range']/len(te),
                fitted_min=float((te.attempt.to_numpy()-d['residual']).min()),fitted_max=float((te.attempt.to_numpy()-d['residual']).max()),
                fitted_below_zero=int((te.attempt.to_numpy()-d['residual']<0).sum()),fitted_above_one=int((te.attempt.to_numpy()-d['residual']>1).sum()),
                game_clusters=te.game_pk.nunique(),player_clusters=te.actor_id.nunique(),retained_names=d['names'],omitted=d['omitted'])
            contexts[(role,truth)]=d['builder'];fits.append(d);frames.append(te);rs.append(r.iloc[0])
            if role=='Batter' and truth=='estimated_correct':
                audit['primary_support']=support_and_influence(te,d);models['primary']=(te,d,tr)
        # Cross-stratum fitting covariance; disjoint pitches, shared games/persons.
        stacked=pd.concat(frames,ignore_index=True);influence=np.zeros((len(stacked),2));n0=len(frames[0])
        influence[:n0,0]=if_beta(fits[0],frames[0]);influence[n0:,1]=if_beta(fits[1],frames[1])
        cov=covariance(influence,stacked);w=np.array([-1,1]);est=rs[1].estimate-rs[0].estimate;se=np.sqrt(w@cov@w)
        joint.append(dict(role=role,contrast='adjusted_change_wrong_minus_correct_gap',estimate=est,se=se,ci_low=est-1.96*se,ci_high=est+1.96*se))
    save('fixed_primary_and_secondary_models',pd.concat(effects,ignore_index=True));save('adjusted_discrimination_contrast',pd.DataFrame(joint));jsave('model_audit',audit)
    with (OUT/'frozen_training_contexts.pkl').open('wb') as s:pickle.dump(contexts,s,protocol=5)
    parameters={}
    for (role,truth),b in contexts.items():
        parameters[role+'_'+truth]=dict(names=b.names,means=b.mean.tolist(),scales=b.scale.tolist(),impute=b.impute,
            spline_knots=b.spline.knots,spline_degree=b.spline.degree,spline_lower=b.spline.lo,spline_upper=b.spline.hi)
    jsave('frozen_training_preprocessing',parameters)
    old=pd.read_csv(OLD/'selected_branch_opportunity_associations.csv')
    new=pd.concat(effects).merge(old,on=['role','geometric_call'],suffixes=('_new','_old'),validate='one_to_one')
    assert np.allclose(new.estimate_new,new.estimate_old,atol=1e-10) and np.allclose(new.se_new,new.se_old,atol=1e-10)
    return models['primary']

def stratification(f):
    rows=[];data=f.copy()
    data['score_state']=np.select([data.raw_score_diff.lt(0),data.raw_score_diff.eq(0)],['Trailing','Tied'],default='Leading')
    data['close_score']=np.where(data.raw_score_diff.abs().le(2),'Within2runs','Morethan2runs')
    data['count_label']=data.balls.astype(str)+'-'+data.strikes.astype(str)
    data['distance_band']=pd.cut(data.oriented_margin.abs(),[.5,1,2,4,np.inf],labels=['0.5–1','1–2','2–4','4+'])
    train=data[data.split.eq('training')];cuts=train.release_speed.dropna().quantile([1/3,2/3]).to_list()
    data['velocity_tercile']=pd.cut(data.release_speed,[-np.inf]+cuts+[np.inf],labels=['Lower','Middle','Upper'])
    jsave('diagnostic_velocity_cutoffs',dict(training_terciles_mph=cuts))
    for role in ['Batter','Defense']:
        s=data[data.split.eq('exploration')&data.role.eq(role)&~data.geometry_missing&data.oriented_margin.abs().gt(.5)]
        s=s.copy();s['geometric_call']=np.where(s.oriented_margin.gt(.5),'estimated_wrong','estimated_correct')
        for dim in ['inning','own_inventory','score_state','close_score','count_label','pitch_family','velocity_tercile','distance_band','month','starting_pitcher_proxy']:
            sub=s if dim=='inning' else s[s.inning.le(3)|s.inning.ge(7)]
            for (truth,level,late),a in sub.groupby(['geometric_call',dim,'late'],observed=True):
                rate=a.attempt.mean();v=(a.attempt.to_numpy()-rate)/len(a)
                status='two-way normal approximation'
                if min(a.game_pk.nunique(),a.actor_id.nunique())<2:
                    se=np.nan;status='insufficient game/person clusters'
                elif rate in [0,1]:
                    se=np.nan;status='zero/all events; normal interval degenerate, counts only'
                else:
                    variance=covariance(v,a)[0,0];se=np.sqrt(variance) if variance>=0 else np.nan
                    if variance<0:status='negative two-way variance; interval unavailable'
                rows.append(dict(role=role,geometric_call=truth,dimension=dim,level=str(level),period='late' if late else 'early_or_middle',
                    opportunities=len(a),challenges=int(a.attempt.sum()),rate=rate,se=se,ci_low=rate-1.96*se,ci_high=rate+1.96*se,
                    game_clusters=a.game_pk.nunique(),player_clusters=a.actor_id.nunique(),uncertainty_status=status))
    save('stratified_rates',pd.DataFrame(rows))

def diagnostics(te,details,tr):
    rows=[]
    configs=[('identity_only',lambda n:False,None,te),('identity_count_inventory',lambda n:n.startswith(('count_','last_inventory','other_inventory')),None,te),
        ('full_minus_geometry',lambda n:not n.startswith(('margin_spline','geometry_missing','sector_')),None,te),
        ('fixed_primary',None,None,te),('full_plus_starting_pitcher_proxy',None,['starting_pitcher_proxy'],te)]
    nphase=te.groupby('actor_id').late.agg(['min','max','size','sum'])
    both=nphase.index[nphase['min'].eq(0)&nphase['max'].eq(1)]
    five=nphase.index[nphase['sum'].ge(5)&(nphase['size']-nphase['sum']).ge(5)]
    configs += [('both_phase_players',None,None,te[te.actor_id.isin(both)].copy()),('five_opportunities_each_phase',None,None,te[te.actor_id.isin(five)].copy()),
        ('exclude_prior_fielding_pitcher_flag',None,None,te[~te.prior_fielding_pitcher_flag].copy()),
        ('exclude_speed_le70_stress_only',None,None,te[te.release_speed.gt(70)|te.release_speed.isna()].copy())]
    for label,columns,extras,s in configs:
        r,d=fit(tr,s,columns,extras);r['diagnostic']=label;r['out_of_range']=d['outside_probability_range'];rows.append(r)
    # Inventory interaction preserves the full primary nuisance controls.
    e=np.column_stack([te.late,te.late*te.own_inventory.eq(1)])
    r,d=fit(tr,te,exposure=e,terms=['late_if_inventory2','additional_late_if_inventory1']);r['diagnostic']='late_inventory_interaction';rows.append(r)
    for inv in [1,2]:
        s=te[te.own_inventory.eq(inv)].copy();r,d=fit(tr,s);r['diagnostic']='within_inventory'+str(inv);rows.append(r)
    save('exploratory_adjustment_diagnostics',pd.concat(rows,ignore_index=True))

def geometric_sensitivity(f):
    nominal=f.copy();rows=[];transitions=[]
    scenarios=[('nominal',1.45,0,0,.5),('radius_min',9/(2*np.pi),0,0,.5),('radius_max',9.25/(2*np.pi),0,0,.5),
        ('margin_minus_quarter',1.45,0,-.25,.5),('margin_plus_quarter',1.45,0,.25,.5),('margin_minus_half',1.45,0,-.5,.5),('margin_plus_half',1.45,0,.5,.5),
        ('z_minus_quarter',1.45,-.25,0,.5),('z_plus_quarter',1.45,.25,0,.5),('robust_core_buffer1',1.45,0,0,1.)]
    def labels(v,buffer):return np.where(v>buffer,'wrong',np.where(v< -buffer,'correct','uncertain'))
    base=nominal[nominal.role.eq('Batter')&nominal.split.eq('exploration')&(nominal.inning.le(3)|nominal.inning.ge(7))&~nominal.geometry_missing]
    original=labels(base.oriented_margin,.5)
    for name,radius,zoff,offset,buffer in scenarios:
        f=nominal.copy();f['distance_inches']=geometry(f,radius,zoff);f['oriented_margin']=f.distance_inches.where(f.role.eq('Batter'),-f.distance_inches)+offset
        if zoff:
            f['sector']=sector_labels(f,zoff);f.loc[f.geometry_missing,'sector']=None
            f['z_norm']=(f.plate_z+zoff/12-f.sz_bot)/(f.sz_top-f.sz_bot)
        changed=f.loc[base.index];newlabels=labels(changed.oriented_margin,buffer)
        tab=pd.crosstab(pd.Series(original,name='nominal'),pd.Series(newlabels,name='perturbed'))
        for before in tab.index:
            for after in tab.columns:transitions.append(dict(scenario=name,nominal=before,perturbed=after,opportunities=int(tab.loc[before,after])))
        for truth,sign in [('estimated_correct',-1),('estimated_wrong',1)]:
            src=f[f.role.eq('Batter')&~f.geometry_missing&f.oriented_margin.mul(sign).gt(buffer)]
            tr=src[src.split.eq('training')];te=src[src.split.eq('exploration')&(src.inning.le(3)|src.inning.ge(7))].copy()
            result,d=fit(tr,te);r=result.iloc[0].to_dict()
            for late in [0,1]:
                s=te[te.late.eq(late)];r['raw_'+('late' if late else 'early')]=s.attempt.mean();r['n_'+('late' if late else 'early')]=len(s)
            r.update(scenario=name,geometric_call=truth,radius_inches=radius,vertical_offset_inches=zoff,margin_offset_inches=offset,buffer_inches=buffer)
            rows.append(r)
    save('geometry_sensitivity',pd.DataFrame(rows));save('classification_transitions',pd.DataFrame(transitions))

def bounded(f):
    rows=[];models={};parameters={}
    for role in ['Batter','Defense']:
        for truth,sign in [('estimated_wrong',1),('estimated_correct',-1)]:
            s=f[f.role.eq(role)&~f.geometry_missing&f.oriented_margin.mul(sign).gt(.5)&(f.inning.le(3)|f.inning.ge(7))].copy()
            tr=s[s.split.eq('training')];te=s[s.split.eq('exploration')]
            b=PhaseFeatures(tr);x=b.transform(tr);m=RidgeLogit(x,tr.attempt,tr.game_pk,b.names,lam=10,player_start=b.start)
            z0,z1=b.transform(te,0),b.transform(te,1);p0,p1=m.predict(z0),m.predict(z1);delta=p1-p0
            gradient=np.asarray(z1.T@(p1*(1-p1))-z0.T@(p0*(1-p0))).ravel()/len(te)
            h=(x.T@sparse.diags(m.p*(1-m.p))@x).toarray()+np.diag(m.penalty);u=np.linalg.solve(h,gradient)
            influence=np.r_[(x@u)*(tr.attempt.to_numpy()-m.p),(delta-delta.mean())/len(te)]
            c=covariance(influence,pd.concat([tr,te],ignore_index=True));se=np.sqrt(c[0,0]);est=delta.mean()
            rows.append(dict(role=role,geometric_call=truth,early_standardized=p0.mean(),late_standardized=p1.mean(),estimate=est,se=se,ci_low=est-1.96*se,ci_high=est+1.96*se))
            models[(role,truth)]=(b,m)
            parameters[role+'_'+truth]=dict(names=b.names,coefficients=m.beta.tolist(),penalty=m.penalty.tolist(),training_n=len(tr))
    frame=pd.DataFrame(rows);save('bounded_logistic_reproduction',frame)
    old=pd.read_csv(OLD/'selected_branch_bounded_associations.csv');j=frame.merge(old,on=['role','geometric_call'],suffixes=('_new','_old'))
    assert np.allclose(j.estimate_new,j.estimate_old,atol=1e-10) and np.allclose(j.se_new,j.se_old,atol=1e-10)
    with (OUT/'frozen_training_bounded_models.pkl').open('wb') as stream:pickle.dump(models,stream,protocol=5)
    jsave('frozen_training_bounded_parameters',parameters)

def main():
    protect();f=pd.read_pickle(OUT/'validated_opportunities.pkl.gz');allowed(f)
    assert sha(OUT/'validated_opportunities.pkl.gz')==json.loads((OUT/'data_manifest.json').read_text())['sample_sha256']
    raw_rates(f);primary=main_models(f);print('Raw, fixed models, influence refits completed.',flush=True)
    diagnostics(*primary);stratification(f);print('Fixed exploratory diagnostic set completed.',flush=True)
    geometric_sensitivity(f);print('All ten prespecified geometry scenarios completed.',flush=True)
    bounded(f);protect();jsave('analysis_manifest',dict(status='completed',reserved_records_accessed=False,final_evaluation_executed=False,
        code_sha256=sha(Path(__file__)),design_sha256=sha(OUT/'validation_design.json')))
    print(pd.read_csv(OUT/'fixed_primary_and_secondary_models.csv')[['role','geometric_call','estimate','se','n','events']].to_string(index=False),flush=True)

if __name__=='__main__':main()
