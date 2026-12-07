"""Fixed specifications, analytic fit-aware influence functions; no model search."""
from common import *
from scipy import sparse
from scipy.special import expit
from scipy.sparse.linalg import spsolve
from scipy.stats import t
from sklearn.preprocessing import StandardScaler,OneHotEncoder

def design(s):
 global NUMERIC_COLUMNS
 a,names,_,_=M.design(s,'challenge',True,False);a=a[:,1:];names=names[1:]
 a=StandardScaler().fit_transform(a);NUMERIC_COLUMNS=a.shape[1]
 cat=s[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str)
 enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cat)
 x=sparse.hstack([sparse.csr_matrix(a),enc.transform(cat),np.ones((len(s),1))],format='csr')
 return x,names+list(enc.get_feature_names_out(cat.columns))+['intercept']

def hessian(x,curv,pen):
 # Algebraically identical block product, avoiding dense-column sparse matmat loops.
 a=x[:,:NUMERIC_COLUMNS].toarray();b=x[:,NUMERIC_COLUMNS:];wa=a*curv[:,None]
 aa=sparse.csr_matrix(a.T@wa);ba=sparse.csr_matrix(b.T@wa);bb=b.T@b.multiply(curv[:,None])
 return (sparse.bmat([[aa,ba.T],[ba,bb]],format='csc')+sparse.diags(pen)).tocsc()

def fit(x,y,mask):
 xx=x[mask];yy=y[mask];pen=np.ones(x.shape[1]);pen[-1]=0;b=np.zeros(x.shape[1]);b[-1]=np.log(yy.mean()/(1-yy.mean()))
 def obj(bb):
  eta=xx@bb;return np.logaddexp(0,np.where(yy==1,-eta,eta)).sum()+.5*(pen*bb)@bb
 for it in range(70):
  eta=xx@b;p=expit(eta);res=np.where(yy==1,-expit(-eta),p);g=np.asarray(xx.T@res).ravel()+pen*b
  h=hessian(xx,p*expit(-eta),pen)
  if abs(g).max()<1e-6:break
  d=spsolve(h,g);step=1.;old=obj(b)
  while obj(b-step*d)>old-1e-4*step*(g@d):
   step/=2
   if step<1e-12:
    if abs(g).max()<1e-4:break
    raise RuntimeError('line search')
  b-=step*d
 else:raise RuntimeError('nonconvergence')
 return expit(x@b),h,dict(iterations=it,max_gradient=float(abs(g).max()),events=int(yy.sum()),n=int(mask.sum()))

def cluster_ci(s,score):
 cov=C.covariance(score,s,1);se=np.sqrt(np.maximum.reduce([np.diag(c) for c in cov.values()]));return se,t.ppf(.975,29)*se

