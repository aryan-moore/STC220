from common import *
from statsmodels.stats.multitest import multipletests
p=pd.read_pickle(SOURCE/'authorized_pitches.pkl.gz');o=pd.read_pickle(SOURCE/'opportunities.pkl.gz');co=pd.read_pickle(SOURCE/'repeat_cohort.pkl.gz')
for a in [p,o,co]:auth(a)
assert not p.duplicated(KEY).any() and not o.duplicated(KEY).any()
assert np.array_equal(o.attempt,o.won_request+o.lost_request)
assert o[o.attempt.eq(1)].is_overturned.isin([0,1]).all()
assert not o.loc[o.own_inventory.eq(0),'attempt'].any()
# Replay regulation bank from independent raw review order,with current review applied AFTER prediction time.
checked=0;reviews=0
for _,g in p.sort_values(KEY).groupby('game_pk',sort=False):
 first=g.iloc[0];bank={first.home_team:2,first.away_team:2}
 for r in g.itertuples(index=False):
  if r.inning>9:continue
  assert r.bat_inventory==bank[r.batting_team] and r.def_inventory==bank[r.fielding_team]
  if pd.notna(r.is_overturned):
   assert r.review_anchor and r.is_overturned in [0,1];reviews+=1
   if r.is_overturned==0:bank[r.challenge_team]-=1
  checked+=1
review=p[p.review_anchor&p.inning.le(9)].sort_values('order')
assert not review.duplicated(KEY).any()
history=[]
for (game,team),g in o.sort_values('order').groupby(['game_pk','team'],sort=False):
 rr=review[review.game_pk.eq(game)&review.challenge_team.eq(team)].sort_values('order');a=rr.order.to_numpy();orders=g.order.to_numpy();k=np.searchsorted(a,orders,side='left')
 wins=np.r_[0,np.cumsum(rr.is_overturned.to_numpy()==1)];losses=np.r_[0,np.cumsum(rr.is_overturned.to_numpy()==0)]
 last=np.where(k>0,a[np.maximum(k-1,0)] if len(a) else -1,-1);gap=np.where(k>0,np.arange(len(g))-np.searchsorted(orders,last,side='right')+1,-1)
 z=g[KEY].copy();z['prior_reviews']=k;z['prior_successes']=wins[k];z['prior_failures']=losses[k];z['opportunities_before']=np.arange(len(g));z['since_review_opportunities']=gap
 assert np.array_equal(2-z.prior_failures.to_numpy(),g.own_inventory.to_numpy())
 history.append(z)
h=pd.concat(history,ignore_index=True);assert not h.duplicated(KEY).any();o=o.merge(h,on=KEY,validate='one_to_one')
q=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].copy().reset_index(drop=True)
q['history_restricted']=q.prior_successes.ge(1)&q.since_review_opportunities.ge(11)
assert q.ordinary.all() and q.geometry_valid.all() and q.eligible.all() and ~q.possible_position_pitcher.any() and q.inning.le(9).all()
q.to_pickle(OUT/'logs/analysis_rows.pkl.gz',compression={'method':'gzip','mtime':0})
flow=[]
for role,call,bank in [('Batter','S','bat_inventory'),('Defense','B','def_inventory')]:
 s=p[p.split.eq('exploration')];stages=[('all_raw',s),('original_adverse',s[s.human_call.eq(call)]),('ordinary_regulation',s[s.human_call.eq(call)&s.ordinary]),('geometry_valid',s[s.human_call.eq(call)&s.ordinary&s.geometry_valid]),('positive_bank',q[q.role.eq(role)])]
 for name,a in stages:flow.append(dict(role=role,stage=name,n=len(a),games=a.game_pk.nunique()))
