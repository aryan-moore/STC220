"""Independent 2021–24 run/WP rulers, 2025 validation. Never reads 2026 DB rows."""
from pathlib import Path
import json, hashlib, os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from scipy.optimize import minimize
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'Research/abs/score_role_phase2';T=OUT/'tables'
def sha(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def jsave(name,obj):
 (T/(name+'.json')).write_text(json.dumps(obj,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
def save(name,f):f.to_csv(T/(name+'.csv'),index=False)
def walk(b):
 nb=b|1
 if b&1:nb|=2
 if b&3==3:nb|=4
 return nb,int(b==7)
def run_table(stats):
 n=stats.n.to_numpy();s=stats.remaining_sum.to_numpy();bo=np.arange(288)//12
 bn=np.bincount(bo,weights=n,minlength=24);bs=np.bincount(bo,weights=s,minlength=24)
 parent=bs/bn;re=(s+100*parent[bo])/(n+100)
 rows=[]
 for base in range(8):
  for out in range(3):
   for balls in range(4):
    for strikes in range(3):
     state=((base*3+out)*4+balls)*3+strikes
     nb,run=walk(base)
     bv=re[((base*3+out)*4+balls+1)*3+strikes] if balls<3 else run+re[(nb*3+out)*12]
     sv=re[state+1] if strikes<2 else (0 if out==2 else re[(base*3+out+1)*12])
     rows.append(dict(state=state,bases=base,outs=out,balls=balls,strikes=strikes,n=int(n[state]),RE=re[state],ball_value=bv,strike_value=sv,raw_stake=bv-sv,run_stake=max(0,bv-sv)))
 return pd.DataFrame(rows)
def fit_wp(agg,rv):
 train=agg[agg.year.le(2024)].copy();train['re']=rv.RE.to_numpy()[train.state.astype(int)]
 time=train.time.to_numpy(int);hd=train.home_margin.clip(-10,10).to_numpy();signed=np.where(time%2==1,1,-1)*train.re.to_numpy()
 n=train.n.to_numpy();y=train.wins.to_numpy()/n
 def predict(beta):return beta[time]+beta[18+time]*hd+beta[36+time]*signed
 penalty=np.r_[np.full(18,.1),np.ones(36)]
 def objective(beta):
  eta=predict(beta);p=expit(eta);r=n*(p-y)
  gradient=np.r_[np.bincount(time,weights=r,minlength=18),np.bincount(time,weights=r*hd,minlength=18),np.bincount(time,weights=r*signed,minlength=18)]+penalty*beta
  return float(np.sum(n*(np.logaddexp(0,eta)-y*eta))+.5*np.dot(penalty,beta*beta)),gradient
 initial=np.r_[np.zeros(18),np.linspace(.3,1.2,18),np.linspace(.3,1.2,18)]
 fit=minimize(objective,initial,jac=True,method='L-BFGS-B',bounds=[(None,None)]*18+[(.001,5)]*36,options=dict(maxiter=1500,ftol=1e-13,gtol=1e-6,maxcor=30))
 assert fit.success,fit.message
 b=fit.x;save('historical_wp_parameters',pd.DataFrame(dict(time=range(18),intercept=b[:18],score_slope=b[18:36],RE_slope=b[36:])))
 diagnostics=[];cal=[]
 for year,g in agg.groupby('year'):
  tm=g.time.to_numpy(int);v=rv.RE.to_numpy()[g.state.astype(int)];p=expit(b[tm]+b[18+tm]*g.home_margin.clip(-10,10).to_numpy()+b[36+tm]*np.where(tm%2==1,1,-1)*v)
  n=g.n.to_numpy();k=g.wins.to_numpy();yy=k/n
  diagnostics.append(dict(year=year,pitches=int(n.sum()),logloss=float(np.sum(-k*np.log(p)-(n-k)*np.log1p(-p))/n.sum()),brier=float(np.sum(k*(1-p)**2+(n-k)*p**2)/n.sum()),mean_prediction=float(np.sum(n*p)/n.sum()),home_win_fraction=float(k.sum()/n.sum()),purpose='Validation' if year==2025 else 'Training'))
  z=pd.DataFrame(dict(bin=np.minimum((p*10).astype(int),9),n=n,k=k,np=n*p))
  for bn,q in z.groupby('bin'):cal.append(dict(year=year,bin=bn,n=int(q.n.sum()),predicted=q.np.sum()/q.n.sum(),observed=q.k.sum()/q.n.sum()))
 save('historical_wp_validation',pd.DataFrame(diagnostics));save('historical_wp_calibration',pd.DataFrame(cal));jsave('historical_wp_fit',dict(converged=True,iterations=fit.nit,gradient_max=float(np.abs(fit.jac).max()),objective=fit.fun,training_years=[2021,2022,2023,2024],validation_year=2025,structure='18 half-inning intercepts + nonnegative half-inning slopes for pre-home margin and batting-signed historical RE288',penalty='0.1 intercepts; 1 slopes',limitation='Nuisance calibration does not validate hypothetical count-transition differences or future inventory value'))
 return b

def values(f,rv,params,tie_wp):
 """Only pre-pitch state enters. Return own-side WP and ball/strike reversal stake."""
 a=f.copy();n=len(a);inning=a.inning.to_numpy(int);bot=a.inning_topbot.eq('Bot').to_numpy();time=(inning-1)*2+bot
 home_margin=(a.bat_score-a.fld_score).to_numpy()*np.where(bot,1,-1)
 bases=sum(a['on_'+str(i)+'b'].notna().to_numpy(int)*2**(i-1) for i in range(1,4)) if 'bases' not in a else a.bases.to_numpy(int)
 outs=a.outs_when_up.to_numpy(int);balls=a.balls.to_numpy(int);strikes=a.strikes.to_numpy(int)
 re=rv.RE.to_numpy();b=np.asarray(params)
 def wp(tm,hd,state):
  return expit(b[tm]+b[18+tm]*np.clip(hd,-10,10)+b[36+tm]*np.where(tm%2==1,1,-1)*re[state])
 state=((bases*3+outs)*4+balls)*3+strikes
 pre=wp(time,home_margin,state)
 nb=np.array([walk(int(x))[0] for x in bases]);forced=(bases==7).astype(int)
 ballbase=np.where(balls==3,nb,bases);ballcount=np.where(balls==3,0,balls+1);ballstrike=np.where(balls==3,0,strikes)
 hd_ball=home_margin+np.where(balls==3,forced,0)*np.where(bot,1,-1)
 pb=wp(time,hd_ball,((ballbase*3+outs)*4+ballcount)*3+ballstrike)
 pb=np.where(bot&(inning==9)&(hd_ball>0),1,pb)
 outplus=(strikes==2).astype(int);newout=outs+outplus
 newtime=time.copy();newbase=bases.copy();newballs=balls.copy();newstrikes=strikes+1
 k=strikes==2;newballs[k]=0;newstrikes[k]=0
 advance=newout==3;newtime[advance]=time[advance]+1;newout[advance]=0;newbase[k]=bases[k];newbase[advance]=0
 # Tied regulation completion uses a historical extra-inning continuation rate.
 terminal=newtime>=18;safe=np.minimum(newtime,17)
 ps=wp(safe,home_margin,((newbase*3+newout)*4+newballs)*3+newstrikes)
 ps=np.where(terminal,np.where(home_margin>0,1,np.where(home_margin<0,0,tie_wp)),ps)
 ps=np.where((time==16)&advance&(home_margin>0),1,ps)
 eligible_home=np.where(a.role.eq('Batter'),bot,~bot)
 own=pre*np.where(eligible_home,1,-1)+np.where(eligible_home,0,1)
 raw=(pb-ps)*np.where(bot,1,-1)
 return pd.DataFrame(dict(pre_own_wp=own,wp_stake=np.maximum(raw,0),raw_wp_stake=raw,run_stake=rv.run_stake.to_numpy()[state]))

def main():
 import sqlite3
 T.mkdir(parents=True,exist_ok=True);db=ROOT/'Data/MLB.sqlite';st=db.stat()
 protected={str(p.relative_to(ROOT)):sha(p) for directory in ['analysis','results','figures','reports/proposals/trajectory_revision','Research/abs/exploration'] for p in (ROOT/directory).rglob('*') if p.is_file() and not any(s.startswith('.') or s=='__pycache__' for s in p.relative_to(ROOT).parts)}
 jsave('preservation_manifest',protected)
 jsave('design',dict(status='Exploratory refinement after Phase 1; specifications recorded before Phase 2 fits',date='2026-11-17',reserved_games='483 excluded; do not repurpose',primary='Role difference in change of standardized leading-minus-trailing request probability from innings1–3 to7–9; matched absolute scores1–3 and identical common within-role pitch/player target',models=['M1 location/context/player','M2 add independent historical RE/WP stakes and own pre-WP','M3 M2 score abs<=3 fit','M4 M2 geometry +/-0.5inch buffered and stronger player shrinkage'],uncertainty='Joint game/person clustered influence; all formal risk interaction contrasts; conditional on historical rulers and penalties',historical='2021–24 regular season; validate WP on2025, never2026 training; only historical SQL allowed',decomposition='Sequential standardized composition accounting on actual challenges, then Shapley group replacement using small regularized working success model; order sensitivity and residual shown',robustness='Fixed alternatives, game/actor dependence, matched1/2/3 scores, close and low-prewin/high-prewin, value quartiles, exact leave-team and influential-player refits if feasible'))
 ledgers=[];aggs=[];restats=[];counts=[];extra_k=extra_n=0
 with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
  c.execute('PRAGMA query_only=ON')
  for year in range(2021,2026):
   print('Historical year',year,flush=True)
   sql="SELECT game_pk,inning,inning_topbot,balls,strikes,outs_when_up,bat_score,post_bat_score,home_score,away_score,post_home_score,post_away_score,CASE WHEN on_1b IS NULL THEN 0 ELSE 1 END+CASE WHEN on_2b IS NULL THEN 0 ELSE 2 END+CASE WHEN on_3b IS NULL THEN 0 ELSE 4 END AS bases FROM pitches WHERE year=? AND game_type='R'"
   a=pd.read_sql_query(sql,c,params=[year]);ledgers.append(dict(sql=sql,year=year,rows=len(a)))
   assert not a.game_pk.isin(pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv').game_pk).any()
   complete=a.groupby('game_pk').agg(max_inning=('inning','max'),hs=('post_home_score','max'),aws=('post_away_score','max'))
   good=complete.index[complete.max_inning.ge(9)&complete.hs.ne(complete.aws)]
   wins=complete.hs.gt(complete.aws).astype(int)
   a=a[a.game_pk.isin(good)].copy();a['win']=a.game_pk.map(wins);a['time']=(a.inning-1)*2+a.inning_topbot.eq('Bot').astype(int)
   reg=a[a.inning.le(9)].dropna(subset=['balls','strikes','outs_when_up','home_score','away_score']).copy()
   reg=reg[reg.balls.between(0,3)&reg.strikes.between(0,2)&reg.outs_when_up.between(0,2)]
   reg['state']=((reg.bases*3+reg.outs_when_up)*4+reg.balls)*3+reg.strikes
   reg['home_margin']=(reg.home_score-reg.away_score).clip(-10,10).astype(int)
   agg=reg.groupby(['time','home_margin','state']).agg(n=('win','size'),wins=('win','sum')).reset_index();agg['year']=year;aggs.append(agg)
   half=a.groupby(['game_pk','time']).post_bat_score.max();halfset=set(half.index)
   valid=np.array([(g,t+1) in halfset and t<16 for g,t in zip(reg.game_pk,reg.time)])
   v=reg.loc[valid].copy();v['remaining']=pd.MultiIndex.from_frame(v[['game_pk','time']]).map(half).to_numpy()-v.bat_score.to_numpy();v=v[v.remaining.ge(0)]
   if year<=2024:
    stats=v.groupby('state').remaining.agg(n='size',remaining_sum='sum').reindex(range(288),fill_value=0);restats.append(stats)
    extra=complete[complete.max_inning.gt(9)];extra_k+=wins.reindex(extra.index).sum();extra_n+=len(extra)
   counts.append(dict(year=year,raw_rows=ledgers[-1]['rows'],games=len(good),regulation_states=len(reg),RE_pitches=len(v),date_scope='Existing local regular-season historical snapshot; schedule/feed completeness unverified'))
 agg=pd.concat(aggs,ignore_index=True);agg.to_csv(T/'historical_wp_aggregate.csv.gz',index=False,compression='gzip')
 re_stats=sum(restats[1:],restats[0]);save('historical_re_sufficient_statistics',re_stats.reset_index())
 rv=run_table(re_stats);save('historical_run_values',rv);params=fit_wp(agg,rv)
 jsave('historical_manifest',dict(source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,queries=ledgers,training_years=[2021,2022,2023,2024],validation_year=2025,tied_extra_home_wp=extra_k/extra_n,tied_extra_games=extra_n,negative_RE_stake_states=int(rv.raw_stake.lt(0).sum()),reserved_records_accessed=False,source_unchanged=True))
 save('historical_coverage',pd.DataFrame(counts));assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
 print(pd.DataFrame(counts).to_string(index=False));print(pd.read_csv(T/'historical_wp_validation.csv').to_string(index=False))
if __name__=='__main__':main()
