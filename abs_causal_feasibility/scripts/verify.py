"""Independent source arithmetic, selection, geometry, and preservation checks."""
from common import *
from PIL import Image
import fitz
checks=[]
def ck(name,condition,detail=''):
 checks.append(dict(check=name,passed=bool(condition),detail=str(detail)))
 assert condition,(name,detail)
mf=json.loads((OUT/'logs/input_manifest.json').read_text())
for p,h in mf['inputs'].items():ck('Frozen input '+p,sha(ROOT/p)==h)
db=ROOT/'Data/MLB.sqlite';ck('Database unchanged',[db.stat().st_size,db.stat().st_mtime_ns]==mf['database_stat'])
ck('All prior files preserved',preserve()==mf['prior_files'])
yes,no=auth();ledger=json.loads((OUT/'logs/local_query.json').read_text());ck('Local SQL whitelist',set(ledger['authorized_ids'])==yes and not yes&no)
plan=pd.read_csv(OUT/'tables/compact_sample_plan.csv').set_index('game_pk');ck('Fixed Friday plan',len(plan)==168 and pd.to_datetime(plan.date).dt.day_of_week.eq(4).all() and plan.scheduled_innings.eq(9).all() and plan.doubleheader.eq('N').all() and plan.rescheduled_from.isna().all() and plan.resume_date.isna().all())
ck('No protected AAA game IDs',not set(plan.index)&no)
for stem,folder,template in [('compact','compact','aaa2024_pbp_{}.json'),('summary','summaries','aaa2024_summary_{}.json')]:
 entries=json.loads((OUT/f'logs/{stem}_download_ledger.json').read_text());ck('Download coverage '+stem,len(entries)==168 and {e['game_pk'] for e in entries}==set(plan.index))
 for e in entries:
  path=OUT/'sources'/folder/template.format(e['game_pk']);ck('Source hash '+stem+str(e['game_pk']),e.get('status')!='failed' and sha(path)==e['sha256'])
for f in (OUT/'sources').glob('mlb2026_feed_*.json'):
 gid=int(f.stem.split('_')[-1]);ck('Permitted MLB provenance feed '+str(gid),gid in yes and gid not in no)
q=pd.read_csv(OUT/'tables/did_official_team_games.csv');ck('Complete source-counter sample',len(q)==336 and q.game_pk.nunique()==168 and q.team.nunique()==30)
ck('Zero-counter games retained',q.groupby('game_pk').requests.sum().eq(0).sum()==2 and len(q[~q.source_has_challenges])==4)
indexed=q.set_index(['game_pk','team']);cell={};policyflags=[]
for gid,s in plan.iterrows():
 obj=json.loads((OUT/'sources/summaries'/f'aaa2024_summary_{gid}.json').read_text());a=obj['gameData']['absChallenges'];ck('Date matches metadata '+str(gid),obj['gameData']['datetime']['officialDate']==s.date)
 for side in ['home','away']:
  team=int(s[side+'_id']);v=a[side];requests=int(v['usedSuccessful'])+int(v['usedFailed']);corrections=int(v['usedSuccessful']);r=indexed.loc[(gid,team)]
  ck('Independent official counter '+str(gid)+side,requests==r.requests and corrections==r.corrections and v['remaining']==r.remaining)
  key=(int(s.home_league),s.date>='2024-06-25');c=cell.setdefault(key,dict(n=0,r=0,c=0));c['n']+=1;c['r']+=requests;c['c']+=corrections
p=pd.read_csv(OUT/'tables/did_period_outcomes.csv').set_index(['league','post'])
for key,c in cell.items():
 r=p.loc[key];ck('Independent period aggregation '+str(key),r.team_games==c['n'] and r.requests==c['r'] and r.corrections==c['c'] and abs(r.requests_per_team_game-c['r']/c['n'])<1e-12 and abs(r.corrections_per_team_game-c['c']/c['n'])<1e-12 and abs(r.success_percent-100*c['c']/c['r'])<1e-12)
contrasts=pd.read_csv(OUT/'tables/did_descriptive_contrasts.csv').set_index('outcome')
for metric in ['requests_per_team_game','corrections_per_team_game','success_percent']:
 d=p.loc[(117,True),metric]-p.loc[(117,False),metric]-p.loc[(112,True),metric]+p.loc[(112,False),metric]
 ck('Independent DiD arithmetic '+metric,abs(d-contrasts.loc[metric,'arithmetic_did'])<1e-12)
 # No misleading assignment-valid interval is generated.
 ck('Descriptive label '+metric,not contrasts.loc[metric,'causal_estimate'] and not contrasts.loc[metric,'assignment_valid_ci_available'])
