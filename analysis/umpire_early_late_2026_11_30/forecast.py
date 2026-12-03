"""One fixed prospective-history, game-disjoint forecasting diagnostic.

Game-level only: the audited source has no usable umpire identity.
See prediction_protocol.json, written before any model fit.
"""
from audit import *
from scipy.special import expit,logit
from scipy.stats import norm
from sklearn.ensemble import HistGradientBoostingClassifier
import joblib

SEED=20261130
NUM=['plate_x','plate_z','sz_bot','sz_top','z_norm','distance','release_speed',
     'balls','strikes','inning','outs_when_up','bases','margin','month']
CAT=['stand','p_throws','pitch_type','fielder_2','batting_team','fielding_team','inning_topbot']
PARAM=dict(learning_rate=.1,max_iter=100,max_leaf_nodes=15,min_samples_leaf=100,
           l2_regularization=10,early_stopping=False,random_state=SEED)

def encode(train,test):
    a=train[NUM].to_numpy(dtype=float,na_value=np.nan)
    b=test[NUM].to_numpy(dtype=float,na_value=np.nan)
    maps={}
    for col in CAT:
        levels=sorted(train[col].dropna().unique().tolist())
        assert len(levels)<=255,(col,len(levels))
        maps[col]=levels
        x=pd.Categorical(train[col],categories=levels).codes.astype(float)
        z=pd.Categorical(test[col],categories=levels).codes.astype(float)
        x[x<0]=np.nan;z[z<0]=np.nan
        a=np.column_stack([a,x]);b=np.column_stack([b,z])
    return a,b,maps

def losses(y,p):
    p=np.clip(p,1e-8,1-1e-8)
    return -y*np.log(p)-(1-y)*np.log1p(-p),(y-p)**2

def calibration(y,p,g):
    # Evaluation-only logistic intercept/slope with game-cluster sandwich.
    x=np.column_stack([np.ones(len(p)),logit(p)])
    beta=np.array([0.,1.])
    for _ in range(30):
        q=expit(x@beta);h=x.T@((q*(1-q))[:,None]*x)
        step=np.linalg.solve(h,x.T@(y-q));beta+=step
        if np.max(np.abs(step))<1e-10:break
    q=expit(x@beta);bread=np.linalg.inv(x.T@((q*(1-q))[:,None]*x))
    scores=pd.DataFrame(x*(y-q)[:,None]).groupby(np.asarray(g)).sum().to_numpy()
    cov=bread@(scores.T@scores)@bread*len(scores)/(len(scores)-1)
    se=np.sqrt(np.diag(cov))
    return beta,se

