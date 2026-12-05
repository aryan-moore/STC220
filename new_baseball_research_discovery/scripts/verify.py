from common import *
from PIL import Image
from scipy import sparse
from scipy.sparse.linalg import lsmr
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from statsmodels.stats.multitest import multipletests
import fitz
checks=[]
def ck(name,value,detail=''):
 checks.append(dict(check=name,passed=bool(value),detail=str(detail)));assert value,(name,detail)

for p,h in json.loads((OUT/'logs/input_manifest.json').read_text()).items():ck('Input hash '+p,sha(ROOT/p)==h)
ck('All original snapshot files unchanged',preserve()==3854)
frozen=pd.read_csv(OUT/'logs/ideas_100_before_models.csv');ck('Original registry hash',sha(OUT/'logs/ideas_100_before_models.csv')==json.loads((OUT/'logs/registry_before_models.json').read_text())['sha256'])
i=pd.read_csv(OUT/'ideas_100.csv');r=pd.read_csv(OUT/'rankings_100.csv');ck('All100 exact IDs',set(i.id)==set(range(1,101)) and len(i)==100 and i.id.is_unique and len(r)==100)
ck('Original names/questions preserved',i.set_index('id').name.equals(frozen.set_index('id').name))
ck('Full ranking unique',r['rank'].tolist()==list(range(1,101)) and set(r.id)==set(range(1,101)))
weights=dict(originality=.25,contribution=.25,data=.20,credibility=.15,scope=.15)
ck('All scores in1–10',i[list(weights)].ge(1).all().all() and i[list(weights)].le(10).all().all())
ck('User weighted scores',np.allclose(sum(r[c]*v for c,v in weights.items()),r.weighted_score_10))
ck('Gate order precedes score',r.priority_tier.is_monotonic_increasing and r.head(5).novelty_gate.eq('CONDITIONAL_DOCUMENTED_GAP').all() and r.head(5).data_gate.eq('USABLE_NARROW_TARGET').all())
ck('Correct shortlist',r.head(5).id.tolist()==[29,73,3,17,32])
ck('All ideas operationalized and audited',i.question.notna().all() and i.required_data.notna().all() and i.main_obstacle.notna().all() and i.data_audit_executed.all())
ck('All RED reasons specific',set(i.loc[i.feasibility.eq('RED'),'id'])=={53,64,88,96,99} and i.loc[i.feasibility.eq('RED'),'main_obstacle'].str.len().gt(100).all())
ck('Exact/proxy distinction',not i.loc[i.id.isin([13,14,24,26,27,38,57,83]),'exact_registered_target_tested'].any())
ck('No fabricated blocked estimates',not i.loc[i.id.isin([53,59,85]),'empirical_test_executed'].any())
ck('Every top15 has an executed fit',r.head(15).empirical_test_executed.all())
ck('No verified novelty claim',not i.novelty_verified.any() and not json.loads((OUT/'logs/decision.json').read_text())['unconditional_go'])
sources=pd.read_csv(OUT/'results/literature_sources.csv');valid=set(sources.source_id)
ck('Source mapping valid',all(set(x.split(';'))<=valid for x in i.closest_source_ids))
ck('Walk overlap incorporated',i.loc[i.id.eq(72),'novelty_gate'].iloc[0]=='FAIL_GENERIC_QUESTION' and 'Full55' in sources.loc[sources.source_id.eq('S06'),'verification'].iloc[0])
ck('No paper redistribution',not (OUT/'sources/leonard2024.pdf').exists())

raw=pd.read_pickle(OUT/'results/permitted_features.pkl.gz');auth(raw);ck('Authorized source counts',len(raw)==573061 and raw.game_pk.nunique()==1942)
yes,no=auth();ck('All483 excluded',len(no)==483 and not set(raw.game_pk)&no)
for file in ['command_matched_pitch_keys.csv','historical_pilot_games.csv','command_join_pilot.csv']:
 f=pd.read_csv(OUT/'results'/file);ck('No reserved ID '+file,not set(f.game_pk)&no)
keys=pd.read_csv(OUT/'results/command_matched_pitch_keys.csv');ck('Unique independently matched keys',not keys.duplicated(KEY).any() and not keys.duplicated(['game_pk','play_id']).any() and len(keys)==76524 and keys.game_pk.nunique()==285)
ck('2025 source only',pd.to_datetime(keys.date).dt.year.eq(2025).all())
for ledger_name in ['new_downloads.json','command_extension_downloads.json']:
 for record in json.loads((OUT/'logs'/ledger_name).read_text()):
  p=OUT/record['file'];p=p if p.exists() else OUT/'sources'/record['file'];ck('Cached source hash '+record['file'],sha(p)==record['sha256'])
