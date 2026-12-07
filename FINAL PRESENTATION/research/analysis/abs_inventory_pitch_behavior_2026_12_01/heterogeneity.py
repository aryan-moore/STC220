"""Labeled exploratory probes for offsetting context-specific associations."""
from common import *
from methods import *

def align(details,contrast,key,ids):
    z=details[contrast]
    source=z['game_ids'] if key=='game_scores' else z['pitcher_ids']
    # Intersection IDs are not exported, so formal heterogeneity uses the
    # conservative game-plus-pitcher covariance (no subtraction).
    a=np.zeros((len(ids),len(z['outcomes'])))
    ix=pd.Index(ids).get_indexer(source);a[ix]=z[key]
    return a
def main():
    preserve();f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');auth(f);q=f[f.split.eq('exploration')].copy()
    dump('heterogeneity_addendum',dict(status='Exploratory probes added after pooled results, all prespecified splits retained',splits=['Two strikes vs fewer','Starter proxy vs reliever proxy','Innings7-9 with absolute score margin<=2 vs other'],outcomes=KEY_OUT,formal_test='Difference of separately adjusted subgroup coefficients; game+pitcher clustered covariance without subtracting intersection, conservative; Holm over all tests. Different subgroup support remains a limitation.'))
    allrows=[];tests=[]
    for name,z in [('Two strikes',q.strikes.eq(2)),('Starter',q.starter.eq(1)),('Late close',q.inning.ge(7)&q.score.abs().le(2))]:
        ds=[];rs=[]
        for value in [0,1]:
            print('Heterogeneity',name,value,flush=True)
            r,_,_,d=fit(q[z.eq(bool(value))],KEY_OUT,['pitcher_game','batter'],False,name+f'={value}',True)
            r['moderator']=name;r['level']=value;allrows.append(r);rs.append(r);ds.append(d)
        for contrast in ['bat_0_vs_1','bat_1_vs_2','def_0_vs_1','def_1_vs_2']:
            dg=[]
            for key,ids in [('game_scores',np.array(sorted(q.game_pk.unique()))),('pitcher_scores',np.array(sorted(q.pitcher.unique())))]:
                a=align(ds[1],contrast,key,ids)-align(ds[0],contrast,key,ids)
                dg.append(a.T@a*len(ids)/(len(ids)-1)*max(ds[0][contrast]['correction'],ds[1][contrast]['correction']))
            cov=dg[0]+dg[1];se=np.sqrt(np.diag(cov))
            b=ds[1][contrast]['estimate']-ds[0][contrast]['estimate']
            df=int(min(rs[0].pitchers.iloc[0],rs[1].pitchers.iloc[0],rs[0].games.iloc[0],rs[1].games.iloc[0])-1)
            for j,o in enumerate(KEY_OUT):tests.append(dict(moderator=name,contrast=contrast,outcome=o,difference=b[j],se=se[j],ci_low=b[j]-t.ppf(.975,df)*se[j],ci_high=b[j]+t.ppf(.975,df)*se[j],p_value=2*t.sf(abs(b[j]/se[j]),df),df=df))
    save('subgroup_effects',pd.concat(allrows,ignore_index=True));test=pd.DataFrame(tests);test['p_holm']=multipletests(test.p_value,method='holm')[1];save('heterogeneity_tests',test)
    preserve();print(test.sort_values('p_value').head(10).to_string(index=False),flush=True)
if __name__=='__main__':main()
