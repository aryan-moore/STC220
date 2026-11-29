"""Audit and strengthen existing trajectory research, NEVER querying reserved games.

Run: analysis/.venv/bin/python analysis/audit_trajectory_v2.py
New results only; original code, cache and saved results are fingerprinted unchanged.
"""
from pathlib import Path
from bisect import bisect_left
import gc
import hashlib
import json
import os
import sqlite3
import sys
import numpy as np
import pandas as pd
from scipy.special import expit
from abs_inventory import KEY, CALLED, AUTOMATIC, reconstruct
from prepare_trajectory_data import FIELDS
from trajectory_features import KINEMATIC, RELEASE, PLATE_Y, abs_geometry, trajectory
from trajectory_models import Features, RidgeLogit, paired_metrics, risk_contrast
from trajectory_audit_models import AuditFeatures, CONVENTIONAL, discrimination, design_effective_n
from analyze_trajectory import CONTROLS, supported_data, local_effect_targets

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/trajectory_audit_v2'
OLD=ROOT/'results/trajectory_research'
CACHE=ROOT/'analysis/.trajectory_cache'


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, default=lambda v:v.item() if hasattr(v,'item') else str(v), allow_nan=False)+'\n')


def save(f, name):
    f.to_csv(OUT/(name+'.csv'), index=False)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frozen_design():
    plan=dict(date='2026-11-12', seed=2202026, version=2,
        scope='All new analyses exploratory. Preserve original 603 training / 1339 exploration / 483 reserved game split. No reserved records.',
        prior_primary_metric='Combined pitch-weighted paired exploration log-loss gain; two-sided 0.05 only for future frozen confirmation, no new significance search.',
        models={'A':'Exact original type/speed/location/context baseline on the frozen original prediction keys',
            'B':'A plus joint pfx_x, pfx_z, release_pos_x, release_pos_z, release_extension, release_spin_rate; linear spin, other conventional fields 3-df quadratic splines; raw field x boundary-sector slopes; train-only scaling/0.5%-99.5% clipping and median imputation with train-observed missing indicators',
            'C':'Exact B block plus original physical boundary-normal approach residualized against FULL B training design (ridge 0.001, intercept unpenalized), scaled by training residual SD; adding direction at fixed B covariates',
            'A_plus_original_direction':'Reproduce original augmented model for audit only',
            'C_location_centered':'Sensitivity retaining original location-only approach residualization; identifies ridge parameterization dependence'},
        arm_angle='Include in primary only if >=95% finite among training pitches; observed 5.174%, excluded before new outcome fits. No arm-complete subset chosen.',
        extension='Use extension rather than also adding release_pos_y; these encode almost the same release distance. Release x/z retained.',
        exclusions='No extra complete-case deletions for B/C. All A/B/C keys identical; imputation learned only on training. Actual eligibility unverified where outage/position-player flags absent.',
        no_tautology='Do not add vx0/vy0/vz0, accelerations, HAA, VAA or exact approach algebra to B. Conventional measurements can share tracking provenance.',
        fitting='Original ridge logistic summed likelihood + lambda/2 * squared standardized slopes; lambda=10, intercept unpenalized, no new outcome-tuned hyperparameters.',
        inference='Original conditional game-clustered sandwich for local contrasts; paired game bootstrap 2000 draws seed 2202026 for fixed-model predictive differences; combined roles share game clusters. No confirmatory p-values.',
        support='Primary preserves frozen original transductive geometry/handedness support and within-type training quartiles. Additional training-only support uses same thresholds applied to training only; no new exploration-count thresholds.',
        first_sensitivities='Reproduce all 20 previously frozen variants as saved evidence; refit A and new B/C for original primary, half-inch exclusion and 10-90% uncertainty.',
        additional_sensitivities=['30-70% call uncertainty (prior project-wide region, new trajectory analysis)',
            'geometry distance bands 0.5,1,2 inches (prior project-wide cutoffs, new trajectory analysis)',
            '0.25-inch exclusion (prior measurement buffer; new trajectory fit)',
            'exact inning within existing phase span', 'training-only support diagnostic'],
        reversal_decomposition='Use frozen primary fits and primary quartiles on near/far subset, common far target, then refit exclusion model on same target with primary quartiles, then training-only exclusion quartiles. Also show sector/support/event composition.',
        correlation='Training-only Pearson and Spearman by role/boundary, and game-cross-validated prediction of physical approach from A/B features; no outcome use.',
        precision='Report event counts, effective ridge df, cluster concentration diagnostics (not independent ESS), conditional MDE; rough reserve-size projections use ONLY 483/1339 game counts, never reserved records.',
        physical_audit='Independent direct roots, finite-difference approach/normal derivative, straight-boundary closed form, all corner/tie logic, measured signed x/z residuals; internal consistency only.')
    path=OUT/'audit_design.json'
    if path.exists():
        assert json.loads(path.read_text())==plan, 'Changed configuration requires another output version'
    else:
        write_json(path, plan)
    return plan


