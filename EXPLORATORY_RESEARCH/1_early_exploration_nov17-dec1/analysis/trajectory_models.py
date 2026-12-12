"""Small ridge logistic models, train-only transforms, game-clustered inference."""
import numpy as np
import pandas as pd
import patsy
from scipy import sparse
from scipy.optimize import minimize
from scipy.special import expit,logit
from scipy.sparse.linalg import LinearOperator,cg
from scipy.stats import norm


def add_type_support(f,output):
    """Observed counterfactual contrasts stay within the same pitch type too."""
    from inspect_abs import write_json
    write_json(output/'estimand_support_detail.json',dict(
        purpose='Local Q75-versus-Q25 risk contrasts must also have within-pitch-type trajectory support, not merely compare different pitch types',
        rule='Within role/geometry/handedness/pitch_type cell: >=10 training opportunities and 3 games, >=15 exploration and 3 games, training IQR>=0.05 in/ft',
        timing='Specified after opportunity feasibility checks and before trajectory outcome-model fits',
        prediction_target='All retained geometry/handedness cells; marginal-effect target additionally requires within-type support'))
    base=f[f.primary&f.common_support].copy()
    keys=['role','support_cell','pitch_type']
    tr,te=base[base.split.eq('training')],base[base.split.eq('exploration')]
    tn=tr.groupby(keys).agg(train_n=('game_pk','size'),train_games=('game_pk','nunique'))
    en=te.groupby(keys).agg(test_n=('game_pk','size'),test_games=('game_pk','nunique'))
    q=tr.groupby(keys).approach_out.quantile([.1,.25,.5,.75,.9]).unstack()
    q.columns=['type_a10','type_a25','type_a50','type_a75','type_a90']
    q['type_iqr']=q.type_a75-q.type_a25
    table=tn.join(en,how='outer').join(q)
    table['type_supported']=table.train_n.ge(10)&table.train_games.ge(3)&table.test_n.ge(15)&table.test_games.ge(3)&table.type_iqr.ge(.05)
    table.reset_index().to_csv(output/'within_pitch_type_overlap.csv',index=False)
    f=f.merge(table.reset_index()[keys+q.columns.tolist()+['type_supported']],on=keys,how='left',validate='many_to_one')
    f['type_supported']=f.type_supported.fillna(False).astype(bool)
    f[f.primary&f.common_support&f.type_supported].groupby(['split','role']).agg(
        opportunities=('game_pk','size'),attempts=('attempt','sum'),games=('game_pk','nunique'),median_type_iqr=('type_iqr','median')).reset_index().to_csv(output/'within_type_effect_sample.csv',index=False)
    return f


class Spline:
    def __init__(self,x,df,lo,hi,degree=3):
        self.lo,self.hi,self.degree=lo,hi,degree
        k=df-degree
        self.knots=np.quantile(np.clip(x,lo,hi),np.arange(1,k+1)/(k+1)).tolist() if k else []
    def transform(self,x):
        return np.asarray(patsy.bs(np.clip(np.asarray(x),self.lo,self.hi),knots=self.knots,
            degree=self.degree,include_intercept=False,lower_bound=self.lo,upper_bound=self.hi))


