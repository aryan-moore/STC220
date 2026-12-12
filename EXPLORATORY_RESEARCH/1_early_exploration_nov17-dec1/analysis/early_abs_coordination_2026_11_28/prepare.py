"""Read-only, whitelist-only construction of early ABS first-loss cohorts.

Run from repository root with analysis/.venv/bin/python.
No full-season outcome file or protected game record is read.
"""
from pathlib import Path
import sys,os,json,hashlib,sqlite3
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'analysis'))
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import numpy as np
import pandas as pd
from abs_inventory import KEY,CALLED,reconstruct
from defensive_inventory_methods import team_inventories
from trajectory_features import abs_geometry

OUT=ROOT/'results/early_abs_coordination_2026_11_28'
OUT.mkdir(parents=True,exist_ok=True)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def write(name,x):
    (OUT/name).write_text(json.dumps(x,indent=2,default=lambda z:z.item() if hasattr(z,'item') else str(z))+'\n')

def save(name,f):f.to_csv(OUT/(name+'.csv'),index=False)

def fingerprint():
    ans={}
    for p in ROOT.rglob('*'):
        rel=p.relative_to(ROOT)
        if not p.is_file() or any(x in rel.parts for x in ['.git','.venv','__pycache__','early_abs_coordination_2026_11_28']):continue
        s=p.stat();v={'size':s.st_size,'mtime_ns':s.st_mtime_ns}
        if s.st_size<10_000_000:v['sha256']=sha(p)
        ans[str(rel)]=v
    return ans

