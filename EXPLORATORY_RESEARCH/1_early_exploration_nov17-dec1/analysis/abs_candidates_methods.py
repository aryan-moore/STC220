"""Small, fixed exploratory estimators; no reserved-data or network access."""
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.optimize import minimize, minimize_scalar
from scipy.special import betaln,expit,logit,digamma
from scipy.stats import beta as beta_distribution
from trajectory_models import Spline,RidgeLogit


def logloss(y,p):
    p=np.clip(np.asarray(p),1e-9,1-1e-9);y=np.asarray(y)
    return -y*np.log(p)-(1-y)*np.log1p(-p)


def clustered_ratio(f,numerator,denominator=None):
    y=np.asarray(f[numerator],dtype=float)
    d=np.ones(len(f)) if denominator is None else np.asarray(f[denominator],dtype=float)
    total=d.sum()
    if not total:return dict(n=len(f),denominator=0,events=int(y.sum()),rate=np.nan,se=np.nan,ci_low=np.nan,ci_high=np.nan,games=f.game_pk.nunique())
    estimate=y.sum()/total
    influence=pd.Series((y-estimate*d)/total).groupby(f.game_pk.to_numpy()).sum()
    ng=len(influence);se=float(np.sqrt(ng/(ng-1)*np.square(influence).sum())) if ng>1 else np.nan
    return dict(n=len(f),denominator=int(total),events=int(y.sum()),rate=float(estimate),se=se,
        ci_low=float(estimate-1.96*se),ci_high=float(estimate+1.96*se),games=ng)


def beta_binomial(k,n):
    k,n=np.asarray(k,dtype=float),np.asarray(n,dtype=float)
    good=np.isfinite(k)&np.isfinite(n)&(n>0);k,n=k[good],n[good]
    if not len(n):return dict(mu=.5,kappa=1e6,alpha=5e5,beta=5e5,identified=False,at_upper_bound=True,players=0,events=0,attempts=0)
    assert ((k>=0)&(k<=n)).all()
    mu=np.clip(k.sum()/n.sum(),.001,.999)
    # Integer-count rising-factorial form avoids subtracting nearly identical
    # log-beta values when concentration approaches the binomial limit.
    assert np.allclose(k,np.round(k)) and np.allclose(n,np.round(n))
    ki=np.round(k).astype(int);ni=np.round(n).astype(int);fi=ni-ki
    jj=np.arange(int(ni.max()),dtype=float)
    def objective(v):
        m=expit(v[0]);c=np.exp(v[1]);a,b=m*c,(1-m)*c
        ha=np.r_[0,np.cumsum(np.log1p(jj/a))]
        hb=np.r_[0,np.cumsum(np.log1p(jj/b))]
        hc=np.r_[0,np.cumsum(np.log1p(jj/c))]
        return -float(np.sum(k*np.log(m)+(n-k)*np.log1p(-m)+ha[ki]+hb[fi]-hc[ni]))
    def gradient(v):
        m=expit(v[0]);c=np.exp(v[1]);a,b=m*c,(1-m)*c
        da=np.r_[0,np.cumsum(jj/(a+jj))]
        db=np.r_[0,np.cumsum(jj/(b+jj))]
        dc=np.r_[0,np.cumsum(jj/(c+jj))]
        return -np.array([np.sum(k-n*m-(1-m)*da[ki]+m*db[fi]),np.sum(-da[ki]-db[fi]+dc[ni])])
    bounds=[(-7,7),(np.log(.1),np.log(1e6))]
    fits=[minimize(objective,[logit(mu),np.log(c)],jac=gradient,method='L-BFGS-B',bounds=bounds,options=dict(maxiter=1000,ftol=1e-11,gtol=1e-6)) for c in [2,20,200,1e5]]
    fit=min(fits,key=lambda a:a.fun)
    if not fit.success:
        # Same likelihood and bounds; do not drop a role because near-binomial
        # concentrations make finite-difference quasi-Newton optimization flat.
        other=minimize(objective,fit.x,method='Powell',bounds=bounds,options=dict(maxiter=1000,ftol=1e-11,xtol=1e-7))
        if other.success and other.fun<=fit.fun+1e-6:fit=other
    m=float(expit(fit.x[0]));c=float(np.exp(fit.x[1]))
    identified=bool(np.max(n)>1 and len(n)>=5)
    return dict(mu=m,kappa=c,alpha=m*c,beta=(1-m)*c,identified=identified,
        at_upper_bound=bool(c>9e5),players=len(n),events=int(k.sum()),attempts=int(n.sum()),
        latent_sd=float(np.sqrt(m*(1-m)/(c+1))),intraclass_correlation=float(1/(c+1)),
        objective=float(fit.fun),optimization_success=bool(fit.success),
        near_binomial_limit=bool(c>=1e4),concentration_caveat='Large concentration estimates are weakly identified; posterior intervals condition on fitted hyperparameters.')