audit=json.loads((OUT/'results/command_extension_audit.json').read_text());ck('Source/target coverage explicitly qualified',audit['matched_games']==285 and audit['eligible_consecutive_block_pairs']==361 and audit['protected_accessed'] is False)
parts=[]
for file,label in [('association_screen.csv','primary'),('forecast_associations.csv','forecast'),('command_sequence_associations.csv','command'),('walk_robustness.csv','walk'),('promoted_priority_associations.csv','promoted')]:
 a=pd.read_csv(OUT/'results'/file);parts.append(a)
 if 'lsqr_status_x' in a:ck('Converged '+file,a.lsqr_status_x.isin([1,2,4,5]).all() and a.lsqr_status_y.isin([1,2,4,5]).all())
 if 'lsqr_x' in a:ck('Converged '+file,a.lsqr_x.isin([1,2,4,5]).all() and a.lsqr_y.isin([1,2,4,5]).all())
allr=pd.read_csv(OUT/'results/all_scalar_tests.csv');ck('Every scalar logged',len(allr)==48 and len(allr)==sum(len(a) for a in parts))
ck('BH family verified',np.allclose(multipletests(allr.p_value,method='fdr_bh')[1],allr.q_bh_all_scalar_tests))
ck('Empirical flags match fitted family',set(i.loc[i.empirical_test_executed,'id'])==set(allr.id)|{22})
ck('Working CI signs/SE',allr.se.gt(0).all() and (allr.ci_low<allr.estimate).all() and (allr.ci_high>allr.estimate).all())

