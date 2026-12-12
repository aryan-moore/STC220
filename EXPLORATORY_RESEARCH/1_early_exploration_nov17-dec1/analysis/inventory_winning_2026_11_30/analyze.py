"""Fixed landmark prediction comparisons with paired game bootstraps."""
from common import *
from scipy.special import expit
from scipy.stats import norm
import time

BASE=['home_sign','margin_clip','margin_hinge1','margin_hinge3','prior_strength_diff','delivered_diff','opportunity_diff']

def features(z,model):
 z=z.copy();s=z.margin.clip(-8,8).to_numpy(float)
 z['margin_clip']=s;z['margin_hinge1']=np.sign(s)*np.maximum(abs(s)-1,0);z['margin_hinge3']=np.sign(s)*np.maximum(abs(s)-3,0)
 z['inventory0_diff']=z.inventory.eq(0).astype(int)-z.opp_inventory.eq(0).astype(int)
 z['inventory1_diff']=z.inventory.eq(1).astype(int)-z.opp_inventory.eq(1).astype(int)
 cols=BASE+(['inventory0_diff','inventory1_diff'] if model in ['B','C'] else [])+(['elapsed_zero_diff'] if model=='C' else [])
 return z[cols].to_numpy(float),cols

def fit(X,y,weights=None):
 n=len(y);w=np.ones(n) if weights is None else np.asarray(weights,float);assert w.sum()>0
 scale=np.sqrt((w[:,None]*X**2).sum(axis=0)/w.sum());scale[scale<1e-12]=1;Z=X/scale
 b=np.zeros(X.shape[1]);converged=False
 def obj(beta):
  eta=Z@beta;return float(w@(np.logaddexp(0,eta)-y*eta)+.5*(beta@beta))
 loss=obj(b)
 for iteration in range(100):
  pr=expit(Z@b);g=Z.T@(w*(pr-y))+b;H=Z.T@((w*pr*(1-pr))[:,None]*Z)+np.eye(len(b))
  if np.max(abs(g))<1e-8:converged=True;break
  step=np.linalg.solve(H,g);alpha=1
  while alpha>1e-10:
   nxt=b-alpha*step;nl=obj(nxt)
   if nl<=loss+1e-10:break
   alpha*=.5
  b=nxt;loss=nl
  if np.max(abs(alpha*step))<1e-10:converged=True;break
 assert converged,'Fixed logistic fit failed'
 return b/scale,dict(iterations=iteration+1,objective=loss,gradient_max=float(np.max(abs(g))),scale=scale.tolist(),standardized_coefficients=b.tolist())

def losses(y,p):
 p=np.clip(p,1e-12,1-1e-12)
 return np.column_stack([-(y*np.log(p)+(1-y)*np.log1p(-p)),(y-p)**2])

def calibration(z,model):
 y=z.won.to_numpy(float);p=z['p'+model].to_numpy();x=np.column_stack([np.ones(len(z)),np.log(np.clip(p,1e-9,1-1e-9)/np.clip(1-p,1e-9,1))]);b=np.array([0.,1.])
 for iteration in range(100):
  pr=expit(x@b);H=x.T@((pr*(1-pr))[:,None]*x);g=x.T@(pr-y);step=np.linalg.solve(H,g);b-=step
  if max(abs(step))<1e-9:break
 residual=y-expit(x@b);bread=np.linalg.inv(H);meat=(x*residual[:,None]).T@(x*residual[:,None]);cov=bread@meat@bread*len(z)/(len(z)-2);se=np.sqrt(np.diag(cov))
 rows=[];binid=np.minimum((p*10).astype(int),9)
 for j in range(10):
  mask=binid==j;n=int(mask.sum());wins=int(y[mask].sum());rate=wins/n if n else np.nan
  q=1.959963984540054;ctr=(rate+q*q/(2*n))/(1+q*q/n) if n else np.nan
  hw=q*np.sqrt(rate*(1-rate)/n+q*q/(4*n*n))/(1+q*q/n) if n else np.nan
  rows.append(dict(landmark=int(z.landmark.iat[0]),model=model,bin_low=j/10,bin_high=(j+1)/10,games=n,wins=wins,mean_prediction=float(p[mask].mean()) if n else np.nan,win_rate=rate,lo95=ctr-hw,hi95=ctr+hw))
 bins=pd.DataFrame(rows);ece=float((bins.games*(bins.mean_prediction-bins.win_rate).abs()).sum()/len(z))
 return bins,dict(landmark=int(z.landmark.iat[0]),model=model,games=len(z),observed_home_win_rate=float(y.mean()),mean_home_prediction=float(p.mean()),calibration_intercept=float(b[0]),intercept_lo95=float(b[0]-1.96*se[0]),intercept_hi95=float(b[0]+1.96*se[0]),calibration_slope=float(b[1]),slope_lo95=float(b[1]-1.96*se[1]),slope_hi95=float(b[1]+1.96*se[1]),ece10=ece,calibration_diagnostic_only=True)