save('tables/denominator_flow.csv',pd.DataFrame(flow))
raw=[]
for (role,bank),g in q.groupby(['role','own_inventory']):
 n=len(g);a=int(g.attempt.sum());w=int(g.won_request.sum());raw.append(dict(role=role,inventory=bank,opportunities=n,requests=a,overturns=w,request_per1000=1000*a/n,success_per100=100*w/a,yield_per1000=1000*w/n,identity_error=w/n-(a/n)*(w/a),games=g.game_pk.nunique(),teams=g.team.nunique()))
save('tables/raw_counts_rates.csv',pd.DataFrame(raw))
oldraw=pd.read_csv(SOURCE/'raw_challenge_rates.csv')
for r in pd.DataFrame(raw).itertuples():
 z=oldraw[oldraw.split.eq('exploration')&oldraw.role.eq(r.role)&oldraw.inventory.eq(r.inventory)].iloc[0];assert r.opportunities==z.n and r.requests==z.attempts and abs(r.request_per1000/1000-z.attempt_rate)<1e-14
screen=pd.read_csv(SOURCE/'primary_screen.csv');assert len(screen)==148
assert np.allclose(screen.q_bh,multipletests(screen.p_value,method='fdr_bh')[1]) and np.allclose(screen.p_holm,multipletests(screen.p_value,method='holm')[1])
save('tables/original_148_screen_reused.csv',screen)
lookup={k:g.sort_values('order') for k,g in o.groupby(['game_pk','team'])}
for r in co.itertuples(index=False):
 g=lookup[(r.game_pk,r.team)];g=g[g.order.gt(r.order)].iloc[:10]
 assert len(g)==10 and r.repeat10==float(g.attempt.sum()>0) and r.own_inventory==2-float(r.first_result=='Failed')
cr=co[co.split.eq('exploration')].groupby(['own_inventory','first_result']).agg(n=('game_pk','size'),repeats=('repeat10','sum'),probability=('repeat10','mean')).reset_index();save('tables/repeat10_reproduced.csv',cr)
geometry=[]
for role,g in q[q.attempt.eq(1)].groupby('role'):
 geometry.append(dict(role=role,n=len(g),official_overturns=int(g.won_request.sum()),geometry_agreement=float(g.wrong.eq(g.success).mean()),within_half_inch=int(g.margin.abs().le(.5).sum())))
save('tables/reviewed_geometry_agreement.csv',pd.DataFrame(geometry))
history_support=q.groupby(['role','own_inventory']).agg(n=('game_pk','size'),prior_review_fraction=('prior_reviews',lambda x:float(x.gt(0).mean())),prior_success_fraction=('prior_successes',lambda x:float(x.ge(1).mean())),history_restricted_n=('history_restricted','sum')).reset_index();save('tables/history_support.csv',history_support)
# Known anomaly from the existing count audit; retain original cohort,disclose contribution.
dirty=q[q.game_pk.eq(824212)&q.at_bat_number.eq(43)];save('tables/known_anomalous_PA_rows.csv',dirty[KEY+['role','own_inventory','attempt','won_request']])
dump('logs/audit.json',dict(raw_rows=len(p),raw_games=p.game_pk.nunique(),all_proxy_opportunities=len(o),exploration_positive_bank=len(q),role_n=q.groupby('role').size().to_dict(),replayed_regulation_rows=checked,replayed_regulation_reviews=reviews,inventory_discrepancies=0,unique_review_keys=True,unique_opportunity_keys=True,history_predecision_verified=True,bank1_equals_one_prior_failure=True,screen_tests=148,screen_fdr05=int(screen.q_bh.lt(.05).sum()),screen_holm05=int(screen.p_holm.lt(.05).sum()),next10_anchors_rebuilt=len(co),known_anomalous_PA_rows=len(dirty),eligibility='Proxy:game-level ABS availability and position-player roster proxy; pitch-level technical outages not fully authenticated',prior_files_preserved=preserve(),protected_outcomes_accessed=False))
print(pd.DataFrame(raw).to_string(index=False));print('Audit/replay PASS; history counts built before current review')