def posterior(k,n,prior):
    k,n=np.asarray(k),np.asarray(n)
    a,b=k+prior['alpha'],n-k+prior['beta']
    return dict(mean=a/(a+b),low=beta_distribution.ppf(.025,a,b),high=beta_distribution.ppf(.975,a,b),
        reliability=n/(n+prior['kappa']))


def correlation(frame,x,y,seed=2202026,draws=1000):
    d=frame[[x,y]].replace([np.inf,-np.inf],np.nan).dropna()
    a,b=d[x].to_numpy(),d[y].to_numpy();n=len(d)
    result=dict(players=n,pearson=np.nan,spearman=np.nan,ci_low=np.nan,ci_high=np.nan,
        observed_correlation_mde80=float(np.tanh((1.96+.8416)/np.sqrt(n-3))) if n>3 else np.nan)
    if n<4 or np.std(a)<1e-12 or np.std(b)<1e-12:return result
    result.update(pearson=float(np.corrcoef(a,b)[0,1]),spearman=float(d[x].corr(d[y],method='spearman')))
    rng=np.random.default_rng(seed);values=[]
    for _ in range(draws):
        j=rng.integers(0,n,n)
        if np.std(a[j])>1e-12 and np.std(b[j])>1e-12:values.append(np.corrcoef(a[j],b[j])[0,1])
    if values:result['ci_low'],result['ci_high']=map(float,np.quantile(values,[.025,.975]))
    return result


def paired_gain(f,y,p0,p1,seed=2202026,draws=2000):
    y=np.asarray(y);d=logloss(y,p0)-logloss(y,p1);br=np.square(y-p0)-np.square(y-p1)
    grouped=pd.DataFrame(dict(game=f.game_pk.to_numpy(),n=1,delta=d,brier=br)).groupby('game').sum()
    rng=np.random.default_rng(seed);boot=rng.multinomial(len(grouped),np.full(len(grouped),1/len(grouped)),size=draws)
    q=np.quantile((boot@grouped.delta.to_numpy())/(boot@grouped.n.to_numpy()),[.025,.975])
    result=dict(n=len(f),games=f.game_pk.nunique(),events=int(y.sum()),baseline_logloss=float(logloss(y,p0).mean()),
        augmented_logloss=float(logloss(y,p1).mean()),gain=float(d.mean()),ci_low=float(q[0]),ci_high=float(q[1]),
        baseline_brier=float(np.mean(np.square(y-p0))),augmented_brier=float(np.mean(np.square(y-p1))),brier_gain=float(br.mean()))
    person=next((field for field in ['player_id','challenging_player_id','person_id','actor_id'] if field in f),None)
    if person is not None:
        influence=(d-d.mean())/len(d)
        covariance,clusters=two_way_meat(influence,f.game_pk,f[person])
        se=float(np.sqrt(covariance[0,0])) if covariance[0,0]>=0 else np.nan
        result.update(two_way_se=se,two_way_ci_low=float(d.mean()-1.96*se),two_way_ci_high=float(d.mean()+1.96*se),player_clusters=clusters['actor_clusters'])
    return result


