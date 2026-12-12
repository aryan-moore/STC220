from core import *
from analysis import targets
from grids import smooth
from role_models import meta_posterior
def distribution_rows(draws,label):
 names=['bat_two','bat_one','def_two','def_one','bat_RD','def_RD','bat_RR','def_RR','RD_difference','RR_ratio'];rows=[]
 for j,n in enumerate(names):rows.append(dict(method=label,quantity=n,estimate=np.median(draws[:,j]),low=np.quantile(draws[:,j],.025),high=np.quantile(draws[:,j],.975),posterior_or_bootstrap_sd=draws[:,j].std(ddof=1)))
 return rows
def effects(p):
 b0,b1,d0,d1=np.moveaxis(p,-1,0);return np.stack([b0,b1,d0,d1,b1-b0,d1-d0,b1/b0,d1/d0,(d1-d0)-(b1-b0),(d1/d0)/(b1/b0)],axis=-1)
def empirical(q,g,gridweight,B=1000):
 p=smooth(g.rawY)/np.maximum(smooth(g.rawN),1e-20);prob=(p*gridweight[None,:,:,:]).sum((1,2,3));point=effects(prob);rng=np.random.default_rng(SEED);draw=[];types=[];curves=[]
 # Fixed target composition within each margin value, shared by all four groups.
 den=gridweight.sum((0,1));mw=np.divide(gridweight,den[None,None,:],out=np.zeros_like(gridweight),where=den[None,None,:]>0)
 curvepoint=(p*mw[None,:,:,:]).sum((1,2))
 for typ in ['game','game_team']:
  for start in range(0,B,20):
   m=min(20,B-start);w=rng.multinomial(g.G,np.repeat(1/g.G,g.G),size=m)[:,g.gamecodes]
   if typ=='game_team':w=w*rng.poisson(1,(m,g.T))[:,g.teamcodes]
   n=(g.N.T@w.T).T.reshape(m,g.groups,g.ns,9,37);y=(g.Y.T@w.T).T.reshape(n.shape);pp=smooth(y)/np.maximum(smooth(n),1e-20);probs=(pp*gridweight[None,None,:,:,:]).sum((2,3,4));draw.extend(effects(probs));types.extend([typ]*m);curves.extend((pp*mw[None,None,:,:,:]).sum((2,3)))
 draws=np.array(draw);curves=np.array(curves);rows=[]
 for j,name in enumerate(['bat_two','bat_one','def_two','def_one','bat_RD','def_RD','bat_RR','def_RR','RD_difference','RR_ratio']):
  v=point[j];se=max(draws[np.array(types)==typ,j].std(ddof=1) for typ in ['game','game_team'])
  if name in ['bat_RR','def_RR','RR_ratio']:
   slog=max(np.log(draws[np.array(types)==typ,j]).std(ddof=1) for typ in ['game','game_team']);lo=np.exp(np.log(v)-t.ppf(.975,29)*slog);hi=np.exp(np.log(v)+t.ppf(.975,29)*slog)
  else:lo=v-t.ppf(.975,29)*se;hi=v+t.ppf(.975,29)*se
  rows.append(dict(method='Empirical_shared_fixed',quantity=name,estimate=v,low=min(lo,np.quantile(draws[:,j],.025)),high=max(hi,np.quantile(draws[:,j],.975)),se=se))
 curve=[]
 for group in range(4):
  for j,margin in enumerate(np.arange(-12,6.001,.5)):
   sample=curves[:,group,j];se=max(curves[np.array(types)==typ,group,j].std(ddof=1) for typ in ['game','game_team']);value=curvepoint[group,j];curve.append(dict(group=group,role='Batter' if group<2 else 'Defense',bank=2 if group%2==0 else 1,margin=margin,estimate=value,low=max(0,min(np.quantile(sample,.025),value-t.ppf(.975,29)*se)),high=min(1,max(np.quantile(sample,.975),value+t.ppf(.975,29)*se)),supported=bool(den[j]>0),target_weight=den[j]))
 save('empirical_distance_curves',curve);np.savez_compressed(V/'empirical_probability_draws.npz',draws=draws,types=np.array(types));return rows