def protected_files():
    paths=list(OLD.rglob('*'))+list((ROOT/'figures/trajectory_research').rglob('*'))
    paths+=list((ROOT/'reports/proposals/trajectory_revision').rglob('*'))
    paths+=[ROOT/'results/exploratory_directions/game_split.csv',
            ROOT/'results/exploratory_directions/location_model.json', CACHE/'manifest.json', CACHE/'prepared.pkl.gz']
    paths += [ROOT/'analysis'/x for x in ['abs_inventory.py','trajectory_models.py','trajectory_features.py',
        'prepare_trajectory_data.py','analyze_trajectory.py','report_trajectory_research.py','verify_trajectory_research.py']]
    return {str(p.relative_to(ROOT)):digest(p) for p in paths if p.is_file()}


def load_and_audit():
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    allowed=split[split.split.isin(['training','exploration'])].copy()
    permitted=set(allowed.game_pk.astype(int)); reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'].astype(int))
    assert len(permitted)==1942 and len(reserved)==483 and permitted.isdisjoint(reserved)
    manifest=json.loads((CACHE/'manifest.json').read_text())
    db=ROOT/'Data/MLB.sqlite'; st=db.stat()
    assert (st.st_size,st.st_mtime_ns)==(manifest['source_size'],manifest['source_mtime_ns'])
    assert digest(ROOT/'results/exploratory_directions/game_split.csv')==manifest['split_sha256']
    f=pd.read_pickle(CACHE/'prepared.pkl.gz')
    assert set(f.game_pk)==permitted and not set(f.game_pk)&reserved and not f.duplicated(KEY).any()
    # Only these explicit whitelisted queries may read data. No whole-table audit.
    extra=['release_extension','arm_angle']
    cols=list(dict.fromkeys(KEY+FIELDS+extra+['game_date','inning','inning_topbot','home_team','away_team',
        'batter','pitcher','fielder_2','description','balls','strikes','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b']))
    ids=sorted(permitted); clause=" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    ledger=[]
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as connection:
        connection.execute('PRAGMA query_only=ON')
        def read(table, fields):
            assert table in ['pitches','abs_challenges','abs_games'] and set(ids)<=permitted
            sql='SELECT '+fields+' FROM '+table+clause
            frame=pd.read_sql_query(sql,connection,params=ids)
            assert set(frame.game_pk)<=permitted and not set(frame.game_pk)&reserved
            ledger.append(dict(table=table,query_template=sql,parameter_count=len(ids),returned_rows=len(frame),
                allowed_games_sha256=hashlib.sha256(','.join(map(str,ids)).encode()).hexdigest(),reserved_records=0))
            return frame
        raw=read('pitches',','.join(cols)); a=read('abs_challenges','*'); games=read('abs_games','*')
    write_json(OUT/'query_ledger.json',ledger)
    save(allowed,'queried_games')
    assert games.has_abs.eq(1).all()
    assert a.groupby('game_pk').size().reindex(ids,fill_value=0).sort_index().equals(games.set_index('game_pk').n_challenges.sort_index())
    p,issues,linked=reconstruct(raw,a)
    save(issues,'inventory_issues'); assert issues.empty
    print('Whitelisted raw records loaded; checking original cache and independent inventories.',flush=True)
    # Independent sequential state machine: record inventory before applying current
    # challenge, independent of the cumulative-sum implementation under audit.
    event_map={tuple(r[:3]):r[3:] for r in a[KEY+['challenge_team','is_overturned']].itertuples(index=False,name=None)}
    inv=[]
    for game, sub in p.groupby('game_pk',sort=False):
        counts={sub.home_team.iloc[0]:2,sub.away_team.iloc[0]:2}
        for row in sub[KEY+['inning','home_team','away_team']].itertuples(index=False,name=None):
            key=row[:3]
            if row[3] <= 9:
                inv.append((key[0],key[1],key[2],counts[row[4]],counts[row[5]]))
                event=event_map.get(key)
                if event is not None and event[1]==0: counts[event[0]]-=1
    independent=pd.DataFrame(inv,columns=KEY+['independent_home','independent_away'])
    comp=p[p.inning.le(9)].merge(independent,on=KEY,validate='one_to_one')
    assert comp.home_challenges_before.eq(comp.independent_home).all()
    assert comp.away_challenges_before.eq(comp.independent_away).all()
    oldcols=['human_call','home_challenges_before','away_challenges_before','batting_challenges_before','description','is_overturned']
    check=f[KEY+oldcols].merge(p[KEY+oldcols],on=KEY,suffixes=('_cache','_raw'),validate='one_to_one')
    for col in oldcols:
        left,right=check[col+'_cache'],check[col+'_raw']
        assert (left.eq(right).fillna(False)|(left.isna()&right.isna())).all(),col
    calls=p[p.is_overturned.notna()]
    assert calls.human_call.eq(calls.original_call).all()
    assert calls.description.map({'called_strike':'S','ball':'B','blocked_ball':'B'}).eq(calls.final_call).all()
    # Prefix invariance: changing later outcomes must not change earlier states.
    game=int(a.groupby('game_pk').size().idxmax())
    pa=raw[raw.game_pk.eq(game)].copy(); ca=a[a.game_pk.eq(game)].sort_values(KEY).copy()
    cut=ca.iloc[len(ca)//2]; later=(ca.at_bat_number.gt(cut.at_bat_number)|(ca.at_bat_number.eq(cut.at_bat_number)&ca.pitch_number.ge(cut.pitch_number)))
    altered=ca.copy(); altered.loc[later,'is_overturned']=1
    altered.loc[later,'final_call']=np.where(altered.loc[later,'is_overturned'].eq(1),altered.loc[later,'original_call'].map({'S':'B','B':'S'}),altered.loc[later,'original_call'])
    original,_,_=reconstruct(pa,ca); changed,_,_=reconstruct(pa,altered)
    before=(original.at_bat_number.lt(cut.at_bat_number)|(original.at_bat_number.eq(cut.at_bat_number)&original.pitch_number.le(cut.pitch_number)))&original.inning.le(9)
    assert np.array_equal(original.loc[before,['home_challenges_before','away_challenges_before']].to_numpy(dtype=int),changed.loc[before,['home_challenges_before','away_challenges_before']].to_numpy(dtype=int))
    p=p.merge(allowed[['game_pk','split']],on='game_pk',validate='many_to_one')
    p['attempt']=p.is_overturned.notna().astype(int)
    p['role']=np.where(p.human_call.eq('S'),'Batter','Defense')
    p['own_inventory']=p.batting_challenges_before.where(p.human_call.eq('S'),p.home_challenges_before.where(p.inning_topbot.eq('Top'),p.away_challenges_before))
    p['ordinary']=p.description.isin(CALLED)
    p['eligible']=p.inning.le(9)&p.is_delivered_pitch&p.ordinary&p.own_inventory.ge(1)
    quality_fields=KINEMATIC+RELEASE+['plate_x','plate_z','sz_bot','sz_top']
    complete=p[quality_fields].notna().all(axis=1)&np.isfinite(p[quality_fields].fillna(0)).all(axis=1)&p.sz_top.gt(p.sz_bot)
    # Each exclusion is sequential and mutually exclusive; counts sum to raw rows.
    reasons=np.select([v.to_numpy(dtype=bool) for v in [p.inning.gt(9),~p.is_delivered_pitch,~p.ordinary,p.own_inventory.lt(1).fillna(True),~complete]],
        ['extra_innings','automatic_event','not_ordinary_take','no_own_inventory','missing_or_invalid_motion'],default='eligible_complete_motion')
    p['construction_status']=reasons
    table=p.groupby(['split','construction_status'],dropna=False).agg(rows=('game_pk','size'),attempts=('attempt','sum'),games=('game_pk','nunique')).reset_index()
    save(table,'raw_sample_flow')
    missing=p[p.eligible&~complete]
    save(missing[KEY+['split','role','attempt']+quality_fields],'missing_trajectory_opportunities')
    flow=[]
    def row(sub, stage, split_name, role):
        return dict(split=split_name,role=role,stage=stage,opportunities=len(sub),attempts=int(sub.attempt.sum()),
            nonchallenges=int(len(sub)-sub.attempt.sum()),games=sub.game_pk.nunique())
    original_pred=pd.read_csv(OLD/'primary_exploration_predictions.csv.gz')
    assert set(original_pred.game_pk)<=set(allowed.loc[allowed.split.eq('exploration'),'game_pk'])
    assert not original_pred.duplicated(KEY).any()
    for sn in ['training','exploration']:
        for role in ['Batter','Defense']:
            base=p[p.split.eq(sn)&p.role.eq(role)&p.eligible]
            flow.append(row(base,'01_inventory_supported_ordinary_takes',sn,role))
            data=f[f.split.eq(sn)&f.role.eq(role)&f.eligible]
            stages=[('02_complete_finite_motion',data),('03_valid_reconstruction',data[data.motion_valid])]
            data=data[data.motion_valid]
            for label,mask in [('04_no_catcher_mismatch',~data.catcher_mismatch),('05_unique_normal',~data.ambiguous_normal),
                ('06_not_corner',~data.corner),('07_uncertainty_20_80',data.location_score.between(.2,.8)),
                ('08_complete_original_controls',data[CONTROLS+['approach_out']].notna().all(axis=1)),
                ('09_frozen_prediction_support',data.common_support),('10_within_type_effect_support',data.type_supported)]:
                data=data[mask.reindex(data.index)]
                stages.append((label,data))
            for label,sub in stages: flow.append(row(sub,label,sn,role))
    save(pd.DataFrame(flow),'sample_flow')
    training=p[p.split.eq('training')]
    availability=[]
    for field in CONVENTIONAL+['arm_angle','release_pos_y']:
        for scope,sub in [('all_training_events',training),('eligible_training',training[training.eligible])]:
            finite=np.isfinite(pd.to_numeric(sub[field],errors='coerce'))
            availability.append(dict(scope=scope,field=field,rows=len(sub),finite=int(finite.sum()),coverage=float(finite.mean())))
    save(pd.DataFrame(availability),'training_field_availability')
    assert np.isfinite(training.arm_angle).mean()<.95
    # Enrich only the already nonreserved cache; no change to original pickle.
    f=f.merge(raw[KEY+extra],on=KEY,how='left',validate='one_to_one')
    important=dict(whitelisted_raw_events=len(p),whitelisted_challenges=len(a),raw_challenges_matched=len(linked),
        initial_final_flips=int(calls.original_call.ne(calls.final_call).sum()),inventory_checks=len(comp),
        cache_rows_reconciled=len(check),prefix_invariance_passed=True,duplicate_keys=0,inventory_issues=0,
        legal_eligibility_verified=False,missing_eligible_motion=len(missing),
        unmatched_challenges=0,catcher_mismatches=int(linked.catcher_abs.ne(linked.catcher).sum()),
        reserved_records_accessed=False,source_size=st.st_size,source_mtime_ns=st.st_mtime_ns)
    save(p.groupby(['split','description'],dropna=False).agg(rows=('game_pk','size'),attempts=('attempt','sum')).reset_index(),'description_inventory')
    del raw,p,comp,check,independent,training
    gc.collect()
    return f,important,manifest


def physical_checks(f):
    # Audit each numeric calculation independently, not just agreement with an
    # implementation sharing the same equation. Rounded release x/z still share
    # tracking provenance with the reference positions.
    s=f.copy()
    d=s.vy0**2-2*s.ay*(50-PLATE_Y)
    tp=(-s.vy0-np.sqrt(d))/s.ay
    tr=(-s.vy0-np.sqrt(s.vy0**2-2*s.ay*(50-s.release_pos_y)))/s.ay
    px=s.release_pos_x+s.vx0*(tp-tr)+.5*s.ax*(tp**2-tr**2)
    pz=s.release_pos_z+s.vz0*(tp-tr)+.5*s.az*(tp**2-tr**2)
    assert np.max(np.abs(tp-s.time_plate))<1e-10
    assert np.max(np.abs(px-s.reconstructed_x))<1e-9
    assert np.max(np.abs(pz-s.reconstructed_z))<1e-9
    # dy/dt < 0: symmetric y-plane finite difference has reversed forward sign.
    eps=1e-4
    front=trajectory(s,PLATE_Y+eps);back=trajectory(s,PLATE_Y-eps)
    fd=12*(s.nx*(back.reconstructed_x-front.reconstructed_x)+s.nz*(back.reconstructed_z-front.reconstructed_z))/(2*eps)
    assert np.max(np.abs(fd-s.approach_out))<1e-6
    for sector,sign,velocity in [('left',-1,'vx_plate'),('right',1,'vx_plate'),('bottom',-1,'vz_plate'),('top',1,'vz_plate')]:
        sub=s[s.sector.eq(sector)]
        assert np.allclose(sub.approach_out,12*sign*sub[velocity]/(-sub.vy_plate),atol=1e-12)
    assert np.allclose(s.nx**2+s.nz**2,1)
    assert np.isfinite(s.loc[s.motion_valid,'approach_out']).all()
    errors=[]
    for sn,sub in s.groupby('split'):
        dx=12*(sub.reconstructed_x-sub.plate_x);dz=12*(sub.reconstructed_z-sub.plate_z)
        errors.append(dict(split=sn,n=len(sub),mean_x_in=dx.mean(),mean_z_in=dz.mean(),
            median_radial_in=sub.position_error_inches.median(),p99_radial_in=sub.position_error_inches.quantile(.99),
            excluded_over_quarter_in=int(sub.position_error_inches.gt(.25).sum()),
            max_time_error_s=float(np.max(np.abs(tp.loc[sub.index]-sub.time_plate))),
            max_finite_difference_error=float(np.max(np.abs(fd.loc[sub.index]-sub.approach_out)))))
    save(pd.DataFrame(errors),'physical_validation')
    # Normal gradient and corner behavior checked on deterministic synthetic points.
    x=np.array([.9,-.9,.1,.1,.9,-.9,0.,0.])
    z=np.array([2.,2.,3.6,1.2,3.6,1.2,2.45,2.45])
    bot=np.full(len(x),1.6);top=np.full(len(x),3.3)
    geo=abs_geometry(x,z,bot,top); e=1e-7
    gx=(abs_geometry(x+e,z,bot,top).distance_inches-abs_geometry(x-e,z,bot,top).distance_inches)/(24*e)
    gz=(abs_geometry(x,z+e,bot,top).distance_inches-abs_geometry(x,z-e,bot,top).distance_inches)/(24*e)
    # At medial-axis ties an arbitrary nearest normal is allowed only when flagged.
    good=~geo.ambiguous_normal
    assert np.allclose(gx[good],geo.nx[good],atol=1e-7)
    assert np.allclose(gz[good],geo.nz[good],atol=1e-7)
    assert geo.loc[4:5,'corner'].all() and geo.loc[6:7,'ambiguous_normal'].all()
    return dict(all_cached_trajectories_checked=len(s),direct_quadratic_roots=True,
        forward_finite_difference=True,horizontal_vertical_closed_forms=True,
        corner_gradient_and_medial_ties=True,independent_physical_validation=False)


def metrics_one(f,p):
    p=np.clip(p,1e-8,1-1e-8);y=f.attempt.to_numpy()
    return dict(logloss=float(np.mean(np.logaddexp(0,np.log(p/(1-p)))-y*np.log(p/(1-p)))),
        brier=float(np.mean((p-y)**2)),**discrimination(y,p),mean_prediction=float(p.mean()),observed_rate=float(y.mean()))


def training_only_support(f, mask):
    data=f.loc[mask].dropna(subset=CONTROLS+['approach_out']).copy()
    tr=data[data.split.eq('training')]
    t=tr.groupby('support_cell').agg(n=('game_pk','size'),g=('game_pk','nunique'))
    q=tr.groupby('support_cell').approach_out.quantile([.25,.75]).unstack()
    good=t.index[t.n.ge(15)&t.g.ge(5)&(q[.75]-q[.25]).ge(.1)]
    return data[data.support_cell.isin(good)].copy()


def train_only_targets(train,test):
    keys=['support_cell','pitch_type']
    t=train.groupby(keys).agg(n=('game_pk','size'),g=('game_pk','nunique'))
    q=train.groupby(keys).approach_out.quantile([.1,.25,.5,.75,.9]).unstack()
    q.columns=['q10','q25','q50','q75','q90']
    good=t.n.ge(10)&t.g.ge(3)&(q.q75-q.q25).ge(.05)
    return test.merge(q.loc[good].reset_index(),on=keys,how='inner',validate='many_to_one')


def scenario_data(f,name,role):
    data=f[f.role.eq(role)].copy()
    mask=data.eligible&data.motion_valid&~data.catcher_mismatch&~data.ambiguous_normal&~data.corner
    region=data.location_score.between(.2,.8)
    if name=='uncertainty_10_90': region=data.location_score.between(.1,.9)
    if name=='uncertainty_30_70': region=data.location_score.between(.3,.7)
    for width in [.5,1,2]:
        if name==f'geometric_{width:g}in':region=data.distance_inches.abs().le(width)
    mask &= region
    if name=='exclude_half_inch':mask &= data.distance_inches.abs().gt(.5)
    if name=='exclude_quarter_inch':mask &= data.distance_inches.abs().gt(.25)
    if name=='training_only_support':return training_only_support(data,mask)
    return supported_data(data,mask)


def effective_df(model):
    x=model.x.toarray(); information=x.T@((model.p*(1-model.p))[:,None]*x)
    return float(np.trace(np.linalg.solve(information+np.diag(model.penalty),information)))


def run_models(f):
    performance=[]; paired=[]; effects=[]; samples=[]; diagnostics=[]; predictions=[]; primary={}; redundancy=[]
    scenarios=['primary','exclude_half_inch','uncertainty_10_90','uncertainty_30_70',
        'geometric_0.5in','geometric_1in','geometric_2in','exclude_quarter_inch','exact_inning','training_only_support']
    for scenario in scenarios:
        joint=[]
        for role in ['Batter','Defense']:
            data=scenario_data(f,scenario,role)
            train=data[data.split.eq('training')].copy();test=data[data.split.eq('exploration')].copy()
            target=(train_only_targets if scenario=='training_only_support' else local_effect_targets)(train,test,**({} if scenario=='training_only_support' else {'feature':'approach_out'}))
            print(f'{scenario} / {role}: train={len(train)} events={int(train.attempt.sum())}, exploration={len(test)}, local={len(target)}',flush=True)
            if len(train)<400 or train.attempt.sum()<30 or len(test)<500:
                diagnostics.append(dict(scenario=scenario,role=role,status='insufficient_prediction_support',training_n=len(train),evaluation_n=len(test)))
                continue
            builders={'A':AuditFeatures(train,strong=False,exact_inning=scenario=='exact_inning'),
                      'B':AuditFeatures(train,strong=True,exact_inning=scenario=='exact_inning')}
            builders['C']=builders['B']
            # A_plus reproduces original model; C_location shows any shrinkage
            # sensitivity caused by retaining the original centering convention.
            if scenario=='primary':
                builders['A_plus_original_direction']=builders['A']
                builders['C_location_centered']=AuditFeatures(train,strong=True,full_residual=False)
            fits={};pred={}
            for name,builder in builders.items():
                aug=name not in ['A','B']
                x=builder.transform(train,trajectory=aug);z=builder.transform(test,trajectory=aug)
                names=builder.names if aug else builder.names[:-1]
                model=RidgeLogit(x,train.attempt,train.game_pk,names,lam=10)
                fits[name]=model;pred[name]=model.predict(z)
                score=metrics_one(test,pred[name]);score.update(scenario=scenario,role=role,model=name,
                    opportunities=len(test),events=int(test.attempt.sum()),games=test.game_pk.nunique(),
                    train_opportunities=len(train),train_events=int(train.attempt.sum()),train_games=train.game_pk.nunique(),
                    parameters=len(names),effective_df=effective_df(model))
                performance.append(score)
                diagnostics.append(dict(scenario=scenario,role=role,model=name,status='converged',iterations=model.iterations,max_gradient=model.gradient_max))
                # Every model explicitly carries the identical row key hashes.
                for sn,sub in [('training',train),('exploration',test)]:
                    key_hash=hashlib.sha256(sub[KEY].to_csv(index=False).encode()).hexdigest()
                    samples.append(dict(scenario=scenario,role=role,model=name,split=sn,keys_sha256=key_hash,
                        **design_effective_n(sub)))
                if aug and len(target)>=100:
                    result,trif,teif=risk_contrast(model,builder,target,target.q25,target.q75)
                    result.update(scenario=scenario,role=role,model=name,evaluation_attempts=int(target.attempt.sum()),
                        **{k:v for k,v in design_effective_n(target,trif).items() if k not in ['games','opportunities','attempts']})
                    effects.append(result)
                cfg=builder.configuration();cfg.update(model=name,role=role,names=names,
                    augmented=aug,coefficients=model.beta.tolist(),lambda_ridge=10)
                config_dir=OUT/'model_configurations'
                config_dir.mkdir(exist_ok=True)
                write_json(config_dir/f'{scenario}_{role.lower()}_{name}.json',cfg)
                if scenario=='primary':
                    write_json(OUT/f'model_{role.lower()}_{name}.json',cfg)
            for lo,hi in [('A','B'),('B','C')]+([('A','A_plus_original_direction'),('B','C_location_centered')] if scenario=='primary' else []):
                result=paired_metrics(test,pred[lo],pred[hi]);result.pop('primary_normal_p',None)
                result.update(scenario=scenario,role=role,comparison=lo+'_to_'+hi)
                paired.append(result)
            out=test[KEY+['role','attempt','distance_inches','sector','approach_out','support_cell','pitch_type']].copy()
            out['scenario']=scenario
            for name,pp in pred.items():out[name]=pp
            joint.append(out)
            if scenario=='primary':
                predictions.append(out)
                primary[role]=dict(train=train,test=test,target=target,fits=fits,builders=builders)
                legacy=pd.read_csv(OLD/'primary_exploration_predictions.csv.gz')
                matched=out.merge(legacy[KEY+['baseline_prediction','trajectory_prediction']],on=KEY,validate='one_to_one')
                assert len(matched)==len(test)
                assert np.max(np.abs(matched.A-matched.baseline_prediction))<2e-8
                assert np.max(np.abs(matched.A_plus_original_direction-matched.trajectory_prediction))<2e-8
                original=builders['A'].base
                strong=builders['B']
                raw=train.approach_out.to_numpy()
                resid=raw-strong.baseline(train)@strong.motion_beta
                redundancy.append(dict(role=role,n=len(train),approach_sd=float(np.std(raw)),
                    location_residual_sd=original.motion_scale,full_B_residual_sd=strong.motion_scale,
                    full_B_training_r2=float(1-np.var(resid)/np.var(raw)),
                    variance_remaining_relative_to_A=float(np.var(resid)/original.motion_scale**2)))
            if scenario=='exclude_half_inch':
                primary[role]['far']=dict(train=train,test=test,target=target,fits=fits,builders=builders)
        if joint:
            both=pd.concat(joint,ignore_index=True)
            for lo,hi in [('A','B'),('B','C')]+([('A','A_plus_original_direction'),('B','C_location_centered')] if scenario=='primary' else []):
                result=paired_metrics(both,both[lo],both[hi]);result.pop('primary_normal_p',None)
                result.update(scenario=scenario,role='Combined',comparison=lo+'_to_'+hi)
                paired.append(result)
        # Preserve progress in the separate version directory.
        save(pd.DataFrame(performance),'model_performance');save(pd.DataFrame(paired),'paired_predictive_differences')
        save(pd.DataFrame(effects),'adjusted_effects');save(pd.DataFrame(samples),'model_samples');save(pd.DataFrame(diagnostics),'fit_diagnostics')
    pd.concat(predictions).to_csv(OUT/'exploration_predictions.csv.gz',index=False,compression='gzip')
    save(pd.DataFrame(redundancy),'training_redundancy')
    return primary


def reversal_and_precision(primary):
    rows=[];composition=[];precision=[];paired=[]
    for role,pp in primary.items():
        target=pp['target'];far=pp['far']
        common=target.merge(far['target'][KEY+['q25','q75']],on=KEY,suffixes=('','_far'),how='inner',validate='one_to_one')
        stages=[('01_primary_fit_primary_target',target,pp,False),
            ('02_primary_fit_near_only',target[target.distance_inches.abs().le(.5)],pp,False),
            ('03_primary_fit_far_only',target[target.distance_inches.abs().gt(.5)],pp,False),
            ('04_primary_fit_common_far_target',common,pp,False),
            ('05_far_refit_common_target_original_quartiles',common,far,False),
            ('06_far_refit_common_target_far_quartiles',common,far,True),
            ('07_far_refit_own_target_far_quartiles',far['target'],far,False)]
        for label,sub,fitset,use_far_q in stages:
            if sub.empty:continue
            for name in ['A_plus_original_direction','C']:
                if name=='A_plus_original_direction' and name not in fitset['fits']:
                    # Original exclusion sensitivity uses the old location-only
                    # parameterization and the same predeclared penalty.
                    tr=far['train'];bb=AuditFeatures(tr,strong=False)
                    far['builders'][name]=bb
                    far['fits'][name]=RidgeLogit(bb.transform(tr),tr.attempt,tr.game_pk,bb.names,lam=10)
                bb=fitset['builders'][name];fit=fitset['fits'][name]
                lo=sub.q25_far if use_far_q else sub.q25;hi=sub.q75_far if use_far_q else sub.q75
                result,trif,teif=risk_contrast(fit,bb,sub,lo,hi)
                result.update(role=role,model=name,stage=label,events=int(sub.attempt.sum()))
                rows.append(result)
                if label in ['01_primary_fit_primary_target','07_far_refit_own_target_far_quartiles']:
                    se=result['se']; projection=np.sqrt(1339/483)
                    precision.append(dict(role=role,model=name,target=label,**design_effective_n(sub,trif),
                        conditional_se_pp=100*se,conditional_ci_halfwidth_pp=196*se,
                        conditional_mde80_pp=100*(1.96+.8416)*se,
                        approximate_one_pp_power=float(__import__('scipy').stats.norm.cdf(-1.96-0.01/se)+__import__('scipy').stats.norm.sf(1.96-0.01/se)),
                        rough_483_game_mde80_pp=100*(1.96+.8416)*se*projection,
                        projection_caveat='Count-only square-root scaling; no reserved observations; not a formal final-test power analysis'))
            for sector,ss in sub.groupby('sector'):
                composition.append(dict(role=role,stage=label,sector=sector,**design_effective_n(ss),
                    mean_distance=ss.distance_inches.mean(),mean_approach=ss.approach_out.mean(),
                    mean_q_iqr=float(np.mean((ss.q75_far-ss.q25_far) if use_far_q else (ss.q75-ss.q25)))))
        # Correlated comparison of standardized risk contrasts. A shared linear
        # logit slope means this reflects risk/target composition, not a test of
        # freely varying approach slopes or a physical mechanism.
        near=target[target.distance_inches.abs().le(.5)];away=target[target.distance_inches.abs().gt(.5)]
        if len(near)>1 and len(away)>1:
            for name in ['A_plus_original_direction','C']:
                fit=pp['fits'][name];bb=pp['builders'][name]
                r1,t1,e1=risk_contrast(fit,bb,near,near.q25,near.q75)
                r2,t2,e2=risk_contrast(fit,bb,away,away.q25,away.q75)
                t1,t2=t1.align(t2,fill_value=0);e1,e2=e1.align(e2,fill_value=0)
                v1=t2-t1;v2=e2-e1
                se=np.sqrt(len(v1)/(len(v1)-1)*np.square(v1).sum()+len(v2)/(len(v2)-1)*np.square(v2).sum())
                est=r2['estimate']-r1['estimate']
                paired.append(dict(role=role,model=name,contrast='far minus near, primary frozen fit and quartiles',estimate=est,se=se,ci_low=est-1.96*se,ci_high=est+1.96*se))
    save(pd.DataFrame(rows),'reversal_decomposition');save(pd.DataFrame(composition),'reversal_composition')
    save(pd.DataFrame(precision),'precision_diagnostics');save(pd.DataFrame(paired),'near_far_contrast_differences')


def training_correlations(primary):
    rows=[];cv=[];support=[]
    for role,pp in primary.items():
        train=pp['train']
        for sector,sub in [('all',train)]+list(train.groupby('sector')):
            for field in CONVENTIONAL:
                finite=np.isfinite(sub[field])&np.isfinite(sub.approach_out)
                d=sub.loc[finite]
                rows.append(dict(role=role,sector=sector,field=field,n=len(d),
                    pearson=d.approach_out.corr(d[field]),spearman=d.approach_out.corr(d[field],method='spearman')))
        # Fixed game-hash five-fold CV; no challenges enter this regression.
        folds=train.game_pk.map(lambda g:int(hashlib.sha256(('trajectory-audit-features-v2:'+str(g)).encode()).hexdigest(),16)%5)
        y=train.approach_out.to_numpy()
        for strong,label in [(False,'A'),(True,'B')]:
            predicted=np.zeros(len(train))
            for fold in range(5):
                use=folds.ne(fold).to_numpy();held=~use
                bb=AuditFeatures(train.loc[use],strong=strong)
                x=bb.baseline(train.loc[use]).toarray();z=bb.baseline(train.loc[held]).toarray()
                penalty=np.full(x.shape[1],.001);penalty[0]=0
                beta=np.linalg.solve(x.T@x+np.diag(penalty),x.T@y[use])
                predicted[held]=z@beta
            residual=y-predicted
            cv.append(dict(role=role,feature_set=label,training_n=len(train),folds=5,
                game_cv_r2=float(1-np.sum(residual**2)/np.sum((y-y.mean())**2)),
                game_cv_rmse=float(np.sqrt(np.mean(residual**2))),
                challenge_labels_used=False))
        # Per local cell count both training and evaluation attempts; sparse event
        # cells are retained in reporting, never filtered after looking at events.
        for sn,sub in [('training',train),('exploration',pp['test'])]:
            table=sub.groupby(['support_cell','pitch_type']).agg(n=('attempt','size'),events=('attempt','sum'),games=('game_pk','nunique')).reset_index()
            table['split']=sn;table['role']=role
            target_keys=pd.MultiIndex.from_frame(pp['target'][['support_cell','pitch_type']].drop_duplicates())
            table['in_effect_target']=pd.MultiIndex.from_frame(table[['support_cell','pitch_type']]).isin(target_keys)
            support.append(table)
    save(pd.DataFrame(rows),'training_correlations');save(pd.DataFrame(cv),'training_direction_predictability')
    save(pd.concat(support),'local_cell_event_counts')


def conditional_support_diagnostic(primary):
    """New descriptive follow-up to observed redundancy, with train-only quartiles.

    This does not replace the requested physical Q75-Q25 contrast or pick a new
    primary endpoint. No model, support threshold or penalty is changed.
    """
    plan=dict(label='Additional exploratory diagnostic after primary audit fits',
        motivation='Very high training-only predictability of approach from conventional controls makes unconditional physical quartile overrides potentially unsupported.',
        rule='Within already frozen local type-support cells, use training B-residual Q25/Q75. Hold each evaluation B feature vector fixed and add these residual quartiles to its B-predicted approach. No new rows filtered, no new support or outcome threshold.',
        reporting='Retain original physical contrasts; report residual-scale alternative and fractions of original overrides outside cell training residual extrema. Add A-to-C predictive comparison and all-cause physical-invalid counts.',
        inferential_status='Conditional exploratory game-clustered interval; shares the original feature/quartile/regularization caveats.')
    path=OUT/'additional_diagnostic_design.json'
    if path.exists():assert json.loads(path.read_text())==plan
    else:write_json(path,plan)
    rows=[];pred_pairs=[];bins=[]
    for role,pp in primary.items():
        bb=pp['builders']['C'];tr=pp['train'].copy();target=pp['target'].copy()
        tr['conditional_residual']=tr.approach_out-bb.baseline(tr)@bb.motion_beta
        keys=['support_cell','pitch_type']
        q=tr.groupby(keys).conditional_residual.quantile([0,.25,.75,1]).unstack()
        q.columns=['rmin','r25','r75','rmax']
        target=target.merge(q.reset_index(),on=keys,validate='many_to_one')
        expected=bb.baseline(target)@bb.motion_beta
        lo=expected+target.r25;hi=expected+target.r75
        result,trif,teif=risk_contrast(pp['fits']['C'],bb,target,lo,hi)
        original_lo=target.q25-expected;original_hi=target.q75-expected
        outside_lo=(original_lo<target.rmin)|(original_lo>target.rmax)
        outside_hi=(original_hi<target.rmin)|(original_hi>target.rmax)
        result.update(role=role,events=int(target.attempt.sum()),
            original_physical_iqr=float((target.q75-target.q25).mean()),
            original_override_outside_cell_residual_range_fraction=float((outside_lo|outside_hi).mean()),
            training_residual_sd=bb.motion_scale,
            residual_extrema_status='Observed training range diagnostic, not guaranteed joint-density support')
        rows.append(result)
        te=pp['test'];pA=pp['fits']['A'].predict(pp['builders']['A'].transform(te,trajectory=False))
        pC=pp['fits']['C'].predict(bb.transform(te))
        out=te[KEY+['role','attempt']].copy();out['A']=pA;out['C']=pC;pred_pairs.append(out)
        for model in ['A','B','C']:
            aug=model=='C';prediction=pp['fits'][model].predict(pp['builders'][model].transform(te,trajectory=aug))
            frame=pd.DataFrame(dict(y=te.attempt.to_numpy(),p=prediction))
            # Original probability-bin endpoints, fixed before this audit.
            frame['bin']=pd.cut(frame.p,[0,.01,.02,.05,.1,.2,.3,.5,.7,1],include_lowest=True).astype(str)
            table=frame.groupby('bin').agg(n=('y','size'),events=('y','sum'),predicted=('p','mean'),observed=('y','mean')).reset_index()
            table['role']=role;table['model']=model;bins.append(table)
    save(pd.DataFrame(rows),'conditional_residual_quartile_diagnostic')
    joint=pd.concat(pred_pairs,ignore_index=True);result=paired_metrics(joint,joint.A,joint.C);result.pop('primary_normal_p',None)
    write_json(OUT/'secondary_A_to_C_comparison.json',result)
    save(pd.concat(bins),'calibration')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    design=frozen_design()
    before=protected_files()
    original_manifest=OUT/'original_file_hashes.json'
    if original_manifest.exists(): assert json.loads(original_manifest.read_text())==before
    else:write_json(original_manifest,before)
    f,audit,source=load_and_audit()
    write_json(OUT/'implementation_checks.json',audit)
    audit['physics']=physical_checks(f)
    # Original sensitivity files are nonreserved evidence; preserve every row in
    # a companion table rather than selectively reporting significant variants.
    old=pd.read_csv(OLD/'marginal_effects.csv');old['evidence']='previously frozen exploratory variant; not a new movement-adjusted fit'
    save(old,'all_original_sensitivity_effects')
    p=run_models(f)
    reversal_and_precision(p);training_correlations(p);conditional_support_diagnostic(p)
    invalid=f[~f.motion_valid].copy()
    invalid['radial_error_over_0p25']=invalid.position_error_inches.gt(.25)
    invalid['nonphysical_plate_time']=~invalid.time_plate.between(.1,1.2)
    invalid['nonforward_plate_velocity']=~invalid.vy_plate.lt(0)
    invalid['release_y_out_of_bounds']=~invalid.release_pos_y.between(45,61)
    save(invalid[KEY+['split','role','eligible','position_error_inches','time_plate','vy_plate','release_pos_y',
        'radial_error_over_0p25','nonphysical_plate_time','nonforward_plate_velocity','release_y_out_of_bounds']], 'invalid_motion_records')
    assert protected_files()==before,'An original file changed'
    db=ROOT/'Data/MLB.sqlite';st=db.stat()
    assert (st.st_size,st.st_mtime_ns)==(source['source_size'],source['source_mtime_ns'])
    audit['source_unchanged']=True;audit['original_files_unchanged']=True
    audit['reserved_records_accessed']=False;audit['original_models_reproduced']=True
    write_json(OUT/'implementation_checks.json',audit)
    write_json(OUT/'run_manifest.json',dict(status='analyses_completed',source_unchanged=True,
        source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,split_sha256=source['split_sha256'],
        reserved_records_accessed=False,whitelisted_games=1942,seed=design['seed'],
        code_hashes={str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__),ROOT/'analysis/trajectory_audit_models.py']},
        versions={m:__import__(m).__version__ for m in ['numpy','pandas','scipy','patsy','matplotlib']}))
    print('Audit analyses completed; all original fingerprints unchanged.',flush=True)


if __name__=='__main__':main()