# Independent FWL recovery of the two descriptive fixed-effect contrasts.
controls=np.column_stack([np.ones(len(q)),pd.get_dummies(q.team.astype(str),drop_first=True,dtype=float),pd.get_dummies(q.date,drop_first=True,dtype=float),q.home.to_numpy(float)])
d=q.league.eq(117).to_numpy(float)*q.post.to_numpy(float);resid_d=d-controls@np.linalg.lstsq(controls,d,rcond=None)[0]
for metric,outcome in [('requests_per_team_game','requests'),('corrections_per_team_game','corrections')]:
 yy=q[outcome].to_numpy(float);resid_y=yy-controls@np.linalg.lstsq(controls,yy,rcond=None)[0];beta=resid_d@resid_y/(resid_d@resid_d)
 ck('Independent FE contrast '+metric,abs(beta-contrasts.loc[metric,'team_and_calendar_FE_did'])<1e-12)
weekly=pd.read_csv(OUT/'tables/did_weekly_outcomes.csv');trend=pd.read_csv(OUT/'tables/did_pretrend_diagnostics.csv')
for r in trend.itertuples():
 z=weekly[~weekly.post].pivot(index='week',columns='league',values=r.outcome);slope=np.polyfit(z.index,z[117]-z[112],1)[0]
 ck('Independent pretrend slope '+r.outcome,abs(slope-r.gap_slope_per_week)<1e-12)
ck('Pretrend weak precision stated',not trend.within_resolution.any())
dg=json.loads((OUT/'logs/did_gate.json').read_text());ck('Assignment units and causal gate',dg['treatment_assignment_clusters']==2 and dg['causal_models_fit']==0 and dg['observed_games']==168)
audit=pd.read_csv(OUT/'tables/did_measurement_comparison.csv');ck('Counter audit exact',len(audit)==322 and audit.request_difference.ne(0).sum()==69 and audit.correction_difference.ne(0).sum()==46)
sens=pd.read_csv(OUT/'tables/did_measurement_contrast_sensitivity.csv')
for row in sens.itertuples():
 field=row.outcome if row.source=='counter' else 'parsed_regulation_'+row.outcome
 rates=audit.groupby(['league','post'])[field].mean()
 val=rates.loc[(117,True)]-rates.loc[(117,False)]-rates.loc[(112,True)]+rates.loc[(112,False)]
 ck('Measurement sensitivity '+row.outcome+row.source,abs(val-row.descriptive_did)<1e-12 and not row.causal_estimate)
flags=pd.read_csv(OUT/'tables/did_counter_accounting_flags.csv');ck('Budget flags kept',len(flags)==7 and flags.league.eq(117).all() and set(flags.game_pk)<=set(q.game_pk))
first=pd.read_pickle(OUT/'logs/first_reviews_unfiltered.pkl.gz');auth(first)
r=pd.read_csv(OUT/'tables/rd_first_reviews.csv');auth(r)
ck('First anchor cohort',len(r)==3547 and r.game_pk.nunique()==1922 and r.own_bank_before.eq(2).all() and r.inning.le(9).all() and not r.duplicated(['game_pk','challenge_team']).any())
expected=first[first.inning.le(9)];ck('No future-survival filtering',set(map(tuple,expected[KEY].to_numpy()))==set(map(tuple,r[KEY].to_numpy())))
# Independently reconstruct distance from rectangle faces/corner offsets.
x=r.plate_x.to_numpy()*12;z=r.plate_z.to_numpy()*12;bot=r.sz_bot.to_numpy()*12;top=r.sz_top.to_numpy()*12
dx=np.maximum(abs(x)-8.5,0);dz=np.maximum.reduce([bot-z,z-top,np.zeros(len(r))]);outside=(dx>0)|(dz>0)
inner=np.minimum.reduce([x+8.5,8.5-x,z-bot,top-z]);distance=np.where(outside,np.sqrt(dx*dx+dz*dz)-1.45,-inner-1.45)
margin=distance*np.where(r.challenge_team.eq(r.batting_team),1,-1)
ck('Independent outcome-free geometry',np.max(abs(margin-r.margin_proxy.to_numpy()))<1e-12)
raw=pd.read_pickle(OUT/'logs/authorized_raw_reviews.pkl.gz');auth(raw);ck('Unsigned field never signed by outcome',raw.edge_distance_ft.gt(0).all() and raw.edge_distance_ft.nunique()==len(raw))
support=pd.read_csv(OUT/'tables/rd_bandwidth_support.csv')
for row in support.itertuples():
 s=r if row.role=='Pooled' else r[r.role.eq(row.role)];s=s[s.margin_proxy.abs().le(row.bandwidth_inches)]
 ck('Independent RD support '+row.role+str(row.bandwidth_inches),len(s)==row.n and s.margin_proxy.lt(0).sum()==row.left and s.margin_proxy.ge(0).sum()==row.right)
