"""Post-request landmarks. Competing game/regulation end and bank change.
Role-specific subsequent original adverse takes define the opportunity clock.
The other role's successful requests do not stop the clock; losses do.
"""
from common import *
from scipy.stats import t
import statsmodels.api as sm

B=500; MAX=40

def spells():
 p=pd.read_pickle(ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');auth(p)
 p=p.sort_values(KEY);rows=[];checks=dict(games=p.game_pk.nunique(),review_without_bank=0,bank_disagreements=0,requests_outside_proxy=0,zero_followup_spells=0)
 for gid,f in p.groupby('game_pk',sort=False):
  home=f.home_team.iloc[0];away=f.away_team.iloc[0];bank={home:2,away:2};active={};has_extras=f.inning.max()>9
  def close(k,cause):
   if k not in active:return
   d=active.pop(k);d['cause']=cause;d['duration']=d['opportunities']+(0 if cause=='request' else .5);rows.append(d)
  for r in f.itertuples():
   if r.inning>9:break
   if bank[home]!=r.home_challenges_before or bank[away]!=r.away_challenges_before:checks['bank_disagreements']+=1
   ordinary=bool(r.delivered and r.human_call in ['B','S'] and r.description in ['ball','blocked_ball','called_strike'])
   role='Batter' if r.human_call=='S' else 'Defense';team=r.batting_team if role=='Batter' else r.fielding_team
   req=r.is_overturned in [0.,1.]
   if ordinary and bank[team]>0 and (team,role) in active:active[(team,role)]['opportunities']+=1
   if req:
    team=r.challenge_team;actualrole='Batter' if r.challenging_player_type=='batter' else 'Defense'
    # Verify source labeling by adverse call rather than depending on player-type spelling.
    actualrole='Batter' if r.human_call=='S' else 'Defense'
    if bank[team]<=0:checks['review_without_bank']+=1
    if not ordinary:checks['requests_outside_proxy']+=1
    close((team,actualrole),'request')
    loss=int(r.is_overturned==0);bank[team]-=loss
    if loss:
     for rr in ['Batter','Defense']:close((team,rr),'inventory_transition')
    if bank[team]>0:
     # New recurrent landmark at every own request. Existing opposite-role spell continues
     # after a success, to avoid censoring it merely because of a successful other-role request.
     for rr in ['Batter','Defense']:
      if (team,rr) not in active:
       active[(team,rr)]=dict(game_pk=gid,team=team,role=rr,bank=bank[team],start_inning=int(r.inning),start_score=float((r.bat_score-r.fld_score)*(1 if team==r.batting_team else -1)),prior_success=int(r.is_overturned),opportunities=0,anchor_ab=r.at_bat_number,anchor_pitch=r.pitch_number)
  for k in list(active):close(k,'regulation_end' if has_extras else 'game_end')
 s=pd.DataFrame(rows);checks['zero_followup_spells']=int(s.opportunities.eq(0).sum());auth(s)
 assert checks['bank_disagreements']==checks['review_without_bank']==checks['requests_outside_proxy']==0,checks
 dump('logs/survival_cohort.json',checks);save('survival_spells.csv',s);return s

def curves(g,weights=None):
 # Aalen-Johansen on a half-step clock: exits between opportunities follow that opportunity.
 tt=np.arange(0,MAX+.5,.5);dur=g.duration.to_numpy();cause=g.cause.to_numpy();w=np.ones(len(g)) if weights is None else weights
 S=1.;F=0.;km=1.;out=[]
 for time in tt:
  risk=w[dur>=time].sum();d=w[(dur==time)&(cause=='request')].sum();c=w[(dur==time)&(cause!='request')].sum()
  if risk>0:F+=S*d/risk;S*=1-(d+c)/risk;km*=1-d/risk
  out.append([risk,S,F,km])
 return np.array(out)

def main():
 s=spells();rng=np.random.default_rng(SEED);games=np.sort(s.game_pk.unique());G=len(games);idx=np.searchsorted(games,s.game_pk);boot=rng.multinomial(G,np.ones(G)/G,size=B)
 allc=[];stats=[];model=[];cal=[]
 for (role,bank),g in s.groupby(['role','bank']):
  ix=g.index.to_numpy();point=curves(g);rep=np.array([curves(g,b[idx[ix]]) for b in boot]);lo,hi=np.quantile(rep[:,:,[1,2,3]],[.025,.975],axis=0)
  for k,time in enumerate(np.arange(0,MAX+.5,.5)):
   allc.append(dict(role=role,bank=bank,time=time,at_risk=point[k,0],active_survival=point[k,1],challenge_cif=point[k,2],km_net_survival=point[k,3],active_low=lo[k,0],active_high=hi[k,0],cif_low=lo[k,1],cif_high=hi[k,1],km_low=lo[k,2],km_high=hi[k,2]))
  stats.append(dict(role=role,bank=bank,spells=len(g),games=g.game_pk.nunique(),opportunities=int(g.opportunities.sum()),requests=int(g.cause.eq('request').sum()),game_end=int(g.cause.eq('game_end').sum()),regulation_end=int(g.cause.eq('regulation_end').sum()),inventory_transition=int(g.cause.eq('inventory_transition').sum()),zero_followup=int(g.opportunities.eq(0).sum()),median_followup=float(g.opportunities.median()),cif10=point[20,2],cif10_low=lo[20,1],cif10_high=hi[20,1]))
 # Cause-specific discrete opportunity hazard: observed risk opportunities only.
 # Endpoint competition handled by AJ, not by interpreting a hazard as a marginal risk.
 for role,g in s.groupby('role'):
  pp=[]
  for i,r in g.iterrows():
   for k in range(1,int(r.opportunities)+1):
    pp.append(dict(game_pk=r.game_pk,bank=r.bank,k=k,inning=r.start_inning,score=r.start_score,event=int(r.cause=='request' and k==r.opportunities)))
  d=pd.DataFrame(pp);b=d.bank.eq(1).astype(float);lt=np.log(d.k);x=pd.DataFrame(dict(intercept=1.,bank_one=b,log_opportunity=lt,bank_log_opportunity=b*lt,start_inning=(d.inning-5)/4,start_score=d.score.clip(-8,8)/4))
  fit=sm.GLM(d.event,x,family=sm.families.Binomial()).fit(cov_type='cluster',cov_kwds={'groups':d.game_pk})
  for name in x:
   beta=fit.params[name];se=fit.bse[name];model.append(dict(role=role,term=name,log_odds=beta,se=se,odds_ratio=np.exp(beta),ci_low=np.exp(beta-t.ppf(.975,d.game_pk.nunique()-1)*se),ci_high=np.exp(beta+t.ppf(.975,d.game_pk.nunique()-1)*se),n=len(d),events=int(d.event.sum()),games=d.game_pk.nunique()))
  d['predicted']=fit.predict(x);d['time_band']=pd.cut(d.k,[0,5,10,20,40,np.inf]).astype(str)
  cc=d.groupby(['bank','time_band']).agg(n=('event','size'),events=('event','sum'),observed=('event','mean'),predicted=('predicted','mean')).reset_index();cc['role']=role;cal.append(cc)
  dump(f'logs/hazard_{role}.json',dict(converged=fit.converged,brier=float(np.mean((d.event-d.predicted)**2)),deviance=float(fit.deviance),interpretation='conditional descriptive discrete hazard; interaction explicitly allows bank association to vary over time; calibration in sample'))
 save('survival_curves.csv',pd.DataFrame(allc));save('survival_summary.csv',pd.DataFrame(stats));save('survival_hazard_model.csv',pd.DataFrame(model));save('survival_calibration.csv',pd.concat(cal,ignore_index=True))
 # Paired game-bootstrap bank contrast in marginal challenge incidence.
 dif=[]
 for role in ['Batter','Defense']:
  gg=[s[s.role.eq(role)&s.bank.eq(k)] for k in [1,2]];pts=[curves(g) for g in gg]
  reps=[np.array([curves(g,b[idx[g.index]]) for b in boot]) for g in gg]
  for time in [5,10,20,40]:
   k=time*2;v=pts[0][k,2]-pts[1][k,2];lo,hi=np.quantile(reps[0][:,k,2]-reps[1][:,k,2],[.025,.975]);dif.append(dict(role=role,opportunity=time,cif_difference=v,ci_low=lo,ci_high=hi))
 save('survival_bank_contrasts.csv',pd.DataFrame(dif));print('Survival complete',flush=True)
if __name__=='__main__':main()
