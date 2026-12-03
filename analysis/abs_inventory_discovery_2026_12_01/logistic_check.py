"""Sparse penalized logistic robustness for the rare challenge decision."""
from common import *
from methods import *
from scipy.special import expit,logit
from scipy.sparse.linalg import LinearOperator,cg
from scipy.sparse.linalg import spsolve

def fit_logit(q,role):
    q=q.reset_index(drop=True);x,names,_,_=design(q,'challenge',True,False)
    parts=[sparse.csr_matrix(np.column_stack([np.ones(len(q)),x]))]
    start=1+x.shape[1]
    for field in ['actor','other_actor']:
        g,n,c=base.grouper(q[field]);parts.append(g)
    xx=sparse.hstack(parts,format='csr');y=q.attempt.to_numpy(float)
    penalty=np.full(xx.shape[1],.01);penalty[:2]=0;penalty[start:]=.1
    initial=np.zeros(xx.shape[1]);initial[0]=logit(y.mean())
    def objective(b):
        eta=xx@b;p=expit(eta)
        return np.logaddexp(0,eta).sum()-y@eta+.5*np.sum(penalty*b*b),np.asarray(xx.T@(p-y)).ravel()+penalty*b
    beta=initial.copy()
    for iteration in range(60):
        value,grad=objective(beta);prob=expit(xx@beta)
        if np.max(abs(grad))<1e-6:break
        hessian=(xx.T@xx.multiply((prob*(1-prob))[:,None])+sparse.diags(penalty)).tocsc()
        delta=spsolve(hessian,grad);decrement=float(grad@delta)
        step=1.
        while objective(beta-step*delta)[0]>value-1e-4*step*decrement:
            step/=2
            if step<1e-10:raise RuntimeError('Newton line search failed')
        beta-=step*delta
    else:raise RuntimeError('Newton convergence failed')
    final_gradient=float(np.max(abs(objective(beta)[1])))
    assert final_gradient<1e-6,final_gradient
    p=expit(xx@beta)
    # Only last-challenge indicator changes under standardization; both states are legally possible.
    p1=expit(xx@beta+(1-x[:,0])*beta[1]);p2=expit(xx@beta-x[:,0]*beta[1])
    n=len(q);effect=(p1-p2).mean()
    grad=np.asarray(xx.T@(p1*(1-p1)-p2*(1-p2))).ravel()/n
    grad[1]=np.mean(p1*(1-p1))
    w=p*(1-p)
    h=LinearOperator((len(beta),len(beta)),matvec=lambda v:np.asarray(xx.T@(w*(xx@v))).ravel()+penalty*v)
    diag=np.asarray(xx.power(2).T@w).ravel()+penalty
    prec=LinearOperator(h.shape,matvec=lambda v:v/np.maximum(diag,1e-9))
    u,info=cg(h,grad,M=prec,rtol=1e-8,maxiter=10000)
    assert info==0,info
    # Empirical standardization target and fit influence use the same observed games.
    score=((xx@u)*(y-p)+(p1-p2-effect)/n)[:,None]
    vg,_=grouped_cov(score,q.game_pk);va,_=grouped_cov(score,q.actor);vi,_=grouped_cov(score,pd.MultiIndex.from_frame(q[['game_pk','actor']]))
    vt,_=grouped_cov(score,q.team)
    se=np.sqrt(max(vg[0,0],va[0,0],vg[0,0]+va[0,0]-vi[0,0]));seteam=max(se,np.sqrt(vt[0,0]));df=min(q.game_pk.nunique(),q.actor.nunique())-1
    return dict(role=role,estimate=effect,se=se,ci_low=effect-t.ppf(.975,df)*se,ci_high=effect+t.ppf(.975,df)*se,rate_one=p1.mean(),rate_two=p2.mean(),n=n,events=int(y.sum()),games=q.game_pk.nunique(),actors=q.actor.nunique(),team_ci_low=effect-t.ppf(.975,29)*seteam,team_ci_high=effect+t.ppf(.975,29)*seteam,penalty_players=.1,penalty_context=.01,iterations=iteration,max_gradient=final_gradient,gradient_note='Penalized fit; intervals omit shrinkage bias and are a sensitivity check, not primary inference')
def main():
    preserve();o=pd.read_pickle(OUT/'opportunities.pkl.gz');auth(o);out=[]
    for role in ['Batter','Defense']:
        q=o[o.split.eq('exploration')&o.role.eq(role)&o.own_inventory.isin([1,2])]
        print('Logistic check',role,len(q),flush=True);out.append(fit_logit(q,role));save('logistic_robustness',pd.DataFrame(out))
    preserve();print(pd.DataFrame(out).to_string(index=False),flush=True)
if __name__=='__main__':main()
