"""Unknown-future marked-Poisson Bellman model in expected-run-equivalent units.

The maximum is inside the expectation over the next observable mark. This is
not backward optimization on an evaluation game's known future pitch list.
"""
from common import *

def integrate(v,lam,reward,failure,weights,steps=32):
 v=np.asarray(v,float).copy();step=float(lam)/steps
 def derivative(x):
  c=np.array([x[1]-x[0],x[2]-x[1]])
  return np.r_[0,np.sum(weights[:,None]*np.maximum(reward[:,None]-failure[:,None]*c[None,:],0),axis=0)]
 for _ in range(steps):
  a=derivative(v);v+=step*derivative(v+.5*step*a)
 return v
def marks(q,pcol,benefit='B_run',weights=None):
 p=q[pcol].to_numpy();b=q[benefit].to_numpy();w=np.ones(len(q)) if weights is None else weights
 if len(q)==0 or w.sum()==0:return np.array([0.]),np.array([1.]),np.array([1.])
 pb=np.digitize(p,[.02,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,.98]);bb=np.digitize(b,[.05,.1,.2,.4,.8,1.5,3]);code=pb*8+bb;den=np.bincount(code,weights=w,minlength=112);ok=den>0
 reward=np.bincount(code,weights=w*p*b,minlength=112)[ok]/den[ok];failure=np.bincount(code,weights=w*(1-p),minlength=112)[ok]/den[ok]
 return reward,failure,den[ok]/den.sum()

