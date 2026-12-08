"""Valuation fitness, actual transition checks, source links and sample audit."""
from common import *
from sklearn.metrics import log_loss,brier_score_loss,roc_auc_score
import sqlite3

def transition(row,call):
 r=dict(row);inn=int(r['inning']);bot=r['inning_topbot']=='Bot';base=int(r['bases']);out=int(r['outs_when_up']);balls=int(r['balls']);strikes=int(r['strikes']);hd=float(r['home_lead']);forced=0;terminal=''
 if call=='B':
  if balls==3:base,forced=walk(base);balls=strikes=0;hd+=forced*(1 if bot else -1)
  else:balls+=1
  if bot and inn>=9 and hd>0:terminal='Home win: walk-off forced run'
 else:
  if strikes==2:out+=1;balls=strikes=0
  else:strikes+=1
  if out==3:
   if not bot and inn>=9 and hd>0:terminal='Home win after top half'
   elif bot and inn>=9 and hd!=0:terminal='Home win' if hd>0 else 'Away win'
   out=0;base=0
   if bot:inn+=1;bot=False;base=2 if inn>=10 else 0
   else:bot=True
 return dict(inning=inn,half='Bot' if bot else 'Top',outs=out,bases=base,balls=balls,strikes=strikes,forced_runs=forced,home_lead=hd,terminal=terminal)

