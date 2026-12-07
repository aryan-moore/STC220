from common import *
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from scipy.special import expit
from scipy.sparse.linalg import splu

def recover(s,role):
 a,names,_,_=M.design(s,'challenge',True,False);a=a[:,1:];names=names[1:]
 a=StandardScaler().fit_transform(a);k=a.shape[1]
 cats=s[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str)
 enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cats)
 b=sparse.hstack([enc.transform(cats),np.ones((len(s),1))],format='csr')
 x=sparse.hstack([sparse.csr_matrix(a),b],format='csr');names+=list(enc.get_feature_names_out(cats.columns))+['intercept']
 mod=json.loads((ROOT/f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text())
 assert names==mod['feature_names'];eta=x@np.array(mod['beta']);e=expit(eta);comp=expit(-eta);z=s.own_inventory.eq(1).to_numpy()
 w=np.where(z,comp,e);old=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz')
 assert s[KEY].equals(old[KEY]);assert np.max(abs(w-old.weight))<1e-12
 cur=e*comp;wa=a*cur[:,None];aa=sparse.csr_matrix(a.T@wa);ba=sparse.csr_matrix(b.T@wa);bb=b.T@b.multiply(cur[:,None])
 pen=np.ones(x.shape[1]);pen[-1]=0
 h=(sparse.bmat([[aa,ba.T],[ba,bb]],format='csc')+sparse.diags(pen)).tocsc()
 return x,names,z,w,e,comp,h,old

def influence_audit(s,w,keep,score_full,score_restricted,role):
 z=s.own_inventory.eq(1).to_numpy();y=s.won_request.to_numpy(float)
 nums=np.column_stack([w*z*y,w*(~z)*y,w*z*y*keep,w*(~z)*y*keep])
 dens=np.column_stack([w*z,w*(~z),w*z*keep,w*(~z)*keep]);N=nums.sum(axis=0);D=dens.sum(axis=0)
 full=1000*(N[0]/D[0]-N[1]/D[1]);rest=1000*(N[2]/D[2]-N[3]/D[3]);delta=rest-full
 point_full=1000*(nums[:,0]/D[0]-nums[:,1]/D[1]);point_rest=1000*(nums[:,2]/D[2]-nums[:,3]/D[3])
 records=[];summ=[]
 for col in ['game_pk','pitcher','catcher','team']:
  codes,levels=pd.factorize(s[col].fillna('Missing').astype(str),sort=True);g=len(levels)
  agg=sparse.csr_matrix((np.ones(len(s)),(codes,np.arange(len(s)))),shape=(g,len(s)))
  ng=np.asarray(agg@np.ones(len(s))).ravel();ni=agg@nums;di=agg@dens
  cf=np.asarray(agg@point_full).ravel();cr=np.asarray(agg@point_rest).ravel()
  iff=np.asarray(agg@score_full).ravel();irr=np.asarray(agg@score_restricted).ravel()
  lof=1000*((N[0]-ni[:,0])/(D[0]-di[:,0])-(N[1]-ni[:,1])/(D[1]-di[:,1]))
  lor=1000*((N[2]-ni[:,2])/(D[2]-di[:,2])-(N[3]-ni[:,3])/(D[3]-di[:,3]))
  dat=pd.DataFrame(dict(role=role,unit=col,cluster=levels,n=ng.astype(int),corrections=agg@y,retained_corrections=agg@(y*keep),
                        full_contribution=cf,restricted_contribution=cr,change_contribution=cr-cf,
                        full_influence=iff,restricted_influence=irr,change_influence=irr-iff,
                        deleted_full_fixed_weights=lof,deleted_restricted_fixed_weights=lor,deleted_change_fixed_weights=lor-lof,
                        deleted_full_first_order=full-iff/(1-ng/len(s)),
                        deleted_restricted_first_order=rest-irr/(1-ng/len(s)),
                        deleted_change_first_order=delta-(irr-iff)/(1-ng/len(s))))
  assert abs(cf.sum()-full)<1e-10 and abs((cr-cf).sum()-delta)<1e-10
  for kind in ['full','change']:
   vals=dat[kind+'_contribution'].to_numpy();ifs=dat[kind+'_influence'].to_numpy()
   for top in [1,5,10]:
    summ.append(dict(role=role,unit=col,quantity=kind,top=min(top,g),clusters=g,
                     absolute_contribution_share=np.sort(abs(vals))[-top:].sum()/abs(vals).sum(),
                     squared_influence_share=np.sort(ifs**2)[-top:].sum()/(ifs@ifs),
                     absolute_influence_share=np.sort(abs(ifs))[-top:].sum()/abs(ifs).sum(),
                     deletion_min=dat['deleted_'+kind+'_fixed_weights'].min(),deletion_max=dat['deleted_'+kind+'_fixed_weights'].max(),
                     deletion_sign_reversals=int((dat['deleted_'+kind+'_fixed_weights']*(full if kind=='full' else delta)<0).sum()),
                     largest_absolute_contribution=abs(vals).max(),largest_absolute_influence=abs(ifs).max()))
  records.append(dat)
 return pd.concat(records,ignore_index=True),pd.DataFrame(summ)

def raw_explanation(s,w,role):
 parts={'inning':s.inning.astype(str),'count_stand':s.count_stand.astype(str),
        'margin_bin':pd.cut(s.margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf]).astype(str),
        'geometry_side':np.where(s.margin>0,'Overturn-favoring proxy','Original-call-favoring proxy'),
        'score_band':np.select([s.score.lt(-2),s.score.gt(2)],['Below -2','Above +2'],default='-2 to +2'),
        'pitch_type':s.pitch_type.fillna('Missing').astype(str),'team':s.team.astype(str),
        'other_inventory':s.other_inventory.astype(str),'outs':s.outs_when_up.astype(str),'bases':s.bases.astype(str)}
 distributions=[];decomposition=[]
 for outcome,column,scale,conditional in [('request','attempt',1000,False),('yield','won_request',1000,False),('success','won_request',100,True)]:
  good=s.attempt.eq(1).to_numpy() if conditional else np.ones(len(s),bool)
  for partition,levels in parts.items():
   cparts=[];withinparts=[];raw=[];adjusted=[]
   for bank in [1,2]:
    sel=good&s.own_inventory.eq(bank).to_numpy();yy=s[column].to_numpy(float);n=sel.sum();den=w[sel].sum()
    a=pd.DataFrame(dict(level=np.asarray(levels)[sel],y=yy[sel],w=w[sel],wy=yy[sel]*w[sel]))
    g=a.groupby('level',observed=True).agg(n=('y','size'),events=('y','sum'),weight=('w','sum'),weighted_events=('wy','sum'))
    pr=g.n/n;pw=g.weight/den;mr=g.events/g.n;mw=g.weighted_events/g.weight
    comp=(pw-pr)*(mr+mw)/2;within=(mw-mr)*(pr+pw)/2
    r=yy[sel].mean();v=np.average(yy[sel],weights=w[sel]);assert abs(comp.sum()+within.sum()-(v-r))<1e-12
    cparts.append(float(comp.sum())*scale);withinparts.append(float(within.sum())*scale);raw.append(r*scale);adjusted.append(v*scale)
    g=g.assign(role=role,outcome=outcome,partition=partition,bank=bank,raw_share=pr,weighted_share=pw,
               raw_group_mean=mr*scale,weighted_group_mean=mw*scale,composition_term=comp*scale,within_term=within*scale).reset_index()
    distributions.append(g)
   delta=(adjusted[0]-adjusted[1])-(raw[0]-raw[1])
   decomposition.append(dict(role=role,outcome=outcome,partition=partition,raw_contrast=raw[0]-raw[1],weighted_contrast=adjusted[0]-adjusted[1],
                             change=delta,composition=cparts[0]-cparts[1],within=withinparts[0]-withinparts[1],
                             identity_error=(cparts[0]-cparts[1])+(withinparts[0]-withinparts[1])-delta))
 return pd.concat(distributions,ignore_index=True),pd.DataFrame(decomposition)

