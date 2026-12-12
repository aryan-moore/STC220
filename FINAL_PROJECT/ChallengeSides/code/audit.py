from core import *
import hashlib
from statsmodels.stats.multitest import multipletests
def main():
 q=load();s=pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/exploratory_directions/game_split.csv');reserved=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);allow=set(s.loc[s.split.eq('exploration'),'game_pk'])
 p=pd.read_pickle(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');a=pd.read_pickle(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/early_abs_coordination_2026_11_28/authorized_challenges.pkl.gz');assert not set(p.game_pk)&reserved and not set(a.game_pk)&reserved
 p=p[p.game_pk.isin(allow)].sort_values(K).reset_index(drop=True);a=a[a.game_pk.isin(allow)].sort_values(K).reset_index(drop=True);assert not p.duplicated(K).any() and not a.duplicated(K).any()
 official={tuple(row[:3]):row[3:] for row in a[K+['challenge_team','is_overturned','is_in_progress','original_call','challenging_player_type']].itertuples(index=False,name=None)};bad=[];replay=[];wins=losses=0
 for game,z in p.groupby('game_pk',sort=False):
  first=z.iloc[0];bank={first.home_team:2,first.away_team:2}
  for r in z.itertuples(index=False):
   if r.inning>9:continue
   kb=(r.game_pk,r.at_bat_number,r.pitch_number);bat=first.away_team if r.inning_topbot=='Top' else first.home_team;field=first.home_team if r.inning_topbot=='Top' else first.away_team
   if (r.bat_inventory,r.def_inventory)!=(bank[bat],bank[field]):bad.append(dict(key=str(kb),reason='bank_mismatch'))
   replay.append(dict(zip(K,kb),bat_bank=bank[bat],def_bank=bank[field]))
   review=official.get(kb)
   if review:
    team,over,ongoing,call,role=review
    if ongoing!=0 or over not in [0,1] or bank[team]<1:bad.append(dict(key=str(kb),reason='invalid_review'))
    if call!=('S' if role=='batter' else 'B'):bad.append(dict(key=str(kb),reason='role_call_mismatch'))
    if over==0:bank[team]-=1;losses+=1
    else:wins+=1
    if min(bank.values())<0:bad.append(dict(key=str(kb),reason='negative_bank'))
 rec=pd.DataFrame(replay);j=q.merge(rec,on=K,validate='one_to_one');assert len(j)==len(q);own=np.where(j.role.eq('Batter'),j.bat_bank,j.def_bank);other=np.where(j.role.eq('Batter'),j.def_bank,j.bat_bank);assert np.array_equal(own,q.own_inventory) and np.array_equal(other,q.other_inventory)
 raw=q.merge(p[K+['human_call','description','eligible','delivered','geometry_valid','possible_position_pitching','is_overturned']],on=K,validate='one_to_one');assert raw.human_call.eq(np.where(raw.role.eq('Batter'),'S','B')).all();assert raw.is_overturned.notna().astype(int).eq(raw.attempt).all();assert raw.delivered.all() and raw.geometry_valid.all();assert q.own_inventory.isin([1,2]).all() and q.inning.between(1,9).all()
 excluded=p[p.inning.le(9)&p.is_overturned.notna()].merge(q[K].assign(in_analysis=True),on=K,how='left');excluded=excluded[excluded.in_analysis.isna()];save('excluded_regulation_reviews',excluded[K+['inning','description','human_call','challenging_player_type','is_overturned','plate_x','plate_z','sz_bot','sz_top','geometry_valid','eligible']])
 save('data_funnel',pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/3_last_challenge_inventory_poster_dec2-7/01_abs_inventory_paper/tables/denominator_flow.csv'))
 # Independently recover the rounded rectangular ball-center boundary in physical inches.
 x=q.plate_x.to_numpy()*12;z=q.plate_z.to_numpy()*12;lo=q.sz_bot.to_numpy()*12;hi=q.sz_top.to_numpy()*12;dx=np.maximum(abs(x)-8.5,0);dz=np.maximum.reduce([lo-z,z-hi,np.zeros(len(q))]);outside=(dx>0)|(dz>0);inside=np.minimum.reduce([8.5-abs(x),z-lo,hi-z]);D=np.where(outside,np.hypot(dx,dz),-inside)-1.45;M=D*np.where(q.role.eq('Batter'),1,-1);err=float(np.max(abs(M-q.M)));assert err<1e-9
 # Strictly earlier success histories, reconstructed from a separate review ledger.
 order=lambda f:f.at_bat_number.to_numpy()*100+f.pitch_number.to_numpy()
 history_errors=[]
 for (game,team),ix in q.groupby(['game_pk','team']).groups.items():
  opp=q.loc[ix[0],'away_team'] if team==q.loc[ix[0],'home_team'] else q.loc[ix[0],'home_team'];rr=a[a.game_pk.eq(game)];cur=order(q.loc[ix])
  for col,tm in [('own_successes',team),('opp_successes',opp)]:
   seq=order(rr[rr.challenge_team.eq(tm)&rr.is_overturned.eq(1)]);expect=np.searchsorted(seq,cur,side='left')
   if not np.array_equal(expect,q.loc[ix,col]):history_errors.append([game,team,col])
 # Opportunity counts span both roles of the shared team bank.
 sq=q.sort_values(K);cum=sq.groupby(['game_pk','team']).cumcount();opp_mismatch=int(cum.ne(sq.opportunities_before).sum())
 # Gap since the last strictly earlier team review, using the actual opportunity sequence.
 gap_errors=0
 for (game,team),zq in sq.groupby(['game_pk','team'],sort=False):
  rr=a[a.game_pk.eq(game)&a.challenge_team.eq(team)];rs=order(rr);cur=order(zq);k=np.searchsorted(rs,cur,'left');prevord=np.where(k>0,rs[np.maximum(k-1,0)] if len(rs) else -1,-1);expected=np.where(k>0,np.arange(len(zq))-np.searchsorted(cur,prevord,'right')+1,-1);gap_errors+=int(np.sum(expected!=zq.since_review_opportunities))
 counts=q.groupby(['role','own_inventory']).agg(opportunities=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique'),official_overturns=('won_request','sum')).reset_index();save('cohort_counts',counts)
 stages=p.groupby('human_call',dropna=False).agg(n=('game_pk','size'),games=('game_pk','nunique')).reset_index();save('parent_call_counts',stages)
 support=q.assign(margin_region=np.select([q.M.lt(-1),q.M.le(1)],['Call-favoring','Borderline'],default='Favorable')).groupby(['role','own_inventory','margin_region']).agg(n=('attempt','size'),requests=('attempt','sum'),games=('game_pk','nunique')).reset_index();save('margin_support',support)
 tests=[]
 for label,path in [('original_five','EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/primary_tests.csv'),('recent_seven','EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/primary_tests.csv')]:
  z=pd.read_csv(ROOT/path);assert np.allclose(multipletests(z.p,method='holm')[1],z.holm_p);z['family']=label;tests.append(z)
 save('historical_test_families',pd.concat(tests,ignore_index=True))
 # Recalculate the historical Bayesian summaries from saved draws, independently of table formatting.
 bay=np.load(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/role_bayes_primary.npz');mu=bay['mu'];dump('independent_bayesian_headline',dict(median=np.median(np.exp(mu)),low=np.quantile(np.exp(mu),.025),high=np.quantile(np.exp(mu),.975),prob_below_08=np.mean(np.exp(mu)<.8)))
 oldpred=pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/test_predictions.csv');newmetric=pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/prediction_metrics.csv');from sklearn.metrics import log_loss,brier_score_loss
 for _,row in newmetric.iterrows():
  pred=oldpred[row.model+'_'+row.block];assert abs(log_loss(oldpred.attempt,pred)-row.logloss)<1e-11;assert abs(brier_score_loss(oldpred.attempt,pred)-row.brier)<1e-12
 # Calendar comparison uses exactly the same test rows/outcome; not a new model selection.
 oldmet=pd.read_csv(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/02_five_focused_investigations/results/prediction_metrics.csv');oldB=oldmet[(oldmet.investigation==5)&oldmet.period.eq('primary')&oldmet.model.eq('B')].iloc[0];newB=newmetric[newmetric.model.eq('logistic')&newmetric.block.eq('B')].iloc[0];save('calendar_prediction_audit',[dict(specification='Earlier categorical month',n=oldB.n,logloss=oldB.logloss,brier=oldB.brier,predicted=oldB.predicted,observed=oldB.observed),dict(specification='Continuous season time',n=newB.n,logloss=newB.logloss,brier=newB.brier,predicted=newB.predicted,observed=newB.observed)])
 # Histories are current-source checks, not an independent authentication of every feed field.
 report=dict(passed=not bad and not history_errors and opp_mismatch==0 and gap_errors==0,regulation_event_rows_replayed=len(rec),games_replayed=rec.game_pk.nunique(),review_successes=wins,review_failures=losses,inventory_errors=bad,success_history_errors=history_errors,opportunity_history_mismatches=opp_mismatch,gap_history_mismatches=gap_errors,geometry_max_abs_error=err,all_keys_matched=True,all_original_roles_matched=True,request_ledger_matches=True,protected_games=483,reserved_outcomes_read=False,raw_database_opened=False,source_regulation_only=True,extra_inning_games_in_parent=int(p.loc[p.inning.gt(9),'game_pk'].nunique()),position_pitching_proxy_flagged_in_analysis=int(raw.possible_position_pitching.sum()),analytical_eligibility_field_false=int((~raw.eligible).sum()),known_count_anomaly_rows=int((q.game_pk.eq(824212)&q.at_bat_number.eq(43)).sum()))
 dump('data_audit',report);print(json.dumps(report,indent=2),flush=True)
 if not report['passed']:raise RuntimeError('Data/history audit failed; resolve before interpretation.')
if __name__=='__main__':main()
