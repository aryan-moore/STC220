from common import *
from scipy.stats import t as tdist
from PIL import Image
import fitz
checks=[]
def ck(name,yes,detail=''):
 checks.append(dict(check=name,passed=bool(yes),detail=str(detail)))
 assert yes,(name,detail)
mf=json.loads((OUT/'results/input_manifest.json').read_text())
for p,h in mf['inputs'].items():ck('Frozen input '+p,sha(ROOT/p)==h)
db=ROOT/'Data/MLB.sqlite';ck('Database unchanged',[db.stat().st_size,db.stat().st_mtime_ns]==mf['database_stat'])
for package in ['abs_causal_feasibility','abs_inventory_paper']:
 old=json.loads((ROOT/package/'logs/final_verification.json').read_text())
 for p,h in old['artifact_sha256'].items():ck('Earlier artifact '+package+'/'+p,sha(ROOT/package/p)==h)
yes,no=auth();p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');auth(p)
raw=pd.read_pickle(PRE/'logs/authorized_raw_reviews.pkl.gz');auth(raw)
ck('Only authorized provenance download',825000 in yes and 825000 not in no)
for record in json.loads((OUT/'results/provenance_downloads.json').read_text()):ck('Provenance source hash '+record['file'],sha(OUT/'sources'/record['file'])==record['sha256'])
source=json.loads((OUT/'results/rd_source_trace.json').read_text());ck('RD gate remains explicit',source['signed_by_review_outcome'] is False and source['independent_official_margin_verified'] is False and source['new_outcome_RD_models']==0)
out=json.loads((OUT/'results/rd_outlier_trace.json').read_text());ck('Outlier label independently confirmed',out['official_feed_overturned'] is False and out['local_overturned'] is False and out['local_independent_margin']>0 and out['feed_coordinate_margin']<0)
p=p.sort_values(KEY).reset_index(drop=True);rr=raw.merge(p[KEY+['inning']],on=KEY,validate='one_to_one')
teaminnings=pd.read_csv(OUT/'results/team_inning_inventory.csv');ck('No team-inning duplication',not teaminnings.duplicated(['game_pk','team','inning']).any())
# Independent recurrence from raw loss counts, rather than pitch-loop state.
loss=rr[rr.is_overturned.eq(0)].groupby(['game_pk','challenge_team','inning']).size().to_dict()
requests=rr.groupby(['game_pk','challenge_team','inning']).size().to_dict();wins=rr.groupby(['game_pk','challenge_team','inning']).is_overturned.sum().to_dict()
actual=teaminnings.set_index(['game_pk','team','inning']);starts={};ends={};grants={}
for gid,f in p.groupby('game_pk',sort=False):
 for team in [f.home_team.iloc[0],f.away_team.iloc[0]]:
  bank=2
  for inning in sorted(f.inning.unique()):
   key=(int(gid),team,int(inning));grant=int(inning>=10 and bank==0);starts[key]=bank+grant;grants[key]=grant
   bank=starts[key]-loss.get(key,0);ends[key]=bank
ck('Independent state recurrence',all(actual.loc[k,'bank_start']==v and actual.loc[k,'bank_end']==ends[k] and actual.loc[k,'replenished']==grants[k] for k,v in starts.items()))
ck('Independent raw review counts',all(actual.loc[k,'requests']==requests.get(k,0) and actual.loc[k,'corrections']==wins.get(k,0) for k in starts))
st=pd.read_pickle(OUT/'results/replayed_pitch_states.pkl.gz');auth(st);paired=p.merge(st,on=KEY,validate='one_to_one')
for side in ['home','away']:
 current_loss=paired.is_overturned.eq(0)&paired.challenge_team.eq(paired[side+'_team'])
 prior_loss=current_loss.groupby([paired.game_pk,paired.inning]).cumsum()-current_loss.astype(int)
 expected=np.array([starts[(int(g),tm,int(inn))] for g,tm,inn in zip(paired.game_pk,paired[side+'_team'],paired.inning)])-prior_loss.to_numpy()
 ck('Independent all-pitch bank '+side,np.array_equal(expected,paired[side+'_bank']))