rg=json.loads((OUT/'logs/rd_gate.json').read_text());ck('RD stopping gate',not rg['proxy_signed_using_outcome'] and not rg['independent_official_signed_assignment_margin_verified'] and rg['outcome_RD_models_fit']==0 and rg['inventory_IV_models_fit']==0)
ck('Geometry disagreement exact',r.assignment_disagrees.sum()==1 and abs(r.loc[r.assignment_disagrees,'margin_proxy'].iloc[0]-.7667005037527215)<1e-12)
names=['rd_feasibility.md','did_feasibility.md','identification_assumptions.md','data_availability.md','literature_gap.md','design_comparison.md','README.md']
for name in names:ck('Requested report '+name,(OUT/name).stat().st_size>1000)
figs=json.loads((OUT/'logs/figure_manifest.json').read_text());ck('Six diagnostic figures',len(figs)==6)
for fig in figs:
 stem=OUT/'figures'/fig['figure']
 for ext in ['png','svg','pdf']:ck('Figure export '+fig['figure']+ext,stem.with_suffix('.'+ext).stat().st_size>1000)
 with Image.open(stem.with_suffix('.png')) as im:ck('300dpi '+fig['figure'],abs(im.info['dpi'][0]-300)<.1)
 with fitz.open(stem.with_suffix('.pdf')) as doc:ck('Vector PDF '+fig['figure'],len(doc)==1 and len(doc[0].get_images(full=True))==0)
ck('Final preservation',preserve()==3243)
visual=json.loads((OUT/'logs/visual_review.json').read_text())
for p,h in visual['artifact_sha256'].items():ck('Visual review current '+p,sha(OUT/p)==h)
save('logs/verification_checks.csv',pd.DataFrame(checks))
write('verification_report.md',f'''# Verification

PASS: {len(checks)} source, selection, arithmetic, geometry, export and preservation checks.

Independent source JSON arithmetic reproduces the four period cells and descriptive DiD. FWL residualization reproduces the two team/date/home-adjusted contrasts. An independent rectangle/corner calculation reproduces the outcome-free RD proxy and bandwidth counts. All selected Friday summaries are available; zero-request and flagged-counter games remain included. Six vector diagnostic figures have 300-dpi PNG copies.

All {preserve():,} pre-existing snapshot files remain unchanged, including the fallback poster. Frozen inputs and database size/mtime match. All 483 reserved MLB games remain excluded. The two MLB provenance feeds are explicitly authorized IDs.

This PASS verifies reproducibility and reporting, **not causal identification or source-counter truth**. No assignment-valid causal interval, inventory IV, outcome RD, survival or MSM effect was estimated. Pretrend intervals are working short-time-series diagnostics; reported policy contrasts remain descriptive. Counter/review discrepancies, legal denominator availability and operational exceptions remain unresolved. Visual review is recorded separately in `logs/visual_review.json`.
''')
dump('logs/final_verification.json',dict(status='PASS',checks=len(checks),prior_files_preserved=preserve(),protected_games=483,
 protected_outcomes_accessed=False,poster_modified=False,did_causal_models=0,rd_outcome_models=0,inventory_iv_models=0,
 descriptive_fe_models=2,assignment_clusters=2,rd_first_reviews=3547,aaa_pilot_games=168,legal_opportunities_verified=False,
 source_counter_truth_independently_verified=False,artifact_sha256={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='final_verification.json'}))
print('PASS',len(checks),'checks;',preserve(),'prior files preserved; 483 protected games excluded; poster unchanged')
