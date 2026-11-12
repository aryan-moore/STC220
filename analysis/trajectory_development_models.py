"""Training-only nested-CV features and ridge fits for trajectory development v3."""
import hashlib
from dataclasses import dataclass
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import expit, logit
from trajectory_models import Features, Spline
from trajectory_audit_models import CONVENTIONAL

ALPHAS=[1e-5,1e-4,1e-3,1e-2,.1,1.]
FAMILIES=['linear','sector','spline','surrogate']
MULTIPLIERS=[1.,10.]
G_FIELDS=CONVENTIONAL+['plate_x','plate_z','sz_bot','sz_top','release_speed']


def group_fold(game,salt,k):
    return int(hashlib.sha256((str(salt)+':'+str(int(game))).encode()).hexdigest(),16)%k


def support(train, validation):
    """No validation counts, quantiles or labels enter retained-cell selection."""
    t=train.groupby('support_cell').agg(n=('game_pk','size'),g=('game_pk','nunique'))
    q=train.groupby('support_cell').approach_out.quantile([.25,.75]).unstack()
    keep=t.index[t.n.ge(15)&t.g.ge(5)&(q[.75]-q[.25]).ge(.1)]
    return train[train.support_cell.isin(keep)].copy(),validation[validation.support_cell.isin(keep)].copy(),keep.tolist()


def losses(y,p):
    p=np.clip(np.asarray(p),1e-12,1-1e-12);y=np.asarray(y)
    return -y*np.log(p)-(1-y)*np.log1p(-p)


@dataclass
class LogisticFit:
    beta: np.ndarray
    iterations: int
    gradient_max: float
    penalty: np.ndarray
    def predict(self,x):return expit(x@self.beta)
    def effective_df(self,x):
        p=self.predict(x);h=x.T@((p*(1-p))[:,None]*x)/len(x)
        return float(np.trace(np.linalg.solve(h+np.diag(self.penalty),h)))


def fit_logit(x,y,alpha,extra_start,multiplier=1.,fixed_lambda=None,initial=None):
    x=np.ascontiguousarray(x);y=np.asarray(y,dtype=float)
    penalty=np.full(x.shape[1],alpha if fixed_lambda is None else fixed_lambda/len(y))
    penalty[extra_start:]*=multiplier;penalty[0]=0
    if initial is None:
        initial=np.zeros(x.shape[1]);initial[0]=logit(np.clip(y.mean(),1e-6,1-1e-6))
    def objective(beta):
        eta=x@beta;p=expit(eta)
        return float(np.mean(np.logaddexp(0,eta)-y*eta)+.5*np.sum(penalty*beta**2)),x.T@(p-y)/len(y)+penalty*beta
    result=minimize(objective,initial,jac=True,method='L-BFGS-B',options=dict(maxiter=1000,ftol=1e-11,gtol=1e-7,maxcor=20))
    beta=result.x;iterations=int(result.nit)
    if not result.success:
        # Weak ridge and redundant bases can exhaust quasi-Newton iterations.
        # Solve the SAME objective with exact, damped Newton steps; do not omit
        # an inconvenient candidate or alter its penalty.
        for iteration in range(60):
            value,gradient=objective(beta)
            if np.max(np.abs(gradient))<1e-7:break
            p=expit(x@beta)
            h=x.T@((p*(1-p))[:,None]*x)/len(y)+np.diag(penalty)
            step=np.linalg.solve(h,gradient);rate=1.
            while rate>1e-10:
                proposal=beta-rate*step
                if objective(proposal)[0]<=value-1e-4*rate*float(gradient@step):break
                rate*=.5
            beta=proposal
        iterations+=iteration+1
        if np.max(np.abs(objective(beta)[1]))>2e-6:
            raise ValueError('Both ridge solvers failed: '+str(result.message))
    return LogisticFit(beta,iterations,float(np.max(np.abs(objective(beta)[1]))),penalty)


class PolynomialDirection:
    """Conventional-only nonlinear surrogate, never uses v/a at prediction."""
    def __init__(self,train):
        x=train[G_FIELDS].to_numpy(dtype=float)
        self.median=np.nanmedian(np.where(np.isfinite(x),x,np.nan),axis=0)
        x=np.where(np.isfinite(x),x,self.median)
        self.lo,self.hi=np.quantile(x,[.005,.995],axis=0)
        x=np.clip(x,self.lo,self.hi)
        self.mean=x.mean(axis=0);self.scale=np.maximum(x.std(axis=0),1e-6)
        p=self.polynomial(train)
        self.pmean=p.mean(axis=0);self.pscale=np.maximum(p.std(axis=0),1e-6)
        z=np.column_stack([np.ones(len(p)),(p-self.pmean)/self.pscale])
        self.models={}
        for sector in ['all']+sorted(train.sector.unique().tolist()):
            mask=np.ones(len(train),dtype=bool) if sector=='all' else train.sector.eq(sector).to_numpy()
            xx=z[mask];yy=train.approach_out.to_numpy()[mask]
            reg=np.full(xx.shape[1],.001);reg[0]=0
            self.models[sector]=np.linalg.solve(xx.T@xx/len(xx)+np.diag(reg),xx.T@yy/len(xx))
    def polynomial(self,f):
        raw=f[G_FIELDS].to_numpy(dtype=float)
        x=(np.clip(np.where(np.isfinite(raw),raw,self.median),self.lo,self.hi)-self.mean)/self.scale
        i,j=np.triu_indices(x.shape[1])
        return np.column_stack([x,x[:,i]*x[:,j]])
    def predict(self,f):
        p=self.polynomial(f);z=np.column_stack([np.ones(len(p)),(p-self.pmean)/self.pscale])
        result=np.zeros(len(f))
        for sector in f.sector.unique():
            m=f.sector.eq(sector).to_numpy();result[m]=z[m]@self.models.get(sector,self.models['all'])
        return result


