"""One specification audit: add omitted edge main effects to both frozen bases.

Same data, C=1 penalty, location/context terms and targets. Warm-start Newton
fitting writes separate sensitivity artifacts only. No CV or holdout tuning.
"""
from review import *

def hierarchical_fit(q,spec):
    f,_=frozen_fit(q,spec,factor=False)
    oldn=f.nfixed
    ee=f.design.ee.transform(f.design.catframe(q,['edge']))
    en=['edge_main:'+s for s in f.design.ee.get_feature_names_out(['edge'])]
    assert not any(n.startswith('edge_') for n in f.names[:oldn]),'Original already includes edge main effects'
    f.fixed=sparse.hstack([f.fixed,ee],format='csr');f.nfixed=f.fixed.shape[1]
    f.names=f.names[:oldn]+en+f.names[oldn:]
    f.beta=np.r_[f.beta[:oldn],np.zeros(ee.shape[1]),f.beta[oldn:]]
    f.x=sparse.hstack([f.fixed,f.effect.multiply(q.last.to_numpy()[:,None])],format='csr')
    pen=np.ones(len(f.beta));pen[0]=0;y=q.attempt.to_numpy()
    def objective(b):
        eta=f.x@b;p=expit(eta)
        return float(np.logaddexp(0,eta).sum()-y@eta+.5*np.dot(pen*b,b)),np.asarray(f.x.T@(p-y)).ravel()+pen*b
    for it in range(30):
        value,grad=objective(f.beta)
        if abs(grad).max()<1e-5:break
        p=expit(f.x@f.beta)
        lu=splu((f.x.T@f.x.multiply((p*(1-p))[:,None])+sparse.diags(pen)).tocsc())
        step=lu.solve(grad);rate=1.
        while objective(f.beta-rate*step)[0]>value-1e-4*rate*np.dot(grad,step):
            rate/=2
            if rate<1e-9:raise RuntimeError('Line search failed')
        f.beta-=rate*step
    value,grad=objective(f.beta);assert abs(grad).max()<1e-5
    f.p=expit(f.x@f.beta);f.res=y-f.p
    f.lu=splu((f.x.T@f.x.multiply((f.p*(1-f.p))[:,None])+sparse.diags(pen)).tocsc())
    f.locations=[i for i,n in enumerate(f.names) if n.startswith(('availability:margin','availability:hinge','availability:edge','availability:spatial'))]
    np.savez_compressed(OUT/'results'/f'model_edge_main_{spec}_{q.role.iloc[0]}.npz',beta=f.beta,names=np.array(f.names))
    return f,dict(role=q.role.iloc[0],spec=spec,gradient_max=float(abs(grad).max()),newton_iterations=it,parameters=len(f.beta),penalized_loss=value)

def main():
    before=fingerprint();rows=[];diagnostics=[];focals=[]
    dump_review('hierarchy_sensitivity_plan',dict(reason='Code inspection shows edge-sector main effects absent despite protocol Main geometry description. Add identical four edge main indicators to additive and primary models to assess whether interaction evidence depends on omitted baseline sectors.',fixed='Existing exploration rows, C=1, all original context and geometry terms, pooled regional targets.',not_done='No parameter/threshold search, new CV, reserved games, or changes to original fits.'))
    for role in ROLES:
        q=load(role);ms=[q.region.eq(r).to_numpy() for r in REGIONS];w=sparse.csc_matrix(np.column_stack([m/m.sum() for m in ms]));keys=['region_'+str(j) for j in range(4)]
        for spec in ['additive','primary']:
            print('Hierarchy check',role,spec,flush=True)
            f,diag=hierarchical_fit(q,spec)
            summ,vals,sums=standardized_summary(f,w,keys);summ['role']=role;summ['spec']=spec;rows.append(summ)
            k=4;vec=np.array([0,0,-1,1]);delta=(vals[k:]-vals[:k])@vec
            ss={n:(v[:,k:]-v[:,:k])@vec[:,None] for n,v in sums.items()}
            focals.append(dict(role=role,spec=spec,contrast='absolute_clear_minus_borderline',**inference([delta],ss)[0]))
            if f.locations:
                cs=f.coefficient_influence(f.locations);cov=component_cov(cs['game']);b=f.beta[f.locations];rank=int(np.linalg.matrix_rank(cov,tol=1e-10));wald=float(b@np.linalg.pinv(cov,rcond=1e-10)@b)
                diag.update(working_wald=wald,df=rank,p_value=float(chi2.sf(wald,rank)))
                lp=np.array(f.locations)-f.nfixed;eta=f.effect[:,lp]@b;wa=w[:,3].toarray().ravel();wb=w[:,2].toarray().ravel();v=wa-wb
                g=np.zeros((len(f.beta),1));g[f.locations,0]=f.effect[:,lp].T@v
                direct=(wa*(eta-wa@eta)-wb*(eta-wb@eta))[:,None]
                r=inference([v@eta],f.influence(g,direct))[0]
                focals.append(dict(role=role,spec=spec,contrast='location_logodds_clear_minus_borderline',**r))
            diagnostics.append(diag);print(diag,flush=True)
            del f;gc.collect()
    write('hierarchy_region_comparison',pd.concat(rows,ignore_index=True));write('hierarchy_diagnostics',pd.DataFrame(diagnostics));write('hierarchy_focal_contrasts',pd.DataFrame(focals))
    assert before==fingerprint()
    dump_review('hierarchy_verification',dict(passed=True,original_files_unchanged=len(before),new_models=4,reserved_outcomes_read=False,poster_changed=False))

if __name__=='__main__':main()
