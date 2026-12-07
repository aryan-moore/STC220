"""Exact overlap contrasts, geometry and deterministic half-sample stability."""
import pickle,gc
from common import *
from methods import *
from trajectory_features import abs_geometry

def exact_overlap(q,role,a,b,within_type=False,within_inning=False):
    exposure=role+'_inventory';other='def_inventory' if role=='bat' else 'bat_inventory'
    outs=LOCATION+PHYSICAL if within_type else KEY_OUT
    q=q[q[exposure].isin([a,b])].dropna(subset=outs).copy()
    cell=['pitcher_game','count_stand',other]+(['pitch_type'] if within_type else [])+(['inning'] if within_inning else [])
    c=q.groupby(cell+[exposure]).size().unstack(fill_value=0).reindex(columns=[a,b],fill_value=0)
    keep=c.index[c.min(axis=1).ge(3)]
    q=q[pd.MultiIndex.from_frame(q[cell]).isin(keep)].reset_index(drop=True)
    label=('type_' if within_type else '')+('inning_' if within_inning else '')+'exact_overlap'
    support=dict(model=label,role=role,contrast=f'{a}vs{b}',cells=len(keep),pitches=len(q),games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),pitcher_games=q.pitcher_game.nunique())
    if not len(q) or min(q.game_pk.nunique(),q.pitcher.nunique())<2:
        support['status']='Insufficient clusters for uncertainty'
        return pd.DataFrame(),support
    support['status']='Estimated' if min(q.game_pk.nunique(),q.pitcher.nunique())>=20 else 'Point only; fewer than 20 game or pitcher clusters'
    x=q[exposure].eq(a).to_numpy(float)
    c=pd.MultiIndex.from_frame(q[cell]);g,n,ix=grouper(c)
    xx=x-(g.T@x/n)[ix]
    y=q[outs].to_numpy(float);yy=y-((g.T@y)/n[:,None])[ix]
    den=xx@xx;beta=xx@yy/den
    scores=xx[:,None]*(yy-xx[:,None]*beta)/den
    cov,vg,vp,_=clustered(scores,q,(len(q)-1)/(len(q)-len(keep)-1))
    se=np.sqrt(np.maximum.reduce([np.diag(cov),np.diag(vg),np.diag(vp)]));df=min(q.game_pk.nunique(),q.pitcher.nunique())-1;critical=t.ppf(.975,df)
    ans=[]
    for j,o in enumerate(outs):
        valid=min(q.game_pk.nunique(),q.pitcher.nunique())>=20 and se[j]>0
        ans.append(dict(**support,outcome=o,estimate=beta[j],se=se[j] if valid else np.nan,ci_low=beta[j]-critical*se[j] if valid else np.nan,ci_high=beta[j]+critical*se[j] if valid else np.nan,p_value=2*t.sf(abs(beta[j]/se[j]),df) if valid else np.nan,df=df))
    return pd.DataFrame(ans),support

def main():
    preserve();f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');auth(f);q=f[f.split.eq('exploration')].copy()
    exact=[];sup=[]
    for role in ['bat','def']:
        for a,b in [(0,1),(1,2),(0,2)]:
            for typ,inning in [(False,False),(True,False),(False,True)]:
                r,s=exact_overlap(q,role,a,b,typ,inning);exact.append(r);sup.append(s)
    save('exact_overlap_effects',pd.concat(exact,ignore_index=True));save('exact_overlap_support',pd.DataFrame(sup))
    # Unlike the former iterative joint-support rule, each retained exact cell itself contains both states.
    print(pd.DataFrame(sup).to_string(index=False),flush=True)
    # Re-estimate the same main specification by calendar halves, never label these independent confirmation.
    games=q[['game_pk','game_date']].drop_duplicates().sort_values(['game_date','game_pk'])
    parts=np.array_split(games.game_pk.to_numpy(),2);stability=[]
    for name,ids in zip(['Early exploration','Late exploration'],parts):
        print('Fitting stability',name,flush=True)
        r,_,_,_=fit(q[q.game_pk.isin(ids)],KEY_OUT,['pitcher_game','batter'],False,name)
        stability.append(r)
    save('calendar_stability',pd.concat(stability,ignore_index=True))
    geometry=[]
    for radius in [9/(2*np.pi),1.45,9.25/(2*np.pi)]:
        a=q.copy();d=abs_geometry(a.plate_x,a.plate_z,a.sz_bot,a.sz_top,radius).distance_inches.to_numpy()
        for w in [1,2,3]:a[f'outside{w}']=((d>0)&(d<=w)).astype(float);a[f'edge{w}']=(abs(d)<=w).astype(float)
        outs=['outside1','outside2','outside3','edge1','edge2','edge3']
        print('Fitting geometry',radius,flush=True)
        r,_,_,_=fit(a,outs,['pitcher_game','batter'],False,'Geometry')
        r['radius_inches']=radius;geometry.append(r)
    save('geometry_sensitivities',pd.concat(geometry,ignore_index=True))
    # Cluster influence is a first-order diagnostic; exact refits below verify focal influential deletions.
    details=pickle.load((OUT/'main_cluster_scores.pkl').open('rb'));influence=[];top=set()
    for contrast in ['bat_0_vs_1','def_0_vs_1']:
        s=details[contrast]
        for o in ['outside2','speed','fastball']:
            j=s['outcomes'].index(o);vals=s['game_scores'][:,j]
            order=np.argsort(abs(vals))[::-1]
            for k in order[:10]:influence.append(dict(contrast=contrast,outcome=o,game_pk=int(s['game_ids'][k]),first_order_contribution=vals[k],fraction_abs_contribution=abs(vals[k])/np.sum(abs(vals))))
            top.update(int(s['game_ids'][k]) for k in order[:1])
    save('game_influence',pd.DataFrame(influence))
    deletions=[]
    for game in sorted(top):
        print('Influence refit dropping game',game,flush=True)
        r,_,_,_=fit(q[q.game_pk.ne(game)],['outside2','speed','fastball'],['pitcher_game','batter'],False,'Delete game')
        r['deleted_game']=game;deletions.append(r)
    save('influential_game_deletions',pd.concat(deletions,ignore_index=True));preserve()
if __name__=='__main__':main()