class Context:
    def __init__(self,training,geometry=True,phase=True,month=False):
        self.geometry,self.phase,self.month=geometry,phase,month
        self.impute={}
        for field in ['oriented_margin','release_speed','z_norm','plate_x']:
            self.impute[field]=float(pd.to_numeric(training[field],errors='coerce').replace([np.inf,-np.inf],np.nan).median())
        d=training.oriented_margin.fillna(self.impute['oriented_margin'])
        self.spline=Spline(d,5,-8,8)
        raw,names=self.raw(training)
        self.mean=raw.mean(axis=0);self.scale=raw.std(axis=0);self.scale[self.scale<1e-8]=1
        self.names=['Intercept']+names
    def raw(self,f):
        pieces=[];names=[]
        def add(a,name):pieces.append(np.asarray(a,dtype=float)[:,None]);names.append(name)
        for balls in range(4):
            for strikes in range(3):
                if balls or strikes:add(f.balls.eq(balls)&f.strikes.eq(strikes),f'count_{balls}_{strikes}')
        add(f.own_inventory.eq(1),'last_inventory')
        other=f.def_inventory.where(f.role.eq('Batter'),f.bat_inventory)
        for n in [0,1]:add(other.eq(n),f'other_inventory_{n}')
        if self.phase:
            for phase in [1,2]:add(f.phase.eq(phase),f'phase_{phase}')
        if self.month:
            for month in range(5,10):add(f.month.eq(month),f'month_{month}')
        for field in ['score_diff','outs_when_up','runners']:add(f[field],field)
        for field in ['stand','p_throws']:add(f[field].eq('R'),field+'_R')
        for family in ['Breaking','Offspeed','Other']:add(f.pitch_family.eq(family),'pitch_'+family)
        add(f.release_speed.fillna(self.impute['release_speed']),'speed');add(f.release_speed.isna(),'speed_missing')
        if self.geometry:
            d=f.oriented_margin.fillna(self.impute['oriented_margin'])
            x=self.spline.transform(d);pieces.append(x);names += [f'margin_spline_{i}' for i in range(x.shape[1])]
            add(f.geometry_missing,'geometry_missing')
            for sector in ['left','right','top','corner']:add(f.sector.eq(sector),'sector_'+sector)
        return np.column_stack(pieces),names
    def transform(self,f):
        x,_=self.raw(f)
        return np.column_stack([np.ones(len(f)),(x-self.mean)/self.scale])


def ridge_context(train,test,outcome='attempt',geometry=True,extra_train=None,extra_test=None):
    builder=Context(train,geometry=geometry)
    x,z=builder.transform(train),builder.transform(test);names=builder.names.copy()
    if extra_train is not None:
        a=np.asarray(extra_train);b=np.asarray(extra_test)
        if a.ndim==1:a,b=a[:,None],b[:,None]
        means=a.mean(axis=0);scales=np.maximum(a.std(axis=0),1e-6)
        x=np.column_stack([x,(a-means)/scales]);z=np.column_stack([z,(b-means)/scales]);names += [f'extra_{i}' for i in range(a.shape[1])]
    model=RidgeLogit(sparse.csr_matrix(x),train[outcome],train.game_pk,names,lam=10)
    return model.predict(sparse.csr_matrix(z)),dict(builder=builder,model=model,names=names)


def _cluster_sum(values,codes):
    c,levels=pd.factorize(codes)
    if values.ndim==1:values=values[:,None]
    scores=np.column_stack([np.bincount(c,weights=values[:,j]) for j in range(values.shape[1])])
    ng=len(levels)
    return (scores.T@scores)*(ng/(ng-1) if ng>1 else np.nan),ng


def two_way_meat(values,games,actors):
    a,ng=_cluster_sum(values,np.asarray(games));b,na=_cluster_sum(values,np.asarray(actors))
    ab,nab=_cluster_sum(values,pd.MultiIndex.from_arrays([np.asarray(games),np.asarray(actors)]))
    return a+b-ab,dict(game_clusters=ng,actor_clusters=na,intersection_clusters=nab)


