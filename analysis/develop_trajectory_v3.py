"""Develop models exclusively in the original 603 training games; no final test.

Existing analyses and artifacts are immutable inputs. All writes use v3 paths.
"""
from pathlib import Path
import argparse
import gc
import hashlib
import json
import os
import pickle
import sqlite3
import numpy as np
import pandas as pd
from abs_inventory import KEY,CALLED,reconstruct
from prepare_trajectory_data import FIELDS
from defensive_inventory_methods import team_inventories,score_frozen_model
from trajectory_features import KINEMATIC,RELEASE,abs_geometry,trajectory
from analyze_trajectory import CONTROLS
from trajectory_audit_models import CONVENTIONAL,discrimination
from trajectory_development_models import (ALPHAS,FAMILIES,MULTIPLIERS,DevelopmentFeatures,
    NuisanceBundle,SurrogateDiagnostic,fit_logit,group_fold,losses,support)

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/trajectory_development_v3'
DATA=OUT/'training_opportunities.pkl.gz'
MODELS=['A_fixed','B_fixed','A_tuned','B_selected','C_direction','D_surrogate','E_residual']
COMPARISONS=[('A_fixed','B_fixed'),('A_tuned','B_selected'),('B_selected','C_direction'),
    ('B_selected','D_surrogate'),('D_surrogate','E_residual')]


