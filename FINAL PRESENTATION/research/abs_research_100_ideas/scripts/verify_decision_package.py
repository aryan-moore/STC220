"""Artifact/data checks and an independent explicit-dummy paired-role calculation."""
from common import *
from models import nuisance
from scipy.linalg import lstsq
from statsmodels.stats.multitest import multipletests
checks=[]
def check(name,ok,detail=''):
 checks.append(dict(check=name,passed=bool(ok),detail=str(detail)))
 if not ok:raise AssertionError((name,detail))
r=pd.read_csv(OUT/'research_ranking.csv');f=pd.read_csv(OUT/'logs/missing_screen_results.csv')
check('All 100 original IDs ranked exactly once',len(r)==100 and set(r.idea_id)==set(range(1,101)) and r.idea_id.is_unique)
check('Ranks1through100',r['rank'].tolist()==list(range(1,101)))
check('Frozen initial registry unchanged',sha(OUT/'logs/registry_before_tests.csv')=='eb96189d117f83a1b1a84f352c798228f721136edc65fe131770bdbca9ecfaf7')
cols=['originality','contribution','statistical_feasibility','data_readiness','baseball_usefulness','scope_fit']
check('Scores reproduced',np.allclose(r[cols].to_numpy()@np.array([.2,.25,.2,.15,.1,.1]),r.weighted_score))
check('Score range',r[cols].ge(1).all().all() and r[cols].le(10).all().all())
check('Every idea has evidence assessment',r[['screen_finding','evidence_file','novelty_verdict','empirical_status']].notna().all().all())
missing=[p for paths in r.evidence_file for p in paths.split(';') if not (ROOT/p).is_file()]
check('All evidence files exist',not missing,missing)
check('No pending empirical status',not r.empirical_status.str.contains('pending').any())
check('Blocked original questions gated RED',r.loc[r.evidence_kind.eq('blocked'),'triage_final'].eq('RED').all())
o=pd.read_pickle(OUT/'logs/opportunities.pkl.gz');s,yes,no=auth(o)
p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p)
c=pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz');auth(c)
check('All loaded inputs whitelist only',all(set(z.game_pk)<=yes and not set(z.game_pk)&no for z in [o,p,c]))
check('483 distinct protected IDs',len(no)==483)
check('Unique pitch keys in each input',all(not z.duplicated(KEY).any() for z in [o,p,c]))
dm=json.loads((OUT/'logs/data_manifest.json').read_text())
check('Prepared cache hash',sha(OUT/'logs/opportunities.pkl.gz')==dm['analysis_cache_sha256'])
check('Canonical source cache hash',sha(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz')==dm['source_cache_sha256'])
check('Split hash',sha(ROOT/'results/exploratory_directions/game_split.csv')==dm['split_sha256'])
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])]
check('Positive exploration sample',len(e)==188289 and e.attempt.sum()==5707)
check('Role sample totals',e.groupby('role').size().to_dict()=={'Batter':58503,'Defense':129786})
check('Official outcomes only selected requests',o.loc[o.attempt.eq(0),'success_official'].isna().all())
check('Official outcome binary on requests',o.loc[o.attempt.eq(1),'success_official'].isin([0,1]).all())
check('Current inventories valid',o.own_inventory.isin([0,1,2]).all())
# Recompute source support summaries, without an effect search.
fields=['umpire','sv_id','age_bat','age_pit','pitcher_days_since_prev_game','venue_id','temperature','condition','wind_speed','day_night','is_dome_closed','plate_x','plate_z','sz_top','sz_bot','release_speed','release_extension','pfx_x','pfx_z']
coverage=pd.DataFrame([dict(field=k,rows=len(o),nonmissing=int(o[k].notna().sum()),missing_fraction=float(o[k].isna().mean()),unique=int(o[k].nunique())) for k in fields])
actual=pd.read_csv(OUT/'logs/field_coverage.csv');pd.testing.assert_frame_equal(actual,coverage,check_dtype=False)
check('Field coverage independently recomputed',True)
corner=e[e.margin.abs().between(.5,3)].groupby(['role','corner','wrong']).agg(n=('attempt','size'),requests=('attempt','sum')).reset_index()
pd.testing.assert_frame_equal(corner,pd.read_csv(OUT/'logs/corner_support.csv'),check_dtype=False)
check('Corner support independently recomputed',True)
check('209 defensive corner estimated errors',int(corner.query("role=='Defense' and corner==1 and wrong==1").n.iloc[0])==209)
nr=pd.read_csv(OUT/'logs/nonregular_abs_support.csv');post=nr[nr.game_type.isin(['D','F','L','W'])]
check('Postseason support correction',post.game_pk.nunique()==39 and post.reviews.sum()==187 and nr.reviews.sum()==452)
mask=f.p_value.notna()&~f.model.str.startswith('6_57_')
check('26 valid scalar contrasts',mask.sum()==26)
check('Holm adjustment independently recomputed',np.allclose(f.loc[mask,'holm_p'],multipletests(f.loc[mask,'p_value'],method='holm')[1]))
check('Pointwise intervals contain estimate',((f.loc[mask,'ci_low']<=f.loc[mask,'estimate'])&(f.loc[mask,'estimate']<=f.loc[mask,'ci_high'])).all())
check('Both unidentified original paired fits retained',f[f.model.isin(['46_paired','46_common_counts_near_boundary'])].status.str.contains('not identified').all())
check('Only corner request contrasts survive Holm',set(f.loc[mask&f.holm_p.lt(.05),'model'])=={'19_corner_Defense','19_corner_Defense_buffer'})
# Source-derived sequence support: genuine previous delivery in PA/pitcher group, not last called event.
d=p[p.delivered.eq(1)].sort_values(['game_pk','order']).copy();g=d.groupby(['game_pk','at_bat_number','pitcher'],sort=False)
d['previous_family']=g.family.shift();d['previous_number']=g.pitch_number.shift()
d['switch']=np.where(d.previous_family.notna()&d.family.notna()&d.pitch_number.gt(d.previous_number),d.family.ne(d.previous_family).astype(float),np.nan)
z=e.merge(d[KEY+['switch']],on=KEY,how='left',validate='one_to_one')
check('Sequence support and switch counts',len(z[z.role.eq('Batter')&z.switch.notna()])==31279 and len(z[z.role.eq('Defense')&z.switch.notna()])==94025 and int(z.loc[z.role.eq('Batter'),'switch'].sum())==14614 and int(z.loc[z.role.eq('Defense'),'switch'].sum())==51973)
# Independent dense least squares with explicit actor/pitcher dummies, no absorbed solver or normal-equation inversion.
q=e.merge(c[KEY+['challenging_player_id','person_role']],on=KEY,how='left',validate='one_to_one')
q=q[q.attempt.eq(1)&q.person_role.isin(['Batter','Catcher'])].copy();q['actor']=q.challenging_player_id
ids=q.groupby('actor').person_role.nunique();q=q[q.actor.isin(ids[ids.eq(2)].index)].copy();q['other_actor']=q.pitcher
check('Paired sample counts',len(ids[ids.eq(2)])==73 and q.person_role.value_counts().to_dict()=={'Catcher':2548,'Batter':293})
controls,names=nuisance(q,omit=('role',),geometry='absolute')
fe=pd.get_dummies(q[['actor','other_actor']].astype(str),drop_first=True,dtype=float).to_numpy()
x=np.column_stack([q.person_role.eq('Catcher').to_numpy(float),controls,fe,np.ones(len(q))])
beta,_,rank,_=lstsq(x,q.success_official.to_numpy(float),cond=1e-10,lapack_driver='gelsd')
reported=float(f.loc[f.model.eq('46_pitcher_identity'),'estimate'].iloc[0]);error=abs(float(beta[0])-reported)
check('Paired coefficient explicit-dummy verification',error<1e-7,f'absolute_difference={error:.3g}; dense_rank={rank}')
# Verify report headline numbers against the numerical CSV, independently of report writer.
expected={'19_corner_Defense':(-.02423257,29921),'19_corner_Defense_buffer':(-.01948302,25063),'29_request_Batter':(-.001858,31279),'29_request_Defense':(.001150,94025),'46_pitcher_identity':(.055920,2841),'3_53_feedback_40':(-.000886,9214),'98_request':(-.002550,25040)}
for model,(b,n) in expected.items():
 z=f[f.model.eq(model)].iloc[0];check('Report numerical crosscheck '+model,abs(z.estimate-b)<1e-6 and z.n==n)
check('Earlier files preserved',preserve()==2831)
required=['final_decision_report.md','full_ranking.md','research_ranking.csv','top_10_candidates.md','five_research_proposals.md','evidence_coverage.csv','methodology.md','data_audit.md','literature_review.md','README.md']
check('All deliverables present',all((OUT/k).is_file() and (OUT/k).stat().st_size>0 for k in required))
texts='\n'.join((OUT/k).read_text() for k in required if k.endswith('.md'))
check('No unresolved placeholders','TODO' not in texts and 'TBD' not in texts)
manifest={k:sha(OUT/k) for k in required}
save('logs/final_verification_checks.csv',pd.DataFrame(checks))
dump('logs/final_verification.json',dict(status='PASS',checks=len(checks),all_checks_passed=True,independent_paired_coefficient=float(beta[0]),paired_difference=error,ranking_rows=100,evidence_categories=r.evidence_kind.value_counts().to_dict(),protected_games=483,protected_outcomes_accessed=False,preserved_preexisting_files=2831,deliverable_sha256=manifest))
print('PASS',len(checks),'checks; paired coefficient difference',error)