def build(tr,half,pcol='p_sigma0',horizon=18,frequency=1.,benefit_scale=1.,steps=32,benefit='B_run',game_weights=None):
 auth(tr,True);half=half[half.split.eq('training')&half.stage.lt(horizon)].copy();tr=tr[tr.stage.lt(horizon)].copy();tr=tr.merge(half[['game_pk','stage','band']].rename(columns={'band':'start_band'}),on=['game_pk','stage'],validate='many_to_one')
 tr['w']=1. if game_weights is None else tr.game_pk.map(game_weights).fillna(0);half['w']=1. if game_weights is None else half.game_pk.map(game_weights).fillna(0)
 nxt=half[['game_pk','stage','band']].copy();nxt.stage-=1;nxt=nxt.rename(columns={'band':'next_band'});half=half.merge(nxt,on=['game_pk','stage'],how='left',validate='one_to_one')
 counts=tr.groupby(['game_pk','stage','home']).size();start=np.zeros((horizon+1,2,3,3));rows=[];detail=[]
 for h in range(horizon-1,-1,-1):
  for home in [0,1]:
   role='Batter' if bool(h%2)==bool(home) else 'Defense'
   for band in [-1,0,1]:
    ha=half[half.stage.eq(h)&half.band.eq(band)];fallback=False
    if len(ha)<10:
     ha=half[half.stage.eq(h)];fallback=True
    den=ha.w.sum();nextval=np.zeros(3)
    if den and h+1<horizon:
     for b in [-1,0,1]:
      mass=ha.loc[ha.next_band.eq(b),'w'].sum()/den;nv=start[h+1,home,b+1].copy()
      if h+1>=18 and (h+1)%2==0:nv[0]=nv[1] # Official replenishment only when empty.
      nextval+=mass*nv
    sq=tr[tr.stage.eq(h)&tr.home.eq(bool(home))]
    if not fallback:sq=sq[sq.start_band.eq(band)]
    donor=sq
    if len(donor)<30 or donor.game_pk.nunique()<10:
     donor=tr[tr.role.eq(role)&(tr.stage-h).abs().le(2)]
     if len(donor)<30:donor=tr[tr.role.eq(role)]
    reward,fail,ww=marks(donor,pcol,benefit,donor.w.to_numpy());reward*=benefit_scale
    # A half never begun contributes no opportunities in transition probabilities;
    # a played half with zero adverse calls remains in the denominator here.
    lam=sq.w.sum()/den if den else 0
    if h>=17 and h%2==1 and band>0:lam=0;nextval=np.zeros(3) # Home already leads: no bottom half.
    start[h,home,band+1]=integrate(nextval,lam*frequency,reward,fail,ww,steps)
    detail.append(dict(stage=h,home=home,band=band,role=role,played_half_donors=len(ha),mark_donors=len(donor),full_half_lambda=lam,start_band_pooled=fallback,next_stage_probability=float(ha.next_band.notna().mul(ha.w).sum()/den) if den else 0,mark_review_supported_fraction=float(donor.review_supported.mean()) if len(donor) else np.nan))
    for outs in [0,1,2]:
     rr=tr[tr.stage.eq(h)&tr.home.eq(bool(home))&tr.band.eq(band)&tr.outs_when_up.eq(outs)];local=True
     if len(rr)<50 or rr.game_pk.nunique()<10:rr=tr[tr.stage.eq(h)&tr.home.eq(bool(home))&tr.outs_when_up.eq(outs)];local=False
     if len(rr)<20:rr=tr[tr.role.eq(role)&tr.outs_when_up.eq(outs)];local=False
     remaining=float(np.average(rr.remaining_same_half,weights=rr.w)) if len(rr) and rr.w.sum() else 0
     if h>=17 and h%2==1 and band>0:remaining=0
     v=integrate(nextval,remaining*frequency,reward,fail,ww,steps);assert v[2]+1e-10>=v[1] and v[1]+1e-10>=v[0],v
     rows.append(dict(stage=h,inning=h//2+1,home=home,band=band,role=role,outs=outs,lambda_remaining=remaining,remaining_donor_opportunities=len(rr),remaining_donor_games=rr.game_pk.nunique(),local_score_donors=local,V0=v[0],V1=v[1],V2=v[2],C1=max(v[1]-v[0],0),C2=max(v[2]-v[1],0),units='expected run-equivalent replay reward' if benefit=='B_run' else 'WP-unit replay reward; local valuation unfit'))
 return pd.DataFrame(rows),pd.DataFrame(detail)

def main():
 q=pd.read_pickle(D/'valued_probabilities.pkl.gz');tr=q[q.split.eq('training')&q.complete_proxy];auth(tr,True);half=pd.read_csv(D/'half_innings.csv');allrows=[];diags=[]
 scenarios=[('tracking_upper_benchmark','p_sigma0',18,1.,1.),('margin_uncertainty_1in','p_sigma1',18,1.,1.),('margin_uncertainty_2in','p_sigma2',18,1.,1.),('half_future_frequency','p_sigma0',18,.5,1.),('higher_future_frequency','p_sigma0',18,1.5,1.),('half_future_benefits','p_sigma0',18,1.,.5),('higher_future_benefits','p_sigma0',18,1.,1.5),('extra_continuation_proxy','p_sigma0',22,1.,1.)]
 for label,pcol,hz,fr,bv in scenarios:
  f,d=build(tr,half,pcol,hz,fr,bv);f['scenario']=label;d['scenario']=label;allrows.append(f);diags.append(d);print('Built future option values',label,flush=True)
 save('future_values',pd.concat(allrows,ignore_index=True));save('future_process_diagnostics',pd.concat(diags,ignore_index=True))
 # Numerical resolution, same model and all settings; no selected replacement.
 f64,_=build(tr,half,steps=64);f32=allrows[0].sort_values(['stage','home','band','outs']);f64=f64.sort_values(['stage','home','band','outs']);err=float(np.max(abs(f64[['C1','C2']].to_numpy()-f32[['C1','C2']].to_numpy())));dump('future_integration_check',dict(steps_primary=32,steps_check=64,max_absolute_C_difference_runs=err,maximum_before_expectation=False,evaluation_game_futures_used=False,horizon_is_declared=True));print('Maximum integration difference',err)
if __name__=='__main__':main()
