"""Challenge-use stability, shared support, role/inning and repeat-request checks."""
from common import *
from methods import *
from analyze import CHALLENGE_OUT

def raw_difference(q,outcome='attempt',col='own_inventory',a=1,b=2):
    q=q[q[col].isin([a,b])].dropna(subset=[outcome]).copy()
    z=q[col].eq(a).to_numpy();y=q[outcome].to_numpy(float);ma=y[z].mean();mb=y[~z].mean()
    score=np.where(z,(y-ma)/z.sum(),-(y-mb)/(~z).sum())[:,None]
    vg,_=grouped_cov(score,q.game_pk);va,_=grouped_cov(score,q.actor);vi,_=grouped_cov(score,pd.MultiIndex.from_frame(q[['game_pk','actor']]))
    se=np.sqrt(max(vg[0,0],va[0,0],vg[0,0]+va[0,0]-vi[0,0]));df=min(q.game_pk.nunique(),q.actor.nunique())-1
    return dict(estimate=ma-mb,se=se,ci_low=ma-mb-t.ppf(.975,df)*se,ci_high=ma-mb+t.ppf(.975,df)*se,n=len(q),rate1=ma,rate2=mb,games=q.game_pk.nunique(),actors=q.actor.nunique())

def support_sample(s):
    s=s.copy();s['margin_bin']=pd.cut(s.margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False)
    s['score_bin']=np.select([s.score.lt(-2),s.score.gt(2)],[-1,1],default=0)
    keys=['inning','count_stand','margin_bin','score_bin']
    c=s.groupby(keys+['own_inventory']).agg(n=('game_pk','size'),games=('game_pk','nunique')).unstack('own_inventory').fillna(0)
    keep=(c['n'][1].ge(5)&c['n'][2].ge(5)&c['games'][1].ge(3)&c['games'][2].ge(3))
    s=s[pd.MultiIndex.from_frame(s[keys]).isin(c.index[keep])].copy()
    s['support_cell']=pd.factorize(pd.MultiIndex.from_frame(s[keys]))[0]
    return s

def main():
    preserve();o=pd.read_pickle(OUT/'opportunities.pkl.gz');p=pd.read_pickle(OUT/'authorized_pitches.pkl.gz');auth(o);auth(p)
    rows=[];raw=[];sup=[];interactions=[];inning=[]
    for role in ['Batter','Defense']:
        s=o[o.role.eq(role)&o.own_inventory.isin([1,2])].copy()
        ev=s[s.split.eq('exploration')];ga=ev[['game_pk','game_date']].drop_duplicates().sort_values(['game_date','game_pk']);halves=np.array_split(ga.game_pk.to_numpy(),2)
        for label,q in [('Training reproduction',s[s.split.eq('training')]),('Early exploration',ev[ev.game_pk.isin(halves[0])]),('Late exploration',ev[ev.game_pk.isin(halves[1])]),('Exclude 0.5in buffer',ev[ev.margin.abs().gt(.5)]),('Within 3in of boundary',ev[ev.margin.abs().le(3)])]:
            print('Follow-up',role,label,len(q),flush=True)
            r,_,_=fit(q,CHALLENGE_OUT,'challenge',True,False,('actor','other_actor'),label);r['role']=role;rows.append(r)
        print('Three-player sensitivity',role,flush=True)
        other='pitcher' if role=='Defense' else 'catcher'
        r,_,_=fit(ev,CHALLENGE_OUT,'challenge',True,False,('actor','other_actor',other),'Three-player FEs');r['role']=role;rows.append(r)
        ss=support_sample(ev)
        for bank,qq in ss.groupby('own_inventory'):sup.append(dict(role=role,inventory=bank,n=len(qq),games=qq.game_pk.nunique(),actors=qq.actor.nunique(),cells=qq.support_cell.nunique()))
        r,_,_=fit(ss,CHALLENGE_OUT,'challenge',True,False,('actor','support_cell'),'Exact common contexts');r['role']=role;rows.append(r)
        for c,name in [('attempt','Overall request'),('success','Success among requests')]:
            q=ev if c=='attempt' else ev[ev.attempt.eq(1)]
            raw.append(dict(role=role,outcome=c,**raw_difference(q,c)))
        r,_,_=fit(ev,['attempt'],'interaction',True,False,('actor','other_actor'),'Late interaction');r['role']=role;interactions.append(r)
        r,_,_=fit(ev,['attempt'],'inning',True,False,('actor','other_actor'),'Each inning');r['role']=role;inning.append(r)
        save('challenge_robustness',pd.concat(rows,ignore_index=True))
    save('challenge_raw_differences',pd.DataFrame(raw));save('common_context_support',pd.DataFrame(sup));save('late_interaction',pd.concat(interactions));save('inning_effects',pd.concat(inning))
    # A literal "challenge again" cohort; first result and remaining bank are inseparable here.
    first=p[p.review_anchor&p.inning.le(9)].sort_values(KEY).drop_duplicates(['game_pk','challenge_team'])
    cohort=[];flow=[]
    for _,a in first.iterrows():
        q=o[o.game_pk.eq(a.game_pk)&o.team.eq(a.challenge_team)&o.order.gt(a.order)].sort_values('order')
        after=(a.bat_inventory if a.challenging_player_type=='batter' else a.def_inventory)-float(a.is_overturned==0)
        assert after in [1,2]
        flow.append(dict(game_pk=a.game_pk,team=a.challenge_team,split=a.split,available_followup=len(q),bank_after=after,retained10=len(q)>=10))
        if len(q)<10:continue
        z=q.iloc[:10];r=a.to_dict();r['team']=a.challenge_team;r['actor']=a.batter if a.challenging_player_type=='batter' else a.catcher
        r['role']='Batter' if a.challenging_player_type=='batter' else 'Defense'
        r['own_inventory']=after;r['repeat10']=float(z.attempt.sum()>0);r['next_request_slot']=float(np.flatnonzero(z.attempt.to_numpy())[0]+1) if z.attempt.sum()>0 else np.nan
        r['first_result']='Failed' if a.is_overturned==0 else 'Overturned';cohort.append(r)
    c=pd.DataFrame(cohort);auth(c);save('first_review_followup_flow',pd.DataFrame(flow))
    c.to_pickle(OUT/'repeat_cohort.pkl.gz',compression={'method':'gzip','compresslevel':1,'mtime':0})
    save('repeat_challenge_rates',c.groupby(['split','own_inventory','first_result']).agg(n=('game_pk','size'),repeat10=('repeat10','mean'),repeats=('repeat10','sum'),mean_inning=('inning','mean')).reset_index())
    rr=[]
    for role in ['Both','Batter','Defense']:
        s=c[c.split.eq('exploration')&(c.role.eq(role) if role!='Both' else True)]
        rr.append(dict(role=role,**raw_difference(s,'repeat10')))
    save('repeat_challenge_differences',pd.DataFrame(rr));preserve()
    print(pd.concat(interactions)[['role','contrast','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
    print(pd.read_csv(OUT/'repeat_challenge_rates.csv').to_string(index=False),flush=True)
if __name__=='__main__':main()
