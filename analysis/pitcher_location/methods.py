"""Fixed-effect linear associations and dependence-aware event matching."""
import numpy as np
import pandas as pd
from scipy.linalg import eigh
from scipy.stats import t
OUTCOMES=['outside2','edge2','horizontal_outside2','vertical_outside2','corner_outside2','abs_x_inches','z_norm','distance','far_outside','deep_inside']
CELL=['inning','count','family','stand','score_bin','starter']
def codes(s):return pd.factorize(s,sort=True)[0]
def demean(a,group):
    a=np.asarray(a,dtype=float);g=codes(group);n=np.bincount(g);v=a.copy()
    if v.ndim==1:return v-np.bincount(g,weights=v)[g]/n[g]
    for j in range(v.shape[1]):v[:,j]-=(np.bincount(g,weights=v[:,j])/n)[g]
    return v
def support(f,strict=True):
    q=f[f.bat_inventory.isin([0,1])].copy();flow=[]
    for iteration in range(50):
        before=len(q)
        n=q.groupby(CELL+['bat_inventory'],dropna=False).agg(n=('game_pk','size'),games=('game_pk','nunique')).unstack('bat_inventory').fillna(0)
        if not len(n) or not {0.,1.}<=set(n['n'].columns):return q.iloc[:0],pd.DataFrame(flow)
        keep=(n['n'][0].ge(10)&n['n'][1].ge(10)&n.games[0].ge(5)&n.games[1].ge(5))
        q=q[pd.MultiIndex.from_frame(q[CELL]).isin(n.index[keep])]
        if strict and len(q):
            c=q.groupby(['pitcher_game','bat_inventory']).size().unstack(fill_value=0).reindex(columns=[0.,1.],fill_value=0)
            q=q[q.pitcher_game.isin(c.index[c.min(axis=1).ge(5)])]
        flow.append(dict(iteration=iteration,pitches=len(q),zero=int(q.bat_inventory.eq(0).sum()),one=int(q.bat_inventory.eq(1).sum())))
        if len(q)==before or not len(q):break
    else:raise AssertionError('Support iteration did not converge')
    return q,pd.DataFrame(flow)
class Design:
    def __init__(self,tr,no_type=False):
        self.cat=['count','inning','stand','outs_when_up','bases','score','month','batting_team','def_inventory']
        if not no_type:self.cat+=['pitch_type']
        self.levels={k:sorted(set(tr[k].fillna('Missing').astype(str))|{'Missing'}) for k in self.cat}
    def transform(self,q):
        arrays=[q.bat_inventory.eq(0).to_numpy(float),q.bat_inventory.eq(2).to_numpy(float)];names=['zero_vs_one','two_vs_one']
        for k in self.cat:
            v=q[k].fillna('Missing').astype(str);v=v.where(v.isin(self.levels[k]),'Missing')
            for level in self.levels[k][1:]:arrays.append(v.eq(level).to_numpy(float));names.append(k+'='+level)
        arrays += [q.starter.to_numpy(float),q.workload.to_numpy(float)/100,(q.workload.to_numpy(float)/100)**2,(q.sz_top-q.sz_bot).to_numpy(float)]
        names += ['starter','workload100','workload100sq','zone_height']
        return np.column_stack(arrays),names
def cluster_cov(influence,q,correction=1.):
    def get(group):
        c=codes(group);n=c.max()+1
        if n<2:raise ValueError('Too few clusters')
        sums=np.zeros((n,influence.shape[1]));np.add.at(sums,c,influence)
        return sums.T@sums*n/(n-1)*correction
    vg=get(q.game_pk);vp=get(q.pitcher);vi=get(pd.MultiIndex.from_frame(q[['game_pk','pitcher']]))
    return vg+vp-vi,vg,vp
