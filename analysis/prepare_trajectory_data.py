"""Inspect and prepare non-reserved ABS opportunities; no outcome model fits."""
from pathlib import Path
import json
import hashlib
import sqlite3
import numpy as np
import pandas as pd
from abs_inventory import KEY, CALLED, reconstruct
from defensive_inventory_methods import team_inventories,score_frozen_model
from trajectory_features import KINEMATIC,RELEASE,PLATE_Y,abs_geometry,trajectory
from inspect_abs import write_json

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"results/trajectory_research"
CACHE=ROOT/"analysis/.trajectory_cache"
FIELDS=["plate_x","plate_z","sz_top","sz_bot"]+KINEMATIC+["pfx_x","pfx_z","release_speed","release_spin_rate"]+RELEASE+["pitch_type","p_throws","stand"]


def save(f,name):f.to_csv(OUT/(name+".csv"),index=False)


def design():
    plan=dict(seed=2202026,partitions="Existing 603 training / 1339 exploration games only; reserved 483 never queried",
        hypothesis="Boundary-normal approach direction improves challenge-attempt prediction beyond flexible final location, count, type, speed and context",
        primary_measure="12*(nx*vx_plate+nz*vz_plate)/(-vy_plate), inches outward per foot of forward travel; positive outward",
        primary_population="Ordinary delivered takes, innings 1–9, initially adverse call, relevant inventory>=1, frozen umpire uncertainty 20–80%, valid kinematics, noncorner unique normal",
        kinematic_validation="Predict mid-plate x/z from rounded release coordinates and v/a at y=50; primary radial discrepancy <=0.25 inches, physical t in [0.1,1.2] s",
        geometry="y=17/24 ft, width=17 in, measured sz bounds, modeled ball radius=1.45 in, rounded corners; ambiguous inside normals within 0.25 in excluded",
        common_support="Per side: training cell sector x 1-inch signed-distance bin x tangential-position bin x handedness; >=15 opportunities/5 games in training, >=30/5 exploration; training approach IQR>=0.1 in/ft",
        models="Separate batter/defense ridge logistic models, same flexible location/context baseline then one approach feature; primary includes pitch type and speed; lambda=10 for standardized base slopes, 50 for player intercepts",
        trajectory_residualization="Training-only least-squares location surface centers approach; fixed training residual scale. Conditional local training IQR contrasts remain in observed physical units.",
        primary_test="One combined, pitch-weighted held-out log-loss improvement for type/speed baseline versus plus approach; paired game-clustered CI and exploratory normal p-value",
        effects="Held-out standardized local Q75-vs-Q25 approach risk difference; conditional training-model game influence plus independent evaluation-game target influence",
        sensitivities=["richer 2D/distance location basis","player intercept shrinkage","exclude |boundary distance|<0.5 in","radius endpoints","mid-plane ±0.2 ft approach sensitivity","include rounded corners","uncertainty 10–90%","one-at-a-time HAA/VAA/late direction change/pfx movement","ridge lambda=1","exclude potential position pitching heuristically"],
        secondary="Official failure conditional on challenge attempted; batter-defense coefficient interaction with shared-game covariance; no perception/cause claims",
        materiality="1 percentage point between observed local approach quartiles is a decision-scale yardstick, not a run/win valuation; predictive gains must also be meaningful",
        inference="Game-clustered conditional inference; frozen features and shrinkage bias/specification-selection uncertainty not fully represented; no final confirmatory test")
    path=OUT/"analysis_design.json"
    if path.exists():assert json.loads(path.read_text())==plan,"Use a new output version for a changed design"
    else:write_json(path,plan)


