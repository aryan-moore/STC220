"""Fixed historical profile and prospective, game-disjoint scouting evaluation."""
from pathlib import Path
import os
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/pitcher_abs_dependence_2026_11_29'
os.environ['MPLCONFIGDIR']=str(OUT/'.mplconfig')
import sys, json, hashlib, warnings
sys.path.insert(0,str(Path(__file__).parent))
from prepare import sha,write,allowed,snapshot,KEY
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit,logit
from scipy.optimize import minimize
from scipy.stats import spearmanr
from sklearn.preprocessing import SplineTransformer,OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning

SEED=2201129
MODELS={'Intercept':[], 'Borderline':['border'], 'Called-strike rate':['called'],
    'Simple combined':['border','called'], 'Simple + adjusted':['border','called','adjusted'],
    'Simple + raw exterior':['border','called','raw']}

def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)
def fold_game(ids,k):
    return pd.Series({int(g):int(hashlib.sha256(str(int(g)).encode()).hexdigest()[:10],16)%k for g in set(ids)})

def clean(f):
    q=f.copy()
    q=q[q.inning.between(1,9)&q[['plate_x','plate_z','sz_bot','sz_top','fielder_2']].notna().all(axis=1)&q.sz_top.gt(q.sz_bot)&q.pitch_type.ne('PO')].copy()
    q['z_norm']=(q.plate_z-q.sz_bot)/(q.sz_top-q.sz_bot)
    q['called']=q.description.eq('called_strike').astype(int)
    q['count']=q.balls.astype(str)+'-'+q.strikes.astype(str)
    x=q.plate_x.abs()*12; low=(q.sz_bot-q.plate_z)*12;up=(q.plate_z-q.sz_top)*12
    dx=(x-8.5).clip(lower=0);dz=np.maximum(low,up).clip(lower=0)
    outside=(dx.gt(0)|dz.gt(0))
    dist=np.where(outside,np.hypot(dx,dz),np.maximum(x-8.5,np.maximum(low,up)))-1.45
    q['outside']=dist>0;q['border']=np.abs(dist)<=3
    return q.reset_index(drop=True)

def features(f):
    # Knots and categories depend only on 2024-2025 covariates. No common ABS zone.
    x=np.clip(f.plate_x,-2.5,2.5).to_numpy()[:,None]
    z=np.clip(f.z_norm,-1,2).to_numpy()[:,None]
    bx=SplineTransformer(degree=3,knots=np.linspace(-2.5,2.5,8)[:,None],include_bias=True).fit_transform(x)
    bz=SplineTransformer(degree=3,knots=np.linspace(-1,2,8)[:,None],include_bias=True).fit_transform(z)
    tensor=(bx[:,:,None]*bz[:,None,:]).reshape(len(f),-1)
    hand=f.p_throws.fillna('R')+f.stand.fillna('R')
    parts=[sparse.csr_matrix(tensor*(hand.eq(h).to_numpy()[:,None])) for h in ['RR','RL','LR','LL']]
    # Count-specific marginal location curves supplement the handedness surface.
    marg=np.column_stack([bx,bz])
    for count in sorted(f['count'].unique()):parts.append(sparse.csr_matrix(marg*f['count'].eq(count).to_numpy()[:,None]))
    cat=f[['count','pitch_type','fielder_2','batter','home_team','year']].fillna('missing').astype(str)
    enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True)
    parts.append(enc.fit_transform(cat))
    speed=f.release_speed.fillna(f.release_speed.median()).to_numpy()
    height=(f.sz_top-f.sz_bot).to_numpy()
    parts.append(sparse.csr_matrix(np.column_stack([(speed-90)/10,(height-2)/.5])))
    return sparse.hstack(parts,format='csr')

