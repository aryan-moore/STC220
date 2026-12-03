"""Regulation missed-correction follow-up and a gated pitcher sample screen."""
from common import *

def main():
 p=pd.read_pickle(OUT/'authorized_pitches.pkl.gz');auth(p);lm=pd.read_csv(OUT/'landmarks.csv')
 anchor=lm[lm.landmark.eq(7)&lm.split.eq('exploration')].copy()
 f=p[p.split.eq('exploration')&p.inning.between(7,9)&p.ordinary&p.tracked].copy()
 f['team']=f.batting_team.where(f.human_call.eq('S'),f.fielding_team)
 f['role']=np.where(f.human_call.eq('S'),'batting','fielding')
 f['inventory_now']=f.home_challenges_before.where(f.team.eq(f.home_team),f.away_challenges_before).astype(int)
 f=f.merge(anchor[['game_pk','team','inventory','margin','at_bat_number','pitch_number']].rename(columns={'inventory':'inventory_at7','margin':'margin_at7','at_bat_number':'anchor_pa','pitch_number':'anchor_pitch'}),on=['game_pk','team'],how='inner',validate='many_to_one')
 assert ((f.at_bat_number>f.anchor_pa)|(f.at_bat_number.eq(f.anchor_pa)&f.pitch_number.ge(f.anchor_pitch))).all()
 f['zero_at7']=f.inventory_at7.eq(0).astype(int)
 f['estimated_error']=((f.human_call.eq('S')&f.distance.gt(.5))|(f.human_call.eq('B')&f.distance.lt(-.5))).astype(int)
 f['correction']=f.review.eq(1)&f.is_overturned.eq(1)
 f['error_correction']=f.estimated_error.eq(1)&f.correction
 f['uncorrected_error']=f.estimated_error-f.error_correction.astype(int)
 f['error_unavailable_now']=f.estimated_error.eq(1)&f.inventory_now.eq(0)
 f['error_with_bank_now']=f.estimated_error.eq(1)&f.inventory_now.gt(0)
 f['zero_now']=f.inventory_now.eq(0).astype(int)
 f['own_margin_now']=(f.home_score-f.away_score)*np.where(f.team.eq(f.home_team),1,-1)
 f['close_now']=f.own_margin_now.abs().le(2).astype(int)
 f['terminal_count']=((f.human_call.eq('S')&f.strikes.eq(2))|(f.human_call.eq('B')&f.balls.eq(3))).astype(int)
 assert not (f.inventory_now.eq(0)&f.review.eq(1)).any()
 assert f.loc[f.zero_at7.eq(1),'inventory_now'].eq(0).all()
 ruler=ROOT/'Research/abs/score_role_phase2/tables/historical_run_values.csv';rv=pd.read_csv(ruler)
 manifest=json.loads((ruler.parent/'historical_manifest.json').read_text());assert manifest['training_years']==[2021,2022,2023,2024] and manifest['reserved_records_accessed'] is False
 assert len(rv)==288 and not rv.duplicated(['bases','outs','balls','strikes']).any()
 f=f.merge(rv[['bases','outs','balls','strikes','run_stake']].rename(columns={'outs':'outs_when_up'}),on=['bases','outs_when_up','balls','strikes'],how='left',validate='many_to_one');assert f.run_stake.notna().all()
 for name,col in [('estimated_error_stakes','estimated_error'),('uncorrected_stakes','uncorrected_error'),('corrected_stakes','error_correction'),('unavailable_stakes','error_unavailable_now')]:f[name]=f.run_stake*f[col]
 numeric=['estimated_error','correction','error_correction','uncorrected_error','error_unavailable_now','error_with_bank_now','zero_now','estimated_error_stakes','uncorrected_stakes','corrected_stakes','unavailable_stakes']
 f['opportunities']=1
 # Include every landmark team even if it had no classifiable future calls.
 sums=f.groupby(['game_pk','team','zero_at7','inventory_at7'])[['opportunities']+numeric].sum().reset_index()
 team=anchor[['game_pk','team','inventory']].rename(columns={'inventory':'inventory_at7'}).assign(zero_at7=lambda x:x.inventory_at7.eq(0).astype(int)).merge(sums,on=['game_pk','team','zero_at7','inventory_at7'],how='left',validate='one_to_one').fillna(0)
 save('mechanism_team_followup',team)
 tab=team.groupby('zero_at7').agg(team_games=('team','size'),games=('game_pk','nunique'),opportunities=('opportunities','sum'),**{c:(c,'sum') for c in numeric}).reset_index()
 tab['errors_per100_opps']=100*tab.estimated_error/tab.opportunities;tab['uncorrected_per100_opps']=100*tab.uncorrected_error/tab.opportunities;tab['uncorrected_fraction']=tab.uncorrected_error/tab.estimated_error;tab['correction_fraction']=tab.error_correction/tab.estimated_error
 save('mechanism_summary',tab)
 agg=f.groupby(['game_pk','zero_at7'])[['opportunities']+numeric].sum().unstack('zero_at7',fill_value=0)
 for col in ['opportunities']+numeric:
  for g in [0,1]:
   if (col,g) not in agg:agg[col,g]=0
 gameids=sorted(anchor.game_pk.unique());agg=agg.reindex(gameids,fill_value=0);rng=np.random.default_rng(202611301);draws=[]
 for b in range(3000):
  w=rng.multinomial(len(gameids),np.full(len(gameids),1/len(gameids)));row=dict(draw=b)
  for group in [0,1]:
   opp=w@agg['opportunities',group].to_numpy();err=w@agg['estimated_error',group].to_numpy();unc=w@agg['uncorrected_error',group].to_numpy()
   row['error_rate_'+str(group)]=100*err/opp;row['uncorrected_rate_'+str(group)]=100*unc/opp;row['uncorrected_fraction_'+str(group)]=unc/err
  for measure in ['error_rate','uncorrected_rate','uncorrected_fraction']:row[measure+'_zero_minus_positive']=row[measure+'_1']-row[measure+'_0']
  draws.append(row)
 d=pd.DataFrame(draws);intervals=[]
 for c in d.columns[1:]:
  lo,hi=np.quantile(d[c],[.025,.975]);intervals.append(dict(measure=c,lo95=lo,hi95=hi,bootstrap_games=len(gameids),draws=3000))
 save('mechanism_game_bootstrap_intervals',pd.DataFrame(intervals));save('mechanism_game_bootstrap_draws',d)
 errors=f[f.estimated_error.eq(1)].copy();errors['margin_category']=np.select([errors.own_margin_now.lt(-2),errors.own_margin_now.gt(2)],['trailing3+','leading3+'],default='within2')
 save('missed_correction_context',errors.groupby(['zero_at7','role','inning','margin_category','terminal_count','inventory_now']).agg(errors=('estimated_error','size'),corrected=('error_correction','sum'),uncorrected=('uncorrected_error','sum'),potential_uncorrected_run_units=('uncorrected_stakes','sum')).reset_index())
 save('mechanism_error_rows',errors[KEY+['team','role','inventory_at7','inventory_now','zero_at7','human_call','distance','inning','balls','strikes','bases','outs_when_up','own_margin_now','terminal_count','estimated_error','error_correction','uncorrected_error','run_stake','uncorrected_stakes']])
 save('mechanism_role_context',errors.groupby(['zero_at7','role']).agg(errors=('estimated_error','size'),corrected=('error_correction','sum'),uncorrected=('uncorrected_error','sum'),within2=('close_now','sum'),terminal_count=('terminal_count','sum'),unavailable_now=('error_unavailable_now','sum'),uncorrected_run_units=('uncorrected_stakes','sum')).reset_index())
 # A feasibility denominator audit is performed before considering any optional
 # actor model. No pitcher scores or rankings are estimated here.
 q=p[p.ordinary&p.tracked&p.human_call.eq('S')&p.bat_inventory.gt(0)].copy()
 q['failed_batter_review']=(q.review.eq(1)&q.challenging_player_type.eq('batter')&q.is_overturned.eq(0)).astype(int)
 q['borderline']=q.distance.abs().le(1).astype(int)
 ps=q.groupby(['pitcher','split']).agg(called_strike_opportunities=('game_pk','size'),failed_batter_reviews=('failed_batter_review','sum'),games=('game_pk','nunique'),borderline_opportunities=('borderline','sum')).unstack('split',fill_value=0)
 ps.columns=['_'.join(c) for c in ps.columns];ps=ps.reset_index()
 ps['opportunity_gate']=ps.called_strike_opportunities_training.ge(200)&ps.called_strike_opportunities_exploration.ge(200)
 ps['event_gate']=ps.failed_batter_reviews_training.ge(10)&ps.failed_batter_reviews_exploration.ge(10)
 ps['full_gate']=ps.opportunity_gate&ps.event_gate
 save('pitcher_sample_screen',ps)
 failed=[]
 for split,g in q.groupby('split'):
  s=g.groupby('pitcher').failed_batter_review.sum();failed.append(dict(split=split,opportunities=len(g),games=g.game_pk.nunique(),pitchers=g.pitcher.nunique(),failed_batter_reviews=int(g.failed_batter_review.sum()),pitchers_with_1plus_failed=int(s.ge(1).sum()),pitchers_with_5plus_failed=int(s.ge(5).sum()),pitchers_with_10plus_failed=int(s.ge(10).sum()),max_failed_per_pitcher=int(s.max())))
 save('pitcher_split_sample_summary',pd.DataFrame(failed))
 sample_gate=int(ps.full_gate.sum())>=50;main_gate=json.loads((OUT/'primary_prediction_gate.json').read_text())['numerical_go']
 dump('pitcher_gate.json',dict(pitchers_with_200_opportunities_both=int(ps.opportunity_gate.sum()),pitchers_with_10_failed_reviews_both=int(ps.event_gate.sum()),pitchers_meeting_both=int(ps.full_gate.sum()),required_pitchers=50,sample_gate_passed=sample_gate,main_prediction_gate_passed=main_gate,pitcher_ability_model_fitted=False,reason='Stop: insufficient dual-split event support for an adjusted repeatability study' if not sample_gate else 'Sample gate passed; main/mechanism originality gate still requires assessment'))
 dump('mechanism_manifest.json',dict(landmark=7,exploration_games=len(gameids),team_games=len(anchor),future_regulation_calls=len(f),estimated_errors=len(errors),official_confirmations_among_estimated_error_reviews=int((errors.review.eq(1)&errors.is_overturned.eq(0)).sum()),ruler_source=str(ruler),ruler_sha256=sha(ruler),ruler_training_years=manifest['training_years'],run_units_are_potential_not_realized=True,protected_outcomes_accessed=False,earlier_artifacts_preserved=preserve()))
 print('Mechanism',tab.to_json(orient='records'),flush=True);print('Pitcher gate',int(ps.full_gate.sum()),'/50',flush=True)

if __name__=='__main__':main()
