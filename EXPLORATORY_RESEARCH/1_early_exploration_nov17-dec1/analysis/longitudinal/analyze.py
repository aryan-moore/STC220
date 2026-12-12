"""Run-value targeting, common-composition moments, and refit sensitivity."""
import json,pickle,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from scipy import sparse
from abs_candidates_methods import Context
from trajectory_models import RidgeLogit
from prepare import ROOT,OUT,KEY,sha,save,jsave,protect,allowed,tables,apply_rulers

MONTHS=[4,5,6,7,8,9]
def covariance(v,f):
    if v.ndim==1:v=v[:,None]
    d=pd.DataFrame(v);d['g']=f.game_pk.to_numpy();d['p']=f.actor_id.to_numpy();parts=[]
    for groups in [['g'],['p'],['g','p']]:
        s=d.groupby(groups)[list(range(v.shape[1]))].sum().to_numpy();k=len(s)
        if k<2:raise ValueError('Insufficient clusters')
        parts.append(s.T@s*k/(k-1))
    return parts[0]+parts[1]-parts[2]
def se(c,w):
    v=float(w@c@w);return np.sqrt(v) if v>=0 else np.nan
def schur_solve(z,w,y,inverse=None):
    inverse=np.linalg.inv(z.T@z) if inverse is None else inverse
    zw=z.T@w;zy=z.T@y;wy=w.T@y
    dynamic=np.linalg.solve(w.T@w-zw.T@inverse@zw,wy-zw.T@inverse@zy)
    return np.vstack([inverse@(zy-zw@dynamic),dynamic])
def independent_columns(x):
    selected=[];q=[]
    for j in range(x.shape[1]):
        v=x[:,j].copy()
        for _ in range(2):
            for a in q:v-=a*(a@v)
        length=np.linalg.norm(v)
        if length>1e-7:selected.append(j);q.append(v/length)
    return selected
def extras(f,wp_median):
    wp=f.bat_win_exp.fillna(wp_median).clip(0,1)
    return np.column_stack([f['on_1b'].notna(),f['on_2b'].notna(),f['on_3b'].notna(),f.starting_pitcher_proxy,
        4*wp*(1-wp),f.bat_win_exp.isna(),f.raw_score_diff.abs().le(2),f.raw_score_diff.abs().le(2)&f.phase.eq(2)]).astype(float)

