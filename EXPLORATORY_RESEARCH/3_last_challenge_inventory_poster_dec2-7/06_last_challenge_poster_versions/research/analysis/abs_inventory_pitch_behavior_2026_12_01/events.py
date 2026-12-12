"""Same-pitcher event windows and matched generic-review controls."""
import joblib
from common import *
from methods import *
from prediction import enrich

def build(p,k):
    rows=[];flow=[]
    outs=KEY_OUT+['adj_'+o for o in KEY_OUT]
    for game,s in p[p.inning.le(9)&p.delivered].groupby('game_pk',sort=False):
        s=s.sort_values('order').reset_index(drop=True)
        anchors=np.flatnonzero(s.review_anchor)
        for i in anchors:
            a=s.iloc[i]
            role='bat' if a.challenging_player_type=='batter' else 'def'
            own=a[role+'_inventory']
            kind='exhaustion' if own==1 and a.is_overturned==0 else 'first_loss' if own==2 and a.is_overturned==0 else 'success_one' if own==1 and a.is_overturned==1 else 'other'
            if kind=='other':continue
            reason='retained'
            if i<k or i+k>=len(s):reason='insufficient_game_window'
            else:
                w=s.iloc[i-k:i+k+1]
                if not w.half.eq(a.half).all():reason='half_boundary'
                elif not w.pitcher.eq(a.pitcher).all():reason='pitcher_change'
                elif ((anchors>=i-k)&(anchors<=i+k)).sum()>1:reason='other_review'
                elif not w.eligible.all():reason='missing_geometry'
                elif not np.isfinite(w[outs].to_numpy(float)).all():reason='missing_physical'
            flow.append(dict(role=role,k=k,kind=kind,reason=reason,game_pk=game))
            if reason!='retained':continue
            pre=s.iloc[i-k:i];post=s.iloc[i+1:i+k+1]
            r=dict(event_id=f'{game}:{int(a.at_bat_number)}:{int(a.pitch_number)}',game_pk=game,pitcher=a.pitcher,pitcher_game=a.pitcher_game,role=role,k=k,kind=kind,inning=a.inning,phase=a.phase,two_strike=int(a.strikes==2),high_balls=int(a.balls>=2),score_bin=a.score_bin,starter=a.starter,workload=a.workload)
            for o in outs:
                r['pre_'+o]=pre[o].mean();r['post_'+o]=post[o].mean()
                if k==5:
                    r['earlypre_'+o]=pre.iloc[:3][o].mean();r['latepre_'+o]=pre.iloc[3:][o].mean()
            for n,s0 in [('pre',pre),('post',post)]:
                r[n+'_two_strike']=s0.strikes.eq(2).mean();r[n+'_high_balls']=s0.balls.ge(2).mean();r[n+'_left']=s0.stand.eq('L').mean()
            rows.append(r)
    return pd.DataFrame(rows),pd.DataFrame(flow)

def pairs(e,role,control):
    e=e[e.role.eq(role)].copy();ans=[]
    match=['phase','two_strike','high_balls','score_bin','starter']
    for _,a in e[e.kind.eq('exhaustion')].sort_values('event_id').iterrows():
        c=e[e.kind.eq(control)&e.game_pk.ne(a.game_pk)].copy()
        for m in match:c=c[c[m].eq(a[m])]
        c['inning_gap']=(c.inning-a.inning).abs();c['workload_gap']=(c.workload-a.workload).abs()
        c=c[c.inning_gap.le(1)].sort_values(['inning_gap','workload_gap','event_id']).head(5)
        for _,b in c.iterrows():ans.append(dict(treated=a.event_id,control=b.event_id,control_weight=1/len(c),treated_game=a.game_pk,control_game=b.game_pk,inning_gap=b.inning_gap))
    return pd.DataFrame(ans)
