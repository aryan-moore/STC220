"""Verify provenance, denominators, timing, multiplicity and fitted identities."""
from common import *
from methods import *
import importlib.metadata
def main():
    checks=[]
    def ok(name,b,detail=''):
        assert b,(name,detail);checks.append(dict(check=name,passed=True,detail=detail))
    m=json.loads((OUT/'source_manifest.json').read_text())
    for name,digest in m['inputs'].items():ok('Source input unchanged '+name,sha(ROOT/name)==digest)
    for name,digest in m['cache_sha256'].items():ok('Prepared cache digest '+name,sha(OUT/name)==digest)
    ok('Protocol unchanged',sha(HERE/'protocol.json')==m['protocol_sha256'])
    ok('Frozen split unchanged',sha(ROOT/'results/exploratory_directions/game_split.csv')==m['split_sha256'])
    p=pd.read_pickle(OUT/'authorized_pitches.pkl.gz');o=pd.read_pickle(OUT/'opportunities.pkl.gz');pa=pd.read_pickle(OUT/'plate_appearances.pkl.gz');co=pd.read_pickle(OUT/'repeat_cohort.pkl.gz')
    for name,f in [('pitches',p),('opportunities',o),('PA',pa),('repeat cohort',co)]:
        _,yes,no=auth(f);ok('Protected games excluded from '+name,not set(f.game_pk)&no)
    ok('Unique raw pitch keys',not p.duplicated(KEY).any())
    ok('Unique adverse-call role per pitch',not o.duplicated(KEY).any())
    ok('No attempt with zero inventory',not o.loc[o.own_inventory.eq(0),'attempt'].any())
    ok('Requests partition into wins and losses',np.array_equal(o.attempt,o.won_request+o.lost_request))
    # Independent sequential pre-pitch replay from review metadata; inputs already hash-verified against prior official-log audit.
    for game,g in p.sort_values(KEY).groupby('game_pk',sort=False):
        a=g.iloc[0];bank={a.home_team:2,a.away_team:2}
        for r in g.itertuples(index=False):
            if r.inning>9:continue
            assert r.bat_inventory==bank[r.batting_team] and r.def_inventory==bank[r.fielding_team]
            if r.is_overturned==0:bank[r.challenge_team]-=1
    ok('Sequential inventory replay',True)
    first=p.drop_duplicates(['game_pk','at_bat_number'],keep='first')
    pp=pa[['game_pk','at_bat_number','bat_inventory','def_inventory']].merge(first[['game_pk','at_bat_number','bat_inventory','def_inventory']],on=['game_pk','at_bat_number'],suffixes=('_pa','_first'),validate='one_to_one')
    ok('PA exposure is at start, not result',bool(pp.bat_inventory_pa.eq(pp.bat_inventory_first).all() and pp.def_inventory_pa.eq(pp.def_inventory_first).all()))
    raw=pd.read_csv(OUT/'raw_challenge_rates.csv')
    for _,r in raw.iterrows():
        s=o[o.split.eq(r.split)&o.role.eq(r.role)&o.own_inventory.eq(r.inventory)]
        assert len(s)==r.n and np.isclose(s.attempt.mean(),r.attempt_rate) and s.attempt.sum()==r.attempts
    ok('Raw denominators reconcile',True)
    screen=pd.read_csv(OUT/'primary_screen.csv');valid=screen.p_value.notna()
    ok('All 148 declared primary associations retained',len(screen)==148 and valid.sum()==148)
    for method,key in [('fdr_bh','q_bh'),('holm','p_holm')]:ok('Multiplicity '+method,np.allclose(multipletests(screen.loc[valid,'p_value'],method=method)[1],screen.loc[valid,key],atol=1e-12))
    for role in ['Batter','Defense']:
        s=screen[screen.model.eq('Challenge geometry')&screen.role.eq(role)].set_index('outcome')
        ok('Fitted request accounting '+role,np.isclose(s.loc['attempt','estimate'],s.loc['won_request','estimate']+s.loc['lost_request','estimate'],atol=1e-10))
    # Rebuild the literal repeat-within-10 outcome from future adverse opportunities.
    lookup={k:g.sort_values('order') for k,g in o.groupby(['game_pk','team'])}
    for r in co.itertuples(index=False):
        q=lookup[(r.game_pk,r.team)];q=q[q.order>r.order].iloc[:10]
        assert len(q)==10 and r.repeat10==float(q.attempt.sum()>0)
        assert r.own_inventory==2-float(r.first_result=='Failed')
    ok('Repeat cohort uses exactly next10 adverse calls',True,str(len(co))+' team-game anchors')
    repeat=pd.read_csv(OUT/'repeat_challenge_rates.csv')
    for _,r in repeat.iterrows():
        q=co[co.split.eq(r.split)&co.own_inventory.eq(r.own_inventory)]
        assert len(q)==r.n and np.isclose(q.repeat10.mean(),r.repeat10)
    ok('Repeat rates reconcile',True)
    log=pd.read_csv(OUT/'logistic_robustness.csv')
    ok('Logistic Newton optimization converged',bool(log.max_gradient.lt(1e-6).all()))
    ok('Logistic directions agree with main',bool(log.estimate.lt(0).all()))
    robust=pd.read_csv(OUT/'challenge_robustness.csv')
    ok('Every challenge-request robustness estimate negative',bool(robust.loc[robust.outcome.eq('attempt'),'ci_high'].lt(0).all()))
    ok('Prior artifacts preserved',preserve()>0,str(preserve())+' files')
    versions={n:importlib.metadata.version(n) for n in ['numpy','pandas','scipy','statsmodels','patsy','reportlab','matplotlib','PyMuPDF']}
    dump('verification',dict(passed=True,checks=checks,protected_outcomes_accessed=False,versions=versions,code_sha256={x.name:sha(x) for x in HERE.glob('*.py')}));save('verification_checks',pd.DataFrame(checks));print(json.dumps(dict(passed=True,checks=len(checks))),flush=True)
if __name__=='__main__':main()
