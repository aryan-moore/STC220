"""Check whether the detected starter interaction survives anchor removal."""
from common import *
from methods import *
from heterogeneity import align

def main():
    preserve();f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');auth(f)
    q=f[f.split.eq('exploration')&~f.review_anchor].copy();ds=[];rs=[]
    for level in [0,1]:
        r,_,_,d=fit(q[q.starter.eq(level)],KEY_OUT,['pitcher_game','batter'],False,'Starter no anchors='+str(level),True)
        rs.append(r);ds.append(d)
    rows=[]
    for c in ['bat_0_vs_1','bat_1_vs_2','def_0_vs_1','def_1_vs_2']:
        cov=0
        for key,ids in [('game_scores',np.array(sorted(q.game_pk.unique()))),('pitcher_scores',np.array(sorted(q.pitcher.unique())))]:
            s=align(ds[1],c,key,ids)-align(ds[0],c,key,ids)
            cov+=s.T@s*len(ids)/(len(ids)-1)*max(ds[0][c]['correction'],ds[1][c]['correction'])
        se=np.sqrt(np.diag(cov));b=ds[1][c]['estimate']-ds[0][c]['estimate'];df=int(min(rs[0].pitchers.iloc[0],rs[1].pitchers.iloc[0],rs[0].games.iloc[0],rs[1].games.iloc[0])-1)
        for j,o in enumerate(KEY_OUT):rows.append(dict(contrast=c,outcome=o,difference=b[j],se=se[j],ci_low=b[j]-t.ppf(.975,df)*se[j],ci_high=b[j]+t.ppf(.975,df)*se[j],p_value=2*t.sf(abs(b[j]/se[j]),df)))
    r=pd.DataFrame(rows);r['p_holm']=multipletests(r.p_value,method='holm')[1]
    save('starter_interaction_without_anchors',r);preserve();print(r[r.outcome.eq('outside2')].to_string(index=False),flush=True)
if __name__=='__main__':main()
