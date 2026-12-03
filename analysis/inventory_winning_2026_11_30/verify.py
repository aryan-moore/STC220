"""Independent source, landmark, probability and resampling audits."""
from common import *
from analyze import features
from scipy.optimize import minimize
from scipy.special import expit

def independent_fit(X,y,w=None):
 w=np.ones(len(y)) if w is None else w;scale=np.sqrt((w[:,None]*X**2).sum(axis=0)/sum(w));scale[scale<1e-12]=1;Z=X/scale
 def fun(b):
  eta=Z@b;return np.sum(w*(np.logaddexp(0,eta)-y*eta))+.5*(b@b)
 def jac(b):return Z.T@(w*(expit(Z@b)-y))+b
 r=minimize(fun,np.zeros(Z.shape[1]),jac=jac,method='BFGS',options={'gtol':1e-8,'maxiter':500})
 return r.x/scale,float(np.max(abs(jac(r.x))))

def main():
 checks=[]
 def ck(name,value,detail=''):
  checks.append(dict(check=name,passed=bool(value),detail=detail));assert value,name
 p=pd.read_pickle(OUT/'authorized_pitches.pkl.gz');split,yes,no=auth(p);lm=pd.read_csv(OUT/'landmarks.csv');auth(lm)
 ck('1942 whitelisted source games',p.game_pk.nunique()==1942);ck('No protected source IDs',not set(p.game_pk)&no)
 ck('No duplicate pitch keys',not p.duplicated(KEY).any());ck('No duplicate team landmarks',not lm.duplicated(['game_pk','landmark','team']).any())
 ck('11634 landmark rows',len(lm)==11634);ck('1939 internally certified final outcomes',lm.game_pk.nunique()==1939)
 ends=pd.read_csv(OUT/'game_endings_audit.csv');ck('Three ambiguous endpoints quarantined',int((~ends.complete).sum())==3 and not set(lm.game_pk)&set(ends.loc[~ends.complete,'game_pk']))
 ck('All targets from non-tied final post scores',ends.loc[ends.complete,'post_home_score'].ne(ends.loc[ends.complete,'post_away_score']).all())
 ck('Extra-inning games retained',int(ends.loc[ends.complete,'inning'].gt(9).sum())==171)
 ck('Home pre-score equals cached side score',p.home_score.eq(p.bat_score.where(p.inning_topbot.eq('Bot'),p.fld_score)).all())
 ck('Away pre-score equals cached side score',p.away_score.eq(p.bat_score.where(p.inning_topbot.eq('Top'),p.fld_score)).all())
 past_call=p.description.isin(CALLED)&p.human_call.isin(['B','S'])&p.inning.between(1,9)&p.pitch_type.ne('PO')
 ck('Predictive call counter avoids whole-game roster proxy',p.home_adverse_opportunity.eq(past_call&((p.home_batting&p.human_call.eq('S'))|(~p.home_batting&p.human_call.eq('B')))).all() and p.away_adverse_opportunity.eq(past_call&((~p.home_batting&p.human_call.eq('S'))|(p.home_batting&p.human_call.eq('B')))).all())
 ch=p[p.review.eq(1)].copy();ck('8414 official reviews',len(ch)==8414)
 failed=ch[ch.is_overturned.eq(0)]
 source_fail={g:a for g,a in failed.groupby('game_pk')};source_pitch={g:a for g,a in p.groupby('game_pk')}
 for inning in [5,7,9]:
  z=lm[lm.landmark.eq(inning)];pairs=z.groupby('game_pk')
  ck(f'{inning}: exactly two teams',pairs.size().eq(2).all());ck(f'{inning}: outcomes complementary',pairs.won.sum().eq(1).all())
  ck(f'{inning}: opposite margins and home indicators',pairs.margin.sum().eq(0).all() and pairs.home_sign.sum().eq(0).all())
  ck(f'{inning}:602 training games',z.loc[z.split.eq('training'),'game_pk'].nunique()==602);ck(f'{inning}:1337 exploration games',z.loc[z.split.eq('exploration'),'game_pk'].nunique()==1337)
  all_banks=True;all_times=True;all_counts=True;all_context=True
  for game,g in pairs:
   f=source_fail.get(game,p.iloc[:0]);row=g.iloc[0]
   before=f[(f.at_bat_number<row.at_bat_number)|(f.at_bat_number.eq(row.at_bat_number)&f.pitch_number.lt(row.pitch_number))]
   pp=source_pitch[game];anchor=pp[pp.at_bat_number.eq(row.at_bat_number)&pp.pitch_number.eq(row.pitch_number)].iloc[0]
   all_context &= anchor.inning==inning and anchor.inning_topbot=='Top' and anchor.balls==0 and anchor.strikes==0 and anchor.outs_when_up==0 and anchor.bases==0
   prefix=pp[(pp.at_bat_number<row.at_bat_number)|(pp.at_bat_number.eq(row.at_bat_number)&pp.pitch_number.lt(row.pitch_number))]
   for _,r in g.iterrows():
    own=before[before.challenge_team.eq(r.team)];opp=before[before.challenge_team.eq(r.opponent)]
    all_banks &= r.inventory==2-len(own) and r.opp_inventory==2-len(opp)
    for q,name,bank in [(own,'own',r.inventory),(opp,'opp',r.opp_inventory)]:
     observed=r[name+'_observed_exhaustion_inning'];elapsed=r[name+'_elapsed_zero']
     if len(q)==2:
      target=q.sort_values(KEY).iloc[-1].inning;all_times &= observed==target and elapsed==inning-target and target<inning
     else:all_times &= pd.isna(observed) and elapsed==0 and bank>0
    is_batting=prefix.batting_team.eq(r.team);call=prefix.human_call
    prior_called=prefix.description.isin(CALLED)&call.isin(['B','S'])&prefix.inning.between(1,9)&prefix.pitch_type.ne('PO')
    ownop=int((prior_called&((is_batting&call.eq('S'))|(~is_batting&call.eq('B')))).sum())
    oppop=int((prior_called&((~is_batting&call.eq('S'))|(is_batting&call.eq('B')))).sum())
    delivered=~prefix.description.isin(AUTOMATIC);pdiff=int((delivered&is_batting).sum()-(delivered&~is_batting).sum())
    all_counts &= ownop-oppop==r.opportunity_diff and pdiff==r.delivered_diff
  ck(f'{inning}: inventories independently counted before anchor',all_banks)
  ck(f'{inning}: no future onset or elapsed-time features',all_times)
  ck(f'{inning}: workload and opportunity prefixes',all_counts)
  ck(f'{inning}: shared pre-inning empty0out0-0 state',all_context)
 prior=pd.read_csv(OUT/'prior_2025_team_strength.csv').set_index('team');ck('Prior uses2427 historical games',int(prior.games.sum())==2427*2 and int(prior.wins.sum())==2427)
 lookup=(prior.wins+5)/(prior.games+10);ck('2025 strength feature independently reconstructed',np.max(abs(lm.prior_strength_diff-(lm.team.map(lookup)-lm.opponent.map(lookup))))<1e-12)
 pred=pd.read_csv(OUT/'home_game_predictions.csv');team_pred=pd.read_csv(OUT/'team_game_predictions.csv');metrics=pd.read_csv(OUT/'prediction_metrics.csv');comp=pd.read_csv(OUT/'paired_prediction_comparisons.csv');meta=json.loads((OUT/'model_metadata.json').read_text());numerical=[]
 for inning in [5,7,9]:
  tr=lm[lm.landmark.eq(inning)&lm.home_sign.eq(1)&lm.split.eq('training')].sort_values('game_pk');te=lm[lm.landmark.eq(inning)&lm.home_sign.eq(1)&lm.split.eq('exploration')].sort_values('game_pk')
  ck(f'{inning}: training/test game disjoint',not set(tr.game_pk)&set(te.game_pk));s=pred[pred.landmark.eq(inning)].sort_values('game_pk');y=te.won.to_numpy(float)
  ck(f'{inning}: target alignment',np.array_equal(te.game_pk,s.game_pk) and np.array_equal(te.won,s.won))
  losses={};mods=['A','B','C'] if inning==7 else ['A','B']
  for mod in mods:
   X,cols=features(tr,mod);Xt,_=features(te,mod);beta,grad=independent_fit(X,tr.won.to_numpy(float));expected=np.array(meta[f'{inning}_{mod}']['raw_coefficients']);pind=expit(Xt@beta);pr=s['p'+mod].to_numpy(float);delta=float(np.max(abs(pind-pr)))
   ck(f'{inning}{mod}: independent BFGS fit',delta<1e-6,f'max probability difference {delta:.3g}, gradient {grad:.3g}')
   ck(f'{inning}{mod}: published feature list',cols==meta[f'{inning}_{mod}']['columns'])
   val=np.column_stack([-(y*np.log(pr)+(1-y)*np.log1p(-pr)),(y-pr)**2]);losses[mod]=val
   mr=metrics[metrics.landmark.eq(inning)&metrics.model.eq(mod)].iloc[0]
   ck(f'{inning}{mod}: independent logloss and Brier',abs(val[:,0].mean()-mr.log_loss)<1e-12 and abs(val[:,1].mean()-mr.brier)<1e-12)
   pairs=team_pred[team_pred.landmark.eq(inning)].groupby('game_pk')['p'+mod].sum();ck(f'{inning}{mod}: team probabilities sum1',np.max(abs(pairs-1))<1e-12)
   ck(f'{inning}{mod}: probabilities strictly between0and1',np.all((pr>0)&(pr<1)))
   numerical.append(dict(landmark=inning,model=mod,max_probability_difference=delta,max_gradient=grad))
  rng=np.random.default_rng(20261130+inning);pairs=[('A','B')]+([('B','C')] if inning==7 else [])
  for before,after in pairs:
   draws=[];d=losses[before]-losses[after]
   for b in range(2000):draws.append(rng.multinomial(len(te),np.full(len(te),1/len(te)))@d/len(te))
   a=np.asarray(draws)
   for j,metric in enumerate(['log_loss','brier']):
    r=comp[(comp.landmark.eq(inning))&comp.comparison.eq(before+' minus '+after)&comp.metric.eq(metric)].iloc[0];lo,hi=np.quantile(a[:,j],[.025,.975])
    ck(f'{inning}{before}{after}{metric}: paired point',abs(d[:,j].mean()-r.improvement)<1e-12)
    ck(f'{inning}{before}{after}{metric}: conditional game bootstrap',abs(lo-r.conditional_lo95)<1e-12 and abs(hi-r.conditional_hi95)<1e-12)
  # Verify first refit draw against separately optimized weighted likelihood.
  wt=rng.multinomial(len(tr),np.full(len(tr),1/len(tr)));rng.multinomial(len(te),np.full(len(te),1/len(te)))
  for mod in mods:
   X,_=features(tr,mod);b,_=independent_fit(X,tr.won.to_numpy(float),wt);saved=np.load(OUT/f'bootstrap_coefficients_{inning}_{mod}.npy')[0]
   ck(f'{inning}{mod}: bootstrap actually refits weighted training',np.max(abs(X@(b-saved)))<1e-5)
 draws=pd.read_csv(OUT/'paired_refit_bootstrap_draws.csv')
 for (inning,comparison,metric),g in draws.groupby(['landmark','comparison','metric']):
  lo,hi=np.quantile(g.improvement,[.025,.975]);r=comp[comp.landmark.eq(inning)&comp.comparison.eq(comparison)&comp.metric.eq(metric)].iloc[0]
  ck(f'{inning}{comparison}{metric}: fit-aware interval',len(g)==1000 and abs(lo-r.fit_aware_lo95)<1e-12 and abs(hi-r.fit_aware_hi95)<1e-12)
 bins=pd.read_csv(OUT/'calibration_bins.csv');ck('Calibration counts use one home prediction per game',bins.groupby(['landmark','model']).games.sum().eq(1337).all())
 grid=pd.read_csv(OUT/'reference_probability_grid.csv');ck('Figure support rule respected',grid.supported.eq(grid.training_games.ge(5)&grid.exploration_games.ge(10)).all())
 fig=pd.read_csv(OUT/'final_figure_points.csv');hull=pd.read_csv(OUT/'reference_joint_context_support.csv');ck('Nine figure points pass count and context screens',int(fig.figure_supported.sum())==9 and fig.loc[fig.figure_supported,'supported'].all())
 ck('All three tied-score references interpolate observations',hull.loc[hull.home_margin.eq(0),'figure_supported'].all())
 er=pd.read_csv(OUT/'mechanism_error_rows.csv');auth(er);ck('Mechanism calls regulation only',er.inning.between(7,9).all());ck('One adverse team per error',not er.duplicated(KEY).any());ck('Estimated-error margins respected',np.where(er.human_call.eq('S'),er.distance>.5,er.distance<-.5).all())
 ck('Zero landmark teams remain exhausted',er.loc[er.zero_at7.eq(1),'inventory_now'].eq(0).all())
 ck('No corrections at zero current inventory',er.loc[er.inventory_now.eq(0),'error_correction'].eq(0).all())
 mt=pd.read_csv(OUT/'mechanism_summary.csv').set_index('zero_at7');ck('251 exhausted-bank errors uncorrected',int(mt.loc[1,'estimated_error'])==251 and int(mt.loc[1,'uncorrected_error'])==251 and int(mt.loc[1,'error_correction'])==0)
 ck('Mechanism denominators reconcile',int(mt.team_games.sum())==2674 and int(mt.opportunities.sum())==63968 and int(mt.estimated_error.sum())==len(er))
 ck('Mechanism correction and uncorrected counts reconcile',mt.estimated_error.eq(mt.error_correction+mt.uncorrected_error).all())
 ck('Potential run units match saved historical ruler',abs(er.loc[er.zero_at7.eq(1),'run_stake'].sum()-mt.loc[1,'uncorrected_stakes'])<1e-10)
 ck('Active landmark group can exhaust later',int(mt.loc[0,'error_unavailable_now'])==193)
 gate=json.loads((OUT/'pitcher_gate.json').read_text());ps=pd.read_csv(OUT/'pitcher_split_sample_summary.csv');ck('Pitcher extension stops at failed gate',not gate['sample_gate_passed'] and not gate['pitcher_ability_model_fitted'] and gate['pitchers_meeting_both']==0)
 ck('No training pitcher reaches10 failed batter reviews',int(ps.loc[ps.split.eq('training'),'max_failed_per_pitcher'].iat[0])==6)
 ck('Original protocol unchanged',sha(HERE/'protocol.json')==json.loads((OUT/'protocol_hash_before_fitting.json').read_text())['sha256'])
 m=json.loads((OUT/'source_manifest.json').read_text());st=Path(m['database']).stat();ck('SQLite source unchanged',st.st_size==m['size'] and st.st_mtime_ns==m['mtime_ns']);n=preserve();ck('Prior research preserved',n==2508)
 save('independent_fit_crosscheck',pd.DataFrame(numerical));save('verification_checks',pd.DataFrame(checks));dump('verification_summary.json',dict(checks=len(checks),passed=sum(c['passed'] for c in checks),protected_outcomes_accessed=False,prior_artifacts_preserved=n))
 print(json.dumps(dict(checks=len(checks),passed=sum(c['passed'] for c in checks))),flush=True)

if __name__=='__main__':main()
