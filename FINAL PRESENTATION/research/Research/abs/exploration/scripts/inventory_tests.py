"""Joint logistic interaction checks for #7, not separate-CI comparisons."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from explore import *

def main():
    f=pd.read_pickle(OLD/'mlb_opportunities.pkl.gz')
    assert sha(OLD/'mlb_opportunities.pkl.gz')==json.loads((OLD/'data_manifest.json').read_text())['model_data_sha256']
    f=f[f.split.eq('exploration')&~f.catcher_mismatch].copy()
    f['own_margin']=(f.bat_score-f.fld_score)*np.where(f.role.eq('Batter'),1,-1)
    f['own_team']=f.batting_team.where(f.role.eq('Batter'),f.fielding_team)
    f['status']=np.select([f.own_margin.gt(0),f.own_margin.lt(0)],['Leading','Trailing'],default='Tied')
    f['home']=f.own_team.eq(f.home_team).astype(int)
    f['bases']=sum(f['on_'+str(i)+'b'].notna().astype(int)*2**(i-1) for i in range(1,4))
    rows=[]
    for role in ['Batter','Defense']:
        g=f[f.role.eq(role)].copy().reset_index(drop=True)
        design=Design(g,True,True,True,False);x,names,start=design.transform(g)
        beta,p,lu,diag=fit_logistic(x,g.attempt,start,1)
        for term in ['leading_last','leading_phase1','leading_phase2']:
            v=np.zeros(len(beta));v[names.index(term)]=1
            influence=(x@lu.solve(v))*(g.attempt.to_numpy()-p)
            se,game_se,var=inference(g,influence);estimate=float(v@beta)
            rows.append(dict(role=role,contrast=term,scale='Log-odds interaction',estimate=estimate,se=se,ci_low=estimate-1.96*se,ci_high=estimate+1.96*se,ratio_of_odds_ratios=float(np.exp(estimate)),p_exploratory=float(2*norm.sf(abs(estimate/se)))))
        # Inventory association under identical actor/pitch/context target, with
        # each requested score status set identically in both inventory variants.
        for status in ['Trailing','Tied','Leading']:
            a=g.copy();b=g.copy();a['own_inventory']=1;b['own_inventory']=2
            xa,_,_=design.transform(a,status=status);xb,_,_=design.transform(b,status=status)
            pa,pb=expit(xa@beta),expit(xb@beta);delta=pa-pb;estimate=float(delta.mean())
            grad=np.asarray(xa.T@(pa*(1-pa))-xb.T@(pb*(1-pb))).ravel()/len(g)
            influence=(x@lu.solve(grad))*(g.attempt.to_numpy()-p)+(delta-estimate)/len(g)
            se,_,_=inference(g,influence)
            rows.append(dict(role=role,contrast='inventory1_minus2_'+status,scale='Probability difference',estimate=estimate,se=se,ci_low=estimate-1.96*se,ci_high=estimate+1.96*se,ratio_of_odds_ratios=np.nan,p_exploratory=float(2*norm.sf(abs(estimate/se)))))
        # Confirm this refit independently reproduces the saved primary contrast.
        xl,_,_=design.transform(g,status='Leading');xt,_,_=design.transform(g,status='Trailing')
        value=float((expit(xl@beta)-expit(xt@beta)).mean())
        old=pd.read_csv(RES/'idea7_models.csv');target=old[(old.role==role)&old.specification.eq('geometry_players')&old.target.eq('all')].iloc[0]
        assert abs(value-target.estimate)<1e-9
    save('idea7_joint_interactions',pd.DataFrame(rows))
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__':main()