def fit_fe(q,design,group,outcomes=OUTCOMES):
    x,names=design.transform(q);y=q[outcomes].to_numpy(float)
    x=demean(x,q[group]);y=demean(y,q[group]);g=q[group].nunique();n=len(q)
    xx=x.T@x;val,vec=eigh(xx);tol=max(val.max(),1)*1e-10;good=val>tol
    inv=(vec[:,good]/val[good])@vec[:,good].T;beta=inv@(x.T@y);res=y-x@beta
    rank=int(good.sum());factor=(n-1)/(n-g-rank)
    rows=[]
    for term in [0,1]:
        projection=np.linalg.norm((np.eye(len(names))-inv@xx)[:,term])
        if projection>1e-5:continue
        influence=(x@inv[:,term])[:,None]*res
        cov,cg,cp=cluster_cov(influence,q,factor)
        for j,outcome in enumerate(outcomes):
            variance=float(cov[j,j]);se=np.sqrt(max(variance,0));b=beta[term,j]
            rows.append(dict(term=names[term],outcome=outcome,estimate=b,se=se,se_game=np.sqrt(max(cg[j,j],0)),se_pitcher=np.sqrt(max(cp[j,j],0)),ci_low=b-1.96*se,ci_high=b+1.96*se,pitches=n,games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),fe_groups=g,rank=rank,negative_cluster_variance=variance<0,condition=float(val[good].max()/val[good].min()),detectable_80=2.8*se))
    return pd.DataFrame(rows)
def raw_effects(q,outcomes=OUTCOMES):
    s=q[q.bat_inventory.isin([0,1])];z=s.bat_inventory.eq(0).to_numpy();rows=[]
    for y in outcomes:
        values=s[y].to_numpy();a=values[z].mean();b=values[~z].mean()
        influence=np.where(z,(values-a)/z.sum(),-(values-b)/(~z).sum())[:,None]
        cov,cg,cp=cluster_cov(influence,s);se=np.sqrt(max(cov[0,0],0));d=a-b
        rows.append(dict(term='zero_vs_one',outcome=y,estimate=d,se=se,se_game=np.sqrt(cg[0,0]),se_pitcher=np.sqrt(cp[0,0]),ci_low=d-1.96*se,ci_high=d+1.96*se,pitches=len(s),games=s.game_pk.nunique(),pitchers=s.pitcher.nunique(),fe_groups=0,rank=2,negative_cluster_variance=cov[0,0]<0,condition=1,detectable_80=2.8*se))
    return pd.DataFrame(rows)

def build_events(p,f,k):
    """Exact delivered slots: never bridge a substitution, half or missing geometry."""
    rows=[];flows=[]
    for game,s in p.groupby('game_pk',sort=False):
        s=s[s.inning.le(9)&s.delivered].sort_values('order').reset_index(drop=True)
        anchors=np.flatnonzero(s.is_overturned.notna())
        for i in anchors:
            a=s.iloc[i]
            if a.challenging_player_type!='batter':continue
            event_type='exhaustion' if a.is_overturned==0 and a.bat_inventory==1 else ('first_loss' if a.is_overturned==0 and a.bat_inventory==2 else ('success_one' if a.is_overturned==1 and a.bat_inventory==1 else 'other'))
            if event_type=='other':continue
            reason='retained'
            if i<k or i+k>=len(s):reason='insufficient_game_window'
            else:
                win=s.iloc[i-k:i+k+1]
                if not win.half.eq(a.half).all():reason='half_inning_boundary'
                elif not win.pitcher.eq(a.pitcher).all():reason='pitcher_change'
                elif ((anchors>=i-k)&(anchors<=i+k)).sum()>1:reason='other_challenge_in_window'
                elif not win.eligible.all():reason='untracked_or_excluded_pitch'
            flows.append(dict(k=k,event_type=event_type,reason=reason,game_pk=game))
            if reason!='retained':continue
            obs=s.iloc[np.r_[np.arange(i-k,i),np.arange(i+1,i+k+1)]].copy()
            obs['rel']=np.r_[np.arange(-k,0),np.arange(1,k+1)]
            assert (obs.bat_inventory.eq(0) if event_type=='exhaustion' else obs.bat_inventory.eq(1) if event_type=='success_one' else obs.bat_inventory.eq(1)).iloc[k:].all()
            r={a0:a[a0] for a0 in ['game_pk','pitcher','inning','phase','balls','strikes','score_bin','starter','stand','pitcher_game','at_bat_number','pitch_number','bat_inventory']}
            r.update(event_type=event_type,k=k,event_id=f'{game}:{int(a.at_bat_number)}:{int(a.pitch_number)}')
            for label,mask in [('pre',obs.rel.lt(0)),('post',obs.rel.gt(0))]:
                for outcome in OUTCOMES:r[label+'_'+outcome]=obs.loc[mask,outcome].mean()
                b=obs.loc[mask]
                for name,value in [('two_strike',b.strikes.eq(2)),('high_balls',b.balls.ge(2)),('fastball',b.family.eq('Fastball') if 'family' in b else pd.Series(0,index=b.index)),('stand_left',b.stand.eq('L'))]:r[label+'_context_'+name]=value.mean()
            if k==10:
                for b,mask in enumerate([obs.rel.between(-10,-6),obs.rel.between(-5,-1),obs.rel.between(1,5),obs.rel.between(6,10)]):
                    for outcome in OUTCOMES:r[f'bin{b}_'+outcome]=obs.loc[mask,outcome].mean()
            rows.append(r)
    return pd.DataFrame(rows),pd.DataFrame(flows)