def eb_summary(f,label):
    q=f.copy()
    q['r']=q.outside*(q.called-q.p_expected)
    q['v']=q.outside*q.p_expected*(1-q.p_expected)
    q['raw_event']=q.outside*q.called
    g=q.groupby('pitcher').agg(n=('called','size'),sum_r=('r','sum'),sum_v=('v','sum'),called_events=('called','sum'),
        border_events=('border','sum'),raw_events=('raw_event','sum'),outside_n=('outside','sum'),games=('game_pk','nunique'))
    g['unshrunk']=g.sum_r/g.n
    # Game-robust uncertainty within each historical pitcher, conservatively bounded
    # below by conditional Bernoulli noise. Stabilizes singleton/small game samples.
    pg=q.groupby(['pitcher','game_pk']).agg(r=('r','sum'),n=('r','size')).reset_index()
    pg['score']=pg.r-pg.pitcher.map(g.unshrunk)*pg.n
    ss=pg.assign(score2=pg.score**2).groupby('pitcher').score2.sum()
    game_var=(ss/g.n**2)*(g.games/(g.games-1).clip(lower=1))
    g['sampling_var']=np.maximum(g.sum_v/g.n**2,game_var)
    supported=g[g.n.ge(200)]
    mu=float(g.sum_r.sum()/g.n.sum())
    tau2=max(0,float(supported.unshrunk.var(ddof=1)-supported.sampling_var.mean()))
    g['reliability']=tau2/(tau2+g.sampling_var)
    g['adjusted']=mu+g.reliability*(g.unshrunk-mu)
    # The same fixed 200-take prior for simple rates; never tuned on exploration.
    for n,s in [('called','called_events'),('border','border_events'),('raw','raw_events')]:
        rate=g[s].sum()/g.n.sum();g[n]=(g[s]+200*rate)/(g.n+200)
    save('historical_profile_'+label,g.reset_index())
    return g.reset_index(),dict(label=label,mu=mu,tau2=tau2,pitchers=len(g),supported_pitchers=len(supported),
        median_reliability=float(g.loc[g.n.ge(200),'reliability'].median()),
        adjusted_sd_pp=float(g.loc[g.n.ge(200),'adjusted'].std()*100))

def historical():
    fs=[clean(pd.read_pickle(OUT/f'history_{y}.pkl.gz')) for y in [2024,2025]]
    f=pd.concat(fs,ignore_index=True);X=features(f);fold=f.game_pk.map(fold_game(f.game_pk,2)).to_numpy()
    print('Historical nuisance matrix',X.shape,'nonzeros',X.nnz,flush=True)
    prob=np.zeros(len(f));diags=[]
    for k in range(2):
        tr=fold!=k;te=~tr
        model=LogisticRegression(C=1,solver='lbfgs',max_iter=700,tol=1e-6)
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter('always',ConvergenceWarning)
            model.fit(X[tr],f.called.to_numpy()[tr])
        if any(issubclass(v.category,ConvergenceWarning) for v in w):raise RuntimeError('Historical nuisance did not converge')
        prob[te]=model.predict_proba(X[te])[:,1]
        diags.append(dict(fold=k,train_takes=int(tr.sum()),validation_takes=int(te.sum()),iterations=int(model.n_iter_[0]),
            train_games=f.loc[tr,'game_pk'].nunique(),validation_games=f.loc[te,'game_pk'].nunique()))
        np.savez_compressed(OUT/f'nuisance_fold{k}.npz',coef=model.coef_,intercept=model.intercept_)
        print('Historical fold',k,'iterations',model.n_iter_[0],flush=True)
    f['p_expected']=prob
    f['prob_bin']=pd.cut(f.p_expected,[-.001,.01,.05,.1,.25,.5,.75,.9,.95,.99,1.001])
    cal=f.groupby(['year','prob_bin'],observed=True).agg(n=('called','size'),observed=('called','mean'),expected=('p_expected','mean')).reset_index()
    save('historical_nuisance_calibration',cal);write('historical_nuisance_fit.json',diags)
    profiles={};priors=[]
    for label,mask in [('2024',f.year.eq(2024)),('2025',f.year.eq(2025)),('2024_2025',np.ones(len(f),dtype=bool))]:
        profiles[label],prior=eb_summary(f[mask],label);priors.append(prior)
    write('shrinkage_priors.json',priors)
    f.to_pickle(OUT/'historical_scored_takes.pkl.gz',compression={'method':'gzip','mtime':0})
    return f,profiles

def grouped(f):
    return f.groupby(['pitcher','game_pk'],as_index=False).agg(n=('loss','size'),y=('loss','sum'),lost_runs=('lost_runs','sum'),
        initial_strikes=('initial_strike','sum'),positive_inventory=('positive_inventory','sum'))

