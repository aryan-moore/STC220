"""Transparent ratios and bounded linear associations; no player rankings."""
import numpy as np
import pandas as pd
from scipy.linalg import eigh

def component_cov(influence,frame):
    a=np.asarray(influence,float)
    if a.ndim==1: a=a[:,None]
    def one(keys):
        g=pd.factorize(pd.MultiIndex.from_frame(frame[keys]))[0]
        n=g.max()+1
        if n<2: return np.full((a.shape[1],a.shape[1]),np.nan)
        sums=np.zeros((n,a.shape[1]));np.add.at(sums,g,a)
        return sums.T@sums*n/(n-1)
    vg=one(['game_pk']);vb=one(['batter']);vi=one(['game_pk','batter'])
    return vg+vb-vi,vg,vb

def interval(estimate,influence,frame,factor=1):
    vt,vg,vb=component_cov(influence,frame)
    v=float(vt[0,0])*factor;g=float(vg[0,0])*factor;b=float(vb[0,0])*factor
    se=np.sqrt(max(v,g,b,0))
    return dict(estimate=float(estimate),se=se,ci_low=float(estimate)-1.96*se,ci_high=float(estimate)+1.96*se,
        se_two_way=np.sqrt(max(v,0)),se_game=np.sqrt(max(g,0)),se_batter=np.sqrt(max(b,0)),negative_two_way_variance=v<0,detectable_80=2.8*se)

def ratio(q,numerator,denominator):
    n=np.asarray(numerator,float);d=np.asarray(denominator,float)
    assert len(n)==len(q)==len(d) and d.sum()>0
    value=n.sum()/d.sum();influence=(n-value*d)/d.sum()
    return interval(value,influence,q),influence

METRICS=['adverse_per_called','adverse_per_strike','any_error_per_called','realized_correction','inventory_correction','inventory_attempt','no_inventory','weighted_correction','signed_weighted_correction']
def metric(q,name):
    one=np.ones(len(q));ad=q.adverse.to_numpy(float);available=q.available.to_numpy(float)
    if name=='adverse_per_called': return ad,one
    if name=='adverse_per_strike': return ad,q.human_call.eq('S').to_numpy(float)
    if name=='any_error_per_called': return q.error.to_numpy(float),one
    if name=='realized_correction': return ad*q.corrected,ad
    if name=='inventory_correction': return ad*available*q.corrected,ad*available
    if name=='inventory_attempt': return ad*available*q.attempt,ad*available
    if name=='no_inventory': return ad*(1-available),ad
    weight=q.run_stake.to_numpy() if name=='weighted_correction' else q.run_stake_signed.to_numpy()
    return ad*weight*q.corrected,ad*weight

def summarize(q,group='height_group'):
    rows=[];contrasts=[];infs={};est={}
    levels=['Small','Middle','Large'] if group=='height_group' else ['R','L']
    for level in levels:
        s=q[q[group].eq(level)]
        if not len(s): continue
        for name in METRICS:
            n,d=metric(s,name)
            if np.sum(d)<=0: continue
            r,inf=ratio(s,n,d);full=np.zeros(len(q));full[np.flatnonzero(q[group].eq(level))]=inf
            infs[name,level]=full;est[name,level]=r['estimate']
            rows.append(dict(group_variable=group,group=level,metric=name,numerator=float(np.sum(n)),denominator=float(np.sum(d)),n=len(s),adverse=int(s.adverse.sum()),attempts=int((s.adverse*s.attempt).sum()),corrected=int((s.adverse*s.corrected).sum()),games=s.game_pk.nunique(),batters=s.batter.nunique(),**r))
    for name in METRICS:
        if (name,levels[-1]) not in infs: continue
        diff=est[name,levels[-1]]-est[name,levels[0]]
        r=interval(diff,infs[name,levels[-1]]-infs[name,levels[0]],q)
        contrasts.append(dict(group_variable=group,comparison=levels[-1]+' minus '+levels[0],metric=name,**r))
    return pd.DataFrame(rows),pd.DataFrame(contrasts)

def decompose(q):
    a=q[q.adverse.eq(1)].copy()
    a['category']=np.select([a.corrected.eq(1),a.attempt.eq(1)&a.corrected.eq(0),a.available.eq(0),a.attempt.eq(0)&a.available.eq(1)],
        ['Corrected by ABS','Challenged, not overturned','No inventory','No challenge; inventory present'],default='Other / unknown')
    counts=a.groupby(['height_group','category']).size().unstack(fill_value=0).reindex(index=['Small','Middle','Large'],columns=['Corrected by ABS','No challenge; inventory present','No inventory','Challenged, not overturned','Other / unknown'],fill_value=0)
    return counts.reset_index(),a

