from common import *
def risks(q,e,caseweights=None):
 z=q.offense_origin.to_numpy();y=q.attempt.to_numpy();cw=np.ones(len(q)) if caseweights is None else caseweights;w=np.where(z==1,1-e,e)*cw
 return np.array([np.sum(w*(z==state)*y)/np.sum(w*(z==state)) for state in [1,0]])
def main():
 q=prepare(pd.read_pickle(ROOT/'ABS_FIVE_FOCUSED_2026_12_08/results/origin_cache.pkl.gz'));q['elapsed_physical']=q.seq-q.failure_seq;q['failure_inning']=q.failure_half//2+1
 f=Fit(q,y='offense_origin',origin=True);e=f.p;v=risks(q,e);z=q.offense_origin.to_numpy();w=np.where(z==1,1-e,e);support=[]
 for group in [0,1]:
  m=z==group;wg=w[m];g=q.loc[m,['game_pk']].assign(w=wg).groupby('game_pk').w.sum();support.append(dict(origin=group,n=int(m.sum()),events=int(q.loc[m,'attempt'].sum()),weighted_events=float(wg@q.loc[m,'attempt']),weight_sum=wg.sum(),ESS=wg.sum()**2/(wg@wg),effective_games=g.sum()**2/(g@g),propensity_min=e[m].min(),propensity_max=e[m].max()))
 balance=[]
 for j,name in enumerate(f.d.names):
  a=f.x[:,j];sd=np.sqrt((a[z==0].var()+a[z==1].var())/2)
  if sd<1e-8:continue
  balance.append(dict(feature=name,raw_SMD=(a[z==1].mean()-a[z==0].mean())/sd,weighted_SMD=(np.average(a[z==1],weights=w[z==1])-np.average(a[z==0],weights=w[z==0]))/sd))
 save('origin_overlap_support',support);save('origin_balance',balance)
 good=min(r['ESS'] for r in support)>=200 and min(r['effective_games'] for r in support)>=30 and max(abs(r['weighted_SMD']) for r in balance)<=.2
 rng=np.random.default_rng(SEED);games=np.sort(q.game_pk.unique());teams=sorted(q.team.unique());gc=pd.Categorical(q.game_pk,categories=games).codes;tc=pd.Categorical(q.team,categories=teams).codes;draw=[];types=[]
 for kind in ['game','game_team']:
  for b in range(300):
   weights=np.bincount(rng.integers(0,len(games),len(games)),minlength=len(games))[gc]
   if kind=='game_team':weights=weights*rng.poisson(1,len(teams))[tc]
   fit=Fit(q,y='offense_origin',weights=weights,design=f.d,start=f.b);rr=risks(q,fit.p,weights);draw.append([rr[0],rr[1],rr[0]-rr[1]]);types.append(kind)
   if (b+1)%50==0:print(kind,b+1,flush=True)
 draws=np.array(draw);rows=[]
 for j,value in enumerate([v[0],v[1],v[0]-v[1]]):
  intervals=[bootstrap_summary(value,draws[np.array(types)==typ,j]) for typ in ['game','game_team']];se=max(r['se'] for r in intervals);rows.append(dict(quantity=['batting_origin','defensive_origin','difference'][j],estimate=value,se=se,low=min(r['low'] for r in intervals),high=max(r['high'] for r in intervals),p=2*t.sf(abs(value/se),29) if good else 1,game_low=intervals[0]['low'],game_high=intervals[0]['high'],support_passed=good))
 save('origin_overlap_results',rows);dump('origin_diagnostics',dict(n=len(q),games=len(games),team_games=len(q[['game_pk','team']].drop_duplicates()),propensity_gradient=f.gradient,support_passed=good,max_abs_weighted_SMD=max(abs(r['weighted_SMD']) for r in balance),bootstrap_repetitions_each=300,causal_interpretation=False))
 np.savez_compressed(R/'origin_draws.npz',draws=draws,types=np.array(types));print(pd.DataFrame(rows).to_string(index=False),flush=True)
if __name__=='__main__':main()