def fit(X,y,n,penalty,weights=None):
    w=np.ones(len(n)) if weights is None else weights
    def obj(b):
        eta=X@b;p=expit(eta)
        return float(np.sum(w*(n*np.logaddexp(0,eta)-y*eta))+.5*penalty*np.sum(b[1:]**2)),X.T@(w*(n*p-y))+penalty*np.r_[0,b[1:]]
    init=np.zeros(X.shape[1]);init[0]=logit(np.clip(np.sum(w*y)/np.sum(w*n),1e-7,1-1e-7))
    result=minimize(obj,init,jac=True,method='BFGS',options={'gtol':1e-6,'maxiter':300})
    grad=np.max(np.abs(obj(result.x)[1]))
    if not result.success and grad>1e-3:raise RuntimeError((result.message,grad))
    return result.x

def matrix(g,cols,mean=None,sd=None):
    if not cols:return np.ones((len(g),1)),np.array([]),np.array([])
    a=g[cols].to_numpy()
    if mean is None:mean=np.average(a,axis=0,weights=g.n);sd=np.sqrt(np.average((a-mean)**2,axis=0,weights=g.n));sd=np.maximum(sd,1e-8)
    return np.column_stack([np.ones(len(g)),(a-mean)/sd]),mean,sd

def logloss(y,n,p):
    p=np.clip(p,1e-9,1-1e-9)
    return -y*np.log(p)-(n-y)*np.log1p(-p)

def brier(y,n,p):return y*(1-p)**2+(n-y)*p**2

def fit_maps(train,models=MODELS):
    folds=train.game_pk.map(fold_game(train.game_pk,5)).to_numpy();records=[];fits={}
    for name,cols in models.items():
        options=[0] if not cols else [.1,1,10,100]
        vals=[]
        for penalty in options:
            losses=[]
            for k in range(5):
                tr=train[folds!=k];te=train[folds==k]
                X,mu,sd=matrix(tr,cols);V,_,_=matrix(te,cols,mu,sd)
                b=fit(X,tr.y.to_numpy(),tr.n.to_numpy(),penalty)
                losses.append(logloss(te.y.to_numpy(),te.n.to_numpy(),expit(V@b)).sum())
            score=sum(losses)/train.n.sum();vals.append((score,penalty))
            records.append(dict(model=name,penalty=penalty,training_cv_logloss=score))
        _,penalty=min(vals)
        X,mu,sd=matrix(train,cols);b=fit(X,train.y.to_numpy(),train.n.to_numpy(),penalty)
        fits[name]=dict(cols=cols,mu=mu.tolist(),sd=sd.tolist(),b=b.tolist(),penalty=penalty)
    return fits,pd.DataFrame(records)

def predict(g,params):
    X,_,_=matrix(g,params['cols'],np.array(params['mu']),np.array(params['sd']))
    return expit(X@np.array(params['b']))

def cluster_ci(frame,num,den,cluster,b=2000,seed=SEED):
    z=frame.groupby(cluster)[[num,den]].sum();rng=np.random.default_rng(seed)
    ix=rng.integers(0,len(z),(b,len(z)))
    v=z[num].to_numpy()[ix].sum(axis=1)/z[den].to_numpy()[ix].sum(axis=1)
    return float(np.quantile(v,.025)),float(np.quantile(v,.975))

def evaluate(g,fits,prefix='exploration'):
    q=g.copy();rows=[];base=predict(q,fits['Simple combined']);q['base_ll']=logloss(q.y,q.n,base)
    for name,params in fits.items():
        p=predict(q,params);ll=logloss(q.y,q.n,p);bs=brier(q.y,q.n,p)
        q['gain']=q.base_ll-ll;q['rel_denom']=q.base_ll
        pg=q[['pitcher','n','y']].copy();pg['expected']=q.n*p
        pg=pg.groupby('pitcher')[['n','y','expected']].sum()
        err=1000*(pg.y-pg.expected)/pg.n
        lo_p,hi_p=cluster_ci(q,'gain','n','pitcher');lo_g,hi_g=cluster_ci(q,'gain','n','game_pk')
        rp=cluster_ci(q,'gain','rel_denom','pitcher');rg=cluster_ci(q,'gain','rel_denom','game_pk')
        rows.append(dict(model=name,takes=int(q.n.sum()),events=int(q.y.sum()),games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),
            logloss=float(ll.sum()/q.n.sum()),brier=float(bs.sum()/q.n.sum()),
            pitcher_rmse_per1000=float(np.sqrt(np.average(err**2,weights=pg.n))),
            pitcher_equal_rmse_per1000=float(np.sqrt(np.mean(err**2))),
            predicted_events=float(np.sum(q.n*p)),observed_events=int(q.y.sum()),
            logloss_gain=float(q.gain.sum()/q.n.sum()),gain_pitcher_lo=lo_p,gain_pitcher_hi=hi_p,gain_game_lo=lo_g,gain_game_hi=hi_g,
            relative_gain_pct=float(100*q.gain.sum()/q.base_ll.sum()),relative_pitcher_lo=100*rp[0],relative_pitcher_hi=100*rp[1],relative_game_lo=100*rg[0],relative_game_hi=100*rg[1]))
        q['p_'+name]=p
    save(prefix+'_predictions',q.drop(columns=['gain','rel_denom']))
    save(prefix+'_performance',pd.DataFrame(rows))
    return pd.DataFrame(rows),q

