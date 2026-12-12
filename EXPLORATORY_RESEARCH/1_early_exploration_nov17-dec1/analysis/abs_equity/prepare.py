"""Only explicitly permitted games are selected; all previous work is read-only."""
import sqlite3,json
import numpy as np
import pandas as pd
from common import *

def main():
    OUT.mkdir(exist_ok=True); protect()
    assert (OUT/'literature_review.md').exists(), 'Complete novelty gate first'
    design=dict(created='2026-11-13 before new group contrasts',status='exploratory feasibility; no final protocol',
        novelty_gate='Bounded extension only; Stage B already studied. See literature_review.md.',
        sample='Regulation ordinary called pitches (ball/blocked_ball/called_strike); validated original human call; no pitchouts, automatic calls, swings or HBP; all geometry-classifiable calls enter even at zero inventory.',
        groups='Unweighted batter-median zone-height tertile cutoffs from training603. Apply these cutoffs to observed exploration geometry, including previously unseen hitters. Group labels refer to zone geometry, not independent measured stature.',
        geometry='Rounded 17in rectangle, radius1.45in, main boundary exclusion |d|<=0.5in. Full buffer grid0/0.25/0.5/1in and radii9/(2pi),1.45,9.25/(2pi), all reported.',
        outcomes=['adverse/all confidently classified called pitches','adverse/confidently classified initial called strikes','any incorrect/all confidently classified called pitches','attempts/estimated adverse errors with inventory','corrected/all estimated adverse errors','corrected/estimated adverse errors with inventory','zero inventory/all estimated adverse errors','run-stake weighted corrected/all estimated adverse errors'],
        contrasts='Large-minus-small tertile plus continuous zone height per1in; handedness L-minus-R separately; no player rankings.',
        uncertainty='Two-way game/batter clustered influence covariance with conservative max(two-way,game-only,batter-only) variance envelope and normal95% intervals. Conditional training cutoffs/ruler. No significance-based selection.',
        models='Linear probability associations, no causal claims. Primary additive context controls; pitcher-FE sensitivity. Categorized and continuous height specifications reported regardless of results.',
        controls='Fixed distance basis, zone-relative horizontal/vertical position, boundary sector, pitch family+velocity, pitching hand, count, inning phase, outs, bases, score group, home/away, month, starter proxy; inventory for conditional challenge and correction models. Additional pitcher fixed effects. No batter FE for between-hitter geometry.',
        support='For correction comparisons: boundary*distance-bin(.5,1,2,3,6,infinity)*two-strike*inventory-available common cells; >=10 errors and >=3 games in every tertile. Fixed pooled-cell standardization; failure remains reported.',
        practical='5 percentage points correction share = five extra corrections per100 estimated adverse errors. 1pp exposure = one extra estimated adverse error per100 classifiable called pitches. Planning conventions, not welfare thresholds.',
        run_value='Existing training-only RE288 stakes; report clipped and untruncated weights and negative-state counts; descriptive correction-stake fraction, not causal runs saved.',
        restrictions='No reserved observations; no final evaluation; no confirmatory protocol; preserve all prior work.')
    if (OUT/'analysis_design.json').exists(): assert json.loads((OUT/'analysis_design.json').read_text())==design
    else: jsave('analysis_design',design)
    split,ids=allowed(pd.DataFrame({'game_pk':[]}));ledger=[]
    cols=KEY+['game_date','home_team','away_team','inning','inning_topbot','batter','pitcher','fielder_2','description','pitch_type','balls','strikes','stand','p_throws','plate_x','plate_z','sz_top','sz_bot','release_speed','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b']
    with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        tables=c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        schema={name:[dict(zip(['cid','name','type','notnull','dflt_value','pk'],r)) for r in c.execute('PRAGMA table_info("'+name.replace('"','""')+'")')] for name, in tables}
        def query(table,fields):
            sql='SELECT '+fields+' FROM '+table+" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
            f=pd.read_sql_query(sql,c,params=ids);allowed(f)
            ledger.append(dict(table=table,sql=sql,permitted_ids=ids,rows=len(f)));return f
        p=query('pitches',','.join(cols)); a=query('abs_challenges','*'); gm=query('abs_games','*')
    jsave('database_schema',schema)
    (OUT/'queries.sql').write_text('-- Execute with the permitted_ids bindings in query_ledger.json; never remove IN restriction.\n\n'+';\n\n'.join(x['sql'] for x in ledger)+';\n')
    p,issues,_=reconstruct(p,a);save('inventory_issues',issues);assert issues.empty
    counts=a.groupby('game_pk').agg(n=('is_overturned','size'),wins=('is_overturned','sum')).reindex(ids,fill_value=0)
    gm=gm.set_index('game_pk').reindex(ids)
    assert gm.has_abs.eq(1).all() and counts.n.eq(gm.n_challenges).all() and counts.wins.eq(gm.n_overturned).all()
    p=p.merge(split[['game_pk','split']],on='game_pk',validate='many_to_one')
    p['bat_inventory']=p.batting_challenges_before.astype('Float64').astype(float)
    p['def_inventory']=p.home_challenges_before.where(p.inning_topbot.eq('Top'),p.away_challenges_before).astype('Float64').astype(float)
    # Check new reconstruction against the hash-validated, permitted-only prior cache.
    meta=json.loads((ROOT/'results/pitcher_location_abs/data_manifest.json').read_text())
    prior=ROOT/'results/pitcher_location_abs/permitted_pitch_events.pkl.gz'
    assert sha(prior)==meta['events_sha256']
    old=pd.read_pickle(prior);allowed(old)
    check=p.merge(old[KEY+['human_call','bat_inventory','def_inventory']],on=KEY,suffixes=('','_old'),validate='one_to_one')
    assert len(check)==len(p)==len(old)
    for field in ['human_call','bat_inventory','def_inventory']:
        assert (check[field].eq(check[field+'_old'])|(check[field].isna()&check[field+'_old'].isna())).all()
    p['bases']=sum(p['on_'+str(i)+'b'].notna().astype(int)*2**(i-1) for i in range(1,4))
    p['count']=p.balls.astype(int).astype(str)+'-'+p.strikes.astype(int).astype(str)
    p['score_bin']=np.select([(p.bat_score-p.fld_score).lt(-2),(p.bat_score-p.fld_score).gt(2)],[-1,1],default=0)
    p['phase']=((p.inning-1)//3).clip(upper=2).astype(int)
    p['month']=pd.to_datetime(p.game_date).dt.month.clip(lower=4)
    p['home']=p.inning_topbot.eq('Bot').astype(int)
    first=p.groupby(['game_pk','fielding_team']).pitcher.transform('first');p['starter']=p.pitcher.eq(first).astype(int)
    p['family']=np.select([p.pitch_type.isin(['FF','SI','FC']),p.pitch_type.isin(['SL','ST','CU','KC','CS','SV']),p.pitch_type.isin(['CH','FS','FO','SC'])],['Fastball','Breaking','Offspeed'],default='Other')
    regulation=p.inning.le(9);ordinary=regulation&p.description.isin(CALLED)&p.human_call.isin(['B','S'])
    valid=np.isfinite(p[['plate_x','plate_z','sz_top','sz_bot']]).all(axis=1)&p.sz_top.gt(p.sz_bot)&p.sz_bot.gt(0)
    save('sample_flow',pd.DataFrame([dict(stage=n,split=s,rows=int((v&p.split.eq(s)).sum()),games=p.loc[v&p.split.eq(s),'game_pk'].nunique()) for n,v in [('queried',pd.Series(True,index=p.index)),('regulation',regulation),('ordinary_called',ordinary),('valid_geometry',ordinary&valid)] for s in ['training','exploration']]))
    missing=[]
    for s in ['training','exploration']:
        q=p[ordinary&p.split.eq(s)]
        for field in cols[3:]+['human_call','bat_inventory','def_inventory']:
            missing.append(dict(split=s,field=field,n=len(q),missing=int(q[field].isna().sum()),nonfinite=int((~np.isfinite(q[field].dropna())).sum()) if pd.api.types.is_numeric_dtype(q[field]) else 0))
    save('field_missingness',pd.DataFrame(missing))
    f=classify(p[ordinary&valid].copy()).reset_index(drop=True)
    training=f[f.split.eq('training')];med=training.groupby('batter').zone_inches.median()
    cuts=med.quantile([1/3,2/3]).to_numpy();assert cuts[0]<cuts[1]
    f['height_group']=np.select([f.zone_inches.le(cuts[0]),f.zone_inches.le(cuts[1])],['Small','Middle'],default='Large')
    jsave('training_group_cutoffs',dict(lower_inches=cuts[0],upper_inches=cuts[1],training_batters=len(med),method='equal-batter quantiles of median training zone height; cutoffs fixed for all pitches'))
    save('batter_geometry_audit',f.groupby(['split','batter']).agg(n=('batter','size'),games=('game_pk','nunique'),zone_min=('zone_inches','min'),zone_max=('zone_inches','max'),zone_median=('zone_inches','median'),top_unique=('sz_top','nunique'),groups=('height_group','nunique')).reset_index())
    review=p[regulation&valid&p.is_overturned.notna()].copy();g=abs_geometry(review.plate_x,review.plate_z,review.sz_bot,review.sz_top)
    review['distance']=g.distance_inches.to_numpy();review['predicted_final']=np.where(review.distance.le(0),'S','B');review['agreement']=review.predicted_final.eq(review.final_call)
    review['zone_inches']=(review.sz_top-review.sz_bot)*12
    review['height_group']=np.select([review.zone_inches.le(cuts[0]),review.zone_inches.le(cuts[1])],['Small','Middle'],default='Large')
    save('review_geometry_validation',review.groupby(['split','height_group','challenging_player_type']).agg(n=('agreement','size'),agreements=('agreement','sum')).reset_index())
    save('review_geometry_disagreements',review.loc[~review.agreement,KEY+['split','batter','height_group','plate_x','plate_z','sz_top','sz_bot','distance','original_call','final_call','predicted_final']])
    residual=(f.sz_top/.535-f.sz_bot/.27).abs()*12
    bounds=f[['sz_bot','sz_top','zone_inches','plate_x','plate_z','release_speed']].describe(percentiles=[.001,.01,.5,.99,.999]).reset_index()
    save('tracking_ranges',bounds)
    rv=pd.read_csv(ROOT/'results/longitudinal_abs/run_value_table.csv')
    assert len(rv)==288 and rv.state.eq(np.arange(288)).all()
    f['run_stake']=rv.stake.to_numpy()[f.state.astype(int)];f['run_stake_signed']=rv.untruncated_stake.to_numpy()[f.state.astype(int)]
    f.to_pickle(OUT/'called_sample.pkl.gz',compression={'method':'gzip','mtime':0})
    jsave('query_ledger',ledger)
    jsave('data_manifest',dict(reserved_records_accessed=False,training_games=603,exploration_games=1339,reserved_excluded=483,queried_rows=len(p),called_geometry_rows=len(f),matched_prior_rows=len(check),
        reviewed=len(review),review_disagreements=int((~review.agreement).sum()),review_disagreements_beyond_half_inch=int((~review.agreement&review.distance.abs().gt(.5)).sum()),
        max_height_identity_residual_inches=float(residual.max()),missing_independent_height=True,missing_position_player_flag=True,missing_outage_flag=True,
        bounds_nonpositive=int((p.loc[ordinary,'sz_bot'].le(0)).sum()),bounds_reversed=int(p.loc[ordinary,'sz_top'].le(p.loc[ordinary,'sz_bot']).sum()),
        source_size=(ROOT/'Data/MLB.sqlite').stat().st_size,split_sha256=sha(ROOT/'results/exploratory_directions/game_split.csv'),called_sample_sha256=sha(OUT/'called_sample.pkl.gz'),run_ruler_sha256=sha(ROOT/'results/longitudinal_abs/run_value_table.csv')))
    protect();print('Prepared',len(f),'called pitches; no reserved observations.',flush=True)
if __name__=='__main__': main()
