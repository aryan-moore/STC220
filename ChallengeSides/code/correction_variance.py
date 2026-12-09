"""Fixed audit-driven uncertainty comparison; no new hypotheses or smoothing tuning."""
from core import *
from analysis import targets
from grids import smooth
from scipy.stats import beta

def gradient(g,target,estimated):
 n=smooth(g.rawN);p=smooth(g.rawY)/np.maximum(n,1e-20);r=(p*target[None]).sum((1,2,3));coef=np.array([1,-1,-1,1])/r
 hy=coef[:,None,None,None]*smooth(target[None]/np.maximum(n,1e-20));hn=-coef[:,None,None,None]*smooth(target[None]*p/np.maximum(n,1e-20))
 if estimated:
  total=(g.rawN.sum(0)*g.mask).sum();hn+= (g.mask*(coef[:,None,None,None]*(p-r[:,None,None,None])).sum(0)/total)[None]
 u=hn.ravel()[g.cols]+g.q.attempt.to_numpy()*hy.ravel()[g.cols];return r,u,hn,hy

def main(B=1000):
 q=load();ws,g,keep,target=targets(q);rng=np.random.default_rng(22012081);rows=[];draws={};diagnostics={};components=[]
 for estimated in [False,True]:
  label='estimated_target' if estimated else 'fixed_target';r,u,hn,hy=gradient(g,target,estimated);value=np.log(r[3]/r[2])-np.log(r[1]/r[0]);uu=u-u.mean();dd=q[['game_pk','team']].copy();dd['u']=uu
  var={}
  for kind,cols in [('game',['game_pk']),('team',['team']),('intersection',['game_pk','team'])]:
   sums=dd.groupby(cols).u.sum().to_numpy();var[kind]=float(sums@sums*len(sums)/(len(sums)-1));components.append(dict(target=label,component=kind,clusters=len(sums),variance=var[kind]))
  two=var['game']+var['team']-var['intersection'];assert two>0
  for method,v in [(k+'_linearized',v) for k,v in var.items()]+[('two_way_linearized',two),('product_weight_first_order_approx',sum(var.values()))]:
   se=np.sqrt(v);rows.append(dict(target=label,method=method,estimate=np.exp(value),log_estimate=value,se_log=se,low=np.exp(value-t.ppf(.975,29)*se),high=np.exp(value+t.ppf(.975,29)*se),working_p=2*t.sf(abs(value/se),29),post_audit=True))
  # Independent finite perturbations to raw cell totals, with target weights fixed or recomputed as specified.
  def psi(n,y):
   w=n.sum(0)*g.mask if estimated else target
   w=w/w.sum();p=smooth(y)/np.maximum(smooth(n),1e-20);r=(p*w[None]).sum((1,2,3));return np.log(r[3]/r[2])-np.log(r[1]/r[0])
  errors=[]
  for kind,h in [('n',hn),('y',hy)]:
   ix=np.argsort(abs(h.ravel()))[-6:]
   for j in ix:
    n=g.rawN.copy();y=g.rawY.copy();x=n if kind=='n' else y;eps=1e-4;x.flat[j]+=eps;plus=psi(n,y);x.flat[j]-=2*eps;minus=psi(n,y);errors.append(abs((plus-minus)/(2*eps)-h.flat[j]))
  assert max(errors)<1e-7
  # Exact covariance of original product weights: finite-G multinomial game weights and independent Poisson team weights.
  pair=np.bincount(g.codes,weights=u,minlength=g.N.shape[0]);sg=np.bincount(g.gamecodes,weights=pair,minlength=g.G);st=np.bincount(g.teamcodes,weights=pair,minlength=g.T)
  exact=float(sg@sg+(1-1/g.G)*(st@st)+pair@pair-(pair.sum()**2)/g.G)
  diagnostics[label]=dict(influence_sum=float(u.sum()),finite_difference_max_error=max(errors),two_way_variance=two,product_weight_exact_linearized_variance=exact,product_weight_exact_linearized_se=np.sqrt(exact))
 # Simultaneous refits of the fixed smoother under four predetermined resampling schemes, both targets.
 for method in ['game','team','intersection','crossed']:
  ff=[];ee=[]
  for start in range(0,B,20):
   m=min(20,B-start)
   if method=='game':w=rng.multinomial(g.G,np.repeat(1/g.G,g.G),m)[:,g.gamecodes]
   elif method=='team':w=rng.multinomial(g.T,np.repeat(1/g.T,g.T),m)[:,g.teamcodes]
   elif method=='intersection':w=rng.multinomial(g.N.shape[0],np.repeat(1/g.N.shape[0],g.N.shape[0]),m)
   else:w=rng.multinomial(g.G,np.repeat(1/g.G,g.G),m)[:,g.gamecodes]*rng.poisson(1,(m,g.T))[:,g.teamcodes]
   n=(g.N.T@w.T).T.reshape(m,g.groups,g.ns,9,37);y=(g.Y.T@w.T).T.reshape(n.shape);p=smooth(y)/np.maximum(smooth(n),1e-20)
   for estimated,collector in [(False,ff),(True,ee)]:
    wt=n.sum(1)*g.mask if estimated else target[None];wt=wt/wt.sum((-3,-2,-1),keepdims=True);rr=(p*wt[:,None]).sum((2,3,4));collector.extend(np.log(rr[:,3]/rr[:,2])-np.log(rr[:,1]/rr[:,0]))
  for label,values in [('fixed_target',ff),('estimated_target',ee)]:
   d=np.array(values);draws[label+'_'+method]=d;v=float(np.var(d,ddof=1));point=rows[0]['log_estimate'];rows.append(dict(target=label,method=method+'_bootstrap',estimate=np.exp(point),log_estimate=point,se_log=np.sqrt(v),low=np.exp(point-t.ppf(.975,29)*np.sqrt(v)),high=np.exp(point+t.ppf(.975,29)*np.sqrt(v)),working_p=2*t.sf(abs(point/np.sqrt(v)),29),post_audit=True));diagnostics[label][method+'_bootstrap_se']=np.sqrt(v)
  print(method,'bootstrap completed',flush=True)
 for label in ['fixed_target','estimated_target']:
  vv={x:np.var(draws[label+'_'+x],ddof=1) for x in ['game','team','intersection']};v=vv['game']+vv['team']-vv['intersection'];assert v>0;point=rows[0]['log_estimate'];se=np.sqrt(v);rows.append(dict(target=label,method='two_way_bootstrap_combination',estimate=np.exp(point),log_estimate=point,se_log=se,low=np.exp(point-t.ppf(.975,29)*se),high=np.exp(point+t.ppf(.975,29)*se),working_p=2*t.sf(abs(point/se),29),post_audit=True))
 save('smoothing_variance_comparison',rows);save('smoothing_variance_components',components);np.savez_compressed(V/'correction_smoothing_draws.npz',**draws)
 # Four fixed data-generating scenarios; same game/team incidence, balanced cell-weight mean.
 P=g.N.shape[0];gc=g.gamecodes;tc=g.teamcodes;ng=np.bincount(gc);nt=np.bincount(tc);S=6000;sim=[]
 for label,va,vb in [('independent_cells',0.,0.),('game_effect',1.,0.),('team_effect',0.,1.),('both_effects',1.,1.)]:
  truth=(va*(ng@ng)+vb*(nt@nt)+P)/P**2;stats=[];variances=[]
  for start in range(0,S,100):
   m=min(100,S-start);x=rng.normal(size=(m,P))+np.sqrt(va)*rng.normal(size=(m,g.G))[:,gc]+np.sqrt(vb)*rng.normal(size=(m,g.T))[:,tc];mean=x.mean(1);u=(x-mean[:,None])/P;sg=np.zeros((m,g.G));st=np.zeros((m,g.T))
   for j in range(m):sg[j]=np.bincount(gc,weights=u[j],minlength=g.G);st[j]=np.bincount(tc,weights=u[j],minlength=g.T)
   vg=(sg*sg).sum(1)*g.G/(g.G-1);vt=(st*st).sum(1)*g.T/(g.T-1);vp=(u*u).sum(1)*P/(P-1);two=vg+vt-vp;cross=(sg*sg).sum(1)+(1-1/g.G)*(st*st).sum(1)+(u*u).sum(1);stats.extend(mean);variances.extend(np.column_stack([vg,vt,vp,two,cross]))
  z=np.array(variances)
  for j,method in enumerate(['game','team','intersection','two_way','crossed_product']):sim.append(dict(scenario=label,method=method,replicates=S,true_variance=truth,monte_carlo_statistic_variance=np.var(stats,ddof=1),mean_estimated_variance=z[:,j].mean(),ratio_to_truth=z[:,j].mean()/truth,negative_variance_fraction=(z[:,j]<0).mean(),coverage_normal=(abs(np.asarray(stats))<=1.95996398454*np.sqrt(np.maximum(z[:,j],0))).mean()))
 save('smoothing_variance_simulation',sim);dump('smoothing_variance_diagnostics',dict(B_each=B,seed=22012081,targets=diagnostics,games=g.G,teams=g.T,intersections=g.N.shape[0],fixed_mask=True,bandwidth_unchanged=True,simulation_S=S));print(pd.DataFrame(rows).to_string(index=False),flush=True)
if __name__=='__main__':main()