def stability(profiles):
    a=profiles['2024'];b=profiles['2025']
    z=a[a.n.ge(200)].merge(b[b.n.ge(200)],on='pitcher',suffixes=('_24','_25'))
    rng=np.random.default_rng(SEED);rows=[]
    for col in ['adjusted','unshrunk','raw','border','called']:
        x=z[col+'_24'].to_numpy();y=z[col+'_25'].to_numpy();ix=rng.integers(0,len(z),(2000,len(z)))
        cor=[np.corrcoef(x[j],y[j])[0,1] for j in ix]
        rows.append(dict(measure=col,pitchers=len(z),pearson=float(np.corrcoef(x,y)[0,1]),spearman=float(spearmanr(x,y).statistic),
            lo=float(np.nanquantile(cor,.025)),hi=float(np.nanquantile(cor,.975))))
    save('historical_stability',pd.DataFrame(rows));save('historical_stability_pitchers',z)
    return rows

def historical_benchmark(f,profiles):
    # Both nuisance folds use 2024+2025 only; benchmark is deliberately descriptive
    # stability, not an independently trained historical hindcast.
    q=f[f.year.eq(2025)].merge(profiles['2024'].query('n>=200')[['pitcher','adjusted','raw','border','called']],on='pitcher',suffixes=('','_hist'))
    q['loss']=q.outside*q.called;q['lost_runs']=0;q['initial_strike']=q.called;q['positive_inventory']=1
    q=q.rename(columns={'called':'observed_called','border':'observed_border','called_hist':'called','border_hist':'border'})
    g=grouped(q).merge(q[['pitcher','adjusted','raw','border','called']].drop_duplicates(),on='pitcher',validate='many_to_one')
    hf=g.game_pk.map(fold_game(g.game_pk,2));tr=g[hf.eq(0)];te=g[hf.eq(1)]
    fits,cv=fit_maps(tr);write('historical_benchmark_models.json',fits);save('historical_benchmark_cv',cv)
    perf,_=evaluate(te,fits,'historical_benchmark')
    return dict(training_games=tr.game_pk.nunique(),evaluation_games=te.game_pk.nunique(),
        training_events=int(tr.y.sum()),evaluation_events=int(te.y.sum()),evaluation_pitchers=te.pitcher.nunique(),
        label='2025 game-disjoint mapping diagnostic with 2024 profiles; nuisance functions used 2024-2025 covariates/outcomes, so this is a stability benchmark, not a clean 2024-only prediction placebo')

def refit_bootstrap(tr,te,fits,b=500):
    names=['Simple combined','Simple + adjusted'];ids=np.union1d(tr.pitcher,te.pitcher);index=pd.Index(ids)
    a=index.get_indexer(tr.pitcher);v=index.get_indexer(te.pitcher);rng=np.random.default_rng(SEED+4)
    mats={n:(matrix(tr,fits[n]['cols'],np.array(fits[n]['mu']),np.array(fits[n]['sd']))[0],
        matrix(te,fits[n]['cols'],np.array(fits[n]['mu']),np.array(fits[n]['sd']))[0]) for n in names}
    draws=[]
    for i in range(b):
        w=np.bincount(rng.integers(0,len(ids),len(ids)),minlength=len(ids));loss={}
        for name in names:
            X,V=mats[name];coef=fit(X,tr.y.to_numpy(),tr.n.to_numpy(),fits[name]['penalty'],w[a])
            loss[name]=logloss(te.y,te.n,expit(V@coef))
        gain=np.sum(w[v]*(loss[names[0]]-loss[names[1]]));den=np.sum(w[v]*loss[names[0]])
        draws.append(dict(draw=i,relative_logloss_gain_pct=100*gain/den))
    d=pd.DataFrame(draws);save('training_map_refit_draws',d)
    write('training_map_refit_uncertainty.json',dict(draws=b,estimate=float(d.relative_logloss_gain_pct.median()),
        lo=float(d.relative_logloss_gain_pct.quantile(.025)),hi=float(d.relative_logloss_gain_pct.quantile(.975)),
        interpretation='Paired pitcher cluster bootstrap refits training603 mapping, holds historical nuisance/profiles, standardization and chosen penalties fixed; not full pipeline uncertainty'))

