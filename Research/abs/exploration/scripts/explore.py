"""Six-idea ABS feasibility study. Run from any directory; no downloads.

Reads existing, hash-checked nonreserved caches. SQLite is opened read-only only
for permitted-game score validation and inventory-denominator reconciliation.
Earlier results are never overwritten. See methods.md for inference limits.
"""
from pathlib import Path
import sys, json, hashlib, sqlite3, os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
os.environ.setdefault('MPLCONFIGDIR','/private/tmp/stc220-abs-mpl')
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.special import expit, logit
from scipy.sparse.linalg import splu
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'Research/abs/exploration'; RES=OUT/'results'; FIG=OUT/'figures'
sys.path.insert(0,str(ROOT/'analysis'))
from abs_inventory import reconstruct, KEY, CALLED
from abs_candidates_methods import clustered_ratio, correlation, beta_binomial, posterior, paired_gain, ridge_context
OLD=ROOT/'results/abs_research_candidates'

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()
def jsave(name,obj):
    (RES/(name+'.json')).write_text(json.dumps(obj,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
def save(name,f): f.to_csv(RES/(name+'.csv'),index=False)
def figsave(name,fig,caption):
    fig.savefig(FIG/(name+'.png'),dpi=170,bbox_inches='tight')
    fig.savefig(FIG/(name+'.svg'),bbox_inches='tight')
    (FIG/(name+'.txt')).write_text(caption+'\n');plt.close(fig)

def load_and_audit():
    source=json.loads((OLD/'data_manifest.json').read_text())
    db=ROOT/'Data/MLB.sqlite';st=db.stat()
    assert (st.st_size,st.st_mtime_ns)==(source['source_size'],source['source_mtime_ns'])
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    assert sha(ROOT/'results/exploratory_directions/game_split.csv')==source['split_sha256']
    ids=sorted(split.loc[split.split.isin(['training','exploration']),'game_pk'].astype(int))
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert len(ids)==1942 and len(reserved)==483 and not set(ids)&reserved
    f=pd.read_pickle(OLD/'mlb_opportunities.pkl.gz')
    assert sha(OLD/'mlb_opportunities.pkl.gz')==source['model_data_sha256']
    assert not f.duplicated(KEY).any() and set(f.game_pk)<=set(ids)
    assert f.own_inventory.isin([1,2]).all() and f.success.le(f.attempt).all()
    assert (f.split==f.game_pk.map(split.set_index('game_pk').split)).all()
    # Minimal raw audit; no reserved-game data or aggregate queries are read.
    cols=KEY+['game_date','inning','inning_topbot','home_team','away_team','batter','pitcher','fielder_2',
        'description','balls','strikes','bat_score','fld_score','home_score','away_score',
        'post_home_score','post_away_score']
    clause=" WHERE year=2026 AND game_type='R' AND game_pk IN ("+','.join('?' for _ in ids)+')'
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        c.execute('PRAGMA query_only=ON')
        sql='SELECT '+','.join(cols)+' FROM pitches'+clause
        raw=pd.read_sql_query(sql,c,params=ids)
        challenges=pd.read_sql_query('SELECT * FROM abs_challenges'+clause,c,params=ids)
        schemas={t:pd.read_sql_query('PRAGMA table_info('+t+')',c).to_dict('records') for t in ['pitches','games','abs_games','abs_challenges']}
    jsave('query_ledger',dict(sql=sql,challenge_sql='SELECT * FROM abs_challenges'+clause,permitted_ids=ids,rows=len(raw),reserved_rows=0))
    jsave('schema',schemas)
    assert set(raw.game_pk)<=set(ids) and set(challenges.game_pk)<=set(ids)
    p,issues,_=reconstruct(raw,challenges);assert issues.empty
    assert raw[['bat_score','fld_score','home_score','away_score']].notna().all().all()
    batting_home=raw.inning_topbot.eq('Bot')
    assert raw.bat_score.eq(raw.home_score.where(batting_home,raw.away_score)).all()
    assert raw.fld_score.eq(raw.away_score.where(batting_home,raw.home_score)).all()
    # The before-score also equals the previous event's after-score, except the
    # first record. This is an audit only: after-scores never become predictors.
    ordered=raw.sort_values(KEY); nonfirst=ordered.groupby('game_pk').cumcount().gt(0)
    transition={s:int((ordered[s+'_score'].ne(ordered.groupby('game_pk')['post_'+s+'_score'].shift())&nonfirst).sum()) for s in ['home','away']}
    mismatch=np.zeros(len(ordered),bool)
    for side in ['home','away']:
        mismatch|=(ordered[side+'_score'].ne(ordered.groupby('game_pk')['post_'+side+'_score'].shift())&nonfirst).to_numpy()
    changed_games=set(ordered.loc[mismatch,'game_pk'])
    check=ordered.loc[mismatch].copy()
    for side in ['home','away']:check['previous_post_'+side]=ordered.groupby('game_pk')['post_'+side+'_score'].shift().loc[check.index]
    save('score_transition_flags',check)
    # Non-pitch scoring events may occur between recorded pitches. Explicit
    # pre-pitch fields are authoritative; lagged after-scores are not replacements.
    f['score_transition_flag']=f.game_pk.isin(changed_games)
    p['split']=p.game_pk.map(split.set_index('game_pk').split)
    p=p[p.inning.le(9)&p.description.isin(CALLED)].copy()
    p['role']=np.where(p.human_call.eq('S'),'Batter','Defense')
    own_home=p.home_challenges_before.where(p.role.eq('Batter')==p.inning_topbot.eq('Bot'),p.away_challenges_before)
    p['own_inventory']=own_home.astype(int)
    p['own_margin']=(p.bat_score-p.fld_score)*np.where(p.role.eq('Batter'),1,-1)
    p['status']=np.select([p.own_margin.gt(0),p.own_margin.lt(0)],['Leading','Trailing'],default='Tied')
    p['attempt']=p.is_overturned.notna().astype(int)
    p['success']=p.is_overturned.fillna(0).astype(int)
    for keys,name in [(['split','role','own_inventory'],'denominator_flow'),(['split','role','status','own_inventory'],'all_called_status')]:
        save(name,p.groupby(keys).agg(pitches=('attempt','size'),attempts=('attempt','sum'),overturns=('success','sum'),games=('game_pk','nunique')).reset_index())
    support=p[p.own_inventory.gt(0)]
    assert len(support)==len(f) and int(support.attempt.sum())==int(f.attempt.sum())
    a=f.merge(support[KEY+['own_inventory']],on=KEY,suffixes=('','_audit'),validate='one_to_one')
    assert a.own_inventory.eq(a.own_inventory_audit).all()
    f['own_margin']=(f.bat_score-f.fld_score)*np.where(f.role.eq('Batter'),1,-1)
    f['own_team']=f.batting_team.where(f.role.eq('Batter'),f.fielding_team)
    f['status']=np.select([f.own_margin.gt(0),f.own_margin.lt(0)],['Leading','Trailing'],default='Tied')
    f['score_bin']=f.own_margin.clip(-5,5).astype(int)
    f['home']=f.own_team.eq(f.home_team).astype(int)
    f['bases']=sum(f['on_'+str(i)+'b'].notna().astype(int)*2**(i-1) for i in range(1,4))
    f['state']=((f.bases*3+f.outs_when_up)*4+f.balls)*3+f.strikes
    # Fit value ruler strictly before the evaluation window. No future game
    # outcomes enter a pitch's run-stake predictor or policy illustration.
    import importlib.util
    spec=importlib.util.spec_from_file_location('ruler_prepare',ROOT/'analysis/longitudinal/prepare.py')
    ruler=importlib.util.module_from_spec(spec);spec.loader.exec_module(ruler)
    value_raw=pd.read_pickle(ROOT/'results/longitudinal_abs/training_ruler_inputs.pkl.gz')
    dates=pd.to_datetime(value_raw.game_pk.map(split.set_index('game_pk').game_date))
    value_raw=value_raw[dates.lt('2026-05-01')].copy()
    rv,_=ruler.tables(value_raw);save('chronological_run_value_table',rv)
    jsave('run_value_provenance',dict(training_end='2026-04-30',evaluation_start='2026-05-01',training_games=value_raw.game_pk.nunique(),training_rows=len(value_raw),training_complete_value_pitches=int(value_raw.complete_value_half.sum()),negative_stake_states=int(rv.untruncated_stake.lt(0).sum()),method='RE288 shrunk by 100 pseudopitches toward training RE24; negative ball-minus-strike stakes truncated at zero'))
    f['run_stake']=rv.set_index('state').stake.reindex(f.state).to_numpy()
    f.loc[f.date.lt('2026-05-01'),'run_stake']=np.nan
    assert f.loc[f.date.ge('2026-05-01'),'run_stake'].notna().all()
    # Only schema and one import metadata row from the unrelated tracking DB.
    with sqlite3.connect((ROOT/'Data/TM.sqlite').as_uri()+'?mode=ro',uri=True) as c:
        tm_cols=[x[1] for x in c.execute('PRAGMA table_info(pitches)')]
        tm_meta=c.execute('SELECT * FROM file_metadata LIMIT 1').fetchone()
    save('missingness',pd.DataFrame(dict(column=f.columns,missing=f.isna().sum().to_numpy(),rows=len(f))))
    save('sample_counts',f.groupby(['split','role']).agg(opportunities=('attempt','size'),attempts=('attempt','sum'),overturns=('success','sum'),games=('game_pk','nunique'),actors=('actor_id','nunique')).reset_index())
    save('actual_initiators',f[f.attempt.eq(1)].groupby(['split','person_role']).agg(challenges=('attempt','size'),overturns=('success','sum'),players=('challenging_player_id','nunique')).reset_index())
    jsave('data_audit',dict(source_dates=[str(raw.game_date.min()),str(raw.game_date.max())],opportunity_dates=[f.date.min(),f.date.max()],
        raw_rows=len(raw),opportunities=len(f),challenges=int(f.attempt.sum()),ordinary_called=len(p),exhausted_called=int(p.own_inventory.eq(0).sum()),
        score_transition_mismatches=transition,score_transition_flag_games=len(changed_games),score_orientation_verified=True,inventory_reconstructed=True,
        geometry_missing=int(f.geometry_missing.sum()),catcher_mismatches=int(f.catcher_mismatch.sum()),tm_pitch_columns=tm_cols,tm_first_metadata_row=tm_meta,
        permitted_games=len(ids),reserved_games_excluded=len(reserved),source_size=st.st_size,source_mtime_ns=st.st_mtime_ns,
        full_season_complete='Not established: official schedule and feed reconciliation remains outstanding'))
    return f,db,st

def rates(f,keys,name):
    rows=[]
    for values,g in f.groupby(keys,observed=True):
        values=values if isinstance(values,tuple) else (values,)
        row=dict(zip(keys,values));row.update(clustered_ratio(g,'attempt'))
        success=clustered_ratio(g,'success','attempt')
        row.update({ 'success_'+k:v for k,v in success.items()})
        row['mean_margin_in']=g.oriented_margin.mean();row['last_inventory_share']=g.own_inventory.eq(1).mean()
        rows.append(row)
    out=pd.DataFrame(rows);save(name,out);return out

class Design:
    """Status model: trailing reference; fixed interactions with phase/inventory."""
    def __init__(self,train,context=True,geometry=True,players=False,stake=False,magnitude=False):
        self.context,self.geometry,self.players,self.stake,self.magnitude=context,geometry,players,stake,magnitude
        self.medians={v:float(train[v].median()) for v in ['release_speed','oriented_margin','z_norm','plate_x']}
        self.levels={}
        if context:
            for col in ['count','inning','month','bases','outs_when_up','stand','p_throws','pitch_family','own_team']:
                self.levels[col]=sorted(self.prep(train)[col].astype(str).unique())
        if players:
            for col in ['actor_id','pitcher']:self.levels[col]=sorted(train[col].astype(str).unique())
    def prep(self,f):
        f=f.copy();f['count']=f.balls.astype(str)+'-'+f.strikes.astype(str);return f
    def transform(self,f,status=None):
        f=self.prep(f);n=len(f);blocks=[];names=[];fe_start=None
        def add(x,name):
            x=np.asarray(x,dtype=float)
            if x.ndim==1:x=x[:,None]
            blocks.append(sparse.csr_matrix(x));names.extend([name] if x.shape[1]==1 else name)
        lead=f.status.eq('Leading').to_numpy() if status is None else np.full(n,status=='Leading')
        tied=f.status.eq('Tied').to_numpy() if status is None else np.full(n,status=='Tied')
        add(np.ones(n),'Intercept');add(lead,'leading');add(tied,'tied')
        if self.context:
            last=f.own_inventory.eq(1).to_numpy();add(last,'last_inventory')
            for val,label in [(lead,'leading'),(tied,'tied')]:
                add(val*last,label+'_last')
                for phase in [1,2]:add(val*f.phase.eq(phase),label+'_phase'+str(phase))
            for col,levels in self.levels.items():
                if col in ['actor_id','pitcher']:continue
                for lev in levels[1:]:add(f[col].astype(str).eq(lev),col+'='+lev)
            other=f.def_inventory.where(f.role.eq('Batter'),f.bat_inventory)
            for inv in [0,1]:add(other.eq(inv),'other_inventory'+str(inv))
            add(f.home,'home');add((f.release_speed.fillna(self.medians['release_speed'])-90)/10,'speed')
            add(f.release_speed.isna(),'speed_missing')
            if self.geometry:
                d=f.oriented_margin.fillna(self.medians['oriented_margin']).clip(-12,12)/3
                add(d,'margin')
                for knot in [-6,-3,-1,0,1,3,6]:add(np.maximum(d-knot/3,0),'margin_hinge'+str(knot))
                for sector in ['left','right','top','corner']:
                    add(f.sector.eq(sector),'sector'+sector);add(f.sector.eq(sector)*d,'sector_margin'+sector)
                add(f.geometry_missing,'geometry_missing')
                add(f.z_norm.fillna(self.medians['z_norm']).clip(-1,2),'z_norm')
                add(f.plate_x.fillna(self.medians['plate_x']).clip(-3,3),'plate_x')
            if self.stake:add(f.run_stake,'run_stake')
            if self.magnitude:
                add(f.own_margin.abs().clip(upper=5),'absolute_margin')
                add(lead*f.own_margin.abs().clip(upper=5),'leading_absolute_margin')
        if self.players:
            fe_start=len(names)
            for col in ['actor_id','pitcher']:
                levels=self.levels[col][1:];mapping={x:i for i,x in enumerate(levels)}
                codes=f[col].astype(str).map(mapping).fillna(-1).to_numpy(int);good=codes>=0
                blocks.append(sparse.csr_matrix((np.ones(good.sum()),(np.flatnonzero(good),codes[good])),shape=(n,len(levels))))
                names.extend([col+'='+v for v in levels])
        return sparse.hstack(blocks,format='csr'),names,fe_start

def fit_logistic(x,y,fe_start=None,fe_penalty=1):
    y=np.asarray(y,float);pen=np.full(x.shape[1],1e-6);pen[:3]=0
    if fe_start is not None:pen[fe_start:]=fe_penalty
    beta=np.zeros(x.shape[1]);beta[0]=logit(y.mean())
    def loss(b):
        eta=x@b;return np.sum(np.logaddexp(0,eta)-y*eta)+.5*np.dot(pen,b*b)
    for iteration in range(70):
        p=expit(x@beta);grad=np.asarray(x.T@(p-y)).ravel()+pen*beta
        h=(x.T@x.multiply((p*(1-p))[:,None])+sparse.diags(pen)).tocsc()
        lu=splu(h);step=lu.solve(grad);old=loss(beta);alpha=1.
        while loss(beta-alpha*step)>old-1e-4*alpha*np.dot(grad,step) and alpha>1e-8:alpha*=.5
        beta-=alpha*step
        if np.max(np.abs(grad))<1e-5:break
    else:raise ValueError('Logistic did not converge')
    p=expit(x@beta);h=(x.T@x.multiply((p*(1-p))[:,None])+sparse.diags(pen)).tocsc()
    return beta,p,splu(h),dict(iterations=iteration+1,gradient_max=float(np.max(np.abs(grad))),parameters=x.shape[1],n=len(y),fe_penalty=fe_penalty,logloss=float(np.mean(np.logaddexp(0,x@beta)-y*(x@beta))))

def inference(f,influence):
    def variance(key):
        sums=pd.Series(influence).groupby(key,sort=False).sum();g=len(sums)
        return float(np.square(sums).sum()*g/(g-1))
    game=variance(f.game_pk.to_numpy());actor=variance(f.actor_id.to_numpy())
    joint=variance(pd.MultiIndex.from_arrays([f.game_pk,f.actor_id]))
    total=game+actor-joint
    return np.sqrt(max(total,0)),np.sqrt(game),total

def score_models(f):
    rows=[];coef=[];diagnostics=[]
    for role in ['Batter','Defense']:
        g=f[f.split.eq('exploration')&f.role.eq(role)&~f.catcher_mismatch].copy().reset_index(drop=True)
        specs=[('raw',False,False,False,False,1),('context_team',True,False,False,False,1),
            ('geometry_team',True,True,False,False,1),('geometry_players',True,True,True,False,1),
            ('geometry_players_penalty5',True,True,True,False,5),
            ('geometry_players_magnitude',True,True,True,False,1),('geometry_players_score_consistent',True,True,True,False,1)]
        all_role=g.copy()
        for label,ctx,geom,players,stake,penalty in specs:
            g=all_role[~all_role.score_transition_flag].reset_index(drop=True) if label.endswith('score_consistent') else all_role
            print('Fitting #7',role,label,flush=True)
            builder=Design(g,ctx,geom,players,stake,magnitude=label.endswith('magnitude'));x,names,fe_start=builder.transform(g)
            beta,p,lu,diag=fit_logistic(x,g.attempt,fe_start,penalty)
            diag.update(role=role,specification=label,games=g.game_pk.nunique(),actors=g.actor_id.nunique());diagnostics.append(diag)
            for name in ['leading','tied']:
                contrast=np.zeros(len(beta));contrast[names.index(name)]=1
                infl=(x@lu.solve(contrast))*(g.attempt.to_numpy()-p)
                se,gse,var=inference(g,infl);estimate=float(contrast@beta)
                coef.append(dict(role=role,specification=label,term=name,log_odds=estimate,se=se,odds_ratio=np.exp(estimate),ci_low=np.exp(estimate-1.96*se),ci_high=np.exp(estimate+1.96*se),two_way_variance=var))
            xl,_,_=builder.transform(g,status='Leading');xt,_,_=builder.transform(g,status='Trailing')
            pl,pt=expit(xl@beta),expit(xt@beta);delta=pl-pt
            targets=[('all',np.ones(len(g),bool))]
            if ctx:
                targets += [('inventory_'+str(inv),g.own_inventory.eq(inv).to_numpy()) for inv in [1,2]]
                targets += [('phase_'+str(phase),g.phase.eq(phase).to_numpy()) for phase in [0,1,2]]
                targets += [('phase_'+str(phase)+'_inventory_'+str(inv),(g.phase.eq(phase)&g.own_inventory.eq(inv)).to_numpy()) for phase in [0,1,2] for inv in [1,2]]
            for target,mask in targets:
                n=int(mask.sum());est=float(delta[mask].mean())
                grad=np.asarray(xl[mask].T@(pl[mask]*(1-pl[mask]))-xt[mask].T@(pt[mask]*(1-pt[mask]))).ravel()/n
                infl=(x@lu.solve(grad))*(g.attempt.to_numpy()-p)
                # Include empirical target-composition variation, same games/persons.
                infl+=mask*(delta-est)/n
                se,gse,var=inference(g,infl)
                rows.append(dict(role=role,specification=label,target=target,n=n,model_n=len(g),attempts=int(g.attempt.sum()),estimate=est,se=se,ci_low=est-1.96*se,ci_high=est+1.96*se,game_only_se=gse,two_way_variance=var,
                    mde80_pp=100*2.8016*se,leading_standardized=pl[mask].mean(),trailing_standardized=pt[mask].mean()))
    save('idea7_models',pd.DataFrame(rows));save('idea7_odds_ratios',pd.DataFrame(coef));save('idea7_diagnostics',pd.DataFrame(diagnostics))
    return pd.DataFrame(rows)

def prior_candidates(f):
    """Recompute counts/correlations/EB and validate saved adjusted/OOS results."""
    exp=f[f.split.eq('exploration')]
    rates(exp,['role','month'],'idea56_monthly')
    rates(exp,['role','inning'],'idea62_inning')
    rates(exp,['role','phase','own_inventory'],'idea62_phase_inventory')
    rates(exp,['role','month','half'],'idea56_month_half')
    # Experience is prior observed history, not career ABS exposure.
    ex=exp.copy();ex['experience_bin']=pd.cut(ex.prior_observed_challenges,[-1,0,2,5,10,20,np.inf],labels=['0','1–2','3–5','6–10','11–20','21+'])
    rates(ex,['role','experience_bin'],'idea56_observed_experience')
    aaa=pd.read_csv(OLD/'aaa2025_players.csv');matched=[];cors=[];regs=[]
    import statsmodels.api as sm
    for role,source_role in [('Batter','batter'),('Defense','catcher')]:
        a=aaa[aaa.role.eq(source_role)].copy()
        m=f[f.role.eq(role)&(~f.catcher_mismatch|f.role.eq('Batter'))].groupby('actor_id').agg(mlb_n=('attempt','sum'),mlb_k=('success','sum'),mlb_opps=('attempt','size')).reset_index()
        a=a.merge(m,left_on='player_id',right_on='actor_id',validate='one_to_one')
        a['aaa_raw']=a.n_overturns/a.n_challenges.replace(0,np.nan);a['mlb_raw']=a.mlb_k/a.mlb_n.replace(0,np.nan)
        prior=beta_binomial(aaa.loc[aaa.role.eq(source_role),'n_overturns'],aaa.loc[aaa.role.eq(source_role),'n_challenges'])
        a['aaa_eb']=posterior(a.n_overturns,a.n_challenges,prior)['mean'];matched.append(a)
        for threshold in [1,5,10]:
            s=a[a.n_challenges.ge(threshold)&a.mlb_n.ge(threshold)]
            result=correlation(s,'aaa_raw','mlb_raw');result.update(role=source_role,min_challenges_each=threshold);cors.append(result)
        s=a[a.mlb_n.gt(0)].copy();predictor=logit(s.aaa_eb.clip(.001,.999));sd=float(predictor.std());xx=sm.add_constant((predictor-predictor.mean())/sd)
        fit=sm.GLM(np.column_stack([s.mlb_k,s.mlb_n-s.mlb_k]),xx,family=sm.families.Binomial()).fit(cov_type='HC1')
        b,se=float(fit.params.iloc[1]),float(fit.bse.iloc[1]);regs.append(dict(role=source_role,players=len(s),slope_per_aaa_eb_logit_sd=b,se=se,ci_low=b-1.96*se,ci_high=b+1.96*se,caveat='Unadjusted player-level binomial regression; HC1 omits cross-player game dependence and AAA estimation uncertainty; descriptive, not opportunity-difficulty adjustment'))
    save('idea71_matched_players',pd.concat(matched));save('idea71_correlations',pd.DataFrame(cors));save('idea71_regression',pd.DataFrame(regs))
    saved=pd.read_csv(OLD/'H1_correlations.csv');fresh=pd.DataFrame(cors)
    for _,r in fresh.iterrows():
        old=saved[(saved.role==r.role)&(saved.min_challenges_each==r.min_challenges_each)&saved.measure.eq('success')].iloc[0]
        assert abs(old.pearson-r.pearson)<1e-10 and old.players==r.players
    # Initiator rather than receiver attribution for repeatability.
    challenges=f[f.attempt.eq(1)].copy();halfrows=[]
    for role in ['Batter','Catcher','Pitcher']:
        g=challenges[challenges.person_role.eq(role)]
        h=g.groupby(['challenging_player_id','half']).agg(n=('success','size'),k=('success','sum')).unstack('half').fillna(0)
        for threshold in [1,5,10]:
            z=h[(h['n']['early']>=threshold)&(h['n']['late']>=threshold)]
            d=pd.DataFrame({'early':z['k']['early']/z['n']['early'],'late':z['k']['late']/z['n']['late']})
            r=correlation(d,'early','late');r.update(role=role,min_challenges_each=threshold);halfrows.append(r)
    save('idea41_correlations',pd.DataFrame(halfrows))
    imported=['H1_predictive_comparisons','H4_predictive_comparisons','H4_EB_priors','H4_player_rankings','H4_sample_summary','H4_adjusted_halves_catcher',
        'time_adjusted_associations','H3_bounded_standardized_contrasts','H3_early_late_decomposition','H1_overlap_counts','aaa_source_summary','H2_geometric_selection_rates']
    for name in imported: save('verified_prior_'+name,pd.read_csv(OLD/(name+'.csv')))
    # Re-evaluate frozen predictions; do not refit on evaluation observations.
    gains=[]
    for file in ['H1_exploration_predictions','H4_late_exploration_predictions']:
        z=pd.read_csv(OLD/(file+'.csv.gz'))
        keys=['role','measure'] if file.startswith('H1') else ['role','comparison']
        y='y' if file.startswith('H1') else 'success'
        for values,g in z.groupby(keys):
            r=paired_gain(g,g[y],g.baseline,g.augmented);r.update(dict(zip(keys,values)));r['source']=file;gains.append(r)
    save('recomputed_out_of_sample_gains',pd.DataFrame(gains))
    # Strict calendar split: all MLB fit observations precede evaluation.
    # AAA-only priors are fitted to 2025, not MLB data or the 2026 test cohort.
    predictive=[]
    for role,source_role in [('Batter','batter'),('Defense','catcher')]:
        a=aaa[aaa.role.eq(source_role)]
        known=set(a.player_id)
        source=f[f.role.eq(role)&f.actor_id.isin(known)&(~f.catcher_mismatch|f.role.eq('Batter'))].copy()
        for measure,outcome in [('usage','attempt'),('success','success')]:
            z=source if measure=='usage' else source[source.attempt.eq(1)]
            tr=z[z.split.eq('training')&z.date.lt('2026-07-01')].copy()
            te=z[z.split.eq('exploration')&z.date.ge('2026-07-01')].copy()
            k=a.n_challenges if measure=='usage' else a.n_overturns
            n=a.n_total_sample if measure=='usage' else a.n_challenges
            prior=beta_binomial(k,n);eb=posterior(k,n,prior)['mean']
            feature=pd.Series(logit(np.clip(eb,1e-6,1-1e-6)),index=a.player_id)
            p0,_=ridge_context(tr,te,outcome=outcome)
            p1,_=ridge_context(tr,te,outcome=outcome,extra_train=tr.actor_id.map(feature),extra_test=te.actor_id.map(feature))
            te['player_id']=te.actor_id  # opportunity actor, including unchallenged rows
            result=paired_gain(te,te[outcome],p0,p1)
            result.update(role=source_role,measure=measure,training_n=len(tr),training_end=tr.date.max(),evaluation_start=te.date.min(),evaluation_end=te.date.max(),
                limitation='Chronological and held-out games; intervals conditional on training fits and AAA estimates. Geometry-aware context benchmark; catcher attribution collective.')
            predictive.append(result)
    save('idea71_chronological_prediction',pd.DataFrame(predictive))
    jsave('prior_results_provenance',dict(recomputed=['H1 raw correlations, stable-ID joins, binomial regressions','H4 raw half correlations','monthly/inning/experience rates'],
        imported_adjusted_results=imported,original_verification=json.loads((OLD/'verification_results.json').read_text()),
        caveat='Adjusted models were fitted in the earlier repository study. Frozen outputs reused transparently; main prior verifier is rerun separately.'))

def strategy(f):
    g=f[f.split.eq('exploration')&f.date.ge('2026-05-01')].copy();rows=[]
    for role,sub in g.groupby('role'):
        attempts=sub[sub.attempt.eq(1)]
        for inv,a in attempts.groupby('own_inventory'):
            rows.append(dict(role=role,inventory=inv,challenges=len(a),overturns=int(a.success.sum()),mean_stake=a.run_stake.mean(),corrected_run_units=float((a.run_stake*a.success).sum()),
                limitation='Observed official corrections valued by fixed training run-expectancy ruler; excludes future inventory cost and is not causal runs gained'))
    save('idea100_observed_value',pd.DataFrame(rows));scenarios=[]
    for q in [.4,.6,.8]:
        for cost in [0,.02,.05,.10]:
            a=g[g.attempt.eq(1)].copy()
            # Illustrative shadow cost doubles for the last unit; neither cost
            # nor common private confidence q is estimated from these data.
            c=cost*np.where(a.own_inventory.eq(1),2,1)
            ev=q*a.run_stake-(1-q)*c;threshold=c/(a.run_stake+c).replace(0,np.nan)
            for role in ['Batter','Defense']:
                use=a.role.eq(role)
                scenarios.append(dict(role=role,assumed_success_probability=q,assumed_cost_with_two=cost,assumed_cost_with_one=2*cost,challenges=int(use.sum()),fraction_passing_threshold=float((ev[use]>=0).mean()),mean_expected_net_runs_under_assumptions=float(ev[use].mean()),median_break_even_p=float(threshold[use].median())))
    save('idea100_threshold_scenarios',pd.DataFrame(scenarios))
    bycount=g.groupby(['balls','strikes']).agg(opportunities=('attempt','size'),challenges=('attempt','sum'),mean_stake=('run_stake','mean'),min_stake=('run_stake','min'),max_stake=('run_stake','max')).reset_index();save('idea100_count_values',bycount)
    fig,axs=plt.subplots(1,2,figsize=(10,3.7))
    x=np.linspace(0,.7,150)
    for c in [.02,.05,.10,.20]:axs[0].plot(x,c/(x+c),label=f'C={c:.2f} runs')
    axs[0].set(xlabel='Value of changing strike to ball, G (runs)',ylabel='Break-even p = C / (G + C)',title='Illustrative decision thresholds');axs[0].legend(fontsize=8)
    labels=bycount.balls.astype(str)+'–'+bycount.strikes.astype(str)
    axs[1].bar(labels,bycount.mean_stake,color='#197b85');axs[1].tick_params(axis='x',rotation=55)
    axs[1].set(xlabel='Pre-pitch count',ylabel='Mean correction stake (runs)',title='Fixed training ruler, exploration mix')
    fig.tight_layout();figsave('06_strategy_feasibility',fig,'Run stakes are estimated from training games through April 30 and evaluated on May–September exploration opportunities. Shadow costs and private success probabilities are assumptions, not learned optimal-policy values. No measured strategy improvement is asserted.')

def figures(f,models):
    plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10})
    raw=pd.read_csv(RES/'idea7_status.csv');margin=pd.read_csv(RES/'idea7_score_margin.csv')
    fig,axs=plt.subplots(1,2,figsize=(10,3.8))
    for role,color in [('Batter','#197b85'),('Defense','#b45a32')]:
        s=raw[raw.role.eq(role)].set_index('status').reindex(['Trailing','Tied','Leading']);x=np.arange(3)
        axs[0].errorbar(x,s.rate*100,yerr=s.se*196,marker='o',capsize=3,label=role,color=color)
        s=margin[margin.role.eq(role)].sort_values('score_bin');axs[1].errorbar(s.score_bin,s.rate*100,yerr=s.se*196,marker='o',capsize=2,label=role,color=color)
    axs[0].set(xticks=np.arange(3),xticklabels=['Trailing','Tied','Leading'],ylabel='Challenges / available called pitches (%)',title='Unadjusted challenge frequency');axs[0].legend()
    axs[1].set(xlabel="Challenging side's pre-pitch margin (tails at ±5)",ylabel='Challenge frequency (%)',title='Score differential');fig.tight_layout()
    figsave('01_score_descriptives',fig,'Exploration games only; game-clustered pointwise 95% intervals. Each called strike is a batting-side opportunity; each called ball a fielding-side opportunity. Positive inventory is an eligibility proxy.')
    s=models[models.target.eq('all')].copy();fig,axs=plt.subplots(1,2,figsize=(11,4))
    labels={'raw':'Raw','context_team':'Context + team','geometry_team':'Add location','geometry_players':'Add player intercepts','geometry_players_penalty5':'Stronger player shrinkage','geometry_players_magnitude':'Adjust score magnitude','geometry_players_score_consistent':'Exclude score-flag games'}
    for ax,role in zip(axs,['Batter','Defense']):
        z=s[s.role.eq(role)].iloc[::-1];ax.errorbar(z.estimate*100,np.arange(len(z)),xerr=z.se*196,fmt='o',color='#197b85',capsize=3);ax.axvline(0,color='gray',lw=1)
        ax.set(yticks=np.arange(len(z)),yticklabels=z.specification.map(labels),xlabel='Leading − trailing challenge probability (pp)',title=role)
    fig.tight_layout();figsave('02_score_adjustment',fig,'Standardized leading-minus-trailing associations; fixed status×phase and status×last-inventory interactions. Pointwise two-way game/actor 95% sandwich intervals, conditional on ridge penalties. Player models also include pitcher intercepts; inference is observational.')
    z=pd.read_csv(RES/'idea56_monthly.csv');fig,axs=plt.subplots(1,2,figsize=(10,3.7))
    for role,color in [('Batter','#197b85'),('Defense','#b45a32')]:
        a=z[z.role.eq(role)];axs[0].errorbar(a.month,a.rate*100,yerr=a.se*196,marker='o',label=role,color=color)
        axs[1].errorbar(a.month,a.success_rate*100,yerr=a.success_se*196,marker='o',label=role,color=color)
    for ax in axs:ax.set_xticks(range(4,10),['Mar/Apr','May','Jun','Jul','Aug','Sep']);ax.legend()
    axs[0].set(ylabel='Challenge frequency (%)',title='Selection over the season');axs[1].set(ylabel='Overturns / challenges (%)',title='Conditional success');fig.tight_layout()
    figsave('03_season_selectivity',fig,'Exploration data. Pointwise game-clustered 95% intervals. March pooled with April. Opportunity rates and success conditional on challenging measure different behaviors; neither is a causal learning estimate.')
    z=pd.read_csv(RES/'idea62_inning.csv');fig,axs=plt.subplots(1,2,figsize=(10,3.7))
    for role,color in [('Batter','#197b85'),('Defense','#b45a32')]:
        a=z[z.role.eq(role)];axs[0].errorbar(a.inning,a.success_rate*100,yerr=a.success_se*196,marker='o',label=role,color=color)
        a=models[(models.role==role)&(models.specification=='geometry_players')&models.target.isin(['phase_0','phase_1','phase_2'])]
        axs[1].errorbar(np.arange(3),a.estimate*100,yerr=a.se*196,marker='o',label=role,color=color)
    axs[0].set(xlabel='Inning',ylabel='Overturns / challenges (%)',title='Late-game success decline');axs[0].legend()
    axs[1].axhline(0,color='gray',lw=1);axs[1].set(xticks=np.arange(3),xticklabels=['1–3','4–6','7–9'],ylabel='Leading − trailing frequency (pp)',title='Adjusted score association by phase');axs[1].legend();fig.tight_layout()
    figsave('04_inning_and_score',fig,'Left: raw conditional success with game-clustered intervals. Right: new #7 phase-specific associations with two-way intervals. Inning decline does not identify perception or strategic motives; see verified_prior_H3_bounded_standardized_contrasts.csv for adjusted success.')
    a=pd.read_csv(RES/'idea71_matched_players.csv');fig,axs=plt.subplots(1,2,figsize=(9,4))
    for ax,role in zip(axs,['batter','catcher']):
        s=a[a.role.eq(role)&a.n_challenges.ge(1)&a.mlb_n.ge(1)];ax.scatter(s.aaa_raw,s.mlb_raw,s=8+2*np.minimum(s.mlb_n,40),alpha=.4,color='#197b85')
        ax.set(xlim=(-.05,1.05),ylim=(-.05,1.05),xlabel='AAA 2025 raw overturn rate',ylabel='MLB 2026 raw overturn rate',title=f'{role.title()}: {len(s)} matched active players')
    fig.tight_layout();figsave('05_transfer_samples',fig,'Points are stable-ID matched player aggregates with ≥1 challenge in both leagues. Marker area increases with MLB trials. Receiver-attributed catcher totals mix initiating catchers and pitchers. Threshold selection and noisy small samples limit skill interpretation.')
    a=pd.read_csv(OLD/'H4_halves_batter.csv');print('Half table columns',list(a.columns),flush=True)
    cors=pd.read_csv(RES/'idea41_correlations.csv');fig,axs=plt.subplots(1,2,figsize=(10,3.8))
    for role,color in [('Batter','#197b85'),('Catcher','#b45a32')]:
        s=cors[cors.role.eq(role)];axs[0].errorbar(s.min_challenges_each,s.pearson,yerr=[s.pearson-s.ci_low,s.ci_high-s.pearson],marker='o',label=role,color=color)
    axs[0].axhline(0,color='gray',lw=1);axs[0].set(xticks=[1,5,10],xlabel='Minimum challenges in each half',ylabel='Raw half-season correlation',title='Repeatability depends on selected sample');axs[0].legend()
    ranks=pd.read_csv(OLD/'H4_player_rankings.csv');print('Rank columns',list(ranks.columns),flush=True)
    summary=pd.read_csv(OLD/'H4_sample_summary.csv');axs[1].bar(summary.role,summary.median_challenges_active,color=['#197b85','#b45a32','#777777']);axs[1].set(ylabel='Median challenges per active initiator',title='Limited trials per individual');fig.tight_layout()
    figsave('07_repeatability_and_support',fig,'Correlation intervals resample player aggregates and omit cross-player game dependence. All fixed thresholds are shown; tighter thresholds select different players. Individual challenge samples are sparse, especially for pitchers.')