class Features:
    def __init__(self,train,type_speed=True,players=False,rich=False,feature='approach_out'):
        self.type_speed,self.players,self.rich,self.feature=type_speed,players,rich,feature
        df=6 if rich else 4
        self.sx=Spline(train.plate_x,df,-2,2)
        self.sz=Spline(train.z_norm,df,-.75,1.75)
        self.sd=Spline(train.distance_inches,7 if rich else 5,-8,8)
        self.ss=Spline(train.release_speed,3,35,110,degree=2)
        self.types=sorted(train.pitch_type.value_counts().loc[lambda a:a>=30].index)
        loc=self.location(train)
        # Residualizing a physical trajectory variable against the location basis
        # prevents its predictable location component from benefiting merely from
        # the baseline's ridge penalty. No challenge labels enter this regression.
        xr=np.column_stack([np.ones(len(train)),loc])
        self.motion_beta=np.linalg.solve(xr.T@xr+np.diag([0]+[1e-3]*loc.shape[1]),xr.T@train[feature].to_numpy())
        residual=train[feature].to_numpy()-xr@self.motion_beta
        self.motion_scale=max(float(np.std(residual)),1e-6)
        raw,names=self.dense(train)
        self.mean=raw.mean(axis=0);self.scale=raw.std(axis=0);self.scale[self.scale<1e-8]=1
        self.base_names=['Intercept']+names
        self.player_levels={}
        if players:
            actor='batter' if train.role.iloc[0]=='Batter' else 'catcher'
            for field in ['pitcher',actor]:
                levels=train[field].value_counts().loc[lambda n:n>=20].index.tolist()
                self.player_levels[field]={int(v):i for i,v in enumerate(sorted(levels))}
        self.names=self.base_names.copy()
        for field,levels in self.player_levels.items():self.names += [f'{field}:{v}' for v in levels]
        self.names += ['trajectory_residual']
    def location(self,f):
        x,z,d=self.sx.transform(f.plate_x),self.sz.transform(f.z_norm),self.sd.transform(f.distance_inches)
        pieces=[x,z,(x[:,:,None]*z[:,None,:]).reshape(len(f),-1)]
        for region in ['left','right','top','bottom','corner']:
            pieces.append(d*f.sector.eq(region).to_numpy()[:,None])
        pieces.append(np.column_stack([f.sector.eq(r) for r in ['left','right','top','corner']]).astype(float))
        return np.column_stack(pieces)
    def dense(self,f):
        loc=self.location(f);pieces=[loc];names=[f'location_{i}' for i in range(loc.shape[1])]
        def add(a,name):pieces.append(np.asarray(a)[:,None]);names.append(name)
        for balls in range(4):
            for strikes in range(3):
                if balls or strikes:add(f.balls.eq(balls)&f.strikes.eq(strikes),f'count_{balls}_{strikes}')
        add(f.own_inventory.eq(1),'last_challenge')
        for phase in [1,2]:add(f.phase.eq(phase),f'phase_{phase}')
        for inventory in [0,1]:
            other=f.def_inventory.where(f.role.eq('Batter'),f.bat_inventory)
            add(other.eq(inventory),f'other_inventory_{inventory}')
        for field in ['stand','p_throws']:add(f[field].eq('R'),field+'_R')
        for field in ['score_diff','outs_when_up','runners','season_day']:add(f[field],field)
        if self.type_speed:
            for ptype in self.types[1:]:add(f.pitch_type.eq(ptype),'pitch_'+ptype)
            speed=self.ss.transform(f.release_speed);pieces.append(speed);names += [f'speed_{i}' for i in range(speed.shape[1])]
        return np.column_stack(pieces).astype(float),names
    def transform(self,f,trajectory=True,override=None):
        raw,_=self.dense(f)
        pieces=[sparse.csr_matrix(np.column_stack([np.ones(len(f)),(raw-self.mean)/self.scale]))]
        for field,levels in self.player_levels.items():
            cols=f[field].map(levels).fillna(-1).to_numpy(dtype=int);valid=cols>=0
            pieces.append(sparse.csr_matrix((np.ones(valid.sum()),(np.flatnonzero(valid),cols[valid])),shape=(len(f),len(levels))))
        if trajectory:
            motion=f[self.feature].to_numpy() if override is None else np.asarray(override)
            loc=self.location(f)
            residual=(motion-np.column_stack([np.ones(len(f)),loc])@self.motion_beta)/self.motion_scale
            pieces.append(sparse.csr_matrix(residual[:,None]))
        return sparse.hstack(pieces,format='csr')


