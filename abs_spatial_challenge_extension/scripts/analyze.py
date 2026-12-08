"""Bounded spatial/distance follow-up. Execute roles independently if desired."""
from common import *
from model import Fit
from scipy.stats import chi2
import argparse,gc

def targets(q):
 masks=[];meta=[];raw=[];contrast=[]
 def add(kind,key,mask,**extra):
  mask=np.asarray(mask,bool);rs,rd,_=raw_pair(q,mask)
  by={r['bank']:r for r in rs};supported=all(by[b]['n']>=20 and by[b]['games']>=5 for b in [1,2])
  m=dict(kind=kind,key=key,pooled_n=int(mask.sum()),n_one=by[1]['n'],n_two=by[2]['n'],games_one=by[1]['games'],games_two=by[2]['games'],supported=supported,**extra)
  if mask.any():
   sub=q.loc[mask];m.update(mean_M=float(sub.M.mean()),propensity_extreme_fraction=float((sub.full_propensity.lt(.05)|sub.full_propensity.gt(.95)).mean()),retained_n=int(sub.retained.sum()),requests=int(sub.attempt.sum()),official_overturns=int(sub.won_request.sum()))
  meta.append(m)
  for r in rs:raw.append(dict(role=q.role.iloc[0],kind=kind,key=key,supported=supported,**extra,**r))
  contrast.append(dict(role=q.role.iloc[0],kind=kind,key=key,supported=supported,**extra,**rd))
  if supported and mask.any():masks.append((key,mask))
 for ix in range(len(XE)-1):
  for iz in range(len(ZE)-1):add('spatial',f's_{ix}_{iz}',q.spatial_cell.eq(ix*(len(ZE)-1)+iz),xb=ix,zb=iz)
 for i,r in enumerate(REGIONS):add('region',f'region_{i}',q.region.eq(r),label=r)
 for e in EDGES:add('edge','edge_'+e,q.edge.eq(e),label=e)
 for c in np.arange(-3,3.0001,.25):add('curve',f'curve_{c:.2f}',q.M.between(c-.5,c+.5),center=float(c))
 add('overall','overall',np.ones(len(q),bool),label='All eligible opportunities')
 add('target','strict',q.retained.to_numpy(),label='Old strict support target')
 add('target','border_no_buffer',q.M.between(-1,1)&q.M.abs().gt(.25),label='Borderline excluding ±0.25in')
 add('tail','tail_gt3',q.M.gt(3),label='Reconstructed margin >3in')
 indptr=[0];indices=[];values=[];keys=[]
 for key,m in masks:
  ii=np.flatnonzero(m);indices.extend(ii);values.extend(np.full(len(ii),1/len(ii)));indptr.append(len(indices));keys.append(key)
 w=sparse.csc_matrix((np.array(values),np.array(indices),np.array(indptr)),shape=(len(q),len(keys)))
 return pd.DataFrame(meta),pd.DataFrame(raw),pd.DataFrame(contrast),w,keys

def archive_model(fit,role):
 np.savez_compressed(R/f'model_{fit.spec}_{role}.npz',beta=fit.beta,names=np.array(fit.names),means=fit.design.means,scales=fit.design.scales)
 pd.DataFrame(dict(term=fit.names,coefficient=fit.beta)).to_csv(R/f'coefficients_{fit.spec}_{role}.csv',index=False)