def main():
    protocol=HERE/'prediction_protocol.json';assert protocol.exists()
    manifest=json.loads((OUT/'source_manifest.json').read_text())
    cache=Path(manifest['cache']);assert sha(cache)==manifest['cache_sha256']
    p=pd.read_pickle(cache)
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    trids=set(split.loc[split.split.eq('training'),'game_pk'].astype(int))
    teids=set(split.loc[split.split.eq('exploration'),'game_pk'].astype(int))
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'].astype(int))
    assert set(p.game_pk)==trids|teids and not set(p.game_pk)&reserved
    geom=np.isfinite(p[['plate_x','plate_z','sz_bot','sz_top']]).all(axis=1)&p.sz_bot.gt(0)&p.sz_top.gt(p.sz_bot)
    sample=p.description.isin(CALLED)&p.human_call.isin(['B','S'])&p.inning.between(1,9)&p.pitch_type.ne('PO')&geom
    p=p.loc[sample].copy().reset_index(drop=True)
    p['margin']=(p.bat_score-p.fld_score).clip(-8,8)
    p['month']=pd.to_datetime(p.game_date).dt.month
    p['y']=p.human_call.eq('S').astype(int)
    p['xcell']=np.floor(p.plate_x/(17/24)/.25).astype(int)
    p['zcell']=np.floor(p.z_norm/.2).astype(int)
    tr=p[p.split.eq('training')].copy().reset_index(drop=True)
    te=p[p.split.eq('exploration')].copy().reset_index(drop=True)
    assert len(tr)==91126 and len(te)==202937
    assert tr.game_pk.nunique()==603 and te.game_pk.nunique()==1339
    assert not set(tr.game_pk)&set(te.game_pk)
    assert np.isfinite(p[NUM].drop(columns='release_speed')).all().all()
    rng=np.random.default_rng(SEED);games=np.array(sorted(trids));rng.shuffle(games)
    foldmap={int(g):i%5 for i,g in enumerate(games)}
    tr['fold']=tr.game_pk.map(foldmap);tr['pA']=np.nan
    for fold in range(5):
        fit=tr[tr.fold.ne(fold)];test=tr[tr.fold.eq(fold)]
        assert not set(fit.game_pk)&set(test.game_pk)
        x,z,_=encode(fit,test)
        m=HistGradientBoostingClassifier(**PARAM,categorical_features=[False]*len(NUM)+[True]*len(CAT))
        m.fit(x,fit.y);tr.loc[test.index,'pA']=m.predict_proba(z)[:,1]
        print(f'Cross-fit {fold+1}/5: {len(fit):,} fit, {len(test):,} out-of-game calls',flush=True)
    assert tr.pA.notna().all()
    x,z,maps=encode(tr,te)
    model=HistGradientBoostingClassifier(**PARAM,categorical_features=[False]*len(NUM)+[True]*len(CAT))
    model.fit(x,tr.y);te['pA']=model.predict_proba(z)[:,1]
    joblib.dump(dict(model=model,numeric=NUM,categorical=CAT,categories=maps),OUT/'baseline_model.joblib')
    print('Final baseline fitted; no exploration labels used in fitting',flush=True)
    summaries=[]
    for label,f in [('training',tr),('exploration',te)]:
        e=f[f.inning.le(3)].copy();e['r']=e.y-e.pA;e['info']=e.pA*(1-e.pA)
        s=e.groupby('game_pk').agg(early_n=('y','size'),r=('r','sum'),information=('info','sum'),max_signal_inning=('inning','max')).reset_index()
        s['split']=label;summaries.append(s)
    s=pd.concat(summaries,ignore_index=True);st=s[s.split.eq('training')]
    mu=float(st.r.sum()/st.information.sum())
    tau2=float(max(0,(((st.r-mu*st.information)**2-st.information).sum()/(st.information**2).sum())))
    s['offset']=tau2*(s.r-mu*s.information)/(1+tau2*s.information)
    s['shrink_weight']=tau2*s.information/(1+tau2*s.information)
    te=te.merge(s.loc[s.split.eq('exploration'),['game_pk','offset','early_n']],on='game_pk',validate='many_to_one')
    te['pB']=expit(logit(te.pA)+te.offset)
    late=te[te.inning.ge(4)].copy()
    assert len(late)==132733 and late.game_pk.nunique()==1339
    late['borderline']=late.pA.between(.1,.9)
    for name in ['A','B']:
        late['ll'+name],late['bs'+name]=losses(late.y.to_numpy(),late['p'+name].to_numpy())
    late['abs_change']=np.abs(late.pB-late.pA)
    cols=KEY+['inning','y','pA','pB','offset','early_n','borderline','xcell','zcell','stand','llA','llB','bsA','bsB','abs_change']
    late[cols].to_pickle(OUT/'exploration_later_predictions.pkl.gz',compression={'method':'gzip','mtime':0})
    save('early_game_signal',s)
    save('training_game_folds',tr[['game_pk','fold']].drop_duplicates().sort_values('game_pk'))
    tr[KEY+['inning','y','pA','fold']].to_pickle(OUT/'training_crossfit_predictions.pkl.gz',compression={'method':'gzip','mtime':0})
    te.loc[te.inning.le(3),KEY+['inning','y','pA','xcell','zcell','stand']].to_pickle(OUT/'exploration_early_predictions.pkl.gz',compression={'method':'gzip','mtime':0})
    games=np.array(sorted(teids));ng=len(games)
    rng=np.random.default_rng(SEED+1)
    draws=rng.integers(0,ng,size=(2000,ng))
    rows=[];aggs=[]
    def evaluate(name,f):
        g=f.groupby('game_pk').agg(n=('y','size'),llA=('llA','sum'),llB=('llB','sum'),bsA=('bsA','sum'),bsB=('bsB','sum'),abs_change=('abs_change','sum')).reindex(games,fill_value=0)
        aggs.append(g.reset_index().assign(target=name))
        for metric in ['ll','bs','abs_change']:
            n=g.n.to_numpy();den=n[draws].sum(axis=1)
            if metric=='abs_change':
                v=g[metric].to_numpy();v0=float(v.sum()/n.sum());b=v[draws].sum(axis=1)/den
                rows.append(dict(target=name,metric=metric,n=len(f),games=int((n>0).sum()),baseline=None,early_history=None,gain=v0,ci_low=float(np.quantile(b,.025)),ci_high=float(np.quantile(b,.975)),weighting='pitch'))
            else:
                a=g[metric+'A'].to_numpy();b=g[metric+'B'].to_numpy();boot=(a-b)[draws].sum(axis=1)/den
                rows.append(dict(target=name,metric=metric,n=len(f),games=int((n>0).sum()),baseline=float(a.sum()/n.sum()),early_history=float(b.sum()/n.sum()),gain=float((a-b).sum()/n.sum()),ci_low=float(np.quantile(boot,.025)),ci_high=float(np.quantile(boot,.975)),weighting='pitch'))
    evaluate('all_later_calls',late)
    evaluate('baseline_borderline_p0.1_0.9',late[late.borderline])
    # Compare models on identical calls, then fix each game's coarse location mix.
    keys=['game_pk','xcell','zcell','stand']
    early=te[te.inning.le(3)]
    ec=early.groupby(keys).size().rename('early_cell_n')
    lc=late.groupby(keys).agg(n=('y','size'),llA=('llA','mean'),llB=('llB','mean'),bsA=('bsA','mean'),bsB=('bsB','mean'),abs_change=('abs_change','mean'))
    common=lc.join(ec,how='inner').reset_index()
    common['w']=common.early_cell_n/common.groupby('game_pk').early_cell_n.transform('sum')
    for col in ['llA','llB','bsA','bsB','abs_change']:common[col]*=common.w
    standardized=common.groupby('game_pk')[['llA','llB','bsA','bsB','abs_change']].sum().reindex(games)
    assert standardized.notna().all().all()
    for metric in ['ll','bs','abs_change']:
        if metric=='abs_change':
            v=standardized[metric].to_numpy();boot=v[draws].mean(axis=1)
            a=b=None;gain=float(v.mean())
        else:
            av=standardized[metric+'A'].to_numpy();bv=standardized[metric+'B'].to_numpy();boot=(av-bv)[draws].mean(axis=1)
            a=float(av.mean());b=float(bv.mean());gain=float((av-bv).mean())
        rows.append(dict(target='early_location_standardized',metric=metric,n=int(common.n.sum()),games=ng,baseline=a,early_history=b,gain=gain,ci_low=float(np.quantile(boot,.025)),ci_high=float(np.quantile(boot,.975)),weighting='equal game, early common-cell weights'))
    save('forecast_results_table',pd.DataFrame(rows));save('game_metric_sums',pd.concat(aggs,ignore_index=True))
    save('spatial_common_support_cells',common);save('spatial_standardized_game_metrics',standardized.reset_index())
    cal=[];bins=[]
    for name in ['A','B']:
        pp=late['p'+name].to_numpy();yy=late.y.to_numpy();beta,se=calibration(yy,pp,late.game_pk)
        for j,param in enumerate(['intercept','slope']):
            cal.append(dict(model=name,parameter=param,estimate=beta[j],se=se[j],ci_low=beta[j]-1.96*se[j],ci_high=beta[j]+1.96*se[j],cluster='game'))
        temp=late[['game_pk','y']].copy();temp['p']=pp;temp['bin']=np.minimum((pp*10).astype(int),9)
        for binid in range(10):
            z=temp[temp.bin.eq(binid)];g=z.groupby('game_pk').agg(n=('y','size'),s=('y','sum')).reindex(games,fill_value=0)
            den=g.n.to_numpy()[draws].sum(axis=1);obs=g.s.to_numpy()[draws].sum(axis=1)/den
            bins.append(dict(model=name,bin=binid,n=len(z),mean_prediction=float(z.p.mean()),observed=float(z.y.mean()),observed_ci_low=float(np.quantile(obs,.025)),observed_ci_high=float(np.quantile(obs,.975))))
    save('calibration_summary',pd.DataFrame(cal));save('calibration_bins',pd.DataFrame(bins))
    primary=next(r for r in rows if r['target']=='all_later_calls' and r['metric']=='ll')
    border=next(r for r in rows if r['target']=='baseline_borderline_p0.1_0.9' and r['metric']=='abs_change')
    meta=dict(protocol_sha256=sha(protocol),parameters=PARAM,numeric_features=NUM,categorical_features=CAT,baseline_fits=6,model_specifications=1,signal_coefficient=1,mu=mu,tau2=tau2,median_exploration_shrink_weight=float(s.loc[s.split.eq('exploration'),'shrink_weight'].median()),training_calls=len(tr),training_games=603,training_later_outcomes_used_for_signal_hyperparameters=False,exploration_early_calls=len(early),exploration_later_calls=len(late),exploration_games=ng,common_support_later_calls=int(common.n.sum()),common_support_later_fraction=float(common.n.sum()/len(late)),common_support_early_calls=int(common.early_cell_n.sum()),bootstrap_draws=2000,primary_ll_relative_gain=float(primary['gain']/primary['baseline']),practical_numerical_gate=bool(primary['gain']>=.001 and border['gain']>=.01),identity_control_available=False,go=False,protected_games_accessed=False,earlier_artifacts_preserved=preserve())
    dump('forecast_decision.json',meta)
    status=pd.DataFrame([dict(metric=r['metric'],target=r['target'],baseline_value=r['baseline'],early_signal_value=r['early_history'],increment=r['gain'],status='Game-level forecast only; historical umpire-identity adjustment unavailable') for r in rows])
    save('forecast_result_status',status)
    d=json.loads((OUT/'decision.json').read_text());d.update(predictive_effect_tested=True,predictive_effect_zero_claimed=False,forecast_models_fitted=6,predictive_effect_scope='Game-level history diagnostic, not identity-adjusted umpire learning',go=False);dump('decision.json',d)
    manifest['audit_stage_forecast_models_fitted']=0
    manifest['forecast_models_fitted']=6
    manifest['forecast_scope']='Game-level diagnostic; historical umpire-identity control unavailable'
    dump('source_manifest.json',manifest)
    print(pd.DataFrame(rows).to_string(index=False),flush=True)
    print(json.dumps(meta,indent=2),flush=True)

if __name__=='__main__':main()