ordinary=paired.delivered&paired.human_call.isin(['B','S'])&paired.description.isin(['ball','blocked_ball','called_strike'])
o=paired[ordinary].copy();o['team']=np.where(o.human_call.eq('S'),o.batting_team,o.fielding_team);o['bank']=np.where(o.team.eq(o.home_team),o.home_bank,o.away_bank)
opps=o.groupby(['game_pk','team','inning']).size().to_dict();avail=o[o.bank.gt(0)].groupby(['game_pk','team','inning']).size().to_dict()
ck('Independent opportunity counts',all(actual.loc[k,'adverse_takes']==opps.get(k,0) and actual.loc[k,'available_take_proxy']==avail.get(k,0) for k in starts))
entry=pd.read_csv(OUT/'results/extra_entry_team_games.csv');auth(entry)
ck('Exact extra sample',entry.game_pk.nunique()==171 and len(entry)==342 and not entry.duplicated(['game_pk','team']).any())
ck('End-nine inventory',entry.end9_inventory.value_counts().sort_index().tolist()==[112,157,73])
receive=entry[entry.receives_at10].copy();ck('Recipient outcomes',len(receive)==112 and receive.game_pk.nunique()==92 and receive.requests.sum()==36 and receive.corrections.sum()==17 and receive.available_take_proxy.sum()==790 and receive.adverse_takes.sum()==846)
ck('No availability survival filter',receive.available_take_proxy.eq(0).sum()==2 and receive.adverse_takes.eq(0).sum()==2)
ck('All extra grants',teaminnings.loc[teaminnings.inning.ge(10),'replenished'].sum()==126)
threshold=pd.read_csv(OUT/'results/extra_availability_thresholds.csv')
for row in threshold.itertuples():
 f=entry[entry.end9_inventory.eq(row.end9_inventory)];f=f if row.available_take_threshold==0 else f[f.available_take_proxy.ge(row.available_take_threshold)]
 ck('Availability threshold '+str(row.end9_inventory)+':'+str(row.available_take_threshold),len(f)==row.team_games and f.game_pk.nunique()==row.games and f.requests.sum()==row.requests and f.corrections.sum()==row.corrections)
context=pd.read_csv(OUT/'results/extra_first_pitch_context.csv').set_index('inning')
first=p[p.game_pk.isin(entry.game_pk)&p.delivered&p.inning.isin([8,9,10])].drop_duplicates(['game_pk','inning','inning_topbot'],keep='first')
for inning,f in first.groupby('inning'):
 ck('Positional first-pitch context '+str(inning),len(f)==context.loc[inning,'half_innings'] and f.on_2b.notna().sum()==context.loc[inning,'runner_second'])
ck('Boundary context discontinuity',context.loc[9,'runner_second']==0 and context.loc[10,'runner_second']==342)
account=pd.read_csv(OUT/'results/extra_known_zero_accounting.csv')
for row in account.itertuples():
 yy=receive[row.outcome].to_numpy(float);mu=yy.sum()/112;score=(yy-mu)/112;vc=[];gc=[]
 for values in [receive.game_pk.to_numpy(),receive.team.to_numpy(),np.arange(112)]:
  _,codes=np.unique(values,return_inverse=True);sums=np.bincount(codes,weights=score);n=len(sums);vc.append(float(sums@sums)*n/(n-1));gc.append(n)
 se=np.sqrt(max(vc[0],vc[1],vc[0]+vc[1]-vc[2]));crit=tdist.ppf(.975,min(gc[:2])-1)
 ck('Known-zero accounting '+row.outcome,abs(mu-row.mean_enabled_per_recipient)<1e-12 and abs(se-row.working_cluster_se)<1e-12 and abs(mu-crit*se-row.working_ci_low)<1e-12 and abs(mu+crit*se-row.working_ci_high)<1e-12 and row.known_no_grant_counterfactual==0)