MATCH=['phase','two_strike','high_balls','score_bin','starter']
def match_events(events,control):
    if events.empty:return pd.DataFrame()
    e=events.copy();e['two_strike']=e.strikes.eq(2).astype(int);e['high_balls']=e.balls.ge(2).astype(int)
    e['stratum']=list(map(tuple,e[MATCH].to_numpy()))
    controls=e[e.event_type.eq(control)];pairs=[]
    for _,a in e[e.event_type.eq('exhaustion')].sort_values('event_id').iterrows():
        c=controls[controls.stratum.map(lambda v:v==a.stratum)&controls.game_pk.ne(a.game_pk)].copy()
        c['gap']=(c.inning-a.inning).abs();c=c[c.gap.le(1)]
        if c.empty:continue
        c=c.sort_values(['gap','event_id']).iloc[0]
        pairs.append(dict(treated=a.event_id,control=c.event_id,treated_game=int(a.game_pk),control_game=int(c.game_pk),inning_gap=int(c.gap)))
    return pd.DataFrame(pairs)
def event_contrasts(events,pairs,control):
    if pairs.empty:return pd.DataFrame()
    e=events.set_index('event_id');rows=[]
    n=len(pairs)
    contrasts=[('post_minus_pre',{'post':1,'pre':-1})]
    if events.k.iloc[0]==10:contrasts += [(f'bin{j}_minus_bin1',{f'bin{j}':1,'bin1':-1}) for j in [0,2,3]]
    for outcome in OUTCOMES:
        for label,terms in contrasts:
            # Combine all control reuse and covariance across windows at source event level.
            weights=pd.concat([pairs.treated.value_counts(),-pairs.control.value_counts()]).groupby(level=0).sum()/n
            q=e.loc[weights.index];delta=sum(v*q[t+'_'+outcome] for t,v in terms.items())
            diff=float(weights@delta)
            # Centers for treated/control contributions separately before aggregation.
            mt=e.loc[pairs.treated].pipe(lambda a:sum(v*a[t+'_'+outcome] for t,v in terms.items())).mean()
            mc=e.loc[pairs.control].pipe(lambda a:sum(v*a[t+'_'+outcome] for t,v in terms.items())).mean()
            centered=delta-np.where(weights>0,mt,mc)
            influence=(weights.to_numpy()*centered.to_numpy())[:,None]
            cov,cg,cp=cluster_cov(influence,q);var=cov[0,0];se=np.sqrt(var) if var>=0 else np.nan
            df=min(e.loc[pairs.treated,'game_pk'].nunique(),e.loc[pairs.control,'game_pk'].nunique(),q.pitcher.nunique())-1
            critical=t.ppf(.975,df) if df>0 else np.nan
            rows.append(dict(k=int(events.k.iloc[0]),control=control,outcome=outcome,contrast=label,estimate=diff,se=se,se_game=np.sqrt(max(cg[0,0],0)),se_pitcher=np.sqrt(max(cp[0,0],0)),ci_low=diff-critical*se,ci_high=diff+critical*se,pairs=n,unique_controls=pairs.control.nunique(),games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),negative_variance=var<0,df=df,critical=critical,detectable_80=2.8*se))
    return pd.DataFrame(rows)
