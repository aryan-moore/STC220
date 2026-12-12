"""Fit on existing training games; evaluate on exploration games only."""
from pathlib import Path
import json
import hashlib
import numpy as np
import pandas as pd
from scipy import sparse
from abs_inventory import KEY
from trajectory_models import Features,RidgeLogit,risk_contrast,paired_metrics
from trajectory_features import trajectory,abs_geometry,PLATE_Y
from inspect_abs import write_json

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/trajectory_research';CACHE=ROOT/'analysis/.trajectory_cache'
CONTROLS=['release_speed','pitch_type','stand','p_throws','score_diff','outs_when_up','runners','season_day']


def save(f,name):f.to_csv(OUT/(name+'.csv'),index=False)


def supported_data(f,mask):
    """Feature-only support; same rule for every prespecified variant."""
    f=f.loc[mask].dropna(subset=CONTROLS+['approach_out']).copy()
    f['distance_bin']=np.floor(f.distance_inches)
    f['tangent_bin']=np.where(f.sector.isin(['left','right']),np.floor(f.z_norm/.15),np.floor(f.plate_x/.3))
    f['support_cell']=f.sector.astype(str)+'|'+f.distance_bin.astype(str)+'|'+f.tangent_bin.astype(str)+'|'+f.stand.astype(str)+'|'+f.p_throws.astype(str)
    tr=f[f.split.eq('training')];te=f[f.split.eq('exploration')]
    tn=tr.groupby('support_cell').agg(n=('game_pk','size'),g=('game_pk','nunique'))
    en=te.groupby('support_cell').agg(n=('game_pk','size'),g=('game_pk','nunique'))
    q=tr.groupby('support_cell').approach_out.quantile([.25,.75]).unstack()
    t=tn.add_suffix('_train').join(en.add_suffix('_test')).join(q)
    good=t.index[t.n_train.ge(15)&t.g_train.ge(5)&t.n_test.ge(30)&t.g_test.ge(5)&(t[.75]-t[.25]).ge(.1)]
    return f[f.support_cell.isin(good)].copy()


def local_effect_targets(train,test,feature):
    keys=['support_cell','pitch_type']
    tn=train.groupby(keys).agg(n=('game_pk','size'),g=('game_pk','nunique'))
    en=test.groupby(keys).agg(n=('game_pk','size'),g=('game_pk','nunique'))
    q=train.groupby(keys)[feature].quantile([.1,.25,.5,.75,.9]).unstack()
    q.columns=['q10','q25','q50','q75','q90']
    physical=train.groupby(keys).approach_out.quantile([.25,.75]).unstack()
    physical_iqr=(physical[.75]-physical[.25]).rename('physical_iqr')
    table=tn.add_suffix('_train').join(en.add_suffix('_test')).join(q).join(physical_iqr)
    good=table.n_train.ge(10)&table.g_train.ge(3)&table.n_test.ge(15)&table.g_test.ge(3)&table.physical_iqr.ge(.05)
    # Physical approach variability was checked independently in support cells;
    # do not require an outcome or an arbitrary alternate-feature effect size.
    return test.merge(table.loc[good,q.columns].reset_index(),on=keys,how='inner',validate='many_to_one')


def calibration(f,pred,role,variant,which):
    frame=pd.DataFrame(dict(game_pk=f.game_pk.to_numpy(),y=f.attempt.to_numpy(),p=pred))
    frame['bin']=pd.cut(frame.p,[0,.01,.02,.05,.1,.2,.3,.5,.7,1],include_lowest=True).astype(str)
    result=frame.groupby('bin').agg(pitches=('y','size'),games=('game_pk','nunique'),predicted=('p','mean'),observed=('y','mean')).reset_index()
    result['role'],result['variant'],result['model']=role,variant,which
    return result


def coefficient_influence(model,builder,physical_step=.1):
    g=np.zeros(len(model.beta));g[-1]=physical_step/builder.motion_scale
    influence=model.influence(g)
    estimate=float(model.beta[-1]*physical_step/builder.motion_scale)
    se=float(np.sqrt(len(influence)/(len(influence)-1)*np.square(influence).sum()))
    return dict(log_odds_per_0p1=estimate,se=se,ci_low=estimate-1.96*se,ci_high=estimate+1.96*se),influence