def main():
 verify_inputs();allrows=[];allbalance=[];alless=[];allinf=[];allcon=[];alldist=[];alldecomp=[];repro=[]
 for role in ['Batter','Defense']:
  print('Recover original fit',role,flush=True)
  s=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz').reset_index(drop=True);auth(s)
  x,names,z,w,e,comp,h,old=recover(s,role)
  masks=[];ngroups=[]
  for rule in RULES:
   mask,nc=support(s,rule);masks.append(mask);ngroups.append(nc)
  assert np.array_equal(masks[0],s.retained.to_numpy())
  y=s.won_request.to_numpy(float);cur=e*comp;vals=[];direct=[];grads=[];basev=[]
  for mask in masks:
   d=np.zeros(len(s));g=np.zeros(x.shape[1]);means=[]
   for bank,bsel,sign in [(1,z,1),(2,~z,-1)]:
    ww=w*bsel*mask;den=ww.sum();mu=ww@y/den;means.append(mu)
    d+=sign*ww*(y-mu)/den
    dw=bsel*mask*cur*(-1 if bank==1 else 1)
    g+=sign*np.asarray(x.T@(dw*(y-mu))).ravel()/den
   vals.append(1000*(means[0]-means[1]));direct.append(d);grads.append(g);basev.append(means)
  G=np.column_stack(grads);print('Solve original Hessian',role,x.shape,flush=True);lu=splu(h);u=lu.solve(G)
  fit=np.where(z,comp,-e)[:,None]*(x@u);fit-=fit.mean(axis=0)
  inf=1000*(np.column_stack(direct)+fit);solve_error=float(abs(h@u-G).max());assert solve_error<1e-8
  full_mu=[np.average(y[a],weights=w[a]) for a in [z,~z]];full=1000*(full_mu[0]-full_mu[1])
  fullinf=1000*(old.influence_1-old.influence_3).to_numpy();pair=inf-fullinf[:,None]
  se,ci=interval(s,inf);pse,pci=interval(s,pair)
  prior=pd.read_pickle(ROOT/f'abs_poster_final/logs/bridge_influence_full_fit_matched_target_{role}.pkl.gz')
  assert prior[KEY].equals(s[KEY]);maxerr=float(abs(inf[:,0]-1000*(prior.influence_1-prior.influence_3)).max());assert maxerr<1e-9
  oldbridge=pd.read_csv(ROOT/'abs_poster_final/tables/bridge_results.csv');r=oldbridge[oldbridge.role.eq(role)&oldbridge.method.eq('full_fit_matched_target')&oldbridge.outcome.eq('yield_difference')].iloc[0]
  assert abs(vals[0]-r.estimate)<1e-10 and abs(se[0]-r.se)<1e-9
  oldchange=pd.read_csv(ROOT/'abs_methods_extension/results/selection_bridge_changes.csv');r=oldchange[oldchange.role.eq(role)&oldchange.before.eq('overlap_full')].iloc[0]
  assert abs(vals[0]-full-r.change)<1e-10 and abs(pse[0]-r.se)<1e-9
  repro.append(dict(role=role,weight_max_error=float(abs(w-old.weight).max()),F5_influence_max_error=maxerr,hessian_solve_error=solve_error,full=full))
  x2=x.power(2);mus=[];vs=[]
  for bs in [z,~z]:
   bs=bs.astype(float);mu=np.asarray(x.T@bs).ravel()/bs.sum();mus.append(mu)
   vs.append(np.maximum(np.asarray(x2.T@bs).ravel()/bs.sum()-mu**2,0))
  sd=np.sqrt((vs[0]+vs[1])/2);valid=sd>1e-8
  for j,(rule,mask) in enumerate(zip(RULES,masks)):
   name=rule[0];ret=int(mask.sum());nr=int(y[mask].sum());ne=int(y[~mask].sum());rate=1000*y[mask].mean();erate=1000*y[~mask].mean()
   means=[]
   for bank,bs in [(1,z),(2,~z)]:
    ww=w*mask*bs;means.append(np.asarray(x.T@ww).ravel()/ww.sum());evw=ww*y
    alless.append(dict(role=role,rule=name,bank=bank,n=int((mask&bs).sum()),ess=ww.sum()**2/(ww@ww),
                       corrections=int(y[mask&bs].sum()),correction_weight_ess=evw.sum()**2/(evw@evw),
                       original_bank_weight_mass_retained=ww.sum()/w[bs].sum(),max_normalized_weight=ww.max()/ww.sum()))
   smd=(means[0]-means[1])[valid]/sd[valid]
   allbalance.append(pd.DataFrame(dict(role=role,rule=name,feature=np.asarray(names)[valid],smd=smd,abs_smd=abs(smd))))
   allrows.append(dict(role=role,rule=name,input_n=len(s),retained_n=ret,opportunity_retention=ret/len(s),
                       total_requests=int(s.attempt.sum()),retained_requests=int(s.loc[mask,'attempt'].sum()),
                       total_corrections=int(y.sum()),retained_corrections=nr,correction_retention=nr/y.sum(),
                       event_to_opportunity_retention_ratio=(nr/y.sum())/(ret/len(s)),retained_rate=rate,excluded_rate=erate,
                       retained_excluded_rate_ratio=rate/erate,cells=ngroups[j],games=s.loc[mask,'game_pk'].nunique(),
                       contrast=vals[j],se=se[j],ci_low=vals[j]-ci[j],ci_high=vals[j]+ci[j],full_contrast=full,
                       paired_change=vals[j]-full,paired_se=pse[j],paired_ci_low=vals[j]-full-pci[j],paired_ci_high=vals[j]-full+pci[j],
                       max_abs_smd=float(abs(smd).max()),features_over_01=int((abs(smd)>.1).sum()),
                       count00_corrections=int(y[mask&s.balls.eq(0).to_numpy()&s.strikes.eq(0).to_numpy()].sum()),
                       majority_opportunities=ret/len(s)>.5,majority_corrections_excluded=nr/y.sum()<.5,
                       disproportionate_exclusion=(nr/y.sum())<(ret/len(s)),attenuated_magnitude=abs(vals[j])<abs(full)))
  print(pd.DataFrame(allrows).query('role == @role')[['rule','opportunity_retention','correction_retention','contrast','paired_change']].to_string(index=False),flush=True)
  fi,fc=influence_audit(s,w,masks[0],fullinf,inf[:,0],role);allinf.append(fi);allcon.append(fc)
  dist,decomp=raw_explanation(s,w,role);alldist.append(dist);alldecomp.append(decomp)
  frame=s[KEY+['team','actor','pitcher','batter','catcher']].copy();frame['full_influence']=fullinf
  for j,rule in enumerate(RULES):frame[rule[0]+'_influence']=inf[:,j]
  frame.to_pickle(OUT/f'logs/sensitivity_influences_{role}.pkl.gz',compression={'method':'gzip','mtime':0})
  del x,x2,h,lu,u,G,fit,inf
 save('matching_sensitivity.csv',pd.DataFrame(allrows));save('balance.csv',pd.concat(allbalance,ignore_index=True));save('effective_sample_sizes.csv',pd.DataFrame(alless))
 save('cluster_influence.csv',pd.concat(allinf,ignore_index=True));save('influence_concentration.csv',pd.concat(allcon,ignore_index=True))
 save('raw_weighted_covariates.csv',pd.concat(alldist,ignore_index=True));save('composition_decompositions.csv',pd.concat(alldecomp,ignore_index=True))
 dump('logs/analysis_verification.json',dict(original_rule_reproduced=repro,new_models_fit=0,rules=9,roles=2,
      uncertainty='paired fit-aware analytic influence intervals; support/preprocessing conditional; no bootstrap',**preserved()))
 print('Completed all nine rules, cluster deletion diagnostics, and exact reweighting decompositions.',flush=True)

if __name__=='__main__':main()