class Design:
    def __init__(self,tr):
        self.cat=['boundary','stand','family','p_throws','count','phase','outs_when_up','bases','score_bin','home','month','starter']
        self.levels={k:sorted(set(tr[k].fillna('Missing').astype(str))|{'Missing'}) for k in self.cat}
        self.speed=float(tr.release_speed.median())
        self.center=float(tr.zone_inches.median())
    def matrix(self,q,target='group',inventory=False,raw=False):
        a=[np.ones(len(q))];names=['Intercept']
        if target=='group':
            a += [q.height_group.eq(v).to_numpy(float) for v in ['Middle','Large']];names+=['Middle minus Small','Large minus Small']
        elif target=='height': a += [(q.zone_inches-self.center).to_numpy()];names+=['Zone height per inch']
        else: a += [q.stand.eq('L').to_numpy(float)];names+=['L minus R']
        if raw:return np.column_stack(a),names
        if target=='hand':
            a += [(q.zone_inches-self.center).to_numpy()];names+=['zone_height_nuisance']
        cats=self.cat+(['bat_inventory'] if inventory else [])
        for k in cats:
            if k=='stand' and target=='hand':continue
            levels=['0.0','1.0','2.0'] if k=='bat_inventory' else self.levels[k]
            v=q[k].fillna('Missing').astype(str);v=v.where(v.isin(levels),'Missing')
            for level in levels[1:]:
                a.append(v.eq(level).to_numpy(float));names.append(k+'='+level)
        d=q.distance.clip(-6,6).to_numpy()/3
        x=q.x_in.clip(-24,24).to_numpy()/12;z=(q.z_norm.clip(-1,2)-.5).to_numpy()
        a += [d,d*d,x,x*x,z,z*z,(q.release_speed.fillna(self.speed).to_numpy()-self.speed)/10,q.release_speed.isna().to_numpy(float)]
        names += ['distance3','distance3sq','x_in12','x_in12sq','z_relative','z_relative_sq','velocity10','missing_velocity']
        for knot in [-3,-1,0,1,3]:
            a.append(np.maximum(d-knot/3,0));names.append('distance_hinge'+str(knot))
        for boundary in ['Lower','Upper','Inside','Outside']:
            a.append(d*q.boundary.eq(boundary).to_numpy());names.append('distance_by_'+boundary)
        return np.column_stack(a),names

def fit(q,design,outcome,target='group',inventory=False,model='Context',fe=False,raw=False):
    x,names=design.matrix(q,target,inventory,raw);y=q[outcome].to_numpy(float);n=len(q)
    groups=0
    if fe:
        g=pd.factorize(q.pitcher)[0];ng=np.bincount(g);groups=len(ng)
        x=x.copy();y=y-np.bincount(g,weights=y)[g]/ng[g]
        for j in range(x.shape[1]):x[:,j]-=np.bincount(g,weights=x[:,j])[g]/ng[g]
    xx=x.T@x;val,vec=eigh(xx);good=val>max(val.max(),1)*1e-10
    inv=(vec[:,good]/val[good])@vec[:,good].T;rank=int(good.sum())
    b=inv@(x.T@y);res=y-x@b;rows=[]
    factor=(n-1)/(n-rank-groups)
    nterms=2 if target=='group' else 1
    for j in range(1,nterms+1):
        estimable=np.linalg.norm((np.eye(len(names))-inv@xx)[:,j])<1e-6
        if not estimable:raise ValueError('Nonestimable target '+names[j])
        r=interval(b[j],(x@inv[:,j])*res,q,factor)
        # FE predictions recover the original outcome scale, including fitted pitcher means.
        pred=x@b
        if fe:pred+=q.groupby('pitcher')[outcome].transform('mean').to_numpy()
        rows.append(dict(model=model,outcome=outcome,target=target,term=names[j],n=n,events=int(q[outcome].sum()),games=q.game_pk.nunique(),batters=q.batter.nunique(),pitchers=q.pitcher.nunique(),rank=rank,parameters=len(names),condition=float(val[good].max()/val[good].min()),outside_probability_range=int(((pred<0)|(pred>1)).sum()),**r))
    return pd.DataFrame(rows)

