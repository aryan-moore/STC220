"""New four-hypothesis feasibility sample; exclusively whitelisted MLB games."""
from pathlib import Path
import hashlib
import json
import sqlite3
import numpy as np
import pandas as pd
from abs_inventory import KEY,CALLED,reconstruct
from defensive_inventory_methods import team_inventories
from trajectory_features import abs_geometry

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/abs_research_candidates'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def write_json(path,value):path.write_text(json.dumps(value,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v),allow_nan=False)+'\n')
def save(f,name):f.to_csv(OUT/(name+'.csv'),index=False)


def original_hashes():
    dirs=['results/trajectory_research','results/trajectory_audit_v2','results/trajectory_development_v3','reports/proposals/trajectory_revision','figures/trajectory_research']
    files=[p for d in dirs for p in (ROOT/d).rglob('*') if p.is_file()]
    files+=[ROOT/'results/exploratory_directions/game_split.csv',ROOT/'results/exploratory_directions/location_model.json']
    # Preserve every earlier source module; new candidate modules excluded.
    files += [p for p in (ROOT/'analysis').glob('*.py') if 'candidates' not in p.name]
    return {str(p.relative_to(ROOT)):sha(p) for p in files}


def parse_AAA():
    decoder=json.JSONDecoder();frames=[];summary=[]
    for role in ['batter','catcher','pitcher']:
        text=(OUT/'sources'/f'aaa2025_{role}.html').read_text()
        params=decoder.raw_decode(text.split('const serverParams = ',1)[1])[0]
        assert params['season']==['2025'] and params['level']=='aaa' and params['gameType']==['R']
        data=decoder.raw_decode(text.split('const absData = ',1)[1])[0]
        f=pd.DataFrame(data)
        assert f.year.eq(2025).all() and f.level.eq('AAA').all() and not f.id.duplicated().any()
        assert f.n_fails.eq(f.n_challenges-f.n_overturns).all()
        assert f.n_challenges.le(f.n_total_sample).all()
        positive=f.n_total_sample.gt(0)
        assert np.allclose(f.loc[positive,'rate_challenges'],f.loc[positive,'n_challenges']/f.loc[positive,'n_total_sample'])
        f['role']=role;f['player_id']=f.id.astype(int)
        columns=['player_id','player_name','role','year','level','n_total_sample','n_challenges','n_overturns','n_fails','exp_chal','exp_chal_gained','exp_chal_lost','exp_rate_overturns','n_teams','team_abbr','parent_org']
        frames.append(f[columns]);f.to_csv(OUT/'sources'/f'aaa2025_{role}.csv',index=False)
        summary.append(dict(role=role,players=len(f),opportunities=int(f.n_total_sample.sum()),challenges=int(f.n_challenges.sum()),overturns=int(f.n_overturns.sum()),
            players_with_challenge=int(f.n_challenges.gt(0).sum()),median_challenges=float(f.n_challenges.median()),
            p90_challenges=float(f.n_challenges.quantile(.9)),max_challenges=int(f.n_challenges.max()),
            attribution='Batter initiator' if role=='batter' else 'Catcher-attributed fielding; not pure initiator' if role=='catcher' else 'Five isolated reported initiators; incomplete opportunity denominator'))
    pd.concat(frames,ignore_index=True).to_csv(OUT/'aaa2025_players.csv',index=False)
    save(pd.DataFrame(summary),'aaa_source_summary')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    hashes=original_hashes();path=OUT/'original_file_hashes.json'
    if path.exists():assert json.loads(path.read_text())==hashes
    else:write_json(path,hashes)
    parse_AAA()
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    selected=split[split.split.isin(['training','exploration'])].copy();ids=selected.game_pk.astype(int).tolist()
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(ids)==1942 and len(reserved)==483 and not set(ids)&reserved
    save(selected,'queried_games')
    db=ROOT/'Data/MLB.sqlite';st=db.stat();source=json.loads((ROOT/'analysis/.trajectory_cache/manifest.json').read_text())
    assert (st.st_size,st.st_mtime_ns)==(source['source_size'],source['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==source['split_sha256']
    cols=KEY+['game_date','inning','inning_topbot','home_team','away_team','batter','pitcher','fielder_2','batter_name','pitcher_name',
        'description','balls','strikes','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b',
        'plate_x','plate_z','sz_top','sz_bot','release_speed','pitch_type','stand','p_throws']
    clause=" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    ledger=[]
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
        con.execute('PRAGMA query_only=ON')
        def query(table,fields):
            assert table in ['pitches','abs_challenges','abs_games'] and not set(ids)&reserved
            sql='SELECT '+fields+' FROM '+table+clause
            f=pd.read_sql_query(sql,con,params=ids);assert set(f.game_pk)<=set(ids)
            ledger.append(dict(table=table,sql=sql,permitted_ids=ids,rows=len(f),reserved_rows=0))
            return f
        raw=query('pitches',','.join(cols));a=query('abs_challenges','*');games=query('abs_games','*')
    assert games.has_abs.eq(1).all()
    assert a.groupby('game_pk').size().reindex(ids,fill_value=0).sort_index().equals(games.set_index('game_pk').n_challenges.sort_index())
    p,issues,linked=reconstruct(raw,a);save(issues,'inventory_issues');assert issues.empty
    p=p.merge(selected[['game_pk','split']],on='game_pk',validate='many_to_one')
    p=p[p.inning.le(9)&p.is_delivered_pitch].copy().reset_index(drop=True)
    d,b=team_inventories(p);p['def_inventory'],p['bat_inventory']=d.astype(int),b.astype(int)
    p['role']=np.where(p.human_call.eq('S'),'Batter','Defense')
    p['own_inventory']=p.bat_inventory.where(p.role.eq('Batter'),p.def_inventory)
    p['attempt']=p.is_overturned.notna().astype(int);p['success']=p.is_overturned.fillna(0).astype(int)
    p['eligible']=p.description.isin(CALLED)&p.own_inventory.ge(1)
    p['catcher_mismatch']=pd.MultiIndex.from_frame(p[KEY]).isin(pd.MultiIndex.from_frame(linked.loc[linked.catcher_abs.ne(linked.catcher),KEY]))
    counts=[]
    for label,sub in [('regulation_delivered',p),('ordinary_takes',p[p.description.isin(CALLED)]),('inventory_supported',p[p.eligible])]:
        for (sn,role),f in sub.groupby(['split','role']):counts.append(dict(stage=label,split=sn,role=role,opportunities=len(f),challenges=int(f.attempt.sum()),overturns=int(f.success.sum()),games=f.game_pk.nunique()))
    save(pd.DataFrame(counts),'sample_flow')
    f=p[p.eligible].copy().reset_index(drop=True)
    f=f.merge(a[KEY+['challenging_player_id','challenging_player_name','catcher']].rename(columns={'catcher':'catcher_abs'}),on=KEY,how='left',validate='one_to_one')
    f['actor_id']=f.batter.where(f.role.eq('Batter'),f.catcher).astype(int)
    f['person_role']=f.challenging_player_type.map({'batter':'Batter','catcher':'Catcher','pitcher':'Pitcher'})
    f['date']=pd.to_datetime(f.game_date).dt.strftime('%Y-%m-%d')
    f['month']=pd.to_datetime(f.date).dt.month.clip(lower=4)
    f['half']=np.where(pd.to_datetime(f.date)<pd.Timestamp('2026-07-01'),'early','late')
    f['phase']=((f.inning-1)//3).astype(int)
    f['score_diff']=(f.bat_score-f.fld_score).clip(-5,5)
    f['runners']=f[['on_1b','on_2b','on_3b']].notna().sum(axis=1)
    f['pitch_family']=np.select([f.pitch_type.isin(['FF','SI','FC']),f.pitch_type.isin(['SL','ST','CU','KC','SV']),f.pitch_type.isin(['CH','FS','FO'])],['Fastball','Breaking','Offspeed'],default='Other')
    f['geometry_missing']=~(f[['plate_x','plate_z','sz_top','sz_bot']].notna().all(axis=1)&np.isfinite(f[['plate_x','plate_z','sz_top','sz_bot']].fillna(0)).all(axis=1)&f.sz_top.gt(f.sz_bot))
    complete=~f.geometry_missing
    for column in ['distance_inches','nx','nz','sector']:f[column]=None if column=='sector' else np.nan
    geo=abs_geometry(f.loc[complete,'plate_x'],f.loc[complete,'plate_z'],f.loc[complete,'sz_bot'],f.loc[complete,'sz_top'])
    for column in ['distance_inches','nx','nz','sector']:f.loc[complete,column]=geo[column].to_numpy()
    f['oriented_margin']=f.distance_inches.where(f.role.eq('Batter'),-f.distance_inches)
    f['z_norm']=(f.plate_z-f.sz_bot)/(f.sz_top-f.sz_bot)
    # Experience from strictly prior observed dates, not within-day game-ID order.
    day=f.groupby(['role','actor_id','date']).agg(opps=('attempt','size'),challenges=('attempt','sum')).reset_index().sort_values(['role','actor_id','date'])
    for name in ['opps','challenges']:day['prior_observed_'+name]=day.groupby(['role','actor_id'])[name].cumsum()-day[name]
    f=f.merge(day[['role','actor_id','date','prior_observed_opps','prior_observed_challenges']],on=['role','actor_id','date'],validate='many_to_one')
    assert len(f)==273270 and f.attempt.sum()==8246
    assert set(f.game_pk)<=set(ids) and not set(f.game_pk)&reserved
    f.to_pickle(OUT/'mlb_opportunities.pkl.gz',compression={'method':'gzip','mtime':0})
    challenges=f[f.attempt.eq(1)].copy()
    challenges.to_csv(OUT/'mlb_challenges.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    save(challenges.groupby(['split','person_role']).agg(challenges=('attempt','size'),overturns=('success','sum'),players=('challenging_player_id','nunique'),games=('game_pk','nunique')).reset_index(),'actual_challenger_summary')
    write_json(OUT/'query_ledger.json',ledger)
    write_json(OUT/'data_manifest.json',dict(source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,
        split_sha256=source['split_sha256'],permitted_games=1942,reserved_records_accessed=False,raw_rows=len(raw),
        opportunities=len(f),challenges=int(f.attempt.sum()),overturns=int(f.success.sum()),geometry_missing=int(f.geometry_missing.sum()),
        catcher_mismatch=int(f.catcher_mismatch.sum()),model_data_sha256=sha(OUT/'mlb_opportunities.pkl.gz'),
        AAA_data='Official 2025 Triple-A HTML embedded JSON; stable IDs; raw role totals verified; no external 2026 records downloaded'))
    # Immediate priority checks before fitting outcome models.
    aaaa=pd.read_csv(OUT/'aaa2025_players.csv');overlap=[]
    for role,label,person in [('batter','Batter','batter'),('catcher','Defense','catcher')]:
        aa=aaaa[aaaa.role.eq(role)]
        bb=f[f.role.eq(label)].groupby(person).agg(opportunities=('attempt','size'),challenges=('attempt','sum'),overturns=('success','sum'))
        j=aa.merge(bb,left_on='player_id',right_index=True,validate='one_to_one')
        j.to_csv(OUT/f'immediate_overlap_{role}.csv',index=False)
        for minimum in [0,1,5,10]:
            keep=j.n_challenges.ge(minimum)&j.challenges.ge(minimum)
            sub=j[keep]
            overlap.append(dict(role=role,min_challenges_each=minimum,players=len(sub),aaa_challenges=int(sub.n_challenges.sum()),mlb_challenges=int(sub.challenges.sum())))
    save(pd.DataFrame(overlap),'immediate_overlap_counts')
    save(f.groupby(['split','role','inning']).agg(opportunities=('attempt','size'),challenges=('attempt','sum'),overturns=('success','sum')).reset_index(),'immediate_inning_counts')
    assert original_hashes()==hashes
    assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
    print('OVERLAP\n'+pd.DataFrame(overlap).to_string(index=False),flush=True)
    print('ACTUAL CHALLENGERS\n'+pd.read_csv(OUT/'actual_challenger_summary.csv').to_string(index=False),flush=True)
    print('Source, old files and reserved exclusion checks passed.',flush=True)


if __name__=='__main__':main()
