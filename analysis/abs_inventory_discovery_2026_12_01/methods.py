"""Generalized FE associations with game/actor/team dependence diagnostics."""
from common import *
from scipy import sparse
from scipy.linalg import eigh
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
import patsy

BROAD_CONTRASTS=base.CONTRASTS
def exposure(q,mode='broad'):
    if mode=='broad':
        x=np.column_stack([q.bat_inventory.eq(0),q.bat_inventory.eq(2),q.def_inventory.eq(0),q.def_inventory.eq(2)]).astype(float)
        return x,base.TERMS.copy(),BROAD_CONTRASTS
    last=q.own_inventory.eq(1).to_numpy(float)
    if mode=='interaction':
        x=np.column_stack([last,last*q.inning.ge(7).to_numpy(float)])
        return x,['last','last_late'],{'early_1_vs_2':[1,0],'late_1_vs_2':[1,1],'late_minus_early':[0,1]}
    if mode=='inning':
        x=np.column_stack([last*q.inning.eq(k).to_numpy(float) for k in range(1,10)])
        return x,[f'last_inning{k}' for k in range(1,10)],{f'inning{k}_1_vs_2':np.eye(9)[k-1] for k in range(1,10)}
    return last[:,None],['last'],{'own_1_vs_2':[1]}

def design(q,mode='broad',geometry=False,pa=False):
    x,names,contrasts=exposure(q,mode);pieces=[x];ne=x.shape[1]
    def add(v,n):pieces.append(np.asarray(v,float)[:,None]);names.append(n)
    cats=['inning','outs_when_up','bases','score','month','team','stand','p_throws']
    if not pa:cats+=['count_stand']
    if mode!='broad':cats+=['other_inventory']
    for c in cats:
        v=q[c].fillna('Missing').astype(str)
        for k in sorted(v.unique())[1:]:add(v.eq(k),c+'='+k)
    height=q.sz_top-q.sz_bot
    for n,v in [('starter',q.starter),('workload100',q.workload/100),('workload100sq',(q.workload/100)**2),('zone_height',height.fillna(2)),('zone_height_missing',height.isna())]:add(v,n)
    if not pa:
        add(q.pa_pitch/10,'pa_pitch10');add((q.pa_pitch/10)**2,'pa_pitch10sq')
    if geometry:
        # Fixed knots and bounds, unaffected by current challenge labels.
        x0=np.clip(q.plate_x.to_numpy(float),-2.5,2.5);z=np.clip(q.z_norm.to_numpy(float),-.75,1.75)
        bx=np.asarray(patsy.bs(x0,knots=[-1,-.5,0,.5,1],degree=3,include_intercept=False,lower_bound=-2.5,upper_bound=2.5))
        bz=np.asarray(patsy.bs(z,knots=[0,.25,.5,.75,1],degree=3,include_intercept=False,lower_bound=-.75,upper_bound=1.75))
        b=np.column_stack([bx,bz,(bx[:,:,None]*bz[:,None,:]).reshape(len(q),-1)])
        pieces.append(b);names += ['location_'+str(j) for j in range(b.shape[1])]
        # Explicit boundary geometry augments tensor splines near the discontinuous ABS ruling.
        d=q['margin' if mode!='broad' else 'distance'].clip(-12,12).to_numpy(float)/12
        add(d,'margin');add((d>0),'margin_positive')
        for knot in [-6,-3,-1,-.5,0,.5,1,3,6]:add(np.maximum(d-knot/12,0),'margin_hinge'+str(knot))
        for c in ['sector','pitch_type']:
            v=q[c].fillna('Missing').astype(str)
            for k in sorted(v.unique())[1:]:add(v.eq(k),c+'='+k)
        speed=(q.release_speed.fillna(90)-90)/10
        add(speed,'velocity');add(speed**2,'velocity_sq');add(q.release_speed.isna(),'velocity_missing')
    return np.column_stack(pieces),names,contrasts,ne

def grouped_cov(score,group,correction=1):
    g,n,ix=base.grouper(group);s=g.T@score
    if len(n)<2:return np.full((score.shape[1],score.shape[1]),np.nan),s
    return s.T@s*len(n)/(len(n)-1)*correction,s

