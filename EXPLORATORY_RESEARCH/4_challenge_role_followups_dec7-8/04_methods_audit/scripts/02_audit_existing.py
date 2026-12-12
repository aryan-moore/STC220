"""Trace the permitted source stream, recover model inputs and index sensitivity evidence."""
from common import *
from scipy.special import expit
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.metrics import roc_auc_score,brier_score_loss,log_loss
import shutil

def main():
 p=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz');auth(p,False);assert len(p)==573061 and not p.duplicated(KEY).any();split,yes,no=splits();flow=[];restore=[];missing=[];replays=[]
 for label,x in p.groupby('split'):
  auth(x,exploration=label=='exploration')
  for role,call,bank in [('Batter','S','bat_inventory'),('Defense','B','def_inventory')]:
   m=np.ones(len(x),bool)
   stages=[('Permitted raw event rows',m.copy()),('Regulation innings1-9',m&x.inning.between(1,9)),('Delivered regulation pitches',m&x.inning.between(1,9)&x.delivered)]
   m=stages[-1][1]&x.human_call.eq(call);stages.append(('Original adverse called pitches',m.copy()));m &=x.description.isin(['ball','blocked_ball','called_strike']);stages.append(('Ordinary called description',m.copy()));m &=x.pitch_type.ne('PO');stages.append(('Exclude pitchouts',m.copy()));m &=~x.possible_position_pitcher;stages.append(('Exclude position-player proxy',m.copy()));m &=x.geometry_valid;stages.append(('Valid geometry',m.copy()));m &=x[bank].isin([1,2]);stages.append(('One or two challenges remaining',m.copy()));prev=None
   for name,mm in stages:
    a=x.loc[mm];n=len(a);flow.append(dict(split=label,role=role,stage=name,n=n,games=a.game_pk.nunique(),removed_since_previous=0 if prev is None else prev-n,requests=int(a.is_overturned.notna().sum()),official_overturns=int(a.is_overturned.eq(1).sum())));prev=n
   if label=='exploration':
    q=load(role);assert set(map(tuple,x.loc[m,KEY].to_numpy()))==set(map(tuple,q[KEY].to_numpy()))
  rr=x[x.is_overturned.notna()&x.inning.le(9)];restore.append(dict(split=label,regulation_reviews=len(rr),official_successes=int(rr.is_overturned.sum()),original_final_call_changes=int(rr.original_call.ne(rr.final_call).sum()),restored_from_review_logs=len(rr),source_keys_unique=not rr.duplicated(KEY).any()))
 # Independent event-order team replay; apply review loss after comparing states.
 for gid,g in p.sort_values(KEY).groupby('game_pk',sort=False):
  home=g.home_team.iloc[0];away=g.away_team.iloc[0];bank={home:2,away:2};n=reviews=0
  for r in g.itertuples():
   if r.inning>9:continue
   assert r.bat_inventory==bank[r.batting_team] and r.def_inventory==bank[r.fielding_team];n+=1
   if pd.notna(r.is_overturned):
    assert bank[r.challenge_team]>0;reviews+=1
    if r.is_overturned==0:bank[r.challenge_team]-=1
  replays.append(dict(game_pk=gid,regulation_rows=n,reviews=reviews,discrepancies=0))
 save('sample_construction',pd.DataFrame(flow));save('original_call_restoration',pd.DataFrame(restore));save('inventory_replay_by_game',pd.DataFrame(replays))
 # Recover all original standardized context/basis columns, including indicator
 # columns. Identity indicators are appended unscaled, exactly as originally fit.
 import common as ns
 ns.base=module('audit_base','analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py');M=module('audit_design','analysis/abs_inventory_discovery_2026_12_01/methods.py');model_fit=[];balance=[];feature=[];weights=[];retention=[];cells=[];bydim=[];geometry=[]
 for role in ROLES:
  q=load(role)
  a,names,_,_=M.design(q,'challenge',True,False);a=a[:,1:];names=names[1:];sc=StandardScaler().fit(a);a=sc.transform(a);cat=q[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str);enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cat);xx=sparse.hstack([sparse.csr_matrix(a),enc.transform(cat),np.ones((len(q),1))],format='csr');names+=list(enc.get_feature_names_out(cat.columns))+['intercept'];mod=json.loads((ROOT/f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text());assert names==mod['feature_names'];e=expit(xx@np.array(mod['beta']));assert np.max(abs(e-q.full_propensity))<1e-12;z=q.own_inventory.eq(1).to_numpy();w=np.where(z,1-e,e)
  model_fit.append(dict(role=role,n=len(q),games=q.game_pk.nunique(),features=xx.shape[1],standardized_context_basis_columns=a.shape[1],identity_columns=enc.transform(cat).shape[1],auc=roc_auc_score(z,e),brier=brier_score_loss(z,e),logloss=log_loss(z,e),constant_brier=float(z.mean()*(1-z.mean())),outside_05_95=float(((e<.05)|(e>.95)).mean()),same_sample=True,cross_validation='NOT CALCULATED for original availability model',penalty_C=1,coefficient_recovery_max_error=float(np.max(abs(e-q.full_propensity)))))
  mu=[];var=[];wm=[]
  for b in [1,2]:
   m=q.own_inventory.eq(b).to_numpy(float);den=m.sum();mn=np.asarray(xx.T@m).ravel()/den;mu.append(mn);var.append(np.maximum(np.asarray(xx.power(2).T@m).ravel()/den-mn**2,0));ww=w*m;wm.append(np.asarray(xx.T@ww).ravel()/ww.sum())
   for target,keep in [('Full',np.ones(len(q),bool)),('Reference',q.retained.to_numpy())]:
    mm=m.astype(bool)&keep
    for event,yy in [('Opportunities',np.ones(len(q))),('Requests',q.attempt.to_numpy()),('Official corrections',q.won_request.to_numpy())]:
     den0=float((w*m*yy).sum());num=float((w*mm*yy).sum());retention.append(dict(role=role,bank=b,target=target,event=event,observed_n=int((mm*yy).sum()),unweighted_retention=float((mm*yy).sum()/(m*yy).sum()),weighted_mass=num,weighted_retention=num/den0))
  sd=np.sqrt((var[0]+var[1])/2);valid=sd>1e-8
  for i in np.flatnonzero(valid):balance.append(dict(role=role,feature=names[i],smd_before=(mu[0][i]-mu[1][i])/sd[i],smd_after=(wm[0][i]-wm[1][i])/sd[i]))
  for j,name in enumerate(names):feature.append(dict(role=role,position=j,feature=name,coefficient=mod['beta'][j],standardized=j<a.shape[1],input_mean=float(sc.mean_[j]) if j<a.shape[1] else np.nan,input_scale=float(sc.scale_[j]) if j<a.shape[1] else np.nan))
  for c in ['plate_x','plate_z','sz_top','sz_bot','stand','pitch_type','release_speed','batter','pitcher','catcher','team','home_team']:
   missing.append(dict(role=role,variable=c,n=len(q),missing=int(q[c].isna().sum()),zero_ids=int(q[c].eq(0).sum()) if c in ['batter','pitcher','catcher'] else np.nan))
  mask,g,good=support(q);assert np.array_equal(mask,q.retained);cells.append(dict(role=role,possible_cells=9*12*2*3*8,possible_inventory_cell_pairs=2*9*12*2*3*8,observed_cells=len(g),shared_cells=int(((g['n'][1]>0)&(g['n'][2]>0)).sum()),qualified_cells=int(good.sum()),retained_opportunities=int(mask.sum()),retained_requests=int(q.loc[mask,'attempt'].sum()),retained_corrections=int(q.loc[mask,'won_request'].sum())))
  for dimension,groups in [('count',q.balls.astype(int).astype(str)+'-'+q.strikes.astype(int).astype(str)),('inning',q.inning.astype(str)),('margin_band',q.margin_band.astype(str)),('availability',q.own_inventory.astype(str))]:
   for label,ix in groups.groupby(groups).groups.items():
    s=q.loc[ix];m=s.retained;bydim.append(dict(role=role,dimension=dimension,group=label,n=len(s),requests=int(s.attempt.sum()),successes=int(s.won_request.sum()),retained_n=int(m.sum()),retained_requests=int(s.loc[m,'attempt'].sum()),retained_successes=int(s.loc[m,'won_request'].sum())))
  for rad in [1.43,1.45,1.47]:
   m=distance(q,rad)*(1 if role=='Batter' else -1);keep,_,_=support(q,margin=m);v=[]
   for b in [1,2]:
    mm=keep&q.own_inventory.eq(b);ww=q.loc[mm,'full_overlap_weight'];v.append(float(1000*(ww@q.loc[mm,'won_request'])/ww.sum()))
   geometry.append(dict(status='NEW coverage/target diagnostic only',role=role,radius_inches=rad,n=len(q),retained_n=int(keep.sum()),retained_requests=int(q.loc[keep,'attempt'].sum()),retained_corrections=int(q.loc[keep,'won_request'].sum()),correction_retention=float(q.loc[keep,'won_request'].sum()/q.won_request.sum()),fixed_original_weights_yield_difference=v[0]-v[1],geometry_agreement_on_reviews=float(np.mean((m[q.attempt.eq(1)]>0)==q.loc[q.attempt.eq(1),'won_request'].to_numpy())),scope='Only support-bin geometry changes; original propensity inputs/coefficients fixed. NOT a full geometry-model sensitivity. No new CI.'))
 save('availability_model_diagnostics',pd.DataFrame(model_fit));save('balance_all_features',pd.DataFrame(balance));save('full_model_specification',pd.DataFrame(feature));save('missingness_primary',pd.DataFrame(missing));save('weighted_and_raw_retention',pd.DataFrame(retention));save('comparison_cells',pd.DataFrame(cells));save('retention_by_context',pd.DataFrame(bydim));save('radius_support_diagnostic',pd.DataFrame(geometry))
 # One actual observation with all arithmetic exposed.
 q=load('Defense');c=q[q.game_pk.eq(822946)&q.at_bat_number.eq(53)&q.pitch_number.eq(6)].iloc[0];g=q[q.own_inventory.eq(1)];dump('worked_pitch_weight',dict(game_pk=822946,PA=53,pitch=6,propensity_one=float(c.full_propensity),overlap_weight=float(c.full_overlap_weight),sum_weights_one=float(g.full_overlap_weight.sum()),normalized_contribution_to_request_mean=float(c.full_overlap_weight/g.full_overlap_weight.sum()),contribution_to_corrections_per1000=float(1000*c.full_overlap_weight/g.full_overlap_weight.sum()),plate_x_ft=float(c.plate_x),plate_z_ft=float(c.plate_z),zone_bottom_ft=float(c.sz_bot),zone_top_ft=float(c.sz_top),margin_inches=float(c.margin),own_inventory=1,actual_request=1,official_success=1))
 sources=[('core_restrictions','FINAL PRESENTATION/abs_instructor_revision/results/plotted_coverage_and_estimates.csv'),('all_relaxations','FINAL PRESENTATION/abs_hostile_review/results/relaxation_estimates.csv'),('all_relaxation_coverage','FINAL PRESENTATION/abs_hostile_review/results/restriction_relaxations.csv'),('support_bootstrap','FINAL PRESENTATION/abs_hostile_review/results/support_bootstrap_summary.csv'),('alternative_estimators','abs_methods_extension/results/weighting_estimates.csv'),('alternative_targets','abs_methods_extension/results/target_diagnostics.csv'),('original_target_variants','abs_inventory_paper/tables/unified_outcomes.csv'),('bridge_variants','abs_poster_final/tables/bridge_results.csv'),('paired_selection_refit','abs_methods_extension/results/selection_bridge_changes.csv'),('early_late_buffer_models','results/abs_inventory_discovery_2026_12_01/challenge_robustness.csv'),('selected_success_robustness','results/abs_inventory_discovery_2026_12_01/accuracy_robustness.csv'),('request_logit_sensitivity','results/abs_inventory_discovery_2026_12_01/logistic_robustness.csv')]
 ledger=[]
 for family,path in sources:
  f=ROOT/path
  if not f.exists():continue
  shutil.copy2(f,S/(family+'.csv'));a=pd.read_csv(f)
  for i,row in a.iterrows():
   rr=row.to_dict();ledger.append(dict(family=family,source=path,source_csv_row=i+2,**rr))
 save('sensitivity_consolidated',pd.DataFrame(ledger))
 # Previously completed spatial research is copied, never refitted or overwritten.
 for pth in (ROOT/'abs_spatial_challenge_extension/results').glob('*.csv'):
  shutil.copy2(pth,S/('spatial_'+pth.name))
 for name in ['prior_analysis_audit.txt','literature_comparison.txt','results_and_interpretation.txt','decision.txt']:
  shutil.copy2(ROOT/'abs_spatial_challenge_extension'/name,S/('spatial_'+name))
 dump('data_model_audit',dict(passed=True,original_pipeline_keys_recovered=True,replayed_rows=int(sum(r['regulation_rows'] for r in replays)),replayed_reviews=int(sum(r['reviews'] for r in replays)),inventory_discrepancies=0,initial_authorized_rows=len(p),initial_exploration_rows=int(p.split.eq('exploration').sum()),protected_game_outcomes_read=False,original_availability_models_refitted=False,notable_details=['All context/basis columns including context indicators standardized; identity indicators appended unscaled.','March is pooled into April; score clipped +/-5; PA index capped12.','Original availability uses physical x; new spatial x is stance-mirrored. Older x_batter_in variable has opposite outward-positive sign and is not used in current primary estimators.','Original five/three support floors are heuristic; no power justification.','Original availability C=1 sensitivity was not a penalty sweep; older outcome-model shrinkage changes are different specifications.']))
 print('Audited source construction, independent inventories, all original model features, balance, cells, weighted retention and existing sensitivities.')
if __name__=='__main__':main()