def fixed_effects(frame,y,exposure,exposure_names,nuisance,nuisance_names):
    """Within-actor linear probability association, two-way game/person CR1.

    Small fixed model; preserve exposure columns and remove redundant nuisance
    columns without consulting outcomes. No causal interpretation.
    """
    f=frame.reset_index(drop=True);response=np.asarray(y,dtype=float)
    x=np.column_stack([exposure,nuisance]);names=list(exposure_names)+list(nuisance_names)
    actor_codes,actors=pd.factorize(f.actor_id);counts=np.bincount(actor_codes)
    means=np.column_stack([np.bincount(actor_codes,weights=x[:,j])/counts for j in range(x.shape[1])])
    xr=x-means[actor_codes]
    yr=response-(np.bincount(actor_codes,weights=response)/counts)[actor_codes]
    chosen=[];q=[];omitted=[]
    for j,name in enumerate(names):
        v=xr[:,j].copy()
        for _ in range(2):
            for column in q:v-=column*np.dot(column,v)
        length=np.linalg.norm(v)
        if length>1e-7:
            chosen.append(j);q.append(v/length)
        else:omitted.append(name)
    if any(name in omitted for name in exposure_names):raise ValueError('Exposure not identified within actors: '+str(omitted))
    xr=xr[:,chosen];names=[names[j] for j in chosen]
    beta=np.linalg.lstsq(xr,yr,rcond=None)[0];residual=yr-xr@beta
    bread=np.linalg.inv(xr.T@xr)
    meat,clusters=two_way_meat(xr*residual[:,None],f.game_pk,f.actor_id)
    correction=(len(f)-1)/(len(f)-len(names)-len(actors))
    covariance=(bread@meat@bread)*correction
    rows=[]
    for name in exposure_names:
        i=names.index(name);variance=covariance[i,i];se=float(np.sqrt(variance)) if variance>=0 else np.nan
        rows.append(dict(term=name,estimate=float(beta[i]),se=se,ci_low=float(beta[i]-1.96*se),ci_high=float(beta[i]+1.96*se),
            n=len(f),events=int(response.sum()),actors=len(actors),parameters=len(names),**clusters,
            uncertainty='Two-way game/actor CR1; conditional fixed specification'))
    fitted=response-residual
    return pd.DataFrame(rows),dict(names=names,beta=beta,covariance=covariance,bread=bread,x=xr,residual=residual,
        game=f.game_pk.to_numpy(),actor=f.actor_id.to_numpy(),correction=correction,omitted=omitted,
        outside_probability_range=int(((fitted<0)|(fitted>1)).sum()))


def residual_variance_prior(frame,p):
    """Working normal EB: challenge-residual variation estimated on training only."""
    y=frame.success.to_numpy();p=np.asarray(p)
    t=pd.DataFrame(dict(person=frame.challenging_player_id.to_numpy(),score=y-p,information=p*(1-p))).groupby('person').sum()
    z=t.score.to_numpy();w=t.information.to_numpy();good=w>1e-6;z,w=z[good],w[good]
    def obj(v):
        var=w+w*w*v
        return float(.5*np.sum(np.log(var)+z*z/var))
    fit=minimize_scalar(obj,bounds=(0,4),method='bounded',options=dict(xatol=1e-8))
    variance=float(fit.x) if fit.fun<obj(0) else 0.
    return dict(variance=variance,sd=float(np.sqrt(variance)),players=len(z),boundary_zero=bool(variance<1e-6),
        caveat='One-step score normal approximation; small samples, selection and fitted-context shrinkage limit latent-skill interpretation')


def player_offsets(frame,p,variance):
    t=pd.DataFrame(dict(person=frame.challenging_player_id.to_numpy(),score=frame.success.to_numpy()-p,information=p*(1-p))).groupby('person').sum()
    t['offset']=t.score/(t.information+1/variance) if variance>0 else 0.
    return t.offset