def main():
 q=pd.read_pickle(D/'valued_probabilities.pkl.gz');a=q[q.split.eq('exploration')&q.inning.le(9)&q.own_inventory.isin([1,2])];inc=a[~a.complete_proxy];save('policy_sample_exclusions',inc[KEY+['role','attempt','official_success','complete_proxy']]);save('valuation_negative_calls',q[q.raw_B_wp.lt(-1e-12)][KEY+['split','role','stage','balls','strikes','outs_when_up','bases','home_lead','raw_B_wp','B_run']])
 bad=q.groupby(['split','role']).agg(n=('game_pk','size'),negative_B=('raw_B_wp',lambda x:int(x.lt(-1e-12).sum())),minimum_B=('raw_B_wp','min')).reset_index();save('win_value_fitness',bad)
 metrics=[];cal=[];x=q[q.complete_proxy].copy();x['bin']=np.minimum((x.pre_home_wp*10).astype(int),9)
 for split,s in x.groupby('split'):
  y=s.home_won;p=s.pre_home_wp;metrics.append(dict(population=split+' eligible called states',n=len(s),games=s.game_pk.nunique(),brier=brier_score_loss(y,p),logloss=log_loss(y,p),auc=roc_auc_score(y,p),prediction=p.mean(),observed=y.mean(),model_refitted=False,warning='Calibration of observed states does not validate hypothetical call-value differences. Extras use ninth-inning proxy.'))
  for bn,t in s.groupby('bin'):cal.append(dict(split=split,bin=bn,n=len(t),games=t.game_pk.nunique(),predicted=t.pre_home_wp.mean(),observed=t.home_won.mean()))
 save('win_probability_evaluation',pd.DataFrame(metrics));save('win_probability_calibration',pd.DataFrame(cal))
 rv=pd.read_csv(S/'historical_run_values.csv');checks=[]
 for row in rv.to_dict('records'):
  base,out,balls,strikes=[int(row[k]) for k in ['bases','outs','balls','strikes']];nb,run=walk(base);bb=rv.RE.iloc[((base*3+out)*4+balls+1)*3+strikes] if balls<3 else run+rv.RE.iloc[(nb*3+out)*12];ss=rv.RE.iloc[int(row['state'])+1] if strikes<2 else (0 if out==2 else rv.RE.iloc[(base*3+out+1)*12]);assert abs((bb-ss)-row['raw_stake'])<1e-12
  checks.append(dict(state=int(row['state']),ball_value=bb,strike_value=ss,raw_stake=bb-ss,used_stake=max(bb-ss,0),n_historical=int(row['n'])))
 save('all_288_run_transitions',pd.DataFrame(checks))
 fixtures=[(dict(inning=7,inning_topbot='Top',bases=7,outs_when_up=1,balls=3,strikes=2,home_lead=0),'B'),(dict(inning=9,inning_topbot='Bot',bases=7,outs_when_up=0,balls=3,strikes=2,home_lead=0),'B'),(dict(inning=9,inning_topbot='Top',bases=5,outs_when_up=2,balls=1,strikes=2,home_lead=1),'S'),(dict(inning=9,inning_topbot='Bot',bases=5,outs_when_up=2,balls=1,strikes=2,home_lead=0),'S')]
 tests=[dict(before=s,call=c,after=transition(s,c)) for s,c in fixtures];assert tests[0]['after']['forced_runs']==1 and tests[0]['after']['bases']==7;assert tests[1]['after']['terminal'];assert tests[2]['after']['terminal'];assert tests[3]['after']['inning']==10 and tests[3]['after']['bases']==2
 dump('state_transition_fixtures',tests)
 cases=pd.read_csv(R/'feduccia_cases.csv');names=[];ledger=[];allowed=set(pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv').query('split == "exploration"').game_pk)
 with sqlite3.connect((ROOT/'Data/MLB.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as con:
  con.execute('PRAGMA query_only=ON');columns=[r[1] for r in con.execute('PRAGMA table_info(pitches)')];fields=KEY+[n for n in ['batter_name','pitcher_name','game_date','events'] if n in columns]
  for row in cases.itertuples():
   assert row.game_pk in allowed;sql='SELECT '+','.join(fields)+' FROM pitches WHERE game_pk=? AND at_bat_number=? AND pitch_number=?';params=[int(row.game_pk),int(row.at_bat_number),int(row.pitch_number)];z=pd.read_sql_query(sql,con,params=params);assert len(z)==1;auth(z);names.append(z);ledger.append(dict(sql=sql,parameters=params,rows=len(z),purpose='Names/event for an already selected allowed-game case only'))
 save('case_names',pd.concat(names,ignore_index=True));dump('case_query_ledger',ledger)
 cs=[]
 for row in cases.to_dict('records'):
  original='B' if row['role']=='Defense' else 'S';corrected='S' if original=='B' else 'B';base=q[q.game_pk.eq(row['game_pk'])&q.at_bat_number.eq(row['at_bat_number'])&q.pitch_number.eq(row['pitch_number'])].iloc[0].to_dict();row['original_call']=original;row['corrected_call']=corrected;row['state_original']=transition(base,original);row['state_corrected']=transition(base,corrected);cs.append(row)
 dump('worked_cases_with_states',cs)
 # Formal descriptive one-minus-two difference among modeled positive-EV calls.
 local=pd.read_pickle(D/'decision_results.pkl.gz');d=[];rng=np.random.default_rng(SEED+2)
 for scenario,s in local.groupby('scenario',sort=False):
  for role,x in s.groupby('role'):
   x=x[x.positive_EV];tab=x.assign(one=x.own_inventory.eq(1),two=x.own_inventory.eq(2));g=tab.assign(n1=tab.one.astype(int),a1=tab.one*tab.attempt,n2=tab.two.astype(int),a2=tab.two*tab.attempt).groupby('game_pk')[['n1','a1','n2','a2']].sum();v=g.to_numpy();tt=v.sum(0);point=tt[1]/tt[0]-tt[3]/tt[2];boot=[]
   for _ in range(500):tt=v[rng.integers(0,len(v),len(v))].sum(0);boot.append(tt[1]/tt[0]-tt[3]/tt[2])
   d.append(dict(scenario=scenario,role=role,comparison='Request probability among modeled positive-EV calls: one minus two',estimate=point,se=np.std(boot,ddof=1),ci_low=np.quantile(boot,.025),ci_high=np.quantile(boot,.975),n=len(x),games=len(g),scope='Descriptive, selected model-defined populations; fixed nuisance models and no causal inference.'))
 save('conservatism_comparison',pd.DataFrame(d))
 dump('valuation_fitness_decision',dict(primary='Historical expected-run-equivalent call-value ruler; not win probability',why='Existing WP model can fit observed outcomes while violating local ball-versus-strike ordering, especially across third-out transitions.',negative_wp_calls=int(q.raw_B_wp.lt(-1e-12).sum()),wp_stakes_not_used_for_primary_policy=True,run_ruler_negative_states=int(rv.raw_stake.lt(0).sum()),run_negative_stakes_projected_to_zero_disclosed=True,run_ruler_target='Generic full-half-inning expected runs, not actual runs scored or a win-optimal objective. Walk-off/terminal-game recommendations cannot be defended from this ruler alone.',sample_excluded_game=824807,sample_exclusion_reason='Only six recorded innings; completion/outcome proxy not certified. Original research unchanged.',excluded_primary_opportunities=len(inc),evaluation_primary_opportunities=len(a)-len(inc),evaluation_games=a.loc[a.complete_proxy,'game_pk'].nunique(),no_protected_game_outcomes=True))
 print('Valuation failures disclosed; run transitions and actual case states verified.')
if __name__=='__main__':main()
