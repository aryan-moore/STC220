"""Independent replay, explicit dummy fit and numerical/artifact reconciliation."""
import sqlite3,pickle,importlib.metadata
from common import *
from methods import *

def main():
    checks=[]
    def check(name,truth,detail=''):
        assert truth,(name,detail)
        checks.append(dict(check=name,passed=True,detail=detail))
    m=json.loads((OUT/'source_manifest.json').read_text());db=ROOT/'Data/MLB.sqlite';st=db.stat()
    check('Database source metadata unchanged',(st.st_size,st.st_mtime_ns)==(m['database_size'],m['database_mtime_ns']))
    check('Frozen split unchanged',sha(ROOT/'results/exploratory_directions/game_split.csv')==m['split_sha256'])
    check('Protocol unchanged',sha(HERE/'protocol.json')==m['protocol_sha256'])
    f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');p=pd.read_pickle(OUT/'authorized_events.pkl.gz');split,yes,no=auth(f);auth(p)
    check('No protected or unknown records',set(p.game_pk)==yes and not set(p.game_pk)&no)
    check('No duplicate pitch keys',not p.duplicated(KEY).any() and not f.duplicated(KEY).any())
    check('Cache digest matches',sha(OUT/'analysis_sample.pkl.gz')==m['cache_sha256'])
    ids=sorted(yes)
    sql="SELECT game_pk,at_bat_number,pitch_number,challenge_team,is_overturned,challenging_player_type FROM abs_challenges WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
        con.execute('PRAGMA query_only=ON');a=pd.read_sql_query(sql,con,params=ids)
    auth(a)
    s=p.sort_values(KEY).reset_index(drop=True)
    akeys=set(map(tuple,a[KEY].to_numpy()));cached=set(map(tuple,s.loc[s.review_anchor,KEY].to_numpy()))
    check('Review anchors agree with official authorized logs',akeys==cached)
    # Plain sequential state machine, independent of preparation's vector cumsum.
    official={tuple(r[:3]):r[3:] for r in a.itertuples(index=False,name=None)}
    for game,g in s.groupby('game_pk',sort=False):
        first=g.iloc[0];bank={first.home_team:2,first.away_team:2}
        for r in g.itertuples(index=False):
            if r.inning>9:continue
            assert r.home_challenges_before==bank[r.home_team] and r.away_challenges_before==bank[r.away_team]
            assert r.bat_inventory==bank[r.batting_team] and r.def_inventory==bank[r.fielding_team]
            event=official.get((r.game_pk,r.at_bat_number,r.pitch_number))
            if event is not None and event[1]==0:bank[event[0]]-=1
            assert min(bank.values())>=0
    check('Independent sequential pre-pitch inventory replay',True,f'{len(s)} authorized event rows')
    expected=s.review_anchor.to_numpy().copy()
    for _,g in s[s.delivered].groupby('game_pk',sort=False):
        ii=g.index.to_numpy();anchors=np.flatnonzero(g.review_anchor.to_numpy())
        for j in anchors:expected[ii[j:min(j+4,len(ii))]]=True
    check('Review exclusion uses delivered slots',np.array_equal(expected,s.review_or_next3.to_numpy()))
    q=f[f.split.eq('exploration')].dropna(subset=ALL).copy()
    check('Common complete-physical sample',len(q)==388512 and q.game_pk.nunique()==1338)
    main=pd.read_csv(OUT/'model_main.csv');within=pd.read_csv(OUT/'model_within_type.csv')
    check('All declared contrasts and outcomes retained',len(main)==len(ALL)*6 and len(within)==(len(LOCATION)+len(PHYSICAL))*6)
    for frame in [main,within]:
        mask=frame.contrast.isin(['bat_0_vs_1','bat_1_vs_2','def_0_vs_1','def_1_vs_2'])
        expected=multipletests(frame.loc[mask,'p_value'],method='holm')[1]
        check('Holm family reconciles '+str(int(mask.sum())),np.allclose(expected,frame.loc[mask,'p_holm'],atol=1e-12))
        check('Conservative SE dominates both cluster dimensions',bool((frame.se+1e-12>=frame.se_game).all() and (frame.se+1e-12>=frame.se_pitcher).all() and (frame.se+1e-12>=frame.se_two_way).all()))
        for o in frame.outcome.unique():
            for role in ['bat','def']:
                z=frame[frame.outcome.eq(o)].set_index('contrast').estimate
                assert np.isclose(z[role+'_0_vs_2'],z[role+'_0_vs_1']+z[role+'_1_vs_2'],atol=1e-10)
    check('Redundant contrasts reconcile',True)
    # Validate genuine-data coefficients against a completely explicit dummy design.
    c=q.groupby(['pitcher_game','bat_inventory']).size().unstack(fill_value=0).reindex(columns=[0,1,2],fill_value=0)
    games=q.loc[q.pitcher_game.isin(c.index[c[[0,1]].min(axis=1)>=3]),'game_pk'].drop_duplicates().sort_values().iloc[:12]
    small=q[q.game_pk.isin(games)].reset_index(drop=True)
    r,_,_,_=fit(small,['outside2','speed'],['pitcher_game','batter'],False,'Independent verification')
    x,names=make_design(small)
    d=np.column_stack([x,pd.get_dummies(small.pitcher_game).to_numpy(float),pd.get_dummies(small.batter).to_numpy(float)])
    beta=np.linalg.lstsq(d,small[['outside2','speed']].to_numpy(float),rcond=1e-11)[0]
    for c,v0 in CONTRASTS.items():
        v=np.r_[v0,np.zeros(len(names)-4)]
        for j,o in enumerate(['outside2','speed']):
            got=r.loc[r.contrast.eq(c)&r.outcome.eq(o),'estimate'].iloc[0]
            assert np.isclose(got,v@beta[:len(names),j],atol=1e-7),(c,o,got,v@beta[:len(names),j])
    check('Genuine-data explicit dummy fit agrees',True,f'{len(small)} pitches in {len(games)} games; 2 outcomes and all 6 contrasts')
    details=pickle.load((OUT/'main_cluster_scores.pkl').open('rb'))
    for c,z in details.items():
        r=main[main.contrast.eq(c)].set_index('outcome').loc[z['outcomes']]
        np.testing.assert_allclose(r.estimate,z['estimate'],atol=1e-12)
        var=np.maximum.reduce([np.diag(z['covariance']),np.diag(z['game_covariance']),np.diag(z['pitcher_covariance'])])
        np.testing.assert_allclose(r.se,np.sqrt(var),atol=1e-12)
    check('Saved main cluster scores reconcile',True)
    pperf=pd.read_csv(OUT/'prediction_performance.csv')
    check('Prediction paired loss differences reconcile',np.allclose(pperf.baseline_mse-pperf.inventory_mse,pperf.mse_improvement,atol=1e-9))
    check('Physical simultaneous bounds hold for both exhaustion contrasts',bool(within[within.contrast.isin(['bat_0_vs_1','def_0_vs_1'])&within.outcome.isin(['speed','spin','arm_side_move','vertical_move'])].pipe(lambda z:((z.sim_low>-z.bound)&(z.sim_high<z.bound)).all())))
    check('Prior artifacts preserved',preserve()>0,str(preserve())+' existing files')
    check('Source still unchanged',(db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns))
    versions={n:importlib.metadata.version(n) for n in ['numpy','pandas','scipy','statsmodels','scikit-learn','matplotlib','reportlab','PyMuPDF']}
    dump('verification',dict(passed=True,checks=checks,protected_outcomes_accessed=False,code_sha256={x.name:sha(x) for x in HERE.glob('*.py')},source_manifest_sha256=sha(OUT/'source_manifest.json'),versions=versions))
    save('verification_checks',pd.DataFrame(checks));print(json.dumps(dict(passed=True,checks=len(checks),versions=versions)),flush=True)
if __name__=='__main__':main()
