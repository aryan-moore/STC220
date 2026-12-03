"""Multiway absorption, clustered contrasts and declared outcome families."""
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.linalg import eigh
from scipy.stats import t
from statsmodels.stats.multitest import multipletests

LOCATION=['outside2','edge2','in_zone','heart','far_outside','abs_x_inches','x_batter_in','z_center_inches','low','high']
CHOICE=['fastball','breaking','offspeed','type_FF','type_SI','type_FC','type_SL','type_ST','type_CU','type_CH']
PHYSICAL=['speed','spin','arm_side_move','vertical_move','release_arm_side','release_height','extension_inches','haa_arm_side','vaa_deg']
ALL=LOCATION+CHOICE+PHYSICAL
BINARY=set(LOCATION[:5]+['low','high']+CHOICE)
KEY_OUT=['outside2','in_zone','fastball','breaking','offspeed','speed','spin','arm_side_move','vertical_move']
BOUNDS={'outside2':.01,'edge2':.01,'in_zone':.01,'heart':.01,'far_outside':.01,'abs_x_inches':.3,'x_batter_in':.3,'z_center_inches':.3,'low':.01,'high':.01,**{c:.02 for c in CHOICE},'speed':.3,'spin':30.,'arm_side_move':.3,'vertical_move':.3,'release_arm_side':.25,'release_height':.25,'extension_inches':.25,'arm_angle':.5,'haa_arm_side':.1,'vaa_deg':.1}
TERMS=['bat_0_vs_1','bat_2_vs_1','def_0_vs_1','def_2_vs_1']
CONTRASTS={'bat_0_vs_1':[1,0,0,0],'bat_1_vs_2':[0,-1,0,0],'bat_0_vs_2':[1,-1,0,0],'def_0_vs_1':[0,0,1,0],'def_1_vs_2':[0,0,0,-1],'def_0_vs_2':[0,0,1,-1]}

def codes(x):return pd.factorize(x,sort=True)[0]
def grouper(x):
    c=codes(x);n=c.max()+1
    a=sparse.csr_matrix((np.ones(len(c)),(np.arange(len(c)),c)),shape=(len(c),n))
    count=np.asarray(a.sum(axis=0)).ravel()
    return a,count,c
def absorb(a,groups,tol=1e-9,maxiter=2000):
    """Exact two-FE Schur complement; alternate only for higher-way designs."""
    b=np.array(a,dtype=float,order='C',copy=True)
    gs=[grouper(g) for g in groups]
    if len(gs)==2:
        # Eliminate the larger FE block and solve the small batter-FE Schur system.
        # This also handles disconnected components without slow projection convergence.
        if len(gs[0][1])<len(gs[1][1]):gs=gs[::-1]
        ga,na,ca=gs[0];gb,nb,cb=gs[1]
        amean=(ga.T@b)/na[:,None]
        b-=amean[ca]
        cross=ga.T@gb
        weighted=cross.multiply(1/na[:,None])
        schur=np.diag(nb)-(cross.T@weighted).toarray()
        vals,vec=eigh(schur)
        good=vals>max(vals.max(),1)*1e-11
        rhs=gb.T@b
        coef=(vec[:,good]/vals[good])@(vec[:,good].T@rhs)
        b-=coef[cb]
        b+=((cross@coef)/na[:,None])[ca]
        error=max(float(np.max(np.abs((g.T@b)/n[:,None]))) for g,n,c in gs)
        if error>1e-6:raise RuntimeError(f'Schur absorption residual {error}')
        return b,dict(iterations=1,error=error,fe_levels=[len(n) for g,n,c in gs],algorithm='Exact Schur complement')
    error=np.inf
    for it in range(maxiter):
        error=0.
        for g,n,c in gs:
            means=(g.T@b)/n[:,None]
            error=max(error,float(np.max(np.abs(means))))
            b-=means[c]
        if error<tol:break
    else:raise RuntimeError(f'Absorption failed: {error}')
    return b,dict(iterations=it+1,error=error,fe_levels=[len(n) for g,n,c in gs])

def make_design(q,with_type=False,interaction=False):
    arr=[q.bat_inventory.eq(0).to_numpy(float),q.bat_inventory.eq(2).to_numpy(float),q.def_inventory.eq(0).to_numpy(float),q.def_inventory.eq(2).to_numpy(float)]
    names=TERMS.copy()
    cats=['count_stand','inning','outs_when_up','bases','score','month','batting_team','stand']
    if with_type:cats+=['pitch_type']
    for c in cats:
        v=q[c].fillna('Missing').astype(str)
        for level in sorted(v.unique())[1:]:
            arr.append(v.eq(level).to_numpy(float));names.append(c+'='+level)
    vals=[('starter',q.starter),('workload100',q.workload/100),('workload100sq',(q.workload/100)**2),('pa_pitch10',q.pa_pitch/10),('pa_pitch10sq',(q.pa_pitch/10)**2),('zone_height',q.sz_top-q.sz_bot)]
    if interaction:
        for j in [0,1]:
            for k in [2,3]:vals.append((names[j]+':'+names[k],arr[j]*arr[k]))
    for n,v in vals:arr.append(np.asarray(v,float));names.append(n)
    return np.column_stack(arr),names