def main():
    before=json.loads((OUT/'preservation_before.json').read_text());assert snapshot()==before
    f,profiles=historical();st=stability(profiles)
    h=profiles['2024_2025'];h=h[h.n.ge(200)].copy()
    # Freeze all training fits before selecting/loading exploration outcome subset.
    p=pd.read_pickle(OUT/'authorized_2026_takes.pkl.gz');allowed(p)
    p['initial_strike']=p.human_call.eq('S').astype(int);p['positive_inventory']=p.bat_inventory.gt(0).astype(int)
    trp=p[p.split.eq('training')].merge(h[['pitcher','adjusted','raw','border','called']],on='pitcher',validate='many_to_one')
    train=grouped(trp).merge(h[['pitcher','adjusted','raw','border','called']],on='pitcher',validate='many_to_one')
    fits,cv=fit_maps(train);write('frozen_2026_models.json',fits);save('training_cv',cv)
    frozen_sha=sha(OUT/'frozen_2026_models.json')
    tep=p[p.split.eq('exploration')].merge(h[['pitcher','adjusted','raw','border','called']],on='pitcher',validate='many_to_one')
    test=grouped(tep).merge(h[['pitcher','adjusted','raw','border','called']],on='pitcher',validate='many_to_one')
    assert not set(train.game_pk)&set(test.game_pk)
    perf,preds=evaluate(test,fits)
    save('training_pitcher_games',train);save('exploration_pitcher_games',test)
    flow=[]
    for label,z in [('all_authorized',p),('training_matched',trp),('exploration_matched',tep),('exploration_unmatched',p[p.split.eq('exploration')&~p.pitcher.isin(h.pitcher)])]:
        counts=z.groupby('pitcher').loss.agg(['size','sum'])
        flow.append(dict(stage=label,takes=len(z),games=z.game_pk.nunique(),pitchers=z.pitcher.nunique(),events=int(z.loss.sum()),
            pitchers_with_event=int(counts['sum'].gt(0).sum()),pitchers_ge5_events=int(counts['sum'].ge(5).sum()),
            pitchers_ge10_events=int(counts['sum'].ge(10).sum()),median_takes=float(counts['size'].median()),median_events=float(counts['sum'].median()),
            lost_run_stakes=float(z.lost_runs.sum()),initial_strikes=int(z.initial_strike.sum()),positive_inventory_takes=int(z.positive_inventory.sum())))
    save('sample_flow',pd.DataFrame(flow))
    pg=tep.groupby('pitcher').agg(takes=('loss','size'),losses=('loss','sum'),lost_run_stakes=('lost_runs','sum'),
        games=('game_pk','nunique'),initial_strikes=('initial_strike','sum'),positive_inventory=('positive_inventory','sum'))
    save('pitcher_event_support',pg.reset_index())
    # Common-ruler run burden: train the same maps using fractional correction stakes
    # normalized by the training average corrected pitch's stake. Bounded pseudo-binomial
    # estimating equation; not likelihood inference. Only an explicitly secondary score.
    ruler=trp.loc[trp.loss.eq(1),'stake'].mean()
    rt=train.copy();re=test.copy();rt.y=rt.lost_runs/ruler;re.y=re.lost_runs/ruler
    runmodels={k:MODELS[k] for k in ['Simple combined','Simple + adjusted']}
    rf,rcv=fit_maps(rt,runmodels);write('secondary_run_models.json',rf);save('secondary_run_cv',rcv)
    runrows=[]
    for name,fit_ in rf.items():
        pred=predict(re,fit_)*ruler;re['expected_runs']=re.n*pred
        pp=re.groupby('pitcher')[['n','lost_runs','expected_runs']].sum()
        rmse=float(np.sqrt(np.average((1000*(pp.lost_runs-pp.expected_runs)/pp.n)**2,weights=pp.n)))
        re['se_'+name]=(re.lost_runs-re.expected_runs)**2
        runrows.append(dict(model=name,run_rate_rmse_per1000=rmse,predicted_run_stakes=float(re.expected_runs.sum()),observed_run_stakes=float(re.lost_runs.sum())))
    re['gain']=re['se_Simple combined']-re['se_Simple + adjusted'];re['units']=1
    write('secondary_run_uncertainty.json',dict(stake_mean=float(ruler),mean_squared_pitcher_game_error_gain=float(re.gain.mean()),
        pitcher_ci=cluster_ci(re,'gain','units','pitcher'),game_ci=cluster_ci(re,'gain','units','game_pk'),
        caveat='Mean squared pitcher-game run-stake error; mapping fit with fractional binomial quasi-score and fixed training ruler, not a causal value estimate'))
    save('secondary_run_performance',pd.DataFrame(runrows))
    # Exposure and catcher continuity diagnostics with exactly the frozen primary maps.
    historically_seen=set(zip(f.pitcher,f.fielder_2))
    tep['seen_pair']=[(a,b) in historically_seen for a,b in zip(tep.pitcher,tep.fielder_2)]
    diags=[]
    for label,mask in [('seen_pitcher_catcher',tep.seen_pair),('new_pitcher_catcher',~tep.seen_pair),
                       ('positive_batting_inventory',tep.bat_inventory.gt(0)),('zero_batting_inventory',tep.bat_inventory.eq(0)),
                       ('initial_called_strikes',tep.initial_strike.eq(1))]:
        z=tep[mask];gg=grouped(z).merge(h[['pitcher','adjusted','raw','border','called']],on='pitcher',validate='many_to_one')
        if len(gg)==0:continue
        probs={n:predict(gg,fits[n]) for n in ['Simple combined','Simple + adjusted']}
        ll0=logloss(gg.y,gg.n,probs['Simple combined']);ll1=logloss(gg.y,gg.n,probs['Simple + adjusted'])
        diags.append(dict(subset=label,takes=len(z),events=int(z.loss.sum()),pitchers=z.pitcher.nunique(),games=z.game_pk.nunique(),
            relative_logloss_gain_pct=float(100*(ll0-ll1).sum()/ll0.sum()),
            note='Initial-called-strike subset uses frozen all-take probabilities and is not a calibrated conditional prediction model' if label=='initial_called_strikes' else 'Frozen all-take probabilities, no subgroup refitting'))
    save('composition_diagnostics',pd.DataFrame(diags))
    # Profile distributions split by historical receiving continuity and pitch type shifts.
    histtype=f.groupby(['pitcher','pitch_type']).size().unstack(fill_value=0)
    newtype=tep.groupby(['pitcher','pitch_type']).size().unstack(fill_value=0)
    histtype,newtype=histtype.align(newtype,join='outer',axis=1,fill_value=0)
    ht=histtype.div(histtype.sum(axis=1),axis=0);nt=newtype.div(newtype.sum(axis=1),axis=0)
    tv=.5*(nt-ht.reindex(nt.index)).abs().sum(axis=1)
    save('pitch_type_composition_shift',tv.rename('total_variation_take_mix').reset_index())
    hb=historical_benchmark(f,profiles);write('historical_benchmark_design.json',hb)
    refit_bootstrap(train,test,fits)
    row=perf.set_index('model').loc['Simple + adjusted'];base=perf.set_index('model').loc['Simple combined']
    pursue=bool(row.relative_gain_pct>=1 and row.relative_pitcher_lo>0 and row.relative_game_lo>0 and row.pitcher_rmse_per1000<=base.pitcher_rmse_per1000)
    write('decision.json',dict(pursue=pursue,relative_logloss_gain_pct=float(row.relative_gain_pct),
        pitcher_ci=[float(row.relative_pitcher_lo),float(row.relative_pitcher_hi)],game_ci=[float(row.relative_game_lo),float(row.relative_game_hi)],
        planned_minimum_relative_gain_pct=1,exploration_reused=True,causal_abs_effect_identified=False,
        frozen_models_sha256=frozen_sha,models_unchanged=sha(OUT/'frozen_2026_models.json')==frozen_sha,
        historical_measure_uncertainty_fully_propagated=False))
    assert snapshot()==before,'Earlier files changed'
    print(perf.to_string(index=False),flush=True)
    print(pd.DataFrame(flow).to_string(index=False),flush=True)

if __name__=='__main__':main()