def main():
    before=fingerprint();write('preservation_before.json',before)
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    allowed=split[split.split.isin(['training','exploration'])].copy()
    ids=allowed.game_pk.astype(int).tolist()
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(ids)==1942 and len(reserved)==483 and not set(ids)&reserved
    save('authorized_games',allowed)
    db=ROOT/'Data/MLB.sqlite';st=db.stat()
    earlier=json.loads((ROOT/'analysis/.trajectory_cache/manifest.json').read_text())
    assert (st.st_size,st.st_mtime_ns)==(earlier['source_size'],earlier['source_mtime_ns'])
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==earlier['split_sha256']
    cols=list(dict.fromkeys(KEY+['game_date','inning','inning_topbot','home_team','away_team','batter','pitcher','fielder_2',
        'description','balls','strikes','bat_score','fld_score','outs_when_up','on_1b','on_2b','on_3b',
        'plate_x','plate_z','sz_top','sz_bot','release_speed','pitch_type','stand','p_throws']))
    clause=" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    ledger=[]
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        write('schema.json',{tab:c.execute(f'PRAGMA table_info({tab})').fetchall() for tab in ['pitches','abs_challenges','abs_games']})
        def query(tab,fields):
            sql='SELECT '+fields+' FROM '+tab+clause
            f=pd.read_sql_query(sql,c,params=ids)
            assert set(f.game_pk)<=set(ids) and not set(f.game_pk)&reserved
            ledger.append({'table':tab,'sql':sql,'allowed_id_count':len(ids),'allowed_ids_sha256':hashlib.sha256(','.join(map(str,ids)).encode()).hexdigest(),'rows':len(f)})
            return f
        raw=query('pitches',','.join(cols));a=query('abs_challenges','*');games=query('abs_games','*')
    assert games.has_abs.eq(1).all()
    assert a.groupby('game_pk').size().reindex(ids,fill_value=0).sort_index().equals(games.set_index('game_pk').n_challenges.sort_index())
    print('Read only authorized records:',len(raw),'pitch events;',len(a),'challenges',flush=True)
    p,issues,linked=reconstruct(raw,a);save('inventory_issues',issues);assert issues.empty
    p=p.sort_values(KEY).reset_index(drop=True)
    p['event_order']=p.groupby('game_pk').cumcount()
    p=p.merge(allowed[['game_pk','split']],on='game_pk',validate='many_to_one')
    p['def_inventory'],p['bat_inventory']=team_inventories(p)
    p['role']=np.where(p.human_call.eq('S'),'Batter','Defense')
    p['team']=p.batting_team.where(p.role.eq('Batter'),p.fielding_team)
    p['own_inventory']=p.bat_inventory.where(p.role.eq('Batter'),p.def_inventory)
    p['other_inventory']=p.def_inventory.where(p.role.eq('Batter'),p.bat_inventory)
    p['attempt']=p.is_overturned.notna().astype(int)
    p['prior_team_attempts']=0
    is_attempt=p.attempt.eq(1)
    p.loc[is_attempt,'prior_team_attempts']=p.loc[is_attempt].groupby(['game_pk','challenge_team']).cumcount().to_numpy()
    p['geometry_complete']=p[['plate_x','plate_z','sz_top','sz_bot']].notna().all(axis=1)&p.sz_top.gt(p.sz_bot)
    p['distance_inches']=np.nan;p['sector']='missing'
    good=p.geometry_complete
    geo=abs_geometry(p.loc[good,'plate_x'],p.loc[good,'plate_z'],p.loc[good,'sz_bot'],p.loc[good,'sz_top'])
    p.loc[good,'distance_inches']=geo.distance_inches.to_numpy()
    p.loc[good,'sector']=geo.sector.to_numpy()
    p['oriented_margin']=p.distance_inches.where(p.role.eq('Batter'),-p.distance_inches)
    p['score_diff']=(p.bat_score-p.fld_score).where(p.role.eq('Batter'),p.fld_score-p.bat_score).clip(-10,10)
    p['base_state']=(p.on_1b.notna().astype(int)+2*p.on_2b.notna().astype(int)+4*p.on_3b.notna().astype(int))
    p['base_out']=3*p.base_state+p.outs_when_up
    p['half_index']=2*(p.inning-1)+p.inning_topbot.eq('Bot').astype(int)
    p['home']=p.team.eq(p.home_team).astype(int)
    p['actor_id']=p.batter.where(p.role.eq('Batter'),p.catcher)
    p['month']=pd.to_datetime(p.game_date).dt.month
    p['family']=np.select([p.pitch_type.isin(['FF','SI','FC']),p.pitch_type.isin(['SL','ST','CU','KC','SV','CS']),p.pitch_type.isin(['CH','FS','FO','SC'])],['Fastball','Breaking','Offspeed'],default='Other')
    mismatch=linked.loc[linked.catcher_abs.ne(linked.catcher),KEY]
    p['catcher_mismatch']=pd.MultiIndex.from_frame(p[KEY]).isin(pd.MultiIndex.from_frame(mismatch))
    loss=p[p.inning.le(9)&p.is_overturned.eq(0)&p.is_in_progress.eq(0)].copy()
    first=loss.groupby(['game_pk','challenge_team'],sort=False).head(1).copy()
    assert first.own_inventory.eq(2).all()
    cohort=first[first.inning.between(1,3)].copy()
    meta=['game_pk','challenge_team','event_order','inning','challenging_player_type','split','balls','strikes',
        'outs_when_up','score_diff','base_out','home','half_index','oriented_margin','month','prior_team_attempts','at_bat_number','pitch_number']
    cohort=cohort[meta].rename(columns={'challenge_team':'team',**{c:'loss_'+c for c in meta if c not in ['game_pk','challenge_team','split']}})
    names=a.set_index(KEY)[['challenging_player_id','challenging_player_name']]
    origin=first[first.inning.between(1,3)][KEY+['challenge_team']].join(names,on=KEY)
    cohort=cohort.merge(origin[['game_pk','challenge_team','challenging_player_id','challenging_player_name']],
        left_on=['game_pk','team'],right_on=['game_pk','challenge_team'],validate='one_to_one').drop(columns='challenge_team')
    cohort['loss_role']=cohort.loss_challenging_player_type.str.title()
    cohort['loss_group']=np.where(cohort.loss_role.eq('Batter'),'Batter','Defense')
    cohort['early_batter']=cohort.loss_role.eq('Batter').astype(int)
    assert not cohort.duplicated(['game_pk','team']).any()
    # Next actual challenge includes retained successes, and is strictly AFTER first loss.
    attempts=p[p.attempt.eq(1)&p.inning.le(9)].merge(cohort[['game_pk','team','loss_event_order']],
        left_on=['game_pk','challenge_team'],right_on=['game_pk','team'],suffixes=('','_cohort'),validate='many_to_one')
    attempts=attempts[attempts.event_order>attempts.loss_event_order].sort_values(KEY)
    nxt=attempts.groupby(['game_pk','challenge_team']).head(1)[['game_pk','challenge_team','challenging_player_type','event_order','inning','half_index']]
    nxt=nxt.rename(columns={'challenge_team':'team','challenging_player_type':'next_role','event_order':'next_event_order','inning':'next_inning','half_index':'next_half_index'})
    cohort=cohort.merge(nxt,on=['game_pk','team'],how='left',validate='one_to_one')
    cohort['next_role']=cohort.next_role.str.title().fillna('None')
    cohort['next_same_half']=cohort.next_half_index.eq(cohort.loss_half_index)&cohort.next_role.ne('None')
    # Potential adverse called pitches, INCLUDING zero inventory, retain the fixed cohort.
    q=p[p.inning.le(9)&p.is_delivered_pitch&p.description.isin(CALLED)&p.human_call.isin(['B','S'])].copy()
    q=q.merge(cohort,on=['game_pk','team','split'],validate='many_to_one')
    q=q[q.event_order>q.loss_event_order].copy().sort_values(KEY)
    assert q.own_inventory.isin([0,1]).all()
    assert not ((q.own_inventory==0)&q.attempt.eq(1)).any()
    q['since_loss_opportunity']=q.groupby(['game_pk','team']).cumcount()+1
    q['supported']=q.own_inventory.eq(1)
    q['first20']=q.since_loss_opportunity.le(20)
    q['same_half_as_loss']=q.half_index.eq(q.loss_half_index).astype(int)
    q['estimated_wrong']=q.geometry_complete&q.oriented_margin.gt(0)
    q['robust_wrong']=q.geometry_complete&q.oriented_margin.gt(.5)
    q['uncorrected']=q.robust_wrong&q.attempt.eq(0)
    q['uncorrected_nominal']=q.estimated_wrong&q.attempt.eq(0)
    # Metadata-only possible position pitching flag: no same-game fielding-position
    # classifier is claimed. Existing legal opportunity limits are disclosed.
    q.to_pickle(OUT/'cohort_opportunities.pkl.gz')
    cohort.to_pickle(OUT/'early_first_loss_team_games.pkl.gz')
    save('early_first_loss_team_games',cohort)
    a.to_pickle(OUT/'authorized_challenges.pkl.gz')
    counts=[]
    for sn in ['training','exploration','combined']:
        co=cohort if sn=='combined' else cohort[cohort.split.eq(sn)]
        qq=q if sn=='combined' else q[q.split.eq(sn)]
        for role in ['Batter','Catcher','Pitcher']:
            z=co[co.loss_role.eq(role)];v=qq[qq.loss_role.eq(role)]
            counts.append({'split':sn,'first_loss_role':role,'team_games':len(z),'games':z.game_pk.nunique(),
                'teams':z.team.nunique(),'initiating_players':z.challenging_player_id.nunique(),
                'potential_later_calls':len(v),'supported_later_opportunities':int(v.supported.sum()),
                'later_attempts':int(v.attempt.sum()),'supported_batter_opportunities':int((v.supported&v.role.eq('Batter')).sum()),
                'supported_defensive_opportunities':int((v.supported&v.role.eq('Defense')).sum()),
                'batter_actors':v.loc[v.role.eq('Batter'),'batter'].nunique(),
                'catcher_actors':v.loc[v.role.eq('Defense'),'catcher'].nunique(),
                'pitcher_actors':v.loc[v.role.eq('Defense'),'pitcher'].nunique()})
    count=pd.DataFrame(counts);save('cohort_counts',count)
    flows={'authorized_games':len(ids),'raw_pitch_events':len(raw),'all_challenges':len(a),
        'regulation_delivered_pitches':int((p.inning.le(9)&p.is_delivered_pitch).sum()),
        'regulation_team_first_losses':len(first),'early_first_loss_team_games':len(cohort),
        'early_first_loss_games':cohort.game_pk.nunique(),'later_adverse_calls':len(q),
        'later_inventory_supported':int(q.supported.sum()),'late_adverse_calls':int(q.inning.between(7,9).sum()),
        'geometry_missing_followup':int((~q.geometry_complete).sum()),'catcher_mismatch_followup':int(q.catcher_mismatch.sum())}
    write('sample_flow.json',flows)
    write('query_ledger.json',ledger)
    write('source_manifest.json',{'source_size':st.st_size,'source_mtime_ns':st.st_mtime_ns,'split_sha256':sha(ROOT/'results/exploratory_directions/game_split.csv'),
        'allowed_games':1942,'protected_ids_used_only_for_exclusion_check':483,'protected_game_records_accessed':False,
        'prepared_opportunities_sha256':sha(OUT/'cohort_opportunities.pkl.gz')})
    assert before==fingerprint(),'Existing project files changed'
    print(count.to_string(index=False),flush=True)
    print(json.dumps(flows),flush=True)

if __name__=='__main__':main()