def clustered(scores,q,df_correction=1.):
    ans=[];sums=[]
    for g in [q.game_pk,q.pitcher,q.pitcher_game]:
        a,n,c=grouper(g);s=a.T@scores
        ans.append(s.T@s*(len(n)/(len(n)-1))*df_correction);sums.append(s)
    return ans[0]+ans[1]-ans[2],ans[0],ans[1],sums

def fit(q,outcomes,groups,with_type=False,label='',keep_scores=False):
    q=q.reset_index(drop=True)
    ok=np.isfinite(q[outcomes].to_numpy(float)).all(axis=1)
    q=q[ok].reset_index(drop=True)
    x,names=make_design(q,with_type)
    n,p=x.shape
    block,diag=absorb(np.column_stack([x,q[outcomes].to_numpy(float)]),[q[g] for g in groups])
    x=block[:,:p];y=block[:,p:]
    xx=x.T@x;vals,vec=eigh(xx)
    good=vals>max(1,vals.max())*1e-10
    inv=(vec[:,good]/vals[good])@vec[:,good].T
    beta=inv@(x.T@y);res=y-x@beta
    rank=int(good.sum())
    # Sum of FE levels overcounts overlap and is conservative for CR1 here.
    df_fe=sum(diag['fe_levels'])
    correction=(n-1)/(n-df_fe-rank)
    critical=t.ppf(.975,min(q.game_pk.nunique(),q.pitcher.nunique())-1)
    df=min(q.game_pk.nunique(),q.pitcher.nunique())-1
    rows=[];information=[];details={}
    for name,v0 in CONTRASTS.items():
        v=np.r_[v0,np.zeros(p-4)]
        projection=float(np.linalg.norm(v-inv@xx@v))
        if projection>1e-5:raise ValueError(f'Not identified: {label} {name} {projection}')
        b=v@beta
        linear=x@(inv@v)
        score=linear[:,None]*res
        cov,vg,vp,sums=clustered(score,q,correction)
        se2=np.sqrt(np.maximum(0,np.diag(cov)))
        seg=np.sqrt(np.maximum(0,np.diag(vg)))
        sep=np.sqrt(np.maximum(0,np.diag(vp)))
        se=np.maximum.reduce([se2,seg,sep])
        # FWL information concentration, useful when nominal n is misleading.
        info=linear**2
        c=q.groupby('game_pk').indices
        bygame=np.array([info[ix].sum() for ix in c.values()]);bygame/=bygame.sum()
        information.append(dict(model=label,contrast=name,pitches=n,games=q.game_pk.nunique(),effective_games_information=1/np.sum(bygame**2),largest_game_information=bygame.max(),negative_covariance_eigenvalues=int((np.linalg.eigvalsh(cov)<-1e-10).sum())))
        for j,outcome in enumerate(outcomes):
            bound=BOUNDS.get(outcome,np.nan)
            lo,hi=b[j]-critical*se[j],b[j]+critical*se[j]
            rows.append(dict(model=label,contrast=name,outcome=outcome,estimate=b[j],se=se[j],se_two_way=se2[j],se_game=seg[j],se_pitcher=sep[j],ci_low=lo,ci_high=hi,p_value=2*t.sf(abs(b[j]/se[j]),df) if se[j]>0 else 1.,pitches=n,games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),fe_groups=df_fe,rank=rank,condition=vals[good].max()/vals[good].min(),df=df,bound=bound,within_materiality=lo>-bound and hi<bound))
        if keep_scores:
            details[name]=dict(estimate=b,game_scores=sums[0],pitcher_scores=sums[1],intersection_scores=sums[2],covariance=cov,game_covariance=vg,pitcher_covariance=vp,correction=correction,outcomes=outcomes,game_ids=np.array(sorted(q.game_pk.unique())),pitcher_ids=np.array(sorted(q.pitcher.unique())))
    diag.update(n=n,rank=rank,df_fe=df_fe,names=names,condition=vals[good].max()/vals[good].min())
    return pd.DataFrame(rows),pd.DataFrame(information),diag,details

def holm(f,mask=None):
    f=f.copy()
    if mask is None:mask=np.ones(len(f),bool)
    f['p_holm']=np.nan
    f.loc[mask,'p_holm']=multipletests(f.loc[mask,'p_value'],method='holm')[1]
    # Bonferroni simultaneous intervals are deliberately simple and auditable.
    k=int(np.sum(mask))
    crit=t.ppf(1-.05/(2*k),f.loc[mask,'df'])
    f.loc[mask,'sim_low']=f.loc[mask,'estimate']-crit*f.loc[mask,'se']
    f.loc[mask,'sim_high']=f.loc[mask,'estimate']+crit*f.loc[mask,'se']
    return f