def main():
 q=pd.read_pickle(ROOT/'abs_inventory_paper/logs/analysis_rows.pkl.gz');auth(q)
 results=[];balances=[];ess=[];bridges=[];decomp=[];diags=[]
 for role in ['Batter','Defense']:
  print('Weighting',role,flush=True);s=q[q.role.eq(role)].reset_index(drop=True);n=len(s);x,names=design(s);z=s.own_inventory.eq(1).to_numpy();ys=s[['attempt','won_request']].to_numpy(float)
  mod=json.loads((ROOT/f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text());assert names==mod['feature_names'];e=expit(x@np.array(mod['beta']));ee=np.where(z,e,1-e)
  # Recover original weights exactly.
  old=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz');assert old[KEY].equals(s[KEY]);w=np.where(z,1-e,e);assert np.max(abs(w-old.weight))<1e-12
  pen=np.ones(x.shape[1]);pen[-1]=0;hp=hessian(x,e*(1-e),pen)
  def ps_part(g):return (z-e)*(x@spsolve(hp,g))
  vstd=[];istd=[];vdr=[];idr=[]
  for bank,mask in [(1,z),(2,~z)]:
   for j in range(2):
    y=ys[:,j]
    cache=OUT/f'logs/outcome_{role}_{bank}_{j}.npz'
    if cache.exists():
     cc=np.load(cache);m=cc['m'];d=json.loads(str(cc['diagnostics']));cur=m[mask]*(1-m[mask]);h=hessian(x[mask],cur,pen)
    else:
     m,h,d=fit(x,y,mask);np.savez_compressed(cache,m=m,diagnostics=json.dumps(d))
    print(role,bank,j,d,flush=True)
    diags.append(dict(role=role,bank=bank,outcome=['request','correction'][j],**d))
    cur=m*(1-m);grad=np.asarray(x.T@cur).ravel()/n
    direct=(m-m.mean())/n;fitpart=mask*(y-m)*(x@spsolve(h,grad));ii=direct+fitpart;ii-=ii.mean();vstd.append(m.mean());istd.append(ii)
    # AIPW full empirical target, no propensity clipping. Includes nuisance derivative terms.
    score=m+mask/ee*(y-m);b=score.mean();gout=np.asarray(x.T@((1-mask/ee)*cur)).ravel()/n
    gps=np.asarray(x.T@(-mask.astype(float)*(y-m)/ee**2*(e*(1-e))*(1 if bank==1 else -1))).ravel()/n
    ii=(score-b)/n+mask*(y-m)*(x@spsolve(h,gout))+ps_part(gps);ii-=ii.mean();vdr.append(b);idr.append(ii)
  models={
   'full_standardization':(s,np.array(vstd),np.column_stack(istd),None),
   'doubly_robust_full':(s,np.array(vdr),np.column_stack(idr),1/ee),
  }
  vo=np.array([np.average(s.loc[mask,y],weights=w[mask]) for mask in [z,~z] for y in ['attempt','won_request']]);io=old[[f'influence_{j}' for j in range(4)]].to_numpy();models['overlap_full']=(s,vo,io,w)
  ms,vm,im,wm,meta=P.matched(s);models['strict_cells']=(ms,vm,im,wm)
  retain=pd.MultiIndex.from_frame(s[KEY]).isin(pd.MultiIndex.from_frame(ms[KEY]))
  # Same full fitted e, restricted and normalized; analytic derivatives include full fit.
  vr=[];ir=[]
  for mask in [z,~z]:
   ww=w*mask*retain;den=ww.sum()
   for y in ys.T:
    b=ww@y/den;g=np.asarray(x.T@(retain*mask*e*(1-e)*( -1 if mask is z else 1)*(y-b))).ravel()/den
    ii=ww*(y-b)/den+ps_part(g);ii-=ii.mean();vr.append(b);ir.append(ii)
  models['fixed_fit_selected']=(s,np.array(vr),np.column_stack(ir),w*retain)
  # Frozen prior selected refit, key aligned onto complete rows for paired comparisons.
  ref=pd.read_pickle(ROOT/f'abs_poster_final/logs/bridge_influence_matched_refit_overlap_{role}.pkl.gz')
  bp=pd.read_csv(ROOT/'abs_poster_final/tables/bridge_base_probabilities.csv');br=bp[bp.role.eq(role)&bp.method.eq('matched_refit_overlap')].iloc[0];vf=br[['r1','c1','r2','c2']].to_numpy(float)
  aligned=s[KEY].merge(ref[KEY+[f'influence_{j}' for j in range(4)]],on=KEY,how='left',validate='one_to_one').fillna(0);iff=aligned[[f'influence_{j}' for j in range(4)]].to_numpy();models['selected_refit_overlap']=(s,vf,iff,None)
  for label,(ss,v,inf,ww) in models.items():
   table,_=P.summarize(ss,v,inf,label);
   if label in ['fixed_fit_selected','selected_refit_overlap']:
    table['n']=int(retain.sum());table['requests']=int(s.loc[retain,'attempt'].sum());table['overturns']=int(s.loc[retain,'won_request'].sum())
   results.append(table.drop(columns=['p_value']))
   save(f'base_{role}_{label}.csv',pd.DataFrame([dict(zip(['r1','c1','r2','c2'],v))]))
   # The same four standardized joint probabilities support the exact symmetric decomposition.
   val=P.functions(v);sc=inf@P.jacobian(v).T;se,half=cluster_ci(ss,sc)
   for idx in [6,7,8,12,13]:decomp.append(dict(role=role,method=label,quantity=P.NAMES[idx],estimate=val[idx],se=se[idx],ci_low=val[idx]-half[idx],ci_high=val[idx]+half[idx]))
   assert abs(val[12]+val[13]-val[8])<1e-10
   cv=C.covariance(sc[:,[12,13,8]],ss,1)
   for cname,mat in cv.items():
    assert abs(mat[2,2]-(mat[0,0]+mat[1,1]+2*mat[0,1]))<1e-8
   save(f'component_covariance_{role}_{label}.csv',pd.DataFrame([dict(cluster=cname,frequency_variance=mat[0,0],accuracy_variance=mat[1,1],covariance=mat[0,1],total_variance=mat[2,2]) for cname,mat in cv.items()]))
   if label in ['overlap_full','strict_cells','doubly_robust_full']:
    xx=x if len(ss)==n else x[retain]; zz=ss.own_inventory.eq(1).to_numpy();means=[];vars=[];wmn=[]
    for mask in [zz,~zz]:
     mu=np.asarray(xx[mask].mean(axis=0)).ravel();means.append(mu);vars.append(np.asarray(xx[mask].power(2).mean(axis=0)).ravel()-mu**2)
     a=ww*mask;wmn.append(np.asarray(xx.T@a).ravel()/a.sum());ess.append(dict(role=role,method=label,bank=1 if mask is zz else 2,n=int(mask.sum()),ess=float(a.sum()**2/(a@a)),max_weight=float(a.max()),note='inverse residual-weight diagnostic only' if label=='doubly_robust_full' else 'outcome weights'))
    sd=np.sqrt(np.maximum((vars[0]+vars[1])/2,0));ok=sd>1e-8
    balances.append(pd.DataFrame(dict(role=role,method=label,feature=np.array(names)[ok],smd_before=((means[0]-means[1])[ok]/sd[ok]),smd_after=((wmn[0]-wmn[1])[ok]/sd[ok]))))
  # Paired telescoping path; no percent attributed to selection by comparing separate CIs.
  def embed(ss,inf):
   if len(ss)==n:return inf
   f=s[KEY].merge(pd.concat([ss[KEY],pd.DataFrame(inf,columns=list('abcd'))],axis=1),on=KEY,how='left').fillna(0);return f[list('abcd')].to_numpy()
  path=['overlap_full','fixed_fit_selected','selected_refit_overlap','strict_cells']
  for before,after in zip(path,path[1:]):
   a,va,ia,_=models[before];b,vb,ib,_=models[after];sc=(embed(b,ib)[:,1]-embed(b,ib)[:,3]-embed(a,ia)[:,1]+embed(a,ia)[:,3])*1000;v=((vb[1]-vb[3])-(va[1]-va[3]))*1000;se,half=cluster_ci(s,sc[:,None]);bridges.append(dict(role=role,before=before,after=after,change=v,se=se[0],ci_low=v-half[0],ci_high=v+half[0]))
  dump(f'logs/propensity_{role}.json',dict(min_e=float(e.min()),max_e=float(e.max()),fraction_outside_05_95=float(((e<.05)|(e>.95)).mean()),max_inverse_weight=float((1/ee).max())))
 save('weighting_estimates.csv',pd.concat(results,ignore_index=True));save('balance.csv',pd.concat(balances,ignore_index=True));save('effective_sample_sizes.csv',pd.DataFrame(ess));save('selection_bridge_changes.csv',pd.DataFrame(bridges));save('frequency_accuracy.csv',pd.DataFrame(decomp));save('outcome_fit_diagnostics.csv',pd.DataFrame(diags))
 print('Weighting complete',flush=True)
if __name__=='__main__':main()