def main():
 lm=pd.read_csv(OUT/'landmarks.csv');auth(lm);assert sha(HERE/'protocol.json')==json.loads((OUT/'source_manifest.json').read_text())['protocol_sha256']
 metricrows=[];comparisons=[];calrows=[];binrows=[];modelmeta={};allpred=[];bootrows=[];coefrows=[];gridrows=[];supportrows=[]
 dump('protocol_hash_before_fitting.json',dict(sha256=sha(HERE/'protocol.json')))
 for inning in [5,7,9]:
  home=lm[lm.landmark.eq(inning)&lm.home_sign.eq(1)].sort_values('game_pk').copy();tr=home[home.split.eq('training')].copy();te=home[home.split.eq('exploration')].copy()
  assert not set(tr.game_pk)&set(te.game_pk)
  models=['A','B','C'] if inning==7 else ['A','B'];ytr=tr.won.to_numpy(float);yte=te.won.to_numpy(float)
  fits={};Xtr={};Xte={};cols={};rawloss={}
  for mod in models:
   Xtr[mod],cols[mod]=features(tr,mod);Xte[mod],_=features(te,mod);beta,meta=fit(Xtr[mod],ytr);fits[mod]=beta;te['p'+mod]=expit(Xte[mod]@beta);rawloss[mod]=losses(yte,te['p'+mod].to_numpy())
   modelmeta[f'{inning}_{mod}']=dict(landmark=inning,model=mod,training_games=len(tr),exploration_games=len(te),columns=cols[mod],raw_coefficients=beta.tolist(),fit=meta,ridge_lambda=1)
   for name,b in zip(cols[mod],beta):coefrows.append(dict(landmark=inning,model=mod,feature=name,coefficient=b))
   metricrows.append(dict(landmark=inning,model=mod,training_games=len(tr),exploration_games=len(te),log_loss=float(rawloss[mod][:,0].mean()),brier=float(rawloss[mod][:,1].mean())))
   bins,cal=calibration(te,mod);binrows.append(bins);calrows.append(cal)
  pairs=[('A','B')]+([('B','C')] if inning==7 else [])
  cond={};aware={};rng=np.random.default_rng(20261130+inning)
  for before,after in pairs:
   d=rawloss[before]-rawloss[after];draws=[]
   for b in range(2000):
    w=rng.multinomial(len(te),np.full(len(te),1/len(te)));draws.append(w@d/len(te))
   cond[before+after]=np.asarray(draws)
  # Supported reference grid is fixed using counts only, prior to any model
  # comparison. No outcomes determine what is drawn.
  grid=pd.DataFrame([dict(home_sign=1,margin=s,prior_strength_diff=0,delivered_diff=0,opportunity_diff=0,inventory=k,opp_inventory=2,elapsed_zero_diff=0) for k in [0,1,2] for s in range(-3,4)]) if inning==7 else None
  trainref={mod:[] for mod in models};gridboot=[]
  for b in range(1000):
   wt=rng.multinomial(len(tr),np.full(len(tr),1/len(tr)));we=rng.multinomial(len(te),np.full(len(te),1/len(te)));lb={}
   for mod in models:
    beta,_=fit(Xtr[mod],ytr,wt);trainref[mod].append(beta);lb[mod]=losses(yte,expit(Xte[mod]@beta))
   for before,after in pairs:aware.setdefault(before+after,[]).append(we@(lb[before]-lb[after])/len(te))
   if b in [249,499,749]:print(f'Landmark {inning}: {b+1}/1000 training/test game refits',flush=True)
  for mod in models:np.save(OUT/f'bootstrap_coefficients_{inning}_{mod}.npy',np.asarray(trainref[mod]))
  for before,after in pairs:
   key=before+after;arr=np.asarray(aware[key]);point=(rawloss[before]-rawloss[after]).mean(axis=0)
   for j,name in enumerate(['log_loss','brier']):
    clo,chi=np.quantile(cond[key][:,j],[.025,.975]);flo,fhi=np.quantile(arr[:,j],[.025,.975])
    comparisons.append(dict(landmark=inning,comparison=before+' minus '+after,metric=name,improvement=float(point[j]),conditional_lo95=float(clo),conditional_hi95=float(chi),fit_aware_lo95=float(flo),fit_aware_hi95=float(fhi),conditional_draws=2000,fit_aware_draws=1000,positive_favors=after))
    for b,value in enumerate(arr[:,j]):bootrows.append(dict(landmark=inning,comparison=before+' minus '+after,metric=name,draw=b,improvement=value))
  if inning==7:
   gx,_=features(grid,'B');gp=expit(gx@fits['B']);gb=expit(gx@np.asarray(trainref['B']).T);ga,_=features(grid,'A');gpa=expit(ga@fits['A'])
   for idx,row in grid.iterrows():
    k=int(row.inventory);s=int(row.margin);nt=int((tr.inventory.eq(k)&tr.opp_inventory.eq(2)&tr.margin.eq(s)).sum());ne=int((te.inventory.eq(k)&te.opp_inventory.eq(2)&te.margin.eq(s)).sum());keep=nt>=5 and ne>=10
    lo,hi=np.quantile(gb[idx],[.025,.975]);gridrows.append(dict(landmark=7,home_inventory=k,away_inventory=2,home_margin=s,training_games=nt,exploration_games=ne,supported=keep,pA=gpa[idx],pB=gp[idx],pB_lo95=lo,pB_hi95=hi,reference_context='Home, pre2026 strength difference0, prelandmark pitch/opportunity differences0'))
  allpred.append(te[['game_pk','landmark','team','opponent','inventory','opp_inventory','margin','won','prior_strength_diff','delivered_diff','opportunity_diff','own_observed_exhaustion_inning','opp_observed_exhaustion_inning']+['p'+mod for mod in models]])
  print('Landmark',inning,'metric comparison',json.dumps([x for x in comparisons if x['landmark']==inning]),flush=True)
 preds=pd.concat(allpred,ignore_index=True);save('home_game_predictions',preds)
 team_preds=lm[lm.split.eq('exploration')].merge(preds[['game_pk','landmark','pA','pB','pC']],on=['game_pk','landmark'],how='left',validate='many_to_one')
 for mod in ['A','B','C']:team_preds['p'+mod]=team_preds['p'+mod].where(team_preds.home_sign.eq(1),1-team_preds['p'+mod])
 save('team_game_predictions',team_preds)
 residuals=team_preds.assign(residualA=lambda z:z.won-z.pA).groupby(['landmark','inventory']).agg(team_games=('won','size'),wins=('won','sum'),observed_win_rate=('won','mean'),mean_baseline_probability=('pA','mean'),mean_inventory_probability=('pB','mean'),mean_win_minus_baseline=('residualA','mean')).reset_index();save('inventory_win_calibration',residuals)
 save('prediction_metrics',pd.DataFrame(metricrows));save('paired_prediction_comparisons',pd.DataFrame(comparisons));save('paired_refit_bootstrap_draws',pd.DataFrame(bootrows));save('calibration_summary',pd.DataFrame(calrows));save('calibration_bins',pd.concat(binrows,ignore_index=True));save('model_coefficients',pd.DataFrame(coefrows));save('reference_probability_grid',pd.DataFrame(gridrows));dump('model_metadata.json',modelmeta)
 maincmp=pd.DataFrame(comparisons);ll=maincmp[(maincmp.landmark.eq(7))&maincmp.comparison.eq('A minus B')&maincmp.metric.eq('log_loss')].iloc[0];br=maincmp[(maincmp.landmark.eq(7))&maincmp.comparison.eq('A minus B')&maincmp.metric.eq('brier')].iloc[0]
 numerical_go=bool(ll.improvement>=.001 and ll.fit_aware_lo95>0 and br.improvement>=0)
 dump('primary_prediction_gate.json',dict(numerical_go=numerical_go,logloss_improvement=ll.improvement,fit_aware_lo95=ll.fit_aware_lo95,fit_aware_hi95=ll.fit_aware_hi95,brier_improvement=br.improvement,minimum_planning_improvement=.001,selection='Seventh inning fixed primary; secondary results cannot replace it',earlier_artifacts_preserved=preserve()))

if __name__=='__main__':main()
