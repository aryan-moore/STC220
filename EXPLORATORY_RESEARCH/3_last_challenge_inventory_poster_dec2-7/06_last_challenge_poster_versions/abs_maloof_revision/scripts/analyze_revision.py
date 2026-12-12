"""Bounded case reconstruction and descriptive evaluation of frozen weights."""
from pathlib import Path
import hashlib,json,sqlite3
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss

OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];R=OUT/'results'
D=json.loads((R/'chart_data.json').read_text());KEY=['game_pk','at_bat_number','pitch_number']
INPUT={}
def source(path):
    p=ROOT/path;INPUT[path]=hashlib.sha256(p.read_bytes()).hexdigest();return p
def dump(n,a):
    (R/n).write_text(json.dumps(a,indent=2,allow_nan=False,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
def score_band(x):return np.where(np.asarray(x)<-2,-1,np.where(np.asarray(x)>2,1,0))
def display_name(x):
    if ',' in str(x):
        last,first=str(x).split(',',1);return first.strip()+' '+last.strip()
    return str(x)
def context(s,a,location=True):
    k=s.inning.eq(a.inning)&s.balls.eq(a.balls)&s.strikes.eq(a.strikes)&s.stand.eq(a.stand)&(score_band(s.score)==int(score_band(a.score)))
    if location:
        edges=[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf]
        v=pd.cut(s.margin,edges,labels=False);b=pd.cut(pd.Series([a.margin]),edges,labels=False).iloc[0];k&=v.eq(b)
    return k

def main():
    split=pd.read_csv(source('results/exploratory_directions/game_split.csv'))
    explore=set(split.loc[split.split.eq('exploration'),'game_pk']);reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(explore)==1339 and len(reserved)==483 and not explore&reserved
    data={};metrics=[];weights=[];esses=[];cal=[]
    for role in ['Batter','Defense']:
        s=pd.read_pickle(source(f'abs_poster_final/logs/audited_rows_{role}.pkl.gz')).reset_index(drop=True)
        assert set(s.game_pk)<=explore and not set(s.game_pk)&reserved and not s.duplicated(KEY).any()
        data[role]=s;z=s.own_inventory.eq(1).to_numpy();e=s.full_propensity.to_numpy();w=s.full_overlap_weight.to_numpy()
        assert np.allclose(w,np.where(z,1-e,e),rtol=0,atol=1e-12)
        p=float(z.mean());metrics.append(dict(role=role,n=len(s),games=s.game_pk.nunique(),one_fraction=p,auc=roc_auc_score(z,e),brier=brier_score_loss(z,e),constant_brier=p*(1-p),log_loss=log_loss(z,e),outside_05_95=float(((e<.05)|(e>.95)).mean()),evaluation='In-sample descriptive availability prediction; no independent validation'))
        bins=pd.qcut(e,10,labels=False,duplicates='drop')
        for b,q in s.assign(e=e,z=z,bin=bins).groupby('bin'):
            cal.append(dict(role=role,bin=int(b),n=len(q),mean_fitted=float(q.e.mean()),observed_one=float(q.z.mean()),min_fitted=float(q.e.min()),max_fitted=float(q.e.max())))
        for bank in [1,2]:
            b=s.own_inventory.eq(bank).to_numpy();v=w[b];ep=e[b]
            row=dict(role=role,bank=bank,n=int(b.sum()),propensity_min=float(ep.min()),propensity_max=float(ep.max()),weight_min=float(v.min()),weight_max=float(v.max()),max_normalized_weight=float(v.max()/v.sum()),outside_05_95=float(((ep<.05)|(ep>.95)).mean()))
            for q in [.01,.05,.5,.95,.99]:row['weight_q'+str(q)]=float(np.quantile(v,q));row['propensity_q'+str(q)]=float(np.quantile(ep,q))
            weights.append(row)
            for name,m in [('full',np.ones(len(s),bool)),('strict',s.retained.to_numpy(bool))]:
                ww=w*m*b;ev=ww*s.won_request;rq=ww*s.attempt
                esses.append(dict(role=role,target=name,bank=bank,n=int((m&b).sum()),requests=int(s.loc[m&b,'attempt'].sum()),successes=int(s.loc[m&b,'won_request'].sum()),ess=float(ww.sum()**2/(ww@ww)),request_ess=float(rq.sum()**2/(rq@rq)),success_ess=float(ev.sum()**2/(ev@ev)),sum_weights=float(ww.sum())))
    pd.DataFrame(metrics).to_csv(R/'model_fit_diagnostics.csv',index=False)
    pd.DataFrame(weights).to_csv(R/'weight_diagnostics.csv',index=False)
    pd.DataFrame(esses).to_csv(R/'effective_sample_sizes.csv',index=False)
    pd.DataFrame(cal).to_csv(R/'calibration_descriptive.csv',index=False)
    for q in D['ess']:
        row=next(x for x in esses if x['role']==q['role'] and x['bank']==q['bank'] and x['target']==('strict' if q['rule']=='reference' else 'full'))
        assert abs(row['ess']-q['ess'])<1e-7 and abs(row['success_ess']-q['correction_ess'])<1e-7
    balance=pd.read_csv(source('FINAL PRESENTATION/abs_hostile_review/results/balance_all_features.csv'))
    def family(f):
        if f.startswith(('batter_','pitcher_','catcher_')):return 'Player identities'
        if f.startswith(('team_','home_team_','team=')):return 'Team identities'
        if f.startswith(('location_','margin','sector=','zone_height')):return 'Pitch location / zone'
        if f.startswith(('count_stand=','stand=','p_throws=')):return 'Count / handedness'
        if f.startswith(('pitch_type=','velocity')):return 'Pitch type / speed'
        return 'Game context / workload'
    balance['family']=balance.feature.map(family)
    f=balance[balance.rule.isin(['full','reference'])].copy()
    f['raw_abs']=f.smd_before_full.abs();f['weighted_abs']=f.smd_after.abs()
    b=f.groupby(['role','rule','family']).agg(features=('feature','size'),unweighted_max=('raw_abs','max'),weighted_max=('weighted_abs','max')).reset_index()
    b.to_csv(R/'balance_by_family.csv',index=False)
    for q in D['balance']:
        a=b[b.role.eq(q['role'])&b.rule.eq('full')];assert abs(a.unweighted_max.max()-q['max_smd_before'])<1e-10 and abs(a.weighted_max.max()-q['max_smd_after'])<1e-10

    s=data['Defense'];fixed=s.inning.eq(7)&s.stand.eq('R')&s.score.between(-2,2)&s.margin.gt(0)&s.margin.le(.5)
    candidates=[];selected=[]
    for label,count in [('Excluded',(3,2)),('Retained',(0,0))]:
        c=s[fixed&s.balls.eq(count[0])&s.strikes.eq(count[1])&s.won_request.eq(1)].sort_values(['game_date',*KEY]).copy()
        assert len(c)>0;c['case_role']=label;c['selection_rank']=np.arange(1,len(c)+1);candidates.append(c)
        a=c.iloc[0];assert bool(a.retained)==(label=='Retained');selected.append((label,a))
    pd.concat(candidates,ignore_index=True)[['case_role','selection_rank',*KEY,'game_date','team','catcher','balls','strikes','margin','own_inventory','retained']].to_csv(R/'all_case_candidates.csv',index=False)
    gameids=sorted({int(a.game_pk) for _,a in selected});assert set(gameids)<=explore and not set(gameids)&reserved
    db=ROOT/'Data/MLB.sqlite';before=(db.stat().st_size,db.stat().st_mtime_ns)
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
        con.execute('PRAGMA query_only=ON')
        reviews=pd.read_sql_query('SELECT * FROM abs_challenges WHERE year=2026 AND game_type=? AND game_pk IN ('+','.join('?' for _ in gameids)+')',con,params=['R',*gameids]).sort_values(KEY)
        # Explicit names are used; the generic player_name column is not assumed to name the pitcher.
        cols=KEY+['year','game_type','game_date','home_team','away_team','inning','inning_topbot','batter','batter_name','pitcher','pitcher_name','fielder_2','balls','strikes','plate_x','plate_z','sz_bot','sz_top','bat_score','fld_score','stand','description','events']
        pitches=pd.read_sql_query('SELECT '+','.join(cols)+' FROM pitches WHERE year=2026 AND game_type=? AND game_pk IN ('+','.join('?' for _ in gameids)+')',con,params=['R',*gameids])
        games=pd.read_sql_query('SELECT * FROM games WHERE game_pk IN ('+','.join('?' for _ in gameids)+')',con,params=gameids)
    assert set(pitches.game_pk)<=set(gameids) and set(reviews.game_pk)<=set(gameids)
    assert (db.stat().st_size,db.stat().st_mtime_ns)==before
    reviews.to_csv(OUT/'sources/case_game_reviews.csv',index=False);pitches.to_csv(OUT/'sources/case_game_pitches.csv',index=False);games.to_csv(OUT/'sources/case_games.csv',index=False)
    cases=[];support=[];plots=[];sequence=[]
    for label,a in selected:
        key={k:int(a[k]) for k in KEY};match=lambda d:np.logical_and.reduce([d[k].eq(v) for k,v in key.items()])
        rev=reviews[match(reviews)].iloc[0];raw=pitches[match(pitches)].iloc[0]
        assert rev.challenging_player_type=='catcher' and rev.challenging_player_id==a.catcher
        assert rev.original_call=='B' and rev.final_call=='S' and rev.is_overturned==1
        for col in ['batter','pitcher','balls','strikes','inning','plate_x','plate_z','sz_bot','sz_top','bat_score','fld_score']:
            assert np.isclose(raw[col],a[col],atol=1e-10,rtol=0),(label,col)
        assert raw.game_type=='R' and raw.year==2026 and raw.stand=='R'
        local_reviews=reviews[reviews.game_pk.eq(a.game_pk)].sort_values(KEY)
        prior=local_reviews[(local_reviews.at_bat_number<a.at_bat_number)|((local_reviews.at_bat_number==a.at_bat_number)&(local_reviews.pitch_number<a.pitch_number))]
        failures=prior[prior.challenge_team.eq(a.team)&prior.is_overturned.eq(0)]
        assert 2-len(failures)==int(a.own_inventory)
        height=float(a.sz_top-a.sz_bot)
        row=dict(case_role=label,**key,date=str(a.game_date)[:10],catcher=rev.challenging_player_name,catcher_id=int(a.catcher),team=str(a.team),opponent=str(a.batting_team),batter=display_name(raw.batter_name),batter_source_name=raw.batter_name,batter_id=int(a.batter),pitcher=display_name(raw.pitcher_name),pitcher_id=int(a.pitcher),inning=int(a.inning),half=str(a.inning_topbot),batting_score=int(a.bat_score),fielding_score=int(a.fld_score),balls=int(a.balls),strikes=int(a.strikes),batter_hand=str(a.stand),challenges_before=int(a.own_inventory),prior_team_failures=len(failures),original_call='ball',final_call='strike',official_overturn=True,event=None if pd.isna(a.events) else str(a.events),plate_x_ft=float(a.plate_x),plate_x_in=float(a.plate_x*12),plate_z_ft=float(a.plate_z),sz_bot_ft=float(a.sz_bot),sz_top_ft=float(a.sz_top),z_normalized=float((a.plate_z-a.sz_bot)/height),reconstructed_margin_in=float(a.margin),official_edge_distance_ft=float(rev.edge_distance_ft),overlap_weight=float(a.full_overlap_weight),retained=bool(a.retained),venue=games.set_index('game_pk').loc[a.game_pk,'venue_name'])
        cases.append(row)
        for scope,loc in [('Strict',True),('Location combined',False)]:
            m=context(s,a,loc);q=s[m]
            for bank in [1,2]:
                g=q[q.own_inventory.eq(bank)];support.append(dict(case_role=label,scope=scope,bank=bank,opportunities=len(g),games=g.game_pk.nunique(),requests=int(g.attempt.sum()),successes=int(g.won_request.sum())))
            if scope=='Location combined':
                p=q[KEY+['own_inventory','plate_x','plate_z','sz_bot','sz_top','margin','attempt','won_request']].copy();p['case_role']=label;p['in_strict_cell']=context(q,a,True).to_numpy();p['x_in']=12*p.plate_x;p['z_normalized']=(p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot)
                p['inside_plot']=p.x_in.between(-24,24)&p.z_normalized.between(-.75,1.75);plots.append(p)
        for _,rv in local_reviews[local_reviews.challenge_team.eq(a.team)&((local_reviews.at_bat_number<a.at_bat_number)|match(local_reviews))].iterrows():
            rp=pitches[(pitches.game_pk==rv.game_pk)&(pitches.at_bat_number==rv.at_bat_number)&(pitches.pitch_number==rv.pitch_number)].iloc[0]
            earlier=local_reviews[local_reviews.challenge_team.eq(a.team)&((local_reviews.at_bat_number<rv.at_bat_number)|((local_reviews.at_bat_number==rv.at_bat_number)&(local_reviews.pitch_number<rv.pitch_number)))]
            left=2-int(earlier.is_overturned.eq(0).sum())
            sequence.append(dict(case_role=label,**{k:int(rv[k]) for k in KEY},challenger=rv.challenging_player_name,role=rv.challenging_player_type,team=rv.challenge_team,inning=int(rp.inning),half=rp.inning_topbot,balls=int(rp.balls),strikes=int(rp.strikes),original=rv.original_call,final=rv.final_call,overturn=int(rv.is_overturned),before=left,after=left-int(rv.is_overturned==0)))
    pd.DataFrame(support).to_csv(R/'case_support.csv',index=False)
    pd.concat(plots,ignore_index=True).to_csv(R/'case_plot_pitches.csv',index=False)
    pd.DataFrame(sequence).to_csv(R/'case_sequence.csv',index=False);dump('cases.json',cases)
    primary=next(x for x in cases if x['case_role']=='Excluded');buddy=next(x for x in cases if x['case_role']=='Retained')
    assert primary['game_pk']==822946 and primary['catcher']=='Hunter Feduccia' and primary['batter']=='Wyatt Langford'
    assert buddy['game_pk']==823801 and buddy['catcher']=='Tyler Heineman'
    sup=pd.DataFrame(support).set_index(['case_role','scope','bank'])
    assert sup.loc[('Excluded','Strict',1),'opportunities']==1 and sup.loc[('Excluded','Strict',2),'opportunities']==0
    assert sup.loc[('Retained','Strict',1),'opportunities']==sup.loc[('Retained','Strict',2),'opportunities']==12
    for bank in [1,2]:assert sup.loc[('Excluded','Location combined',bank),'opportunities']>=5 and sup.loc[('Excluded','Location combined',bank),'games']>=3
    # Joint retention table is the same bounded set of previously reported relaxations.
    rows=[dict(rule='full',label='Before restriction',opportunities=129786,requests=3103,corrections=1799,opportunity_pct=100,request_pct=100,correction_pct=100)]
    for name,title in [('reference','Strict'),('omit_inning','Combine innings'),('omit_count','Combine counts'),('omit_geometry','Combine location')]:
        r=next(x for x in D['relaxations'] if x['rule']==name);rows.append(dict(r,label=title))
    pd.DataFrame(rows).to_csv(R/'coordinated_retention.csv',index=False)
    dump('case_query_ledger.json',dict(database='Data/MLB.sqlite',read_only=True,game_ids=gameids,guard='Both IDs must belong to the 1,339 exploration games before any pitch/review query',pitch_rows=len(pitches),review_rows=len(reviews),protected_outcomes_read=False,database_metadata_unchanged=True,columns=cols,query_conditions="year=2026 AND game_type='R' AND game_pk IN (explicit selected-game IDs)",name_fields=['challenging_player_name','batter_name','pitcher_name']))
    dump('revision_inputs.json',INPUT)
    print('Cases:',json.dumps(cases,indent=2));print(pd.DataFrame(support).to_string(index=False));print('Model diagnostics:',pd.DataFrame(metrics).to_string(index=False))

if __name__=='__main__':main()