class Moments:
    def __init__(self,tr,te):
        self.f=te.reset_index(drop=True);self.tr=tr;self.builder=Context(tr,geometry=True,phase=True,month=False)
        self.wp_median=float(tr.bat_win_exp.median());d=np.column_stack([te.month.eq(m) for m in MONTHS[1:]]).astype(float)
        z=np.column_stack([d,self.builder.transform(te),extras(te,self.wp_median)])
        names=[f'month_{m}' for m in MONTHS[1:]]+self.builder.names+['base1','base2','base3','first_pitcher','wp_closeness','wp_missing','close_score','close_late']
        self.codes,self.actors=pd.factorize(te.actor_id);self.counts=np.bincount(self.codes)
        zr=self.demean(z);chosen=[];q=[]
        for j in range(zr.shape[1]):
            v=zr[:,j].copy()
            for _ in range(2):
                for a in q:v-=a*(a@v)
            norm=np.linalg.norm(v)
            if norm>1e-7:chosen.append(j);q.append(v/norm)
        assert chosen[:5]==list(range(5))
        self.z=zr[:,chosen];self.names=[names[i] for i in chosen];self.inv=np.linalg.inv(self.z.T@self.z)
        self.q=d.mean(axis=0);self.contrasts=np.vstack([np.zeros(5),np.eye(5)])-self.q
        dynamic=tr[['run_stake','available_value','leverage_proxy']].to_numpy();self.scale=np.maximum(dynamic.std(axis=0),1e-6)
        nominal=self.demean(te[['run_stake','available_value','leverage_proxy']].to_numpy())/self.scale
        projected=nominal-self.z@self.inv@(self.z.T@nominal)
        # In the incorrect-call-only population G*M equals G exactly. Remove
        # that nuisance redundancy without consulting either outcome.
        self.dynamic_keep=independent_columns(projected)
    def demean(self,a):
        if a.ndim==1:a=a[:,None]
        means=np.column_stack([np.bincount(self.codes,weights=a[:,j])/self.counts for j in range(a.shape[1])])
        return a-means[self.codes]
    def solve(self,g,li,inference=False):
        f=self.f;y=np.column_stack([f.attempt.to_numpy(),f.success.to_numpy()*g]);yr=self.demean(y)
        w=(self.demean(np.column_stack([g,g*f.oriented_margin.gt(.5),li]))/self.scale)[:,self.dynamic_keep]
        beta=schur_solve(self.z,w,yr,self.inv);mu=y.mean(axis=0)[None,:]+self.contrasts@beta[:5]
        result=dict(mu=mu,quality=mu[:,1]/mu[:,0],capture=mu[:,1]/f.available_value.mean())
        if not inference:return result
        x=np.column_stack([self.z,w]);bread=np.linalg.inv(x.T@x);res=yr-x@beta
        correction=(len(f)-1)/(len(f)-x.shape[1]-len(self.actors))
        influence=[]
        for outcome in [0,1]:
            coef_if=(x@bread[:,:5])*res[:,outcome,None]
            for j in range(6):influence.append((res[:,outcome]/len(f)+coef_if@self.contrasts[j])*np.sqrt(correction))
        c=covariance(np.column_stack(influence),f)
        gradient=np.zeros(12);gradient[5]=-mu[5,1]/mu[5,0]**2;gradient[0]=mu[0,1]/mu[0,0]**2;gradient[11]=1/mu[5,0];gradient[6]=-1/mu[0,0]
        delta=float(result['quality'][5]-result['quality'][0]);std=se(c,gradient)
        result.update(delta=delta,se=std,ci_low=delta-1.96*std,ci_high=delta+1.96*std,
            cov=c,condition=float(np.linalg.cond(x)),rank=x.shape[1],
            negative_attempt_predictions=int(((y-res)[:,0]<0).sum()),above_one_attempt_predictions=int(((y-res)[:,0]>1).sum()),
            negative_flow_predictions=int(((y-res)[:,1]<0).sum()),
            positive_aggregates=bool((mu>0).all()))
        result['mean_attempt_if']=influence[:6];result['mean_flow_if']=influence[6:]
        return result

def raw_monthly(f,baseline):
    rows=[]
    for (role,month),s in f[f.split.eq('exploration')].groupby(['role','month']):
        a=s.attempt.to_numpy();v=s.available_value.to_numpy();y=s.captured_value.to_numpy();success=s.success.to_numpy();p=s.benchmark_probability.to_numpy();n=len(s)
        values=[a.mean(),success.sum()/a.sum(),y.sum()/n,y.sum()/a.sum(),y.sum()/v.sum()]
        influences=np.column_stack([(a-values[0])/n,(success-values[1]*a)/a.sum(),(y-values[2])/n,(y-values[3]*a)/a.sum(),(y-values[4]*v)/v.sum()])
        c=covariance(influences,s)
        row=dict(role=role,month=month,opportunities=n,attempts=int(a.sum()),overturns=int(success.sum()),players=s.actor_id.nunique(),games=s.game_pk.nunique(),
            available_runs=v.sum(),captured_runs=y.sum(),geometric_captured_runs=s.geometric_captured_value.sum(),
            fixed_policy_yield=float(np.sum(p*v)/np.sum(p)),fixed_policy_capture=float(np.sum(p*v)/v.sum()),fixed_policy_attempt_rate=p.mean())
        for j,name in enumerate(['attempt_rate','success_rate','runs_per_opportunity','runs_per_challenge','value_capture_fraction']):
            st=np.sqrt(c[j,j]) if c[j,j]>=0 else np.nan
            row.update({name:values[j],name+'_se':st,name+'_ci_low':values[j]-1.96*st,name+'_ci_high':values[j]+1.96*st})
        rows.append(row)
    save('monthly_metrics',pd.DataFrame(rows))