def logistic_standardization(q,design,outcome,inventory=False):
    """Fixed weak-ridge logit diagnostic, pooled covariate target, group contrast.

    Ridge=1 prevents separation in sparse nuisance categories; it is not tuned.
    Sandwich intervals condition on that penalty and ignore shrinkage bias.
    """
    from scipy.special import expit
    from scipy.linalg import solve
    x,names=design.matrix(q,'group',inventory);y=q[outcome].to_numpy(float)
    penalty=np.ones(x.shape[1]);penalty[0]=0
    b=np.zeros(x.shape[1]);b[0]=np.log((y.mean()+1e-6)/(1-y.mean()+1e-6))
    def objective(beta):return np.logaddexp(0,x@beta).sum()-y@(x@beta)+.5*np.sum(penalty*beta*beta)
    converged=False
    for iteration in range(100):
        p=expit(x@b);w=p*(1-p)
        h=x.T@(w[:,None]*x)+np.diag(penalty)
        step=solve(h,x.T@(y-p)-penalty*b,assume_a='pos')
        old=objective(b);scale=1.
        while objective(b+scale*step)>old+1e-9 and scale>1e-7:scale*=.5
        b+=scale*step
        if np.max(np.abs(scale*step))<1e-7:converged=True;break
    assert converged,'Weak-ridge logistic did not converge'
    p=expit(x@b);h=x.T@((p*(1-p))[:,None]*x)+np.diag(penalty)
    x0=x.copy();x1=x.copy();x0[:,1:3]=0;x1[:,1:3]=0;x1[:,2]=1
    p0=expit(x0@b);p1=expit(x1@b)
    grad=(x1*(p1*(1-p1))[:,None]-x0*(p0*(1-p0))[:,None]).mean(axis=0)
    influence=(x@solve(h,grad,assume_a='pos'))*(y-p)
    r=interval(float((p1-p0).mean()),influence,q)
    return pd.DataFrame([dict(outcome=outcome,n=len(q),events=int(y.sum()),penalty=1.,iterations=iteration+1,converged=converged,small_standardized=float(p0.mean()),large_standardized=float(p1.mean()),**r)])

def common_standardization(q):
    """Correction means in identical coarse opportunities; pooled weights fixed."""
    a=q[q.adverse.eq(1)].copy()
    a['dbin']=pd.cut(a.distance,[.5,1,2,3,6,np.inf],right=True).astype(str)
    a['two_strike']=a.strikes.eq(2).astype(int)
    keys=['boundary','dbin','two_strike','available']
    c=a.groupby(keys+['height_group']).agg(n=('game_pk','size'),games=('game_pk','nunique'))
    ns=c.n.unstack('height_group').reindex(columns=['Small','Middle','Large']).fillna(0)
    gs=c.games.unstack('height_group').reindex(columns=['Small','Middle','Large']).fillna(0)
    keep=ns.ge(10).all(axis=1)&gs.ge(3).all(axis=1)
    table=pd.concat([ns.add_prefix('n_'),gs.add_prefix('games_')],axis=1);table['retained']=keep
    a=a[pd.MultiIndex.from_frame(a[keys]).isin(table.index[keep])].copy().reset_index(drop=True)
    if a.empty:return pd.DataFrame(),pd.DataFrame(),table.reset_index(),a
    a['cell']=pd.factorize(pd.MultiIndex.from_frame(a[keys]))[0]
    weights=a.groupby('cell').size()/len(a);rows=[];inf={};est={}
    for level in ['Small','Middle','Large']:
        mask=a.height_group.eq(level);s=a[mask].copy()
        means=s.groupby('cell').corrected.mean();ns=s.groupby('cell').size()
        b=float(weights@means);score=(s.corrected-s.cell.map(means))*s.cell.map(weights/ns)
        full=np.zeros(len(a));full[mask]=score
        inf[level]=full;est[level]=b
        rows.append(dict(group=level,n=len(s),events=int(s.corrected.sum()),cells=len(weights),effective_n=float(1/np.square(s.cell.map(weights/ns)).sum()),**interval(b,score,s)))
    diff=interval(est['Large']-est['Small'],inf['Large']-inf['Small'],a)
    return pd.DataFrame(rows),pd.DataFrame([dict(comparison='Large minus Small',**diff)]),table.reset_index(),a