def main():
    RES.mkdir(exist_ok=True,parents=True);FIG.mkdir(exist_ok=True,parents=True)
    # All previous nonhidden artifacts are protected by SHA; DBs by metadata,
    # avoiding a 24 GB read solely for preservation verification.
    prior_files=[p for directory in ['analysis','results','figures','reports/proposals/trajectory_revision'] for p in (ROOT/directory).rglob('*') if p.is_file() and not any(x.startswith('.') or x=='__pycache__' for x in p.relative_to(ROOT).parts)]
    before={str(p.relative_to(ROOT)):sha(p) for p in prior_files}
    jsave('preservation_manifest',before)
    jsave('analysis_design',dict(date='2026-11-17',status='Exploratory follow-up after existing results were inspected; not preregistration',
        priority='#7',population='603 training and 1339 exploration only; adjusted #7 uses exploration',
        own_score='bat_score-fld_score for batting challenges; negative for fielding opportunities; pre-pitch only',
        contrasts='Leading minus trailing, tied separate; all phases/inventories reported; no sign-based selection',
        model='Logistic with status×phase and status×last-inventory; count, inning, month, base state, outs, handedness, pitch family/speed, home and team; piecewise linear oriented geometry; actor and pitcher penalized intercepts',
        inference='Two-way game/actor sandwich plus empirical standardization target; conditional on fixed penalties; exploratory pointwise intervals',
        penalties='1e-6 nuisance stabilization, 0 leading/tied/intercept; player lambda 1 primary and 5 sensitivity',
        strategy='Fixed training RE288 run stakes; assumed private probabilities/shadow costs. No identified policy-gain comparison',
        reserved_records_accessed=False))
    f,db,st=load_and_audit();exp=f[f.split.eq('exploration')]
    rates(exp,['role','status'],'idea7_status');rates(exp,['role','score_bin'],'idea7_score_margin')
    rates(exp,['role','status','phase','own_inventory'],'idea7_phase_inventory')
    initiation=[]
    for role,persons in [('Batter',['Batter']),('Defense',['Catcher','Pitcher'])]:
        for person in persons:
            for status,g in exp[exp.role.eq(role)].groupby('status'):
                g=g.copy();g['initiated']=(g.attempt.eq(1)&g.person_role.eq(person)).astype(int)
                r=clustered_ratio(g,'initiated');r.update(role=role,initiator=person,status=status);initiation.append(r)
    save('idea7_initiation_rates',pd.DataFrame(initiation))
    support=exp.groupby(['role','actor_id','status']).size().unstack(fill_value=0)
    rows=[]
    for role in ['Batter','Defense']:
        a=support.loc[role]
        for minimum in [1,10,30]:rows.append(dict(role=role,min_each=minimum,actors=int((a.Leading.ge(minimum)&a.Trailing.ge(minimum)).sum())))
    save('idea7_actor_overlap',pd.DataFrame(rows))
    if '--resume-models' in sys.argv:
        # Explicit recovery option after a later stage is interrupted. The
        # default command always refits; this option requires complete fit tables.
        models=pd.read_csv(RES/'idea7_models.csv');diag=pd.read_csv(RES/'idea7_diagnostics.csv')
        expected={'raw','context_team','geometry_team','geometry_players','geometry_players_penalty5','geometry_players_magnitude','geometry_players_score_consistent'}
        assert len(diag)==14 and set(diag.specification)==expected and diag.gradient_max.lt(1e-5).all()
        assert len(models[models.target.eq('all')])==14 and models.two_way_variance.gt(0).all()
        assert set(models[models.target.eq('all')].groupby('role').model_n.max())=={58620,130100}
        print('Resuming after complete, source-checked score models.',flush=True)
    else:models=score_models(f)
    prior_candidates(f);strategy(f);figures(f,models)
    assert (db.stat().st_size,db.stat().st_mtime_ns)==(st.st_size,st.st_mtime_ns)
    changed=[p for p,h in before.items() if sha(ROOT/p)!=h];assert not changed,changed
    inputs=[OLD/'mlb_opportunities.pkl.gz',OLD/'aaa2025_players.csv',ROOT/'results/exploratory_directions/game_split.csv',ROOT/'results/longitudinal_abs/training_ruler_inputs.pkl.gz']
    inputs += [p for p in OLD.glob('*.csv')]+[OLD/'H1_exploration_predictions.csv.gz',OLD/'H4_late_exploration_predictions.csv.gz']
    jsave('input_hashes',{str(p.relative_to(ROOT)):sha(p) for p in inputs})
    jsave('run_manifest',dict(status='completed',previous_files_preserved=len(before),source_unchanged=True,reserved_records_accessed=False,final_confirmatory_test_executed=False,python=sys.version,versions={m:__import__(m).__version__ for m in ['numpy','pandas','scipy','statsmodels','matplotlib']},script_sha256=sha(__file__)))
    print(models[models.target.eq('all')].to_string(index=False),flush=True)

if __name__=='__main__': main()
