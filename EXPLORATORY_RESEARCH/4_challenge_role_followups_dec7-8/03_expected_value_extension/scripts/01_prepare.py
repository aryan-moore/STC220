"""Use split-verified caches and old historical rulers; no new outcome search."""
from common import *
import shutil

def main():
 if not (R/'preservation_before.json').exists():
  old={}
  for path,ds,fs in os.walk(ROOT):
   ds[:]=[d for d in ds if d not in ['.git','.venv','__pycache__','ABS_EXPECTED_VALUE_EXTENSION_2026_12_08','ABS_METHODS_AUDIT_2026_12_08']]
   for n in fs:
    p=Path(path)/n
    if p.is_file():old[str(p.relative_to(ROOT))]=[p.stat().st_size,p.stat().st_mtime_ns]
  dump('preservation_before',old)
  posters=[p for p in ROOT.rglob('*.pdf') if 'poster' in p.name.lower() and OUT not in p.parents]
  dump('poster_hashes_before',{str(p.relative_to(ROOT)):sha(p) for p in posters})
  shutil.copy2('/Users/aryanmoore/.codex/attachments/60c57404-7498-47a7-bd7f-51e19633ea04/Pasted text.txt',S/'user_request.txt')
 protocol=dict(status='Exploratory, bounded implementation; previous related research and outcomes already known. No claim of preregistration or fresh confirmation.',outcome_model='Role-specific C=1 logistic official overturn model on challenger-oriented margin clipped +/-6in, with standardized margin; fixed richer geometry comparator. Train only original603 games; 3 game folds for diagnostics; apply to already explored1339 games.',valuation='Reuse historical RE288 and constrained half-inning WP trained2021-24; old2025 temporal evaluation plus new permitted-game calibration. Correct walk/K/inning/walkoff transitions. Negative noisy stakes are disclosed and projected to zero.',future='Empirical exogenous opportunity process learned on training603, including eligible calls at zero inventory. Stage/score/role marks and opportunity frequency; Poisson Bellman integration averages unknown future marks BEFORE decisions. No actual evaluation-game future is used in a decision.',baseline_horizon='Regulation through inning9. Separate continuation scenario through inning11 uses recorded extras, ninth-inning WP coefficients as a proxy, and the official zero-to-one replenishment at each extra-inning start.',policies=['Logged request schedule','p>=0.5','p>=0.8 with one;>=0.5 with two','p>=0.8 innings1-3,>=0.65 innings4-6,>=0.5 innings7+','EV using estimated future inventory value'],information_scenarios=[0,1,2],information_units='Assumed Gaussian uncertainty in challenger-oriented margin, inches; scenario inputs, not estimated player sensory errors.',sensitivity=['Run-value ruler instead of WP reward','Future opportunity frequency x0.5 and x1.5','Future call benefits x0.5 and x1.5','Unrequested-pitch overturn-odds discount 1/2 and1/4 in retrospective selection envelopes','Restricted reviewed-data support versus explicit extrapolation','Extra continuation through11'],uncertainty='Game-cluster resampling for evaluation summaries and paired replay contrasts; explicitly conditional on fitted nuisance models in first baseline. Additional coefficient/future-process propagation if feasible. Scenario envelopes for transport/private information and valuation limits.',interpretation='Sequential expected reward on recorded exogenous opportunities, not actual wins gained. WP-unit reward sums are a replay score, not an identified change in game-winning probability. Local positive EV is not a proved player error.',protected_games=483,protected_outcomes_read=False,no_poster_edits=True)
 dump('protocol',protocol)
 path=ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz';p=pd.read_pickle(path);auth(p);assert not p.duplicated(KEY).any();assert len(p)==573061
 keep=p.description.isin(['ball','blocked_ball','called_strike'])&p.human_call.isin(['B','S'])&p.geometry_valid&p.pitch_type.ne('PO')&~p.possible_position_pitcher&p.inning.between(1,11)
 q=p.loc[keep].copy().reset_index(drop=True);q['role']=np.where(q.human_call.eq('S'),'Batter','Defense');q['team']=np.where(q.role.eq('Batter'),q.batting_team,q.fielding_team);q['home']=q.team.eq(q.home_team);q['own_inventory']=np.where(q.role.eq('Batter'),q.bat_inventory,q.def_inventory);q['D']=distance(q);q['M']=q.D*np.where(q.role.eq('Batter'),1,-1);q['attempt']=q.is_overturned.notna().astype(int);q['official_success']=q.is_overturned.fillna(0);q['stage']=2*(q.inning-1)+q.inning_topbot.eq('Bot').astype(int);q['home_lead']=(q.bat_score-q.fld_score)*np.where(q.inning_topbot.eq('Bot'),1,-1);q['band']=np.sign(q.home_lead).astype(int)
 q['xn']=q.plate_x/(17/24)*np.where(q.stand.eq('R'),-1,1);q['zn']=(q.plate_z-q.sz_bot)/(q.sz_top-q.sz_bot);a=np.abs(q.plate_x)-17/24;b=np.maximum(q.sz_bot-q.plate_z,q.plate_z-q.sz_top);q['edge']=np.where((a>0)&(b>0),'Corner',np.where(a>=b,np.where(q.xn>0,'Inside','Outside'),np.where(q.zn>.5,'Above','Below')))
 q['margin_band']=pd.cut(q.M,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False)
 hist=ROOT/'Research/abs/score_role_phase2/tables';rv=pd.read_csv(hist/'historical_run_values.csv');par=pd.read_csv(hist/'historical_wp_parameters.csv');params=np.r_[par.intercept,par.score_slope,par.RE_slope];vs=values(q,rv,params);q=pd.concat([q,vs],axis=1)
 for name in ['historical_run_values.csv','historical_wp_parameters.csv','historical_wp_validation.csv','historical_wp_calibration.csv','historical_wp_fit.json','historical_manifest.json']:shutil.copy2(hist/name,S/name)
 # Game endpoints are inferred only from already permitted complete event streams.
 ends=[]
 for gid,g in p.groupby('game_pk',sort=False):
  h=g.home_team.iloc[0];aa=g.away_team.iloc[0];hs=g.loc[g.batting_team.eq(h),'post_bat_score'].max();aws=g.loc[g.batting_team.eq(aa),'post_bat_score'].max();ends.append(dict(game_pk=gid,home_runs=hs,away_runs=aws,home_won=int(hs>aws),complete_proxy=bool(g.inning.max()>=9 and hs!=aws),max_inning=int(g.inning.max())))
 end=pd.DataFrame(ends);auth(end);q=q.merge(end[['game_pk','home_won','complete_proxy']],on='game_pk',validate='many_to_one')
 # First rows and zero-opportunity half-innings matter for arrival denominators.
 raw=p[p.inning.between(1,11)].copy();raw['stage']=2*(raw.inning-1)+raw.inning_topbot.eq('Bot').astype(int);half=raw.sort_values(KEY).groupby(['game_pk','stage'],sort=False).first().reset_index();half['band']=np.sign((half.bat_score-half.fld_score)*np.where(half.inning_topbot.eq('Bot'),1,-1)).astype(int)
 half=half[['game_pk','stage','split','band']];q['remaining_same_half']=q.groupby(['game_pk','stage','team']).game_pk.transform('size')-q.groupby(['game_pk','stage','team']).cumcount()-1
 cols=KEY+['game_date','split','role','team','home','inning','inning_topbot','stage','band','home_lead','balls','strikes','outs_when_up','bases','bat_score','fld_score','batter','pitcher','catcher','stand','pitch_type','release_speed','plate_x','plate_z','sz_bot','sz_top','xn','zn','D','M','edge','margin_band','own_inventory','attempt','official_success','pre_home_wp','home_wp_ball','home_wp_strike','raw_B_wp','B_wp','B_run','walkoff','inning_ending_strikeout','extra_coefficient_proxy','home_won','complete_proxy','remaining_same_half']
 q[cols].to_pickle(D/'opportunities.pkl.gz',compression={'method':'gzip','mtime':0});half.to_csv(D/'half_innings.csv',index=False);end.to_csv(D/'game_endpoints.csv',index=False)
 cohort=q.groupby(['split','role']).agg(opportunities=('game_pk','size'),games=('game_pk','nunique'),requests=('attempt','sum'),official_successes=('official_success','sum'),negative_raw_wp_stakes=('raw_B_wp',lambda x:int((x<0).sum()))).reset_index();save('cohort',cohort)
 baseline=q[q.inning.le(9)&q.own_inventory.isin([1,2])&q.split.eq('exploration')]
 for role,n in [('Batter',58503),('Defense',129786)]:
  a=baseline[baseline.role.eq(role)];original=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz');assert len(a)==n and set(map(tuple,a[KEY].to_numpy()))==set(map(tuple,original[KEY].to_numpy()))
 dump('data_gate',dict(passed=True,authorized_raw_rows=len(p),authorized_games=p.game_pk.nunique(),training_games=603,exploration_games=1339,protected_games=483,protected_outcomes_read=False,raw_database_opened_for_outcomes=False,original_primary_keys_reproduced=True,inputs={str(path.relative_to(ROOT)):sha(path)},initial_split_window=q.groupby('split').game_date.agg(['min','max']).astype(str).to_dict()))
 print(cohort.to_string(index=False));print('Prepared baseline, all zero-inventory future opportunities, historical valuations and half-inning arrival denominators.')
if __name__=='__main__':main()