def summaries(fit,w,keys,meta):
 values,sums,g,direct=fit.standardize(w);k=len(keys);idx={name:i for i,name in enumerate(keys)};ci=inference(values,sums,bounded=True)
 meanrows=[];diffrows=[]
 lookup=meta.set_index('key').to_dict('index')
 for state in [0,1]:
  for j,key in enumerate(keys):meanrows.append(dict(role=fit.q.role.iloc[0],spec=fit.spec,key=key,bank=1 if state else 2,**lookup[key],**ci[state*k+j]))
 diffs={name:v[:,k:]-v[:,:k] for name,v in sums.items()};dv=values[k:]-values[:k];di=inference(dv,diffs)
 for j,key in enumerate(keys):diffrows.append(dict(role=fit.q.role.iloc[0],spec=fit.spec,key=key,**lookup[key],**di[j]))
 focal=[];focal_sums={name:[] for name in sums}
 tests=[('clear_minus_borderline',{'region_3':1,'region_2':-1}),('strict_minus_full',{'strict':1,'overall':-1}),('clear_minus_borderline_without_buffer',{'region_3':1,'border_no_buffer':-1})]
 for label,terms in tests:
  if not set(terms)<=set(idx):continue
  vec=np.zeros(k)
  for key,sign in terms.items():vec[idx[key]]=sign
  ss={name:v@vec[:,None] for name,v in diffs.items()};result=inference([dv@vec],ss)[0]
  focal.append(dict(role=fit.q.role.iloc[0],spec=fit.spec,contrast=label,**result))
  for name in ss:focal_sums[name].append(ss[name][:,0])
 # A location-only log-odds component: context-interaction terms excluded.
 # This is zero in the comparator by construction; unlike risk differences,
 # it cannot arise solely from the inverse-logit link under a constant shift.
 if fit.spec!='additive' and {'region_2','region_3'}<=set(idx):
  vector=np.asarray((w[:,idx['region_3']]-w[:,idx['region_2']]).toarray()).ravel()
  state_beta=fit.beta[fit.nfixed:];locpos=np.array([i-fit.nfixed for i in fit.locations]);eta_loc=np.asarray(fit.effect[:,locpos]@state_beta[locpos]).ravel()
  grad=np.zeros((len(fit.beta),1));grad[fit.locations,0]=np.asarray(fit.effect[:,locpos].T@vector).ravel()
  direct=sparse.csc_matrix((vector*eta_loc)[:,None])
  # Each regional empirical target is centered within its own group.
  for key,sign in [('region_3',1),('region_2',-1)]:
   ww=w[:,idx[key]];mu=(ww.T@eta_loc).item();direct-=sign*ww*mu
  est=float(vector@eta_loc);ss=fit.influence(grad,direct)
  focal.append(dict(role=fit.q.role.iloc[0],spec=fit.spec,contrast='location_logodds_clear_minus_borderline',**inference([est],ss)[0]))
  csum=fit.coefficient_influence(fit.locations);v=component_cov(csum['game']);b=fit.beta[fit.locations];rank=int(np.linalg.matrix_rank(v,tol=1e-10));wald=float(b@np.linalg.pinv(v,rcond=1e-10)@b)
  joint=dict(role=fit.q.role.iloc[0],spec=fit.spec,working_wald=wald,df=rank,p_value=float(chi2.sf(wald,rank)),scope='Game-clustered working Wald diagnostic of the predeclared availability-by-location coefficient block; penalty/preprocessing fixed; no project-selection rule.')
 else:joint={}
 if fit.spec=='primary':
  pack={'keys':np.array(keys),'values':values}
  for name,v in sums.items():pack['sum_'+name]=v;pack['ids_'+name]=np.array(fit.group[name][1])
  np.savez_compressed(R/f'primary_cluster_scores_{fit.q.role.iloc[0]}.npz',**pack)
  # Finite-difference check of the complete standardization gradient.
  rng=np.random.default_rng(220);direction=rng.normal(size=len(fit.beta));direction/=np.linalg.norm(direction);eps=1e-5
  j=idx['region_2'];pp=[]
  for sign in [-1,1]:
   bb=fit.beta+sign*eps*direction;eta=fit.fixed@bb[:fit.nfixed]+fit.effect@bb[fit.nfixed:];from scipy.special import expit
   pp.append((w[:,j].T@expit(eta)).item())
  err=abs((pp[1]-pp[0])/(2*eps)-direction@g[:,k+j]);assert err<1e-7,err
  dump('gradient_check_'+fit.q.role.iloc[0],dict(passed=True,error=err))
 return pd.DataFrame(meanrows),pd.DataFrame(diffrows),pd.DataFrame(focal),joint

def raw_accounting(q):
 z=q.last.to_numpy(bool);y=q.attempt.to_numpy();n=len(q);parts=[];influence=[]
 for r in REGIONS:
  which=q.region.eq(r).to_numpy();p=[];rate=[];ip=[];ir=[]
  for state in [0,1]:
   s=z==state;ns=s.sum();both=s&which;nb=both.sum();assert nb>0
   pk=nb/ns;rk=y[both].mean();p.append(pk);rate.append(rk)
   ip.append(s*(which-pk)/ns);ir.append(both*(y-rk)/nb)
  between=(p[1]-p[0])*(rate[1]+rate[0])/2;within=(p[1]+p[0])*(rate[1]-rate[0])/2
  ib=(ip[1]-ip[0])*(rate[1]+rate[0])/2+(p[1]-p[0])*(ir[1]+ir[0])/2
  iw=(ip[1]+ip[0])*(rate[1]-rate[0])/2+(p[1]+p[0])*(ir[1]-ir[0])/2
  parts.extend([dict(region=r,component='location_composition',estimate=between),dict(region=r,component='within_region_request_rate',estimate=within)])
  influence.extend([ib,iw])
 arr=np.column_stack(influence);total=arr.sum(axis=1);delta=y[z].mean()-y[~z].mean();direct=z*(y-y[z].mean())/z.sum()-(~z)*(y-y[~z].mean())/(~z).sum()
 assert abs(sum(p['estimate'] for p in parts)-delta)<1e-12 and np.max(abs(total-direct))<1e-12
 arr=np.column_stack([arr,arr[:,::2].sum(axis=1),arr[:,1::2].sum(axis=1),total]);values=[p['estimate'] for p in parts]+[sum(p['estimate'] for p in parts if p['component']=='location_composition'),sum(p['estimate'] for p in parts if p['component']=='within_region_request_rate'),delta]
 sums={name:np.asarray(g.T@arr) for name,(g,_) in grouping(q).items()};ci=inference(values,sums)
 rows=parts+[dict(region='All',component=c) for c in ['location_composition','within_region_request_rate','total_raw_difference']]
 return pd.DataFrame([dict(role=q.role.iloc[0],**(r|v)) for r,v in zip(rows,ci)])