def main():
    manifest=json.loads((CACHE/'manifest.json').read_text());db=ROOT/'Data/MLB.sqlite';st=db.stat()
    assert (st.st_size,st.st_mtime_ns)==(manifest['source_size'],manifest['source_mtime_ns'])
    f=pd.read_pickle(CACHE/'prepared.pkl.gz')
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    assert not set(f.game_pk)&set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert manifest['split_sha256']==hashlib.sha256((ROOT/'results/exploratory_directions/game_split.csv').read_bytes()).hexdigest()
    variants=[
        dict(name='Location_context',types=False,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Primary_type_speed',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Player_shrinkage',types=True,players=True,rich=False,lam=10,feature='approach_out'),
        dict(name='Richer_location',types=True,players=False,rich=True,lam=10,feature='approach_out'),
        dict(name='Weaker_ridge',types=True,players=False,rich=False,lam=1,feature='approach_out'),
        dict(name='Exclude_uncertain_half_inch',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Radius_min',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Radius_max',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Plane_minus_0p2ft',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Plane_plus_0p2ft',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Include_corners',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Uncertainty_10_90',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Exclude_possible_position',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Correct_initial_calls',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Catcher_attempts_only',types=True,players=False,rich=False,lam=10,feature='approach_out'),
        dict(name='Horizontal_angle',types=True,players=False,rich=False,lam=10,feature='haa_deg'),
        dict(name='Vertical_angle',types=True,players=False,rich=False,lam=10,feature='vaa_deg'),
        dict(name='Late_direction_change',types=True,players=False,rich=False,lam=10,feature='direction_change_10ft'),
        dict(name='Reported_pfx_x',types=True,players=False,rich=False,lam=10,feature='pfx_x'),
        dict(name='Reported_pfx_z',types=True,players=False,rich=False,lam=10,feature='pfx_z')]
    write_json(OUT/'model_specifications.json',dict(variants=variants,primary='Primary_type_speed',normalization='Training only',
        failure_branch='Conditional failure is nearly a deterministic function of official location/ruling; evaluate its geometry classification and raw rates, rather than attributing a residual perception effect to trajectory.'))
    effects=[];metrics=[];cal=[];diagnostics=[];coefs=[];predictions=[];curves=[];primary_ifs={};primary_predictions=[]
    for spec in variants:
        name=spec['name'];feature=spec['feature']
        for role in ['Batter','Defense']:
            if name=='Catcher_attempts_only' and role=='Batter':continue
            data=f[f.role.eq(role)].copy()
            if name in ['Radius_min','Radius_max']:
                radius=9/(2*np.pi) if name=='Radius_min' else 9.25/(2*np.pi)
                geo=abs_geometry(data.plate_x,data.plate_z,data.sz_bot,data.sz_top,radius)
                for c in ['distance_inches','nx','nz','sector','corner','ambiguous_normal']:data[c]=geo[c].to_numpy()
                data['approach_out']=trajectory(data).approach_out
            if name in ['Plane_minus_0p2ft','Plane_plus_0p2ft']:
                offset=-.2 if name=='Plane_minus_0p2ft' else .2
                data['approach_out']=trajectory(data,PLATE_Y+offset).approach_out
            mask=data.eligible&data.motion_valid&~data.catcher_mismatch&~data.ambiguous_normal&data.location_score.between(.2,.8)&~data.corner
            if name=='Include_corners':mask=data.eligible&data.motion_valid&~data.catcher_mismatch&~data.ambiguous_normal&data.location_score.between(.2,.8)
            if name=='Uncertainty_10_90':mask=data.eligible&data.motion_valid&~data.catcher_mismatch&~data.ambiguous_normal&data.location_score.between(.1,.9)&~data.corner
            if name=='Exclude_uncertain_half_inch':mask&=data.distance_inches.abs().gt(.5)
            if name=='Exclude_possible_position':mask&=~data.possible_position_pitching
            if name=='Correct_initial_calls':mask&=~data.wrong_reference&data.distance_inches.abs().gt(.5)
            if name=='Catcher_attempts_only':mask&=~data.challenging_player_type.eq('pitcher')
            data=supported_data(data,mask&data[feature].notna())
            train=data[data.split.eq('training')].copy();test=data[data.split.eq('exploration')].copy()
            print(f"{name} / {role}: train {len(train):,} ({int(train.attempt.sum())} attempts), evaluate {len(test):,}",flush=True)
            if len(train)<400 or train.attempt.sum()<30 or len(test)<500:
                diagnostics.append(dict(variant=name,role=role,status='insufficient support',n_train=len(train),n_test=len(test)))
                continue
            builder=Features(train,type_speed=spec['types'],players=spec['players'],rich=spec['rich'],feature=feature)
            x0=builder.transform(train,trajectory=False);x1=builder.transform(train)
            z0=builder.transform(test,trajectory=False);z1=builder.transform(test)
            player_start=len(builder.base_names) if spec['players'] else None
            baseline=RidgeLogit(x0,train.attempt,train.game_pk,builder.names[:-1],spec['lam'],player_start)
            model=RidgeLogit(x1,train.attempt,train.game_pk,builder.names,spec['lam'],player_start)
            p0,p1=baseline.predict(z0),model.predict(z1)
            result=paired_metrics(test,p0,p1);result.update(variant=name,role=role,training_pitches=len(train),training_attempts=int(train.attempt.sum()),parameters=len(model.beta))
            # Only the predeclared combined primary comparison receives a p-value.
            result.pop('primary_normal_p',None);metrics.append(result)
            target=local_effect_targets(train,test,feature)
            if len(target)>=100:
                effect,trif,teif=risk_contrast(model,builder,target,target.q25,target.q75)
                effect.update(variant=name,role=role,feature=feature,evaluation_attempts=int(target.attempt.sum()),parameters=len(model.beta))
                effects.append(effect)
            else:
                diagnostics.append(dict(variant=name,role=role,status='within-type effect target insufficient',n_effect=len(target)))
            coefficient,coef_if=coefficient_influence(model,builder)
            coefficient.update(variant=name,role=role,feature=feature)
            coefs.append(coefficient)
            diagnostics.append(dict(variant=name,role=role,status='converged',baseline_iterations=baseline.iterations,trajectory_iterations=model.iterations,
                max_gradient=model.gradient_max,trajectory_scale=builder.motion_scale,parameters=len(model.beta),training_pitches=len(train),training_games=train.game_pk.nunique(),evaluation_pitches=len(test),evaluation_games=test.game_pk.nunique()))
            if name=='Primary_type_speed':
                primary_ifs[role]=coef_if
                pred=test[KEY+['role','attempt','is_overturned','challenging_player_type','distance_inches','estimated_wrong','approach_out','support_cell','pitch_type']].copy()
                pred['baseline_prediction'],pred['trajectory_prediction']=p0,p1
                primary_predictions.append(pred)
                cal.extend([calibration(test,p0,role,name,'Baseline'),calibration(test,p1,role,name,'Trajectory')])
                write_json(OUT/f'primary_model_{role.lower()}.json',dict(variant=name,role=role,feature=feature,parameters=len(model.beta),
                    coefficients=dict(zip(builder.names,model.beta)),ridge_lambda=spec['lam'],trajectory_scale=builder.motion_scale,
                    trajectory_location_beta=builder.motion_beta.tolist(),feature_mean=builder.mean.tolist(),feature_scale=builder.scale.tolist(),
                    spline_x_knots=builder.sx.knots,spline_z_knots=builder.sz.knots,spline_distance_knots=builder.sd.knots,
                    support_cells=train.support_cell.nunique(),training_games=train.game_pk.nunique(),status='converged'))
                if len(target)>=100:
                    # Model-adjusted curve: change only the local within-type trajectory percentile.
                    for q in ['q10','q25','q50','q75','q90']:
                        pcurve=model.predict(builder.transform(target,override=target[q]))
                        curves.append(dict(role=role,kind='Adjusted',percentile=int(q[1:]),rate=pcurve.mean(),pitches=len(target)))
                    ranks=[]
                    for r in target[['approach_out','q10','q25','q50','q75','q90']].itertuples(index=False,name=None):
                        ranks.append(np.interp(r[0],r[1:],[.1,.25,.5,.75,.9]))
                    target['approach_percentile']=np.asarray(ranks)*100
                    target['rank_bin']=pd.cut(target.approach_percentile,[0,20,40,60,80,100],include_lowest=True,labels=[10,30,50,70,90])
                    for b,sub in target.groupby('rank_bin',observed=True):
                        rate=sub.attempt.mean();g=sub.groupby('game_pk').attempt.agg(['sum','size'])
                        influence=(g['sum']-rate*g['size'])/len(sub)
                        se=np.sqrt(len(g)/(len(g)-1)*np.square(influence).sum())
                        curves.append(dict(role=role,kind='Observed',percentile=int(b),rate=rate,ci_low=rate-1.96*se,ci_high=rate+1.96*se,pitches=len(sub)))
            # Write progress so a failed later sensitivity cannot hide finished fits.
            save(pd.DataFrame(effects),'marginal_effects');save(pd.DataFrame(metrics),'predictive_performance');save(pd.DataFrame(diagnostics),'fit_diagnostics')
    save(pd.DataFrame(coefs),'trajectory_coefficients')
    save(pd.concat(cal,ignore_index=True),'calibration')
    save(pd.DataFrame(curves),'observed_adjusted_rates')
    pred=pd.concat(primary_predictions,ignore_index=True)
    pred.to_csv(OUT/'primary_exploration_predictions.csv.gz',index=False,compression='gzip')
    joint=paired_metrics(pred,pred.baseline_prediction,pred.trajectory_prediction)
    joint['comparison']='Combined primary: type/speed baseline versus plus approach, held-out exploration games'
    write_json(OUT/'primary_predictive_test.json',joint)
    left,right=primary_ifs['Batter'].align(primary_ifs['Defense'],join='outer',fill_value=0)
    c=pd.DataFrame(coefs);c=c[c.variant.eq('Primary_type_speed')].set_index('role')
    difference=float(c.loc['Defense','log_odds_per_0p1']-c.loc['Batter','log_odds_per_0p1'])
    inf=right-left;se=float(np.sqrt(len(inf)/(len(inf)-1)*np.square(inf).sum()))
    write_json(OUT/'role_interaction.json',dict(contrast='Defense minus batter log-odds slope per +0.1 inch/ft outward approach',estimate=difference,se=se,ci_low=difference-1.96*se,ci_high=difference+1.96*se,
        games=len(inf),interpretation='Explicit interaction with shared-game covariance; role is confounded with original call and viewpoint, not a causal role effect.'))
    # Failure after a challenge is largely fixed by geometry, not a fresh perceptual outcome.
    failures=pred[pred.is_overturned.notna()].copy();failures['failure']=1-failures.is_overturned
    failures['geometry_predicted_failure']=~failures.estimated_wrong
    summary=failures.groupby('role').apply(lambda s:pd.Series(dict(attempts=len(s),failures=int(s.failure.sum()),
        geometry_agreement=float(s.failure.eq(s.geometry_predicted_failure).mean()),games=s.game_pk.nunique())),include_groups=False).reset_index()
    save(summary,'conditional_failure_geometry')
    for role,s in failures.groupby('role'):
        s['approach_bin']=pd.qcut(s.approach_out,5,duplicates='drop').astype(str)
        save(s.groupby('approach_bin').agg(attempts=('game_pk','size'),failure_rate=('failure','mean'),games=('game_pk','nunique')).reset_index(),'failure_by_approach_'+role.lower())
    write_json(OUT/'model_run_manifest.json',dict(source_unchanged=(db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns),reserved_records_accessed=False,
        seed=2202026,source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,split_sha256=manifest['split_sha256'],primary_variant='Primary_type_speed',
        code_hashes={name:hashlib.sha256((ROOT/'analysis'/name).read_bytes()).hexdigest() for name in ['trajectory_features.py','trajectory_models.py','prepare_trajectory_data.py','analyze_trajectory.py']}))
    print('PRIMARY PREDICTIVE TEST:',joint,flush=True)
    print(pd.DataFrame(effects).loc[lambda s:s.variant.eq('Primary_type_speed')].to_string(index=False),flush=True)


if __name__=='__main__':main()