def fit(q,outcomes,mode='broad',geometry=False,pa=False,groups=('pitcher','batter'),label='',scores=False):
    q=q.replace({np.inf:np.nan,-np.inf:np.nan}).dropna(subset=outcomes).reset_index(drop=True)
    x,names,contrasts,ne=design(q,mode,geometry,pa)
    n,p=x.shape
    block0=np.column_stack([x,q[outcomes].to_numpy(float)])
    if len(groups)==2:
        block,ad=base.absorb(block0,[q[g] for g in groups])
    else:
        # Exact joint FE projection for the optional three-player sensitivity.
        gs=[base.grouper(q[g]) for g in groups]
        dd=sparse.hstack([g for g,_,_ in gs],format='csr')
        valfe,vecfe=eigh((dd.T@dd).toarray())
        goodfe=valfe>max(valfe.max(),1)*1e-10
        coef=(vecfe[:,goodfe]/valfe[goodfe])@(vecfe[:,goodfe].T@(dd.T@block0))
        block=block0-dd@coef
        err=max(float(np.max(abs((g.T@block)/counts[:,None]))) for g,counts,_ in gs)
        assert err<1e-6,err
        ad=dict(algorithm='Exact joint sparse dummy projection',fe_levels=[len(c) for _,c,_ in gs],error=err)
    xx=block[:,:p];y=block[:,p:]
    gram=xx.T@xx;val,vec=eigh(gram);good=val>max(val.max(),1)*1e-10
    inv=(vec[:,good]/val[good])@vec[:,good].T
    beta=inv@(xx.T@y);res=y-xx@beta
    correction=(n-1)/(n-sum(ad['fe_levels'])-int(good.sum()))
    if correction<=0:raise ValueError('Insufficient residual df')
    rows=[];detail={}
    df=min(q.game_pk.nunique(),q.actor.nunique())-1
    for contrast,cv in contrasts.items():
        v=np.r_[cv,np.zeros(p-ne)]
        if np.linalg.norm(v-inv@gram@v)>1e-5:
            for o in outcomes:rows.append(dict(model=label,contrast=contrast,outcome=o,status='Not identified'))
            continue
        b=v@beta;score=(xx@(inv@v))[:,None]*res
        vg,sg=grouped_cov(score,q.game_pk,correction)
        va,sa=grouped_cov(score,q.actor,correction)
        vi,si=grouped_cov(score,pd.MultiIndex.from_frame(q[['game_pk','actor']]),correction)
        vt,st=grouped_cov(score,q.team,correction)
        two=vg+va-vi
        se=np.sqrt(np.maximum.reduce([np.diag(vg),np.diag(va),np.diag(two)]))
        seteam=np.sqrt(np.diag(vt));semore=np.maximum(se,seteam)
        for j,o in enumerate(outcomes):
            rare=len(set(q[o]))<=2 and q[o].isin([0,1]).all() and min(q[o].sum(),len(q)-q[o].sum())<20
            valid=not rare and min(q.game_pk.nunique(),q.actor.nunique())>=20 and se[j]>0
            critical=t.ppf(.975,df);teamdf=q.team.nunique()-1
            rows.append(dict(model=label,contrast=contrast,outcome=o,estimate=b[j],se=se[j],ci_low=b[j]-critical*se[j] if valid else np.nan,ci_high=b[j]+critical*se[j] if valid else np.nan,p_value=2*t.sf(abs(b[j]/se[j]),df) if valid else np.nan,se_game=np.sqrt(vg[j,j]),se_actor=np.sqrt(va[j,j]),se_two_way=np.sqrt(max(two[j,j],0)),se_team=seteam[j],team_ci_low=b[j]-t.ppf(.975,teamdf)*semore[j],team_ci_high=b[j]+t.ppf(.975,teamdf)*semore[j],team_p_value=2*t.sf(abs(b[j]/semore[j]),teamdf),n=n,events=q[o].sum() if q[o].isin([0,1]).all() else np.nan,games=q.game_pk.nunique(),actors=q.actor.nunique(),teams=q.team.nunique(),df=df,parameters=int(good.sum()),fe_upper=sum(ad['fe_levels']),condition=val[good].max()/val[good].min(),status='Estimated' if valid else 'Rare or degenerate; descriptive only'))
        if scores:detail[contrast]=dict(outcomes=outcomes,estimate=b,game_scores=sg,actor_scores=sa,team_scores=st,game_ids=np.sort(q.game_pk.unique()),actor_ids=np.sort(q.actor.unique()),team_ids=np.sort(q.team.unique()),correction=correction)
    return pd.DataFrame(rows),detail,dict(absorption=ad,n=n,names=names,rank=int(good.sum()))

def adjust(f):
    f=f.copy();valid=f.p_value.notna()
    for method,name in [('fdr_bh','q_bh'),('holm','p_holm')]:
        f[name]=np.nan;f.loc[valid,name]=multipletests(f.loc[valid,'p_value'],method=method)[1]
    valid=f.team_p_value.notna()
    f['q_bh_team']=np.nan;f.loc[valid,'q_bh_team']=multipletests(f.loc[valid,'team_p_value'],method='fdr_bh')[1]
    return f