def benchmark(f):
    models={};frames=[]
    for role in ['Batter','Defense']:
        s=f[f.role.eq(role)].copy();tr=s[s.split.eq('training')];builder=Context(tr,geometry=True,phase=True,month=False)
        wp=float(tr.bat_win_exp.median());raw0=np.column_stack([extras(tr,wp),tr[['run_stake','available_value','leverage_proxy']]])
        mean=raw0.mean(axis=0);scale=raw0.std(axis=0);scale[scale<1e-8]=1
        def matrix(a):return sparse.csr_matrix(np.column_stack([builder.transform(a),(np.column_stack([extras(a,wp),a[['run_stake','available_value','leverage_proxy']]])-mean)/scale]))
        model=RidgeLogit(matrix(tr),tr.attempt,tr.game_pk,builder.names+[f'extra{j}' for j in range(raw0.shape[1])],lam=10)
        s['benchmark_probability']=model.predict(matrix(s));frames.append(s)
        models[role]=dict(builder=builder,wp_median=wp,mean=mean,scale=scale,model=model,training_games=tr.game_pk.nunique())
    with (OUT/'fixed_training_policy.pkl').open('wb') as stream:pickle.dump(models,stream,protocol=5)
    return pd.concat(frames,ignore_index=True)

def longitudinal_models(f):
    monthly=[];contrasts=[];support=[];audits=[];fitted={}
    for role in ['Batter','Defense']:
        s=f[f.role.eq(role)];tr=s[s.split.eq('training')];te=s[s.split.eq('exploration')].copy()
        counts=te.groupby(['actor_id','month']).size().unstack(fill_value=0).reindex(columns=MONTHS,fill_value=0)
        attempts=te.groupby(['actor_id','month']).attempt.sum().unstack(fill_value=0).reindex(columns=MONTHS,fill_value=0)
        each=counts.gt(0).sum(axis=1);end=counts[4].gt(0)&counts[9].gt(0)
        table=counts.add_prefix('opportunities_month_').join(attempts.add_prefix('attempts_month_'));table['both_endpoints']=end;table['months_observed']=each;table['role']=role;save('player_month_support_'+role.lower(),table.reset_index())
        support.append(dict(role=role,players=len(counts),players_both_endpoints=int(end.sum()),players_all6months=int(each.eq(6).sum()),
            endpoint_opportunity_share=float(te[te.month.isin([4,9])].actor_id.isin(counts.index[end]).mean()),
            endpoint_challenges_both=int(te[te.month.isin([4,9])&te.actor_id.isin(counts.index[end])].attempt.sum()),
            median_monthly_opportunities=float(counts.stack().median()),median_monthly_attempts=float(attempts.stack().median()),
            zero_attempt_player_months=int(attempts.eq(0).sum().sum()),player_months=int(counts.size),
            observed_player_months=int(counts.gt(0).sum().sum()),absent_player_months=int(counts.eq(0).sum().sum()),
            zero_attempt_observed_months=int((counts.gt(0)&attempts.eq(0)).sum().sum()),
            median_opportunities_observed_months=float(counts.where(counts.gt(0)).stack().median()),
            median_attempts_observed_months=float(attempts.where(counts.gt(0)).stack().median())))
        for variant,sub in [('all_actors',te),('endpoint_continuers',te[te.actor_id.isin(counts.index[end])]),('incorrect_calls',te[te.oriented_margin.gt(.5)])]:
            fit=Moments(tr,sub);result=fit.solve(sub.run_stake.to_numpy(),sub.leverage_proxy.to_numpy(),True)
            contrasts.append(dict(role=role,variant=variant,n=len(sub),attempts=int(sub.attempt.sum()),players=sub.actor_id.nunique(),games=sub.game_pk.nunique(),
                estimate=result['delta'],se=result['se'],ci_low=result['ci_low'],ci_high=result['ci_high'],
                april_yield=result['quality'][0],september_yield=result['quality'][-1],positive_aggregates=result['positive_aggregates']))
            if variant=='all_actors':
                fitted[role]=fit
                audits.append(dict(role=role,n=len(sub),rank=result['rank'],condition=result['condition'],
                    negative_attempt_predictions=result['negative_attempt_predictions'],above_one_attempt_predictions=result['above_one_attempt_predictions'],negative_flow_predictions=result['negative_flow_predictions']))
                for j,month in enumerate(MONTHS):
                    mu=result['mu'];grad=np.zeros(12);grad[j]=-mu[j,1]/mu[j,0]**2;grad[j+6]=1/mu[j,0];st=se(result['cov'],grad)
                    monthly.append(dict(role=role,month=month,attempt_rate=mu[j,0],runs_per_opportunity=mu[j,1],runs_per_challenge=result['quality'][j],yield_se=st,
                        yield_ci_low=result['quality'][j]-1.96*st,yield_ci_high=result['quality'][j]+1.96*st,
                        value_capture_fraction=result['capture'][j],target='Common pooled exploration opportunity/player composition; working moments; conditional on training ruler'))
    save('standardized_monthly_metrics',pd.DataFrame(monthly));save('within_player_contrasts',pd.DataFrame(contrasts));save('longitudinal_support',pd.DataFrame(support));save('working_model_diagnostics',pd.DataFrame(audits))
    return fitted