def write_json(path,value):
    path.write_text(json.dumps(value,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(f,name):f.to_csv(OUT/(name+'.csv'),index=False)
def key_hash(f):return hashlib.sha256(f[KEY].to_csv(index=False).encode()).hexdigest()


def protect():
    files=list((ROOT/'results/trajectory_audit_v2').rglob('*'))+list((ROOT/'results/trajectory_research').rglob('*'))
    files+=list((ROOT/'reports/proposals/trajectory_revision').rglob('*'))+list((ROOT/'figures/trajectory_research').rglob('*'))
    files+=list((ROOT/'analysis').glob('*.py'))
    files+=[ROOT/'results/exploratory_directions/game_split.csv',ROOT/'results/exploratory_directions/location_model.json']
    files=[p for p in files if p.is_file() and not p.name.endswith('_v3.py') and p.name!='trajectory_development_models.py']
    return {str(p.relative_to(ROOT)):digest(p) for p in files}


def prepare():
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    ids=sorted(split.loc[split.split.eq('training'),'game_pk'].astype(int).tolist())
    excluded=set(split.loc[~split.split.eq('training'),'game_pk'])
    assert len(ids)==603 and not set(ids)&excluded
    save(split[split.split.eq('training')],'training_games')
    source=json.loads((ROOT/'analysis/.trajectory_cache/manifest.json').read_text())
    db=ROOT/'Data/MLB.sqlite';st=db.stat()
    assert (st.st_size,st.st_mtime_ns)==(source['source_size'],source['source_mtime_ns'])
    assert source['split_sha256']==digest(ROOT/'results/exploratory_directions/game_split.csv')
    if DATA.exists() and (OUT/'data_manifest.json').exists():
        cached=json.loads((OUT/'data_manifest.json').read_text())
        assert cached['training_file_sha256']==digest(DATA)
        assert cached['split_sha256']==source['split_sha256']
        assert (cached['source_size'],cached['source_mtime_ns'])==(st.st_size,st.st_mtime_ns)
        frame=pd.read_pickle(DATA)
        assert set(frame.game_pk)<=set(ids)
        print('Reusing fingerprint-verified training-only opportunities; no new source queries.',flush=True)
        return frame
    cols=list(dict.fromkeys(KEY+FIELDS+['release_extension','game_date','inning','inning_topbot','home_team','away_team',
        'batter','pitcher','fielder_2','description','balls','strikes','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b']))
    clause=" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    ledger=[]
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        def read(table,fields):
            assert table in ['pitches','abs_challenges','abs_games'] and not set(ids)&excluded
            sql='SELECT '+fields+' FROM '+table+clause
            frame=pd.read_sql_query(sql,c,params=ids)
            assert set(frame.game_pk)<=set(ids)
            ledger.append(dict(table=table,query=sql,game_parameters=ids,rows=len(frame),training_only=True))
            return frame
        raw=read('pitches',','.join(cols));a=read('abs_challenges','*');games=read('abs_games','*')
    assert games.has_abs.eq(1).all()
    assert a.groupby('game_pk').size().reindex(ids,fill_value=0).sort_index().equals(games.set_index('game_pk').n_challenges.sort_index())
    p,issues,linked=reconstruct(raw,a);assert issues.empty
    p=p[p.inning.le(9)&p.is_delivered_pitch].copy().reset_index(drop=True)
    d,b=team_inventories(p);p['def_inventory'],p['bat_inventory']=d.astype(int),b.astype(int)
    p['initial_strike']=p.human_call.eq('S');p['role']=np.where(p.initial_strike,'Batter','Defense')
    p['own_inventory']=p.bat_inventory.where(p.initial_strike,p.def_inventory)
    p['attempt']=p.is_overturned.notna().astype(int)
    p['eligible']=p.description.isin(CALLED)&p.own_inventory.ge(1)
    p['catcher_mismatch']=pd.MultiIndex.from_frame(p[KEY]).isin(pd.MultiIndex.from_frame(linked.loc[linked.catcher_abs.ne(linked.catcher),KEY]))
    fields=KINEMATIC+RELEASE+['plate_x','plate_z','sz_bot','sz_top']
    complete=p[fields].notna().all(axis=1)&np.isfinite(p[fields].fillna(0)).all(axis=1)&p.sz_top.gt(p.sz_bot)
    f=p[complete&p.eligible].copy().reset_index(drop=True)
    for column,values in abs_geometry(f.plate_x,f.plate_z,f.sz_bot,f.sz_top).items():f[column]=values.to_numpy()
    for column,values in trajectory(f).items():f[column]=values.to_numpy()
    f['motion_valid']=f.position_error_inches.le(.25)&f.time_plate.between(.1,1.2)&f.vy_plate.lt(0)&f.release_pos_y.between(45,61)
    f['location_score']=score_frozen_model(f,json.loads((ROOT/'results/exploratory_directions/location_model.json').read_text()))
    f['z_norm']=(f.plate_z-f.sz_bot)/(f.sz_top-f.sz_bot)
    f['phase']=((f.inning-1)//3).astype(int)
    f['score_diff']=(f.bat_score-f.fld_score).clip(-5,5)
    f['runners']=f[['on_1b','on_2b','on_3b']].notna().sum(axis=1)
    f['season_day']=(pd.to_datetime(f.game_date)-pd.Timestamp('2026-03-25')).dt.days/60
    f['tangent']=np.where(f.sector.isin(['left','right']),f.z_norm,f.plate_x/(17/12))
    tangent_bin=np.where(f.sector.isin(['left','right']),np.floor(f.z_norm/.15),np.floor(f.plate_x/.3))
    f['support_cell']=f.sector.astype(str)+'|'+np.floor(f.distance_inches).astype(str)+'|'+pd.Series(tangent_bin,index=f.index).astype(str)+'|'+f.stand.astype(str)+'|'+f.p_throws.astype(str)
    mask=f.motion_valid&~f.catcher_mismatch&~f.corner&~f.ambiguous_normal&f.location_score.between(.2,.8)
    f=f.loc[mask].dropna(subset=CONTROLS+['approach_out']).copy().reset_index(drop=True)
    assert len(f)==10122 and f.groupby('role').size().to_dict()=={'Batter':5166,'Defense':4956}
    # Strip review outcomes and post-review fields from the modeling data file.
    keep=list(dict.fromkeys(KEY+CONVENTIONAL+CONTROLS+['role','attempt','plate_x','plate_z','sz_top','sz_bot','z_norm',
        'distance_inches','sector','nx','nz','balls','strikes','own_inventory','phase','bat_inventory','def_inventory',
        'inning','support_cell','tangent','approach_out','human_call','location_score','batter','pitcher','catcher']))
    f=f[keep];assert set(f.game_pk)<=set(ids) and not f.duplicated(KEY).any()
    f.to_pickle(DATA,compression={'method':'gzip','mtime':0})
    write_json(OUT/'query_ledger.json',ledger)
    write_json(OUT/'data_manifest.json',dict(training_games=603,raw_events=len(raw),regulation_delivered=len(p),
        eligible=int(p.eligible.sum()),primary_opportunities=len(f),primary_events=int(f.attempt.sum()),
        training_file_sha256=digest(DATA),split_sha256=source['split_sha256'],
        source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,exploration_records_accessed=False,reserved_records_accessed=False))
    print('Prepared training-only opportunities:\n'+f.groupby('role').agg(n=('game_pk','size'),events=('attempt','sum'),games=('game_pk','nunique')).to_string(),flush=True)
    return f


def choose(path,kind):
    frame=path[path.kind.eq(kind)].copy()
    summary=frame.groupby(['family','alpha','multiplier'],as_index=False).agg(loss_sum=('loss_sum','sum'),n=('n','sum'),train_loss_sum=('train_loss_sum','sum'),train_n=('train_n','sum'))
    summary['logloss']=summary.loss_sum/summary.n;summary['train_logloss']=summary.train_loss_sum/summary.train_n
    minimum=summary.logloss.min();summary['within_tie']=summary.logloss.le(minimum+1e-5)
    candidates=summary[summary.within_tie].copy();candidates['complexity']=candidates.family.map({'A':-1,**{f:i for i,f in enumerate(FAMILIES)}})
    best=candidates.sort_values(['complexity','alpha','multiplier'],ascending=[True,False,False]).iloc[0]
    selected=dict(family=best.family,alpha=float(best.alpha),multiplier=float(best.multiplier),inner_logloss=float(best.logloss),minimum_inner_logloss=float(minimum))
    summary['selected']=(summary.family.eq(best.family)&summary.alpha.eq(best.alpha)&summary.multiplier.eq(best.multiplier))
    return selected,summary


def tune(pool,salt,label):
    records=[]
    folds=pool.game_pk.map(lambda g:group_fold(g,salt,3)).to_numpy()
    for fold in range(3):
        tr,va,cells=support(pool.loc[folds!=fold],pool.loc[folds==fold])
        assert set(tr.game_pk).isdisjoint(set(va.game_pk))
        if len(tr)<100 or len(va)<30:raise ValueError('Insufficient prespecified inner-fold support')
        nuisance=NuisanceBundle(tr)
        for family in ['A']+FAMILIES:
            bb=DevelopmentFeatures(tr,family,nuisance if family=='surrogate' else None)
            x,z=bb.x_train,bb.baseline(va)
            for mult in ([1.] if family=='A' else MULTIPLIERS):
                initial=None
                for alpha in reversed(ALPHAS):
                    fit=fit_logit(x,tr.attempt,alpha,bb.extra_start,mult,initial=initial);initial=fit.beta
                    records.append(dict(context=label,inner_fold=fold,kind='A' if family=='A' else 'B',family=family,
                        alpha=alpha,multiplier=mult,loss_sum=float(losses(va.attempt,fit.predict(z)).sum()),n=len(va),
                        train_loss_sum=float(losses(tr.attempt,fit.predict(x)).sum()),train_n=len(tr),
                        train_events=int(tr.attempt.sum()),validation_events=int(va.attempt.sum()),
                        train_games=tr.game_pk.nunique(),validation_games=va.game_pk.nunique(),
                        fit_game_hash=hashlib.sha256(','.join(map(str,sorted(tr.game_pk.unique()))).encode()).hexdigest(),
                        held_game_hash=hashlib.sha256(','.join(map(str,sorted(va.game_pk.unique()))).encode()).hexdigest()))
    path=pd.DataFrame(records)
    a,pa=choose(path,'A');b,pb=choose(path,'B')
    pa['kind']='A';pb['kind']='B';summary=pd.concat([pa,pb],ignore_index=True);summary['context']=label
    return a,b,path,summary


def fitted_pipeline(train,test,selection_a,selection_b,include_legacy=True):
    nuisance=NuisanceBundle(train)
    aa=DevelopmentFeatures(train,'A')
    bb=DevelopmentFeatures(train,selection_b['family'],nuisance if selection_b['family']=='surrogate' else None)
    dd=SurrogateDiagnostic(bb,train,nuisance)
    models={};pred={};details=[]
    specs=[('A_tuned',aa.x_train,aa.baseline(test),aa.extra_start,selection_a,None),
        ('B_selected',bb.x_train,bb.baseline(test),bb.extra_start,selection_b,None),
        ('C_direction',bb.c_train,bb.augmented(test),bb.extra_start,selection_b,None),
        ('D_surrogate',dd.x_train,dd.baseline(test),bb.extra_start,selection_b,None),
        ('E_residual',dd.c_train,dd.augmented(test),bb.extra_start,selection_b,None)]
    if include_legacy:
        old=DevelopmentFeatures(train,'spline')
        specs += [('A_fixed',aa.x_train,aa.baseline(test),aa.extra_start,dict(alpha=0.,multiplier=1.),10.),
            ('B_fixed',old.x_train,old.baseline(test),old.extra_start,dict(alpha=0.,multiplier=1.),10.)]
    for name,x,z,start,selection,fixed in specs:
        fit=fit_logit(x,train.attempt,selection['alpha'],start,selection['multiplier'],fixed_lambda=fixed)
        pred[name]=fit.predict(z);models[name]=fit
        details.append(dict(model=name,parameters=x.shape[1],effective_df=fit.effective_df(x),
            train_logloss=float(losses(train.attempt,fit.predict(x)).mean()),iterations=fit.iterations,
            gradient_max=fit.gradient_max,alpha=selection['alpha'],multiplier=selection['multiplier'],
            direction_coefficient=float(fit.beta[-1]) if name in ['C_direction','E_residual'] else 0.,
            physical_residual_scale=bb.motion_scale if name=='C_direction' else dd.motion_scale if name=='E_residual' else None))
    out=test[KEY+['role','attempt','human_call','sector','support_cell','pitch_type','stand','p_throws','balls','strikes',
        'own_inventory','distance_inches','tangent','approach_out']+CONVENTIONAL+['release_speed']].copy()
    for name,p in pred.items():out[name]=p
    out['g_direction']=nuisance.full.predict(test)
    out['g_residual']=out.approach_out-out.g_direction
    gkeys=['sector','stand','p_throws','pitch_type']
    temp=train[gkeys].copy();temp['g_residual']=train.approach_out.to_numpy()-nuisance.oof
    med=temp.groupby(gkeys).g_residual.median().rename('training_residual_median').reset_index()
    out=out.merge(med,on=gkeys,how='left',validate='many_to_one')
    return out,pd.DataFrame(details),dict(A=aa,B=bb,D=dd,models=models,nuisance=nuisance)


def score_frames(pred,context):
    result=[];gains=[]
    for role in ['Batter','Defense','Combined']:
        f=pred if role=='Combined' else pred[pred.role.eq(role)]
        if f.empty:continue
        for model in MODELS:
            if model not in f:continue
            p=f[model].to_numpy();y=f.attempt.to_numpy()
            result.append(dict(context=context,role=role,model=model,n=len(f),events=int(y.sum()),games=f.game_pk.nunique(),
                logloss=float(losses(y,p).mean()),brier=float(np.mean((p-y)**2)),**discrimination(y,p)))
        for lo,hi in COMPARISONS:
            if lo not in f or hi not in f:continue
            delta=losses(f.attempt,f[lo])-losses(f.attempt,f[hi])
            gains.append(dict(context=context,role=role,comparison=lo+'_to_'+hi,n=len(f),events=int(f.attempt.sum()),games=f.game_pk.nunique(),
                logloss_gain=float(delta.mean()),brier_gain=float(np.mean((f[lo]-f.attempt)**2-(f[hi]-f.attempt)**2))))
    return pd.DataFrame(result),pd.DataFrame(gains)


def observed_pairs(train,pred,repeat,fold):
    if repeat!=0:return []
    fields=CONVENTIONAL+['release_speed']
    x=train[fields].to_numpy(dtype=float);med=np.nanmedian(x,axis=0)
    scale=np.maximum(np.nanstd(x,axis=0),1e-6)
    v=pred[fields].to_numpy(dtype=float);v=(np.where(np.isfinite(v),v,med)-med)/scale
    work=pred.copy().reset_index(drop=True);work['pos']=np.arange(len(work))
    keys=['sector','stand','p_throws','pitch_type','balls','strikes','own_inventory']
    pairs=[]
    for _,sub in work.groupby(keys):
        high=sub[sub.g_residual.gt(sub.training_residual_median)].sort_values(KEY)
        low=sub[sub.g_residual.le(sub.training_residual_median)].sort_values(KEY)
        available=set(low.index)
        for ih,rh in high.iterrows():
            candidates=[]
            for il in sorted(available):
                rl=work.loc[il]
                diff=np.abs(v[ih]-v[il])
                if diff.max()>.5 or abs(rh.distance_inches-rl.distance_inches)>.25 or abs(rh.tangent-rl.tangent)>.15:continue
                candidates.append((float(np.square(diff).sum()),il))
            if not candidates:continue
            _,il=min(candidates);available.remove(il);rl=work.loc[il]
            pairs.append(dict(repeat=repeat,fold=fold,role=rh.role,high_game=int(rh.game_pk),low_game=int(rl.game_pk),
                high_at_bat=int(rh.at_bat_number),high_pitch=int(rh.pitch_number),low_at_bat=int(rl.at_bat_number),low_pitch=int(rl.pitch_number),
                high_y=int(rh.attempt),low_y=int(rl.attempt),high_pB=float(rh.B_selected),low_pB=float(rl.B_selected),
                residual_direction_difference=float(rh.g_residual-rl.g_residual),physical_direction_difference=float(rh.approach_out-rl.approach_out),
                residual_outcome_difference=float((rh.attempt-rh.B_selected)-(rl.attempt-rl.B_selected)),
                maximum_standardized_conventional_difference=float(np.abs(v[ih]-v[il]).max()),
                signed_distance_difference=float(abs(rh.distance_inches-rl.distance_inches)),tangent_difference=float(abs(rh.tangent-rl.tangent))))
    return pairs


def nested_cv(f):
    predictions=[];all_paths=[];all_candidates=[];selection=[];details=[];pairs=[];splits=[];pilot={}
    for repeat in range(2):
        assignments={int(g):group_fold(g,f'v3-outer-{repeat}',5) for g in sorted(f.game_pk.unique())}
        for fold in range(5):
            held=f.game_pk.map(assignments).eq(fold)
            tr_raw=f[~held];va_raw=f[held]
            print(f'Nested repeat {repeat+1}/2 fold {fold+1}/5: tuning on fitting games only',flush=True)
            for role in ['Batter','Defense']:
                pool=tr_raw[tr_raw.role.eq(role)].copy();val=va_raw[va_raw.role.eq(role)].copy()
                sel_a,sel_b,path,candidates=tune(pool,f'v3-inner-{repeat}-{fold}',f'outer_{repeat}_{fold}_{role}')
                train,test,cells=support(pool,val)
                assert set(train.game_pk).isdisjoint(set(test.game_pk))
                out,detail,packet=fitted_pipeline(train,test,sel_a,sel_b)
                out['repeat']=repeat;out['fold']=fold;predictions.append(out)
                detail['repeat']=repeat;detail['fold']=fold;detail['role']=role;details.append(detail)
                all_paths.append(path);all_candidates.append(candidates)
                selection.append(dict(repeat=repeat,fold=fold,role=role,A_alpha=sel_a['alpha'],
                    **{f'B_{k}':v for k,v in sel_b.items()},train_n=len(train),train_events=int(train.attempt.sum()),
                    train_games=train.game_pk.nunique(),validation_n=len(test),validation_events=int(test.attempt.sum()),
                    validation_games=test.game_pk.nunique(),excluded_validation_rows=len(val)-len(test),
                    train_key_hash=key_hash(train),validation_key_hash=key_hash(test)))
                splits.append(dict(repeat=repeat,fold=fold,role=role,fit_games=sorted(train.game_pk.unique().tolist()),
                    validation_games=sorted(test.game_pk.unique().tolist()),retained_cells=cells))
                pairs+=observed_pairs(train,out,repeat,fold)
                if repeat==0 and fold==0:
                    pilot[role]=dict(train=train,test=test,selection_a=sel_a,selection_b=sel_b,fixed_predictions=out)
            save(pd.concat(all_paths,ignore_index=True),'inner_fold_paths')
            save(pd.concat(all_candidates,ignore_index=True),'inner_candidate_scores')
            save(pd.DataFrame(selection),'outer_selections');save(pd.concat(details,ignore_index=True),'outer_fit_stability')
            pd.concat(predictions,ignore_index=True).to_csv(OUT/'nested_oof_predictions.csv.gz',index=False,compression='gzip')
    save(pd.DataFrame(pairs),'observed_matched_pairs')
    write_json(OUT/'outer_split_audit.json',splits)
    scores=[];gains=[];boundary=[]
    all_pred=pd.concat(predictions,ignore_index=True)
    for repeat in range(2):
        pp=all_pred[all_pred['repeat'].eq(repeat)]
        s,g=score_frames(pp,f'repeat_{repeat}');scores.append(s);gains.append(g)
        for region,mask in [('within_half_inch',pp.distance_inches.abs().le(.5)),('outside_half_inch',pp.distance_inches.abs().gt(.5))]:
            _,gg=score_frames(pp[mask],f'repeat_{repeat}_{region}');boundary.append(gg)
        for fold in range(5):
            s,g=score_frames(pp[pp.fold.eq(fold)],f'repeat_{repeat}_fold_{fold}');scores.append(s);gains.append(g)
    save(pd.concat(scores,ignore_index=True),'nested_performance');save(pd.concat(gains,ignore_index=True),'nested_paired_gains')
    save(pd.concat(boundary,ignore_index=True),'frozen_prediction_boundary_diagnostics')
    return pilot


def bootstrap_uncertainty(pilot):
    rng=np.random.default_rng(2202026+3100)
    rows=[];selections=[]
    fixed=pd.concat([p['fixed_predictions'] for p in pilot.values()],ignore_index=True)
    fit_games=sorted(set().union(*(set(p['train'].game_pk) for p in pilot.values())))
    eval_games=sorted(fixed.game_pk.unique())
    save(pd.DataFrame({'game_pk':fit_games}),'bootstrap_fitting_games')
    save(pd.DataFrame({'game_pk':eval_games}),'bootstrap_validation_games')
    for rep in range(100):
        counts=rng.multinomial(len(fit_games),np.full(len(fit_games),1/len(fit_games)))
        multiplicity=dict(zip(fit_games,counts))
        eval_counts=rng.multinomial(len(eval_games),np.full(len(eval_games),1/len(eval_games)))
        eval_weights=dict(zip(eval_games,eval_counts))
        predictions=[]
        for role,p in pilot.items():
            tr=p['train'];boot=tr.iloc[np.repeat(np.arange(len(tr)),tr.game_pk.map(multiplicity).to_numpy(dtype=int))].copy().reset_index(drop=True)
            a,b,_,_=tune(boot,'v3-bootstrap-inner',f'bootstrap_{rep}_{role}')
            out,detail,_=fitted_pipeline(boot,p['test'],a,b,include_legacy=False)
            predictions.append(out)
            c=detail[detail.model.eq('C_direction')].iloc[0]
            selections.append(dict(replication=rep,role=role,A_alpha=a['alpha'],**{f'B_{k}':v for k,v in b.items()},
                C_coefficient=c.direction_coefficient,C_residual_scale=c.physical_residual_scale,
                fitting_unique_games=boot.game_pk.nunique(),fitting_n=len(boot)))
        trained=pd.concat(predictions,ignore_index=True)
        for role in ['Batter','Defense','Combined']:
            fitted=trained if role=='Combined' else trained[trained.role.eq(role)]
            frozen=fixed if role=='Combined' else fixed[fixed.role.eq(role)]
            for lo,hi in COMPARISONS[1:]:
                dfit=losses(fitted.attempt,fitted[lo])-losses(fitted.attempt,fitted[hi])
                dfix=losses(frozen.attempt,frozen[lo])-losses(frozen.attempt,frozen[hi])
                wf=fitted.game_pk.map(eval_weights).to_numpy();w0=frozen.game_pk.map(eval_weights).to_numpy()
                for mode,value in [('refit_only',float(dfit.mean())),('evaluation_only',float(np.average(dfix,weights=w0))),
                    ('refit_and_evaluation',float(np.average(dfit,weights=wf)))]:
                    rows.append(dict(replication=rep,role=role,comparison=lo+'_to_'+hi,mode=mode,logloss_gain=value))
        if (rep+1)%5==0:
            print(f'Paired training-game bootstrap {rep+1}/100: selection and transforms refitted',flush=True)
            save(pd.DataFrame(rows),'pilot_bootstrap_draws');save(pd.DataFrame(selections),'pilot_bootstrap_selections')
    frame=pd.DataFrame(rows)
    summary=frame.groupby(['role','comparison','mode']).logloss_gain.agg(mean='mean',sd='std',low=lambda x:x.quantile(.025),high=lambda x:x.quantile(.975),positive_fraction=lambda x:float(x.gt(0).mean())).reset_index()
    save(summary,'pilot_bootstrap_summary')


def complexity_analysis(f):
    """Outer validation of every predeclared family with INNER-selected penalties.

    This comparison diagnoses complexity; it never chooses the final family.
    """
    candidates=pd.read_csv(OUT/'inner_candidate_scores.csv')
    rows=[];predictions=[]
    for repeat in range(2):
        folds=f.game_pk.map(lambda g:group_fold(g,f'v3-outer-{repeat}',5))
        for fold in range(5):
            for role in ['Batter','Defense']:
                pool=f[folds.ne(fold)&f.role.eq(role)];validation=f[folds.eq(fold)&f.role.eq(role)]
                train,test,_=support(pool,validation);nuisance=NuisanceBundle(train)
                for family in FAMILIES:
                    path=candidates[candidates.context.eq(f'outer_{repeat}_{fold}_{role}')&candidates.family.eq(family)]
                    selection,_=choose(path,'B')
                    bb=DevelopmentFeatures(train,family,nuisance if family=='surrogate' else None)
                    fit=fit_logit(bb.x_train,train.attempt,selection['alpha'],bb.extra_start,selection['multiplier'])
                    p=fit.predict(bb.baseline(test))
                    rows.append(dict(repeat=repeat,fold=fold,role=role,family=family,alpha=selection['alpha'],
                        multiplier=selection['multiplier'],n=len(test),events=int(test.attempt.sum()),
                        loss_sum=float(losses(test.attempt,p).sum()),train_logloss=float(losses(train.attempt,fit.predict(bb.x_train)).mean()),
                        effective_df=fit.effective_df(bb.x_train),parameters=bb.x_train.shape[1]))
                    frame=test[KEY+['role','attempt']].copy();frame['prediction']=p
                    frame['repeat']=repeat;frame['fold']=fold;frame['family']=family;predictions.append(frame)
    save(pd.DataFrame(rows),'complexity_outer_metrics')
    pd.concat(predictions,ignore_index=True).to_csv(OUT/'complexity_oof_predictions.csv.gz',index=False,compression='gzip')


def final_training(f):
    selected=[];paths=[];summaries=[];diagnostics=[];packets={}
    for role in ['Batter','Defense']:
        raw=f[f.role.eq(role)].copy()
        a,b,path,summary=tune(raw,'v3-final-training-inner',f'final_training_{role}')
        train,_,cells=support(raw,raw)
        out,detail,packet=fitted_pipeline(train,train,a,b)
        # These predictions are in-sample and are NOT evaluated as generalization.
        packet['support_cells']=cells;packet['selection_a']=a;packet['selection_b']=b
        packet['training_key_hash']=key_hash(train)
        packets[role]=packet
        selected.append(dict(role=role,training_n=len(train),training_events=int(train.attempt.sum()),training_games=train.game_pk.nunique(),
            A_alpha=a['alpha'],**{f'B_{k}':v for k,v in b.items()},support_cells=len(cells),training_key_hash=key_hash(train)))
        paths.append(path);summaries.append(summary)
        detail['role']=role;diagnostics.append(detail)
    with (OUT/'frozen_training_models.pkl').open('wb') as stream:pickle.dump(packets,stream,protocol=5)
    save(pd.DataFrame(selected),'final_training_selections');save(pd.concat(paths,ignore_index=True),'final_training_inner_paths')
    save(pd.concat(summaries,ignore_index=True),'final_training_candidate_scores');save(pd.concat(diagnostics,ignore_index=True),'final_training_fit_details')
    # Exact coefficient/penalty lists complement the self-contained transform pickle.
    write_json(OUT/'frozen_model_parameters.json',{role:dict(selection=p['selection_b'],
        names_B=p['B'].names,names_C=p['B'].names+['physical_approach_residual'],
        coefficients_B=p['models']['B_selected'].beta.tolist(),coefficients_C=p['models']['C_direction'].beta.tolist(),
        penalties_B=p['models']['B_selected'].penalty.tolist(),penalties_C=p['models']['C_direction'].penalty.tolist(),
        motion_beta=p['B'].motion_beta.tolist(),motion_scale=p['B'].motion_scale,
        support_cells=p['support_cells'],training_key_hash=p['training_key_hash']) for role,p in packets.items()})


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--stage',choices=['all','prepare','nested','complexity','bootstrap','final'],default='all');args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    design=OUT/'development_design.json';assert design.exists()
    original_path=OUT/'original_file_hashes.json'
    protected=protect()
    if original_path.exists():assert json.loads(original_path.read_text())==protected
    else:write_json(original_path,protected)
    if args.stage in ['all','prepare']:f=prepare()
    else:
        f=pd.read_pickle(DATA);m=json.loads((OUT/'data_manifest.json').read_text());assert digest(DATA)==m['training_file_sha256']
    assert set(f.game_pk)<=set(pd.read_csv(OUT/'training_games.csv').game_pk)
    if args.stage in ['all','nested']:
        pilot=nested_cv(f)
        with (OUT/'bootstrap_pilot.pkl').open('wb') as stream:pickle.dump(pilot,stream,protocol=5)
    if args.stage in ['all','complexity']:complexity_analysis(f)
    if args.stage in ['all','bootstrap']:
        if args.stage=='bootstrap':
            with (OUT/'bootstrap_pilot.pkl').open('rb') as stream:pilot=pickle.load(stream)
        bootstrap_uncertainty(pilot)
    if args.stage in ['all','final']:final_training(f)
    assert protect()==protected,'An existing project file changed'
    source=json.loads((OUT/'data_manifest.json').read_text());st=(ROOT/'Data/MLB.sqlite').stat()
    assert (st.st_size,st.st_mtime_ns)==(source['source_size'],source['source_mtime_ns'])
    write_json(OUT/'run_manifest.json',dict(stage=args.stage,training_games_only=True,exploration_records_accessed=False,
        reserved_records_accessed=False,source_unchanged=True,original_files_unchanged=True,
        design_sha256=digest(design),training_file_sha256=digest(DATA),
        completed_stages=[stage for stage,path in {'prepare':DATA,'nested':OUT/'nested_paired_gains.csv',
            'complexity':OUT/'complexity_outer_metrics.csv','bootstrap':OUT/'pilot_bootstrap_summary.csv',
            'final':OUT/'frozen_training_models.pkl'}.items() if path.exists()],
        versions={name:__import__(name).__version__ for name in ['numpy','pandas','scipy','patsy']},
        code_hashes={str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),ROOT/'analysis/trajectory_development_models.py']}))
    print('Completed v3 stage '+args.stage+'; source and prior artifacts unchanged.',flush=True)


if __name__=='__main__':main()