seq=json.loads((OUT/'results/sequential_summary.json').read_text());reg=o[o.inning.le(9)].copy();active=reg[reg.bank.gt(0)]
ck('Sequential counts independent',len(reg)==294182 and len(active)==273270 and active.is_overturned.notna().sum()==8246 and active.is_overturned.eq(1).sum()==4462 and active.is_overturned.isna().sum()==265024)
cells=pd.read_csv(OUT/'results/sequential_context_support.csv');ck('Action support audit',len(cells)==432 and cells.requests.eq(0).sum()==18 and cells.loc[cells.requests.eq(0),'n'].sum()==1724 and cells.n.sum()==273270 and cells.requests.sum()==8246)
ck('Sequential stopping gate',seq['ipw_models_fit']==0 and seq['causal_models_fit']==0 and seq['private_player_confidence_observed'] is False and seq['unchallenged_official_truth_observed'] is False)
rank=pd.read_csv(OUT/'results/design_ranking.csv');weights={'identification':.30,'originality':.25,'data_power':.20,'baseball':.15,'poster':.10}
ck('Requested weighted scoring',abs(sum(weights.values())-1)<1e-12 and np.allclose(100*sum(rank[k]*v/5 for k,v in weights.items()),rank.weighted_score_100))
ck('Hard gate not overridden',rank.behavior_identification_gate.eq('FAIL').all() and (~rank.replacement_go).all() and rank.weighted_score_100.tolist()==[51.,47.,41.])
for name in ['README.md','rd_final_assessment.md','extra_inning_assessment.md','sequential_causal_assessment.md','iv_candidate_audit.md','identification_diagrams.md','literature_gap.md','method_comparison.md','final_decision.md']:ck('Requested deliverable '+name,(OUT/name).stat().st_size>1000)
figs=json.loads((OUT/'results/figure_manifest.json').read_text());ck('Six diagnostic figures',len(figs)==6)
for f in figs:
 stem=OUT/'figures'/f['figure']
 for ext in ['svg','pdf','png']:ck('Figure '+f['figure']+ext,stem.with_suffix('.'+ext).stat().st_size>1000)
 with Image.open(stem.with_suffix('.png')) as im:ck('300dpi '+f['figure'],abs(im.info['dpi'][0]-300)<.1)
 with fitz.open(stem.with_suffix('.pdf')) as doc:ck('Vector '+f['figure'],len(doc)==1 and not doc[0].get_images(full=True))
visual=json.loads((OUT/'results/visual_review.json').read_text())
for path,h in visual['sha256'].items():ck('Visual review current '+path,sha(OUT/path)==h)
ck('All prior files preserved at completion',preserve()==3672)
save('results/verification_checks.csv',pd.DataFrame(checks))
write('results/verification_report.md',f'''# Verification

PASS: {len(checks)} frozen-input, prior-artifact, source, independent recurrence, count, accounting-interval, support, scoring, export and visual-currentness checks.

Independent raw-loss recurrence and all-pitch vector replay reproduce the extra-inning state loop and opportunity counts. Replenishment/recipient counts, zero-availability retention and known-zero effect arithmetic match. A positional first-row audit preserves null baserunners rather than filling from later pitches. The accounting intervals are independently reconstructed. The hard identification gate overrides weighted ranks.

All {preserve():,} older snapshot files are unchanged, including both prior feasibility/paper artifacts and the fallback poster. All 483 protected games are excluded. The sole new MLB provenance feed is an authorized ID. No outcome-signed distance or causal outcome/IV/IPW regression was fit.

Verification does not establish an exact ABS assignment variable, sequential exchangeability, quasi-random replenishment or exact legal-opportunity denominators. The sole narrow causal quantity is own-team tenth-inning review-count accounting under the stated eligibility/no-alternative-restoration assumptions; its cluster intervals are working sampling approximations. All other strategic causal gates fail. Existing MLB observations remain exploratory.
''')
dump('results/final_verification.json',dict(status='PASS',checks=len(checks),prior_files_preserved=preserve(),protected_games=483,protected_outcomes_accessed=False,poster_modified=False,
 rd_outcome_models=0,iv_models=0,ipw_models=0,extra_causal_regressions=0,
 narrow_known_zero_accounting=True,strategic_causal_identification=False,exact_legal_opportunities=False,
 artifact_sha256={str(p.relative_to(OUT)):sha(p) for p in OUT.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='final_verification.json'}))
print('PASS',len(checks),'checks;',preserve(),'prior files preserved; protected483 excluded; poster unchanged')