# Independent chronology reconstruction from original pitch records.
p=raw[raw.game_date.lt('2026-09-01')&raw.delivered&~raw.possible_position_pitching].copy();p['z']=(p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot)
h=p[p.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play'])].dropna(subset=['bat_speed','swing_length','plate_x','z','release_speed','pitch_type']).sort_values(['game_date']+KEY).copy();h['block']=h.groupby('batter').cumcount()//50
expected=h.groupby(['batter','block']).agg(n=('game_pk','size'),date=('game_date','max'));expected=expected[expected.n.eq(50)].reset_index().rename(columns={'batter':'player'})
hb=pd.read_csv(OUT/'results/hitter_blocks.csv',parse_dates=['date','target_end']);joined=hb.merge(expected,on=['player','block'],validate='one_to_one',suffixes=('','_independent'));ck('Independent date-ordered hitter block membership',len(joined)==len(hb)==len(expected) and joined.date.eq(joined.date_independent).all())
next_date=hb.sort_values(['player','block']).groupby('player').date.shift(-1);sortedh=hb.sort_values(['player','block']);ck('Future target is next chronological block',next_date.fillna(pd.Timestamp('1900-01-01')).eq(sortedh.target_end.fillna(pd.Timestamp('1900-01-01'))).all())
ck('No target preceding current block',hb.loc[hb.target_end.notna(),'target_end'].ge(hb.loc[hb.target_end.notna(),'date']).all())
fp=pd.read_csv(OUT/'results/forecast_predictions.csv');fc=pd.read_csv(OUT/'results/forecast_screen.csv')
for row in fc.itertuples():
 f=fp[fp.id.eq(row.id)&fp.cohort.eq(row.cohort)];b0=float(np.sqrt(np.mean((f.target-f.baseline)**2)));b1=float(np.sqrt(np.mean((f.target-f.augmented)**2)));gain=float(np.mean((f.target-f.baseline)**2-(f.target-f.augmented)**2))
 ck('Forecast arithmetic '+str(row.id)+row.cohort,len(f)==row.test_blocks and f.player.nunique()==row.test_players and abs(b0-row.baseline_rmse)<1e-12 and abs(b1-row.augmented_rmse)<1e-12 and abs(gain-row.mse_gain)<1e-12)
 ck('Forecast chronology '+str(row.id)+row.cohort,pd.to_datetime(f.date).between('2026-08-01','2026-08-31').all())
 for player in f.player.unique():
  held=int(hashlib.sha256(f'220-player-hold-{int(player)}'.encode()).hexdigest()[:8],16)%5==0
  assert held==(row.cohort=='held_players')
ck('Held-player partitions',True)
cp=pd.read_csv(OUT/'results/command_prediction.csv');ck('Independent identities held in primary classifier',cp.loc[cp.cohort.eq('both_players_held'),'test_swings'].iloc[0]==803 and cp.loc[cp.cohort.eq('both_players_held'),'train_swings'].iloc[0]==7203)
ck('Classifier loss arithmetic',np.allclose(cp.baseline_brier-cp.augmented_brier,cp.brier_gain))
cf=pd.read_csv(OUT/'results/command_forecast.csv');ck('Target forecast denominators disclosed',cf.loc[cf.cohort.eq('held_players'),'test_blocks'].eq(19).all() and cf.loc[cf.cohort.eq('held_players'),'test_players'].eq(10).all())

# Independently refit the main2025 slope using LSMR, not the LSQR screening routine.
q=pd.read_pickle(OUT/'results/command_sequence_features.pkl.gz');q=q[q.game_date.ge('2025-09-15')&q.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play'])&q.prev_type.notna()].copy()
q['y']=q.description.isin(['swinging_strike','swinging_strike_blocked']).astype(float);q['x']=q.plate_x;q['z']=(q.plate_z-q.sz_bot)/(q.sz_top-q.sz_bot);q['x2']=q.x**2;q['z2']=q.z**2;q['xz']=q.x*q.z;q['miss10']=q.miss/10;q['miss10_sq']=q.miss10**2;q['pt']=q.pitcher.astype(str)+':'+q.pitch_type
num=['x','z','x2','z2','xz','release_speed','pfx_x','pfx_z','prev_x','prev_z','prev_speed','inning','outs_when_up','miss10','miss10_sq'];cat=['count_cat','stand','p_throws','batter','pt'];q=q.dropna(subset=num+cat+['surprise_bits','y']);a=StandardScaler().fit_transform(q[num]);X=sparse.hstack([sparse.csr_matrix(np.column_stack([np.ones(len(q)),a])),OneHotEncoder().fit_transform(q[cat].astype(str))],format='csr');norm=np.sqrt(np.asarray(X.power(2).sum(axis=0)).ravel());X=X@sparse.diags(1/np.where(norm>0,norm,1));y=q.y.to_numpy();x=q.surprise_bits.to_numpy();ry=y-X@lsmr(X,y,atol=1e-11,btol=1e-11,maxiter=2000)[0];rx=x-X@lsmr(X,x,atol=1e-11,btol=1e-11,maxiter=2000)[0];be=float(rx@ry/(rx@rx));saved=allr[allr.id.eq(29)&allr.specification.eq('plus_glove_miss')].iloc[0];ck('Independent LSMR main coefficient',len(q)==19537 and abs(be-saved.estimate)<1e-8,be)
mech=allr[allr.id.eq(73)].iloc[0];ck('Mechanics inch conversion',abs(mech.estimate*12-(-.0146993977814807))<1e-9 and mech.n==35314)
for file in ['README.md','literature_screen.md','data_feasibility.md','empirical_screening.md','top_15_analysis.md','top_5_proposals.md','final_recommendation.md']:
 ck('Requested report '+file,(OUT/file).stat().st_size>1000)
ck('No stale chronology numbers in proposal','4.05210' not in (OUT/'top_5_proposals.md').read_text() and '123' in (OUT/'top_5_proposals.md').read_text())
figs=json.loads((OUT/'results/figure_manifest.json').read_text());ck('Six diagnostic figures',len(figs)==6)
for f in figs:
 for ext in ['png','pdf','svg']:ck('Figure export '+f['figure']+ext,(OUT/'figures'/f"{f['figure']}.{ext}").stat().st_size>1000)
 with Image.open(OUT/'figures'/f"{f['figure']}.png") as im:ck('Figure resolution '+f['figure'],abs(im.info['dpi'][0]-300)<.1)
 with fitz.open(OUT/'figures'/f"{f['figure']}.pdf") as doc:ck('VectorPDF '+f['figure'],len(doc)==1 and not doc[0].get_images(full=True))
visual=json.loads((OUT/'logs/visual_review.json').read_text())
for path,h in visual['sha256'].items():ck('Visual review current '+path,sha(OUT/path)==h)
ck('Final preservation',preserve()==3854)
save('logs/verification_checks.csv',pd.DataFrame(checks));write('logs/verification_report.md',f'''# Verification

PASS: {len(checks)} checks. All100 exact IDs/names, source links, weighted scores, conditional gates, executed-result flags,48 scalar tests and global BH values reconcile. All retained sparse regressions converge. Independent date-based reconstruction reproduces the hitter blocks and future target dates. Saved predictions reproduce RMSE/loss gains. An independent LSMR refit reproduces the main2025 surprise slope. Source hashes, unique join keys, historical-only new command dates, figure exports and current visual reviews pass.

All483 protected games remain excluded and all {preserve():,} prior snapshot files remain unchanged, including the finished ABS poster. Critical inputs/poster files also have content-hash checks. Source databases are read-only; their size/mtime preservation is checked by the snapshot.

Verification confirms arithmetic/provenance, not publication priority, an exact intended target, causal identification, full-population coverage or independent confirmation. All new discoveries remain conditional/exploratory. No full poster was built.
''')
dump('logs/final_verification.json',dict(status='PASS',checks=len(checks),prior_files_preserved=preserve(),protected_games_excluded=483,poster_changed=False,all100_ranked=True,empirically_fitted_ideas=int(i.empirical_test_executed.sum()),scalar_tests=len(allr),independent_main_slope=be,novelty_priority_verified=False,unconditional_replacement_go=False,
 artifact_sha256={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='final_verification.json'}))
print('PASS',len(checks),'checks;',preserve(),'prior files unchanged;483 protected games excluded')