def main():
    OUT.mkdir(parents=True,exist_ok=True);CACHE.mkdir(parents=True,exist_ok=True)
    design()
    db=ROOT/"Data/MLB.sqlite"
    manifest=json.loads((ROOT/"results/run_manifest.json").read_text());st=db.stat()
    assert (st.st_size,st.st_mtime_ns)==(manifest["database_size"],manifest["database_mtime_ns"])
    split=pd.read_csv(ROOT/"results/exploratory_directions/game_split.csv")
    selected=split[split.split.isin(["training","exploration"])].copy()
    ids=selected.game_pk.tolist();reserved=set(split.loc[split.split.eq("reserved_confirmation"),"game_pk"])
    assert not set(ids)&reserved
    save(selected,"queried_games")
    marks=','.join('?' for _ in ids)
    cols=list(dict.fromkeys(KEY+FIELDS+["game_date","inning","inning_topbot","home_team","away_team","batter","pitcher","fielder_2","description","balls","strikes","bat_score","fld_score","outs_when_up","on_1b","on_2b","on_3b"]))
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as c:
        c.execute("PRAGMA query_only=ON")
        schema={table:c.execute('PRAGMA table_info('+table+')').fetchall() for table in ['pitches','abs_challenges','abs_games','games']}
        write_json(OUT/"schema_inspected.json",schema)
        assert set(cols)<=set(row[1] for row in schema['pitches'])
        clause=f"WHERE year=2026 AND game_type='R' AND game_pk IN ({marks})"
        raw=pd.read_sql_query(f"SELECT {','.join(cols)} FROM pitches {clause}",c,params=ids)
        a=pd.read_sql_query(f"SELECT * FROM abs_challenges {clause}",c,params=ids)
        games=pd.read_sql_query(f"SELECT * FROM abs_games {clause}",c,params=ids)
    assert set(raw.game_pk)<=set(ids) and games.has_abs.eq(1).all()
    assert a.groupby('game_pk').size().reindex(ids,fill_value=0).sort_index().equals(games.set_index('game_pk').n_challenges.sort_index())
    print(f"Loaded {len(raw):,} non-reserved events; reconstructing inventories...",flush=True)
    p,issues,linked=reconstruct(raw,a)
    save(issues,'inventory_issues');assert issues.empty
    p=p[p.inning.le(9)&p.is_delivered_pitch].copy().reset_index(drop=True)
    p=p.merge(selected[['game_pk','split','training_role']],on='game_pk',validate='many_to_one')
    d,b=team_inventories(p);p['def_inventory'],p['bat_inventory']=d.astype(int),b.astype(int)
    p['ordinary_take']=p.description.isin(CALLED)
    p['initial_strike']=p.human_call.eq('S')
    p['role']=np.where(p.initial_strike,'Batter','Defense')
    p['own_inventory']=p.bat_inventory.where(p.initial_strike,p.def_inventory)
    p['attempt']=p.is_overturned.notna().astype(int)
    p['failure']=1-p.is_overturned
    p['eligible']=p.ordinary_take&p.own_inventory.ge(1)
    p['catcher_mismatch']=pd.MultiIndex.from_frame(p[KEY]).isin(pd.MultiIndex.from_frame(linked.loc[linked.catcher_abs.ne(linked.catcher),KEY]))
    p['complete_motion']=p[KINEMATIC+RELEASE+['plate_x','plate_z','sz_bot','sz_top']].notna().all(axis=1)
    p['complete_motion']&=np.isfinite(p[KINEMATIC+RELEASE+['plate_x','plate_z','sz_bot','sz_top']].fillna(0)).all(axis=1)&p.sz_top.gt(p.sz_bot)
    missing=[]
    for scope,f in [('delivered_nonreserved',p),('eligible_takes_nonreserved',p[p.eligible])]:
        for column in FIELDS:
            missing.append(dict(scope=scope,column=column,rows=len(f),missing=int(f[column].isna().sum()),valid=int(f[column].notna().sum())))
    for column in a.columns:
        missing.append(dict(scope='nonreserved_challenge_records',column=column,rows=len(a),missing=int(a[column].isna().sum()),valid=int(a[column].notna().sum())))
    save(pd.DataFrame(missing),'field_missingness')
    f=p[p.complete_motion].copy().reset_index(drop=True)
    geo=abs_geometry(f.plate_x,f.plate_z,f.sz_bot,f.sz_top)
    for column in geo:f[column]=geo[column].to_numpy()
    motion=trajectory(f)
    for column in motion:f[column]=motion[column].to_numpy()
    f['motion_valid']=f.position_error_inches.le(.25)&f.time_plate.between(.1,1.2)&f.vy_plate.lt(0)&f.release_pos_y.between(45,61)
    f['location_score']=score_frozen_model(f,json.loads((ROOT/'results/exploratory_directions/location_model.json').read_text()))
    f['primary_region']=f.location_score.between(.2,.8)&~f.corner&~f.ambiguous_normal
    f['primary']=f.eligible&f.motion_valid&f.primary_region&~f.catcher_mismatch
    f['estimated_wrong']=f.initial_strike.ne(f.estimated_abs_strike)
    f['wrong_reference']=f.estimated_wrong.where(f.attempt.eq(0),f.is_overturned.eq(1))
    f['unchallenged_estimated_error']=f.attempt.eq(0)&f.estimated_wrong&f.eligible
    f['z_norm']=(f.plate_z-f.sz_bot)/(f.sz_top-f.sz_bot)
    f['count']=f.balls.astype(str)+'-'+f.strikes.astype(str)
    f['phase']=((f.inning-1)//3).astype(int)
    f['score_diff']=(f.bat_score-f.fld_score).clip(-5,5)
    f['runners']=f[['on_1b','on_2b','on_3b']].notna().sum(axis=1)
    f['season_day']=(pd.to_datetime(f.game_date)-pd.Timestamp('2026-03-25')).dt.days/60
    f['velocity_bin']=pd.cut(f.release_speed,[0,80,85,90,95,120],right=False).astype(str)
    f['approach_range']=pd.cut(f.approach_out,[-np.inf,-1,-.5,0,.5,1,2,np.inf]).astype(str)
    # A conservative flag, not a verified legal-position label. Applied only as sensitivity.
    train_all=f[f.split.eq('training')]
    style=train_all.groupby('pitcher').release_speed.agg(['size','median','max'])
    slow=style.index[style['size'].ge(10)&style['median'].lt(80)&style['max'].lt(85)]
    f['possible_position_pitching']=f.pitcher.isin(slow)|f.pitch_type.eq('EP')
    save(style.reset_index(),'training_pitcher_speed_flags')
    validation=[]
    for split_name in ['training','exploration']:
        sub=f[f.split.eq(split_name)]
        for plane in [0,PLATE_Y,17/12]:
            err=trajectory(sub,plane).position_error_inches
            validation.append(dict(split=split_name,plane_y_ft=plane,pitches=len(err),median_error_in=err.median(),p90_error_in=err.quantile(.9),p99_error_in=err.quantile(.99),max_error_in=err.max()))
    save(pd.DataFrame(validation),'trajectory_position_validation')
    ground=f[f.split.eq('training')&f.ordinary_take&f.attempt.eq(1)]
    geometry=[]
    for radius in [9/(2*np.pi),1.45,9.25/(2*np.pi)]:
        g=abs_geometry(ground.plate_x,ground.plate_z,ground.sz_bot,ground.sz_top,radius)
        agrees=g.estimated_abs_strike.to_numpy()==ground.final_call.eq('S').to_numpy()
        geometry.append(dict(radius_in=radius,challenges=len(ground),agreement=agrees.mean(),disagreements=int((~agrees).sum())))
    save(pd.DataFrame(geometry),'abs_geometry_validation_training')
    classifications=[]
    for radius in [9/(2*np.pi),1.45,9.25/(2*np.pi)]:
        g=abs_geometry(f.plate_x,f.plate_z,f.sz_bot,f.sz_top,radius)
        classifications.append(dict(radius_in=radius,pitches=len(f),classifications_changed=int(np.count_nonzero(g.estimated_abs_strike.to_numpy()!=f.estimated_abs_strike.to_numpy()))))
    for eps in [.25,.5]:
        classifications.append(dict(radius_in=1.45,pitches=len(f),tracking_buffer_in=eps,within_uncertain_buffer=int(f.distance_inches.abs().le(eps).sum())))
    save(pd.DataFrame(classifications),'geometry_uncertainty')
    samples=[]
    for split_name in ['training','exploration']:
        for role in ['Batter','Defense']:
            base=p[p.split.eq(split_name)&p.role.eq(role)&p.eligible]
            complete=f[f.split.eq(split_name)&f.role.eq(role)&f.eligible]
            primary=complete[complete.primary]
            for label,sub in [('all_eligible',base),('complete_motion',complete),('valid_motion',complete[complete.motion_valid]),('primary_region',primary)]:
                samples.append(dict(split=split_name,role=role,sample=label,opportunities=len(sub),attempts=int(sub.attempt.sum()),successes=int(sub.is_overturned.eq(1).sum()),failures=int(sub.is_overturned.eq(0).sum()),games=sub.game_pk.nunique(),batters=sub.batter.nunique(),pitchers=sub.pitcher.nunique(),catchers=sub.catcher.nunique()))
    save(pd.DataFrame(samples),'sample_counts')
    role_counts=p[p.eligible&p.attempt.eq(1)].groupby(['split','challenging_player_type']).agg(attempts=('game_pk','size'),games=('game_pk','nunique'),successes=('is_overturned','sum')).reset_index()
    role_counts['failures']=role_counts.attempts-role_counts.successes
    save(role_counts,'actual_challenger_counts')
    for dimensions,name in [(['sector'],'boundary_region'),(['pitch_type'],'pitch_type'),(['velocity_bin'],'velocity'),(['approach_range'],'approach'),(['balls','strikes'],'count'),(['own_inventory'],'inventory'),(['human_call'],'initial_call')]:
        table=f[f.eligible&f.motion_valid].groupby(['split','role']+dimensions,observed=True).agg(opportunities=('game_pk','size'),attempts=('attempt','sum'),games=('game_pk','nunique')).reset_index()
        save(table,'sample_by_'+name)
    save(f[f.eligible].groupby(['split','role']).agg(opportunities=('game_pk','size'),estimated_wrong=('estimated_wrong','sum'),unchallenged_estimated_error=('unchallenged_estimated_error','sum')).reset_index(),'estimated_unchallenged_errors')
    # Shared local geometry/handedness cells, defined without challenge outcomes.
    f['tangent_bin']=np.where(f.sector.isin(['left','right']),np.floor(f.z_norm/.15),np.floor(f.plate_x/.3))
    f['distance_bin']=np.floor(f.distance_inches)
    f['support_cell']=f.sector.astype(str)+'|'+f.distance_bin.astype(str)+'|'+f.tangent_bin.astype(str)+'|'+f.stand.astype(str)+'|'+f.p_throws.astype(str)
    support=[];quantiles=[]
    for role in ['Batter','Defense']:
        base=f[f.primary&f.role.eq(role)]
        tr=base[base.split.eq('training')];te=base[base.split.eq('exploration')]
        trn=tr.groupby('support_cell').agg(train_n=('game_pk','size'),train_games=('game_pk','nunique'),train_attempts=('attempt','sum'))
        ten=te.groupby('support_cell').agg(test_n=('game_pk','size'),test_games=('game_pk','nunique'),test_attempts=('attempt','sum'))
        q=tr.groupby('support_cell').approach_out.quantile([.1,.25,.5,.75,.9]).unstack()
        q.columns=['a10','a25','a50','a75','a90'];q['approach_iqr']=q.a75-q.a25
        table=trn.join(ten,how='outer').join(q).fillna({'train_n':0,'train_games':0,'train_attempts':0,'test_n':0,'test_games':0,'test_attempts':0})
        table['retained']=table.train_n.ge(15)&table.train_games.ge(5)&table.test_n.ge(30)&table.test_games.ge(5)&table.approach_iqr.ge(.1)
        table['role']=role
        support.append(table.reset_index())
        q=q.reset_index();q['role']=role;quantiles.append(q)
    support=pd.concat(support,ignore_index=True);save(support,'local_trajectory_overlap')
    q=pd.concat(quantiles,ignore_index=True)
    f=f.merge(q,on=['role','support_cell'],how='left',validate='many_to_one')
    valid=set(zip(support.loc[support.retained,'role'],support.loc[support.retained,'support_cell']))
    f['common_support']=[(r,c) in valid for r,c in zip(f.role,f.support_cell)]
    # Geometry supports first; no outcome model has been fitted.
    summary=f[f.primary&f.common_support].groupby(['split','role']).agg(opportunities=('game_pk','size'),attempts=('attempt','sum'),games=('game_pk','nunique'),cells=('support_cell','nunique'),median_local_approach_iqr=('approach_iqr','median')).reset_index()
    save(summary,'common_support_sample')
    from trajectory_models import add_type_support
    f=add_type_support(f,OUT)
    write_json(OUT/'measurement_summary.json',dict(nonreserved_delivered=len(p),eligible_takes=int(p.eligible.sum()),complete_motion=len(f),eligible_complete=int(f.eligible.sum()),motion_valid=int(f.motion_valid.sum()),median_position_error_in=float(f.position_error_inches.median()),normal_ambiguous=int(f.ambiguous_normal.sum()),corner_pitches=int(f.corner.sum()),catcher_discrepancies=int(f.catcher_mismatch.sum()),possible_position_pitching=int(f.possible_position_pitching.sum()),reserved_records_accessed=False))
    f.to_pickle(CACHE/'prepared.pkl.gz',compression={'method':'gzip','compresslevel':1})
    write_json(CACHE/'manifest.json',dict(source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,split_sha256=hashlib.sha256((ROOT/'results/exploratory_directions/game_split.csv').read_bytes()).hexdigest(),queried_games=len(ids),reserved_records_accessed=False))
    print(pd.DataFrame(samples).to_string(index=False),flush=True)
    print('COMMON SUPPORT BEFORE MODELING:\n'+summary.to_string(index=False),flush=True)
    assert f[f.split.eq('training')].position_error_inches.quantile(.99)<.25,'Kinematic validation failed; stop trajectory inference'
    assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)


if __name__=='__main__':main()