def estimate(e,m,control,role):
    if m.empty:return pd.DataFrame()
    n=m.treated.nunique();ee=e.set_index('event_id');treat=ee.loc[m.treated.drop_duplicates()]
    cw=m.groupby('control').control_weight.sum()/n
    weights=pd.concat([pd.Series(1/n,index=treat.index),-cw]).groupby(level=0).sum()
    ss=ee.loc[weights.index];ans=[]
    df=min(treat.game_pk.nunique(),ee.loc[cw.index].game_pk.nunique(),ss.pitcher.nunique())-1
    cr=t.ppf(.975,df)
    for o in KEY_OUT+['adj_'+o for o in KEY_OUT]:
        for contrast,pre,post in [('post_minus_pre','pre_','post_')]+([('pretrend','earlypre_','latepre_')] if e.k.iloc[0]==5 else []):
            d=ss[post+o]-ss[pre+o]
            td=treat[post+o]-treat[pre+o];cd=ee.loc[cw.index,post+o]-ee.loc[cw.index,pre+o]
            mt=td.mean();mc=cw@cd
            score=(weights.to_numpy()*(d.to_numpy()-np.where(weights>0,mt,mc)))[:,None]
            cov,vg,vp,_=clustered(score,ss)
            se=np.sqrt(max(cov[0,0],vg[0,0],vp[0,0]));b=weights@d
            ans.append(dict(role=role,k=int(e.k.iloc[0]),control=control,outcome=o,contrast=contrast,estimate=b,se=se,ci_low=b-cr*se,ci_high=b+cr*se,p_value=2*t.sf(abs(b/se),df),df=df,matched_exhaustions=n,unique_controls=len(cw),max_control_weight=float(cw.max()),effective_controls=float(1/(cw@cw)),games=ss.game_pk.nunique(),pitchers=ss.pitcher.nunique(),treated_change=mt,control_change=mc))
    return pd.DataFrame(ans)
def main():
    preserve();p=pd.read_pickle(OUT/'authorized_events.pkl.gz');f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');auth(p);auth(f)
    f=f[f.split.eq('exploration')].copy();q=enrich(f)
    nuisance=joblib.load(OUT/'nuisance_total.joblib')
    pred=nuisance['model'].predict(nuisance['preprocessor'].transform(q))*nuisance['sd']+nuisance['mu']
    for j,o in enumerate(nuisance['outcomes']):f['adj_'+o]=f[o]-pred[:,j]
    p=p[p.split.eq('exploration')].merge(f[KEY+KEY_OUT+['adj_'+o for o in KEY_OUT]],on=KEY,how='left',suffixes=('_old',''),validate='one_to_one')
    effects=[];flows=[];summ=[];balance=[]
    for k in [3,5]:
        e,flow=build(p,k);save(f'event_windows_{k}',e);flows.append(flow)
        for role in ['bat','def']:
            for c in ['first_loss','success_one']:
                m=pairs(e,role,c);save(f'event_matches_{k}_{role}_{c}',m)
                r=estimate(e,m,c,role);effects.append(r)
                summ.append(dict(k=k,role=role,control=c,eligible_exhaustions=int((e.role.eq(role)&e.kind.eq('exhaustion')).sum()),eligible_controls=int((e.role.eq(role)&e.kind.eq(c)).sum()),matched_exhaustions=m.treated.nunique() if len(m) else 0,unique_controls=m.control.nunique() if len(m) else 0))
                if len(m):
                    ee=e.set_index('event_id');tt=ee.loc[m.treated.drop_duplicates()];cw=m.groupby('control').control_weight.sum()/len(tt)
                    for o in ['two_strike','high_balls','left','fastball']:
                        a=(tt['post_'+o]-tt['pre_'+o]).mean();b=cw@(ee.loc[cw.index,'post_'+o]-ee.loc[cw.index,'pre_'+o])
                        balance.append(dict(k=k,role=role,control=c,variable=o,treated_change=a,control_change=b,difference=a-b))
    r=pd.concat(effects,ignore_index=True);r=holm(r)
    save('event_effects',r);save('event_match_summary',pd.DataFrame(summ));save('event_context_balance',pd.DataFrame(balance))
    save('event_window_flow',pd.concat(flows).groupby(['k','role','kind','reason']).size().rename('events').reset_index());preserve()
    print(pd.DataFrame(summ).to_string(index=False),flush=True)
if __name__=='__main__':main()