class RidgeLogit:
    def __init__(self,x,y,games,names,lam=10,player_start=None):
        self.x=x;self.y=np.asarray(y,dtype=float);self.games=np.asarray(games);self.names=names
        self.penalty=np.full(x.shape[1],lam,dtype=float);self.penalty[0]=0
        if player_start is not None:self.penalty[player_start:]=50
        if names[-1]=='trajectory_residual':self.penalty[-1]=lam
        initial=np.zeros(x.shape[1]);initial[0]=logit(np.clip(np.mean(y),1e-5,1-1e-5))
        def objective(beta):
            eta=x@beta;p=expit(eta)
            loss=np.sum(np.logaddexp(0,eta)-self.y*eta)+.5*np.sum(self.penalty*beta**2)
            grad=np.asarray(x.T@(p-self.y)).ravel()+self.penalty*beta
            return loss,grad
        fit=minimize(objective,initial,method='L-BFGS-B',jac=True,options=dict(maxiter=1500,ftol=1e-12,gtol=1e-6,maxcor=30))
        if not fit.success:raise ValueError('Logistic optimization failed: '+str(fit.message))
        self.beta=fit.x;self.p=expit(x@self.beta);self.iterations=fit.nit
        self.objective=fit.fun;self.gradient_max=float(np.max(np.abs(fit.jac)))
    def predict(self,x):return expit(x@self.beta)
    def influence(self,gradient):
        w=self.p*(1-self.p)
        def matvec(v):return np.asarray(self.x.T@(w*(self.x@v))).ravel()+self.penalty*v
        h=LinearOperator((len(self.beta),len(self.beta)),matvec=matvec)
        diagonal=np.asarray(self.x.power(2).T@w).ravel()+self.penalty
        pre=LinearOperator(h.shape,matvec=lambda v:v/np.maximum(diagonal,1e-10))
        u,info=cg(h,gradient,M=pre,rtol=1e-9,atol=1e-11,maxiter=5000)
        if info:raise ValueError(f'Influence Hessian solve failed ({info})')
        per_row=(self.x@u)*(self.y-self.p)
        return pd.Series(per_row).groupby(self.games).sum()


def risk_contrast(model,builder,test,lo,hi):
    xlo=builder.transform(test,override=lo);xhi=builder.transform(test,override=hi)
    plo,phi=model.predict(xlo),model.predict(xhi)
    individual=phi-plo;estimate=float(individual.mean())
    gradient=np.asarray(xhi.T@(phi*(1-phi))-xlo.T@(plo*(1-plo))).ravel()/len(test)
    train_if=model.influence(gradient)
    test_if=pd.Series(individual-estimate).groupby(test.game_pk.to_numpy()).sum()/len(test)
    var=len(train_if)/(len(train_if)-1)*np.square(train_if).sum()+len(test_if)/(len(test_if)-1)*np.square(test_if).sum()
    se=float(np.sqrt(var))
    return dict(estimate=estimate,se=se,ci_low=estimate-1.96*se,ci_high=estimate+1.96*se,
        evaluation_pitches=len(test),evaluation_games=test.game_pk.nunique(),training_pitches=len(model.y),training_games=len(train_if),
        mean_contrast_physical_units=float(np.mean(np.asarray(hi)-np.asarray(lo))),mde_80pct_pp=100*(1.96+.8416)*se),train_if,test_if


def paired_metrics(f,base,aug,seed=2202026):
    y=f.attempt.to_numpy();base=np.clip(base,1e-8,1-1e-8);aug=np.clip(aug,1e-8,1-1e-8)
    ll0=-(y*np.log(base)+(1-y)*np.log1p(-base));ll1=-(y*np.log(aug)+(1-y)*np.log1p(-aug))
    b0=(y-base)**2;b1=(y-aug)**2
    result=dict(pitches=len(f),games=f.game_pk.nunique(),attempts=int(y.sum()),base_logloss=ll0.mean(),trajectory_logloss=ll1.mean(),
        logloss_gain=(ll0-ll1).mean(),base_brier=b0.mean(),trajectory_brier=b1.mean(),brier_gain=(b0-b1).mean())
    grouped=pd.DataFrame(dict(game=f.game_pk.to_numpy(),n=np.ones(len(f)),ll_gain=ll0-ll1,brier_gain=b0-b1)).groupby('game').sum()
    rng=np.random.default_rng(seed)
    boot=rng.multinomial(len(grouped),np.ones(len(grouped))/len(grouped),size=2000)
    denominator=boot@grouped.n.to_numpy()
    for metric in ['ll_gain','brier_gain']:
        values=(boot@grouped[metric].to_numpy())/denominator
        prefix='logloss' if metric=='ll_gain' else 'brier'
        result[prefix+'_gain_ci_low'],result[prefix+'_gain_ci_high']=np.quantile(values,[.025,.975])
        est=grouped[metric].sum()/grouped.n.sum()
        influence=(grouped[metric]-est*grouped.n)/grouped.n.sum()
        se=np.sqrt(len(grouped)/(len(grouped)-1)*np.square(influence).sum())
        result[prefix+'_gain_se']=se
        if metric=='ll_gain':result['primary_normal_p']=2*norm.sf(abs(est/se)) if se else np.nan
    return result