def ruler_resampling(f,fits):
    raw=pd.read_pickle(OUT/'training_ruler_inputs.pkl.gz');allowed(raw,True);games=sorted(raw.game_pk.unique());rng=np.random.default_rng(2202026+1);rows=[]
    for b in range(100):
        weights=pd.Series(rng.multinomial(len(games),np.full(len(games),1/len(games))),index=games)
        rv,lev=tables(raw,weights)
        for role,fit in fits.items():
            g=rv.stake.to_numpy()[fit.f.state.astype(int)];li=lev[fit.f.leverage_cell.astype(int)]
            result=fit.solve(g,li,False);delta=result['quality'][-1]-result['quality'][0]
            rows.append(dict(replication=b,role=role,estimate=delta,april_yield=result['quality'][0],september_yield=result['quality'][-1],negative_stake_states=int(rv.untruncated_stake.lt(0).sum())))
        if (b+1)%20==0:print('Training-ruler resamples',b+1,'/100',flush=True)
    save('training_ruler_refits',pd.DataFrame(rows))
    summary=pd.DataFrame(rows).groupby('role').estimate.agg(mean='mean',sd='std',low=lambda x:x.quantile(.025),high=lambda x:x.quantile(.975)).reset_index()
    save('training_ruler_refit_summary',summary)

def experience_audit(f):
    history=pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz')
    allowed(history)
    data=f.merge(history[KEY+['prior_observed_opps','prior_observed_challenges']],on=KEY,validate='one_to_one')
    rows=[];confounding=[]
    for role,s in data[data.split.eq('exploration')].groupby('role'):
        for month,a in s.groupby('month'):
            rows.append(dict(role=role,month=month,median_prior_observed_opportunities=a.prior_observed_opps.median(),median_prior_observed_requests=a.prior_observed_challenges.median()))
        x=s.month-s.groupby('actor_id').month.transform('mean');z=np.log1p(s.prior_observed_opps)
        z-=pd.Series(z,index=s.index).groupby(s.actor_id).transform('mean')
        confounding.append(dict(role=role,within_actor_month_log_observed_experience_correlation=float(np.corrcoef(x,z)[0,1]),
            caveat='Safe-date histories omit483 reserved games and earlier leagues/seasons. Neither true exposure nor an instrument for causal learning.'))
    save('observed_history_by_month',pd.DataFrame(rows));save('calendar_experience_confounding',pd.DataFrame(confounding))

def main():
    protect();f=pd.read_pickle(OUT/'opportunities.pkl.gz');allowed(f)
    assert sha(OUT/'opportunities.pkl.gz')==json.loads((OUT/'data_manifest.json').read_text())['data_sha256']
    f=benchmark(f);raw_monthly(f,None);fits=longitudinal_models(f);experience_audit(f)
    print(readable:=pd.read_csv(OUT/'within_player_contrasts.csv').to_string(index=False),flush=True)
    f[['game_pk','at_bat_number','pitch_number','role','split','month','benchmark_probability']].to_csv(OUT/'benchmark_predictions.csv.gz',index=False,compression='gzip')
    ruler_resampling(f,fits);protect();jsave('analysis_manifest',dict(status='complete',reserved_records_accessed=False,final_evaluation_executed=False,
        design_sha256=sha(OUT/'analysis_design.json'),code_sha256=sha(Path(__file__))))

if __name__=='__main__':main()