def retention(q):
 rows=[]
 for r in ['All']+REGIONS:
  for bank in [1,2]:
   s=q[q.own_inventory.eq(bank)&(q.region.eq(r) if r!='All' else True)];keep=s[s.retained]
   rows.append(dict(role=q.role.iloc[0],region=r,bank=bank,n=len(s),requests=int(s.attempt.sum()),official_overturns=int(s.won_request.sum()),retained_n=len(keep),retained_requests=int(keep.attempt.sum()),retained_overturns=int(keep.won_request.sum()),request_probability=s.attempt.mean(),retained_request_probability=keep.attempt.mean() if len(keep) else np.nan))
 return pd.DataFrame(rows)

def cross_validation(q):
 rows=[];cal=[];preds=[]
 folds=(q.game_pk.astype('int64')%3).to_numpy()
 for fold in range(3):
  train=q.loc[folds!=fold].reset_index(drop=True);test=q.loc[folds==fold].copy()
  for spec in ['additive','primary']:
   fit=Fit(train,spec,factor=False);p=fit.predict(test);y=test.attempt.to_numpy();p=np.clip(p,1e-10,1-1e-10)
   part=test[KEY+['last','region','M']].copy();part['spec']=spec;part['fold']=fold;part['probability']=p;part['observed']=y;preds.append(part)
   rows.append(dict(role=q.role.iloc[0],fold=fold,spec=spec,n=len(test),logloss=float(np.mean(-y*np.log(p)-(1-y)*np.log1p(-p))),brier=float(np.mean((y-p)**2)),training_gradient=fit.diag['gradient_max']))
   del fit;gc.collect()
 pred=pd.concat(preds,ignore_index=True)
 for (spec,bank,r),s in pred.groupby(['spec','last','region']):cal.append(dict(role=q.role.iloc[0],spec=spec,bank=1 if bank else 2,region=r,n=len(s),games=s.game_pk.nunique(),requests=int(s.observed.sum()),observed_rate=s.observed.mean(),mean_prediction=s.probability.mean(),calibration_error=s.probability.mean()-s.observed.mean()))
 save('cv_'+q.role.iloc[0],pd.DataFrame(rows));save('cv_calibration_'+q.role.iloc[0],pd.DataFrame(cal));pred.to_pickle(R/f'cv_predictions_{q.role.iloc[0]}.pkl.gz',compression={'method':'gzip','compresslevel':5,'mtime':0})

def main(role,cv=True):
 q=load(role);meta,raw,rd,w,keys=targets(q)
 save('target_support_'+role,meta);save('raw_rates_'+role,raw);save('raw_differences_'+role,rd);save('raw_location_accounting_'+role,raw_accounting(q));save('retention_by_region_'+role,retention(q))
 allmean=[];alldiff=[];allfocal=[];joint=[];diag=[]
 for spec in ['primary','additive','spatial','game']:
  fit=Fit(q,spec,restore=True);archive_model(fit,role);means,diffs,focals,j=summaries(fit,w,keys,meta)
  allmean.append(means);alldiff.append(diffs);allfocal.append(focals);diag.append(fit.diag)
  if j:joint.append(j)
  save('adjusted_rates_'+role,pd.concat(allmean,ignore_index=True));save('adjusted_differences_'+role,pd.concat(alldiff,ignore_index=True));save('focal_contrasts_'+role,pd.concat(allfocal,ignore_index=True));save('interaction_diagnostics_'+role,pd.DataFrame(joint));save('model_diagnostics_'+role,pd.DataFrame(diag))
  del fit;gc.collect()
 if cv:cross_validation(q)
 print('Completed role',role,flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--role',required=True,choices=ROLES);a.add_argument('--skip-cv',action='store_true');arg=a.parse_args();main(arg.role,not arg.skip_cv)