class NuisanceBundle:
    def __init__(self,train):
        self.full=PolynomialDirection(train)
        self.oof=np.full(len(train),np.nan)
        folds=train.game_pk.map(lambda g:group_fold(g,'v3-nuisance',3)).to_numpy()
        self.fold_audit=[]
        for fold in range(3):
            fit=folds!=fold;held=~fit
            assert set(train.loc[fit,'game_pk']).isdisjoint(set(train.loc[held,'game_pk']))
            model=PolynomialDirection(train.loc[fit])
            self.oof[held]=model.predict(train.loc[held])
            self.fold_audit.append(dict(fold=fold,fit_games=sorted(train.loc[fit,'game_pk'].unique().tolist()),held_games=sorted(train.loc[held,'game_pk'].unique().tolist())))
        assert np.isfinite(self.oof).all()


class DevelopmentFeatures:
    def __init__(self,train,family='A',nuisance=None):
        self.family=family;self.base=Features(train);self.specs={}
        if family!='A':
            for field in CONVENTIONAL:
                x=train[field].to_numpy(dtype=float);good=x[np.isfinite(x)]
                med=float(np.median(good));lo,hi=np.quantile(good,[.005,.995])
                if hi<=lo:hi=lo+1
                filled=np.where(np.isfinite(x),x,med)
                spline=Spline(filled,3,float(lo),float(hi),degree=2) if family=='spline' and field!='release_spin_rate' else None
                self.specs[field]=dict(median=med,lo=float(lo),hi=float(hi),spline=spline,missing=bool((~np.isfinite(x)).any()))
        extra,names=self.extra(train)
        self.mean=extra.mean(axis=0);self.scale=np.maximum(extra.std(axis=0),1e-8)
        base=self.base.transform(train,trajectory=False).toarray()
        self.extra_start=base.shape[1]
        self.names=self.base.names[:-1]+names
        self.x_train=np.column_stack([base,(extra-self.mean)/self.scale])
        self.nuisance=nuisance
        self.g_beta=None
        if family=='surrogate':
            assert nuisance is not None
            self.g_beta=self.project(self.x_train,nuisance.oof)
            residual=nuisance.oof-self.x_train@self.g_beta
            self.g_scale=max(float(residual.std()),1e-6)
            self.x_train=np.column_stack([self.x_train,residual/self.g_scale]);self.names+=['conventional_nonlinear_surrogate']
        self.motion_beta=self.project(self.x_train,train.approach_out.to_numpy())
        residual=train.approach_out.to_numpy()-self.x_train@self.motion_beta
        self.motion_scale=max(float(residual.std()),1e-6)
        self.c_train=np.column_stack([self.x_train,residual/self.motion_scale])
    @staticmethod
    def project(x,y):
        reg=np.full(x.shape[1],.001);reg[0]=0
        return np.linalg.solve(x.T@x+np.diag(reg),x.T@y)
    def extra(self,f):
        pieces=[];names=[]
        for field,spec in self.specs.items():
            raw=f[field].to_numpy(dtype=float);missing=~np.isfinite(raw)
            x=np.clip(np.where(missing,spec['median'],raw),spec['lo'],spec['hi'])
            if spec['spline'] is None:pieces.append(x[:,None]);names.append(field)
            else:
                a=spec['spline'].transform(x);pieces.append(a);names += [field+f'_spline_{i}' for i in range(a.shape[1])]
            if self.family in ['sector','spline','surrogate']:
                for sector in ['left','right','top','corner']:
                    pieces.append((x*f.sector.eq(sector).to_numpy())[:,None]);names.append(field+'_by_'+sector)
            if spec['missing']:pieces.append(missing.astype(float)[:,None]);names.append(field+'_missing')
        return np.column_stack(pieces) if pieces else np.empty((len(f),0)),names
    def baseline(self,f):
        raw,_=self.extra(f)
        x=np.column_stack([self.base.transform(f,trajectory=False).toarray(),(raw-self.mean)/self.scale])
        if self.g_beta is not None:
            g=self.nuisance.full.predict(f)
            x=np.column_stack([x,(g-x@self.g_beta)/self.g_scale])
        return x
    def augmented(self,f):
        x=self.baseline(f)
        return np.column_stack([x,(f.approach_out.to_numpy()-x@self.motion_beta)/self.motion_scale])


class SurrogateDiagnostic:
    """D: B plus g; E: D plus physical residual. B remains exactly nested."""
    def __init__(self,builder,train,nuisance):
        self.builder=builder;self.nuisance=nuisance;self.already_present=builder.family=='surrogate'
        x=builder.x_train
        self.g_beta=DevelopmentFeatures.project(x,nuisance.oof)
        residual=nuisance.oof-x@self.g_beta;self.g_scale=max(float(residual.std()),1e-6)
        self.x_train=x if self.already_present else np.column_stack([x,residual/self.g_scale])
        self.motion_beta=DevelopmentFeatures.project(self.x_train,train.approach_out.to_numpy())
        residual=train.approach_out.to_numpy()-self.x_train@self.motion_beta
        self.motion_scale=max(float(residual.std()),1e-6)
        self.c_train=np.column_stack([self.x_train,residual/self.motion_scale])
    def baseline(self,f):
        x=self.builder.baseline(f)
        if self.already_present:return x
        return np.column_stack([x,(self.nuisance.full.predict(f)-x@self.g_beta)/self.g_scale])
    def augmented(self,f):
        x=self.baseline(f)
        return np.column_stack([x,(f.approach_out.to_numpy()-x@self.motion_beta)/self.motion_scale])