def bayesian(q,ws,B=1200):
 f=fit(q,team_slopes=True);P=len(f.b);teams=f.d.teams;G=np.zeros((P,len(teams)))
 for j,tm in enumerate(teams):G[f.d.names.index('inventory:Defense:'+tm),j]=1;G[f.d.names.index('inventory:Batter:'+tm),j]=-1
 # Full first-stage game-sandwich Gaussian approximation, retaining nuisance covariance.
 gc,games=pd.factorize(q.game_pk);score=np.zeros((len(games),P));np.add.at(score,gc,f.x*(f.y-f.p)[:,None]);inf=cho_solve(f.cf,score.T).T;count=np.bincount(gc);mean=cho_solve(f.cf,f.x.T@(f.y-f.p))/len(q);inf-=count[:,None]*mean;S=inf.T@inf*len(games)/(len(games)-1);Sb=G.T@S@G;b=G.T@f.b
 old=np.load(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/team_meta_inputs.npz');assert np.max(abs(b-old['b']))<1e-7 and np.max(abs(Sb-old['covariance']))<1e-7
 row,mu,tau,theta=meta_posterior(b,Sb,1,.5);oldtheta=np.load(ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/role_bayes_primary.npz');assert np.max(abs(mu-oldtheta['mu']))<1e-6
 A=np.linalg.solve(Sb,(S@G).T).T;residual=S-A@Sb@A.T;ev,U=np.linalg.eigh((residual+residual.T)/2);factor=U[:,ev>1e-10]*np.sqrt(ev[ev>1e-10]);rng=np.random.default_rng(SEED);ix=rng.choice(len(theta),B,replace=False);beta=f.b[None,:]+(theta[ix]-b)@A.T+rng.normal(size=(B,factor.shape[1]))@factor.T;err=np.max(abs(beta@G-theta[ix]));assert err<1e-5
 slot=np.array([f.d.names.index('inventory:'+r+':'+tm) for r,tm in zip(q.role,q.team)]);last=q['last'].to_numpy();labels=['full_role','shared_grid'];arrays={label:[] for label in labels}
 for start in range(0,B,20):
  bb=beta[start:start+20];eta=f.x@bb.T;shift=bb[:,slot].T;eta0=eta-last[:,None]*shift;p0=expit(eta0);p1=expit(eta0+shift)
  for label in labels:
   w=ws[label];pp=np.column_stack([w['Batter']@p0,w['Batter']@p1,w['Defense']@p0,w['Defense']@p1]);arrays[label].extend(effects(pp))
 rows=[]
 for label,array in arrays.items():
  array=np.array(array);rows+=distribution_rows(array,'Bayesian_completion_'+label);np.savez_compressed(V/f'bayesian_probability_{label}.npz',draws=array)
 dump('bayesian_probability_completion',dict(draws=B,conditional_target=True,completion='Joint first-stage game-Gaussian approximation, flat orthogonal directions, existing contrast hierarchy',contrast_lift_max_error=err,stage1_logcontrast_max_reproduction_error=float(np.max(abs(b-old['b']))),residual_covariance_min_eigenvalue=float(ev.min()),historical_ratio_median=float(np.median(np.exp(mu))),historical_ratio_low=float(np.quantile(np.exp(mu),.025)),historical_ratio_high=float(np.quantile(np.exp(mu),.975)),not_exact_pitch_level_posterior=True))
 return rows
def wild_check(q):
 f=fit(q);j=f.d.names.index('role_last');X=f.x;keep=np.arange(X.shape[1])!=j
 class Restricted:
  names=np.array(f.d.names)[keep].tolist();pen=f.d.pen[keep]
  def transform(self,z):return f.d.transform(z)[:,keep]
 null=fit(q,design=Restricted());Xn=null.x;z=X[:,j];w=null.p*(1-null.p);proj=np.linalg.solve(null.h,Xn.T@(w*z));U=(z-Xn@proj)*(null.y-null.p);groups=pd.DataFrame({'game':q.game_pk,'score':U}).groupby('game',sort=False).score.sum().to_numpy();S=groups.sum();center=groups-groups.mean();var=float(center@center*len(groups)/(len(groups)-1));observed=S*S/var;rng=np.random.default_rng(2201209);draw=(rng.choice([-1,1],size=(3999,len(groups)))@center)**2/var;p=(1+(draw>=observed).sum())/4000;old=json.loads((ROOT/'EXPLORATORY_RESEARCH/4_challenge_role_followups_dec7-8/01_abs_behavior_new_findings/results/wild_role_test.json').read_text());assert abs(observed-old['statistic'])<1e-6
 dump('wild_score_independent',dict(statistic=observed,MC_p=p,resolution=1/4000,old_statistic=old['statistic'],old_p=old['wild_p'],null_gradient=null.gradient,no_label_permutation=True,conditional_mean_assumption_required=True))
def main():
 q=load();ws,g,keep,target=targets(q);rows=empirical(q,g,target);save('empirical_probability_effects',rows);print('Fixed-target empirical comparison complete',flush=True);rows=bayesian(q,ws);save('bayesian_probability_effects',rows);print('Bayesian probability completion complete',flush=True);wild_check(q)
if __name__=='__main__':main()
