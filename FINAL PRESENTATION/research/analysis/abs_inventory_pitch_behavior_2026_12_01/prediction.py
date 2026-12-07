"""Training-game CV, exploration-only incremental prediction and nuisance fits."""
import hashlib,joblib
from common import *
from methods import KEY_OUT,PHYSICAL,BINARY
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from scipy import sparse

CAT=['count_stand','inning','outs_when_up','bases','score','month','batting_team','stand','pitcher','batter','starter']
NUM=['workload','workload_sq','pa_pitch','pa_pitch_sq','zone_height']
PRED_OUT=KEY_OUT

def enrich(q):
    q=q.copy();q['workload_sq']=(q.workload/100)**2;q['pa_pitch_sq']=(q.pa_pitch/10)**2;q['zone_height']=q.sz_top-q.sz_bot
    for c in CAT+['pitch_type']:q[c]=q[c].fillna('Missing').astype(str)
    return q
def make_transform(with_type=False):
    return ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore',sparse_output=True),CAT+(['pitch_type'] if with_type else [])),('num',StandardScaler(),NUM)],sparse_threshold=1)
def inventory(q):
    return np.column_stack([q[c].eq(k).to_numpy(float) for c in ['bat_inventory','def_inventory'] for k in [0,2]])
def main():
    preserve();f=pd.read_pickle(OUT/'analysis_sample.pkl.gz');auth(f)
    # The nuisance model is frozen from training only; no exploration outcomes enter tuning.
    tr=enrich(f[f.split.eq('training')].dropna(subset=PRED_OUT));ev=enrich(f[f.split.eq('exploration')].dropna(subset=PRED_OUT))
    sd=tr[PRED_OUT].std().to_numpy();mu=tr[PRED_OUT].mean().to_numpy()
    y=(tr[PRED_OUT].to_numpy()-mu)/sd
    folds=np.array([int(hashlib.sha256(f'ABS-pred-{g}'.encode()).hexdigest()[:12],16)%3 for g in tr.game_pk])
    scores=[];allperf=[];pred=ev[KEY].copy();pred['game_pk']=ev.game_pk.to_numpy()
    rng=np.random.default_rng(2201201)
    for conditional in [False,True]:
        outcomes=PRED_OUT if not conditional else ['speed','spin','arm_side_move','vertical_move']
        ix=[PRED_OUT.index(o) for o in outcomes]
        name='total' if not conditional else 'conditional_type'
        losses={}
        for fold in range(3):
            a=tr.loc[folds!=fold];b=tr.loc[folds==fold]
            prep=make_transform(conditional)
            xa=prep.fit_transform(a);xb=prep.transform(b)
            for use_inventory in [False,True]:
                aa=sparse.hstack([xa,inventory(a)],format='csr') if use_inventory else xa
                bb=sparse.hstack([xb,inventory(b)],format='csr') if use_inventory else xb
                for alpha in [10.,100.,1000.]:
                    model=Ridge(alpha=alpha,solver='lsqr',tol=1e-6)
                    model.fit(aa,y[folds!=fold][:,ix])
                    loss=((model.predict(bb)-y[folds==fold][:,ix])**2).mean(axis=0)
                    for j,o in enumerate(outcomes):scores.append(dict(sample=name,fold=fold,inventory=use_inventory,alpha=alpha,outcome=o,standardized_mse=loss[j]))
            print('Prediction CV',name,fold,flush=True)
        cv=pd.DataFrame(scores)
        prep=make_transform(conditional);xtr=prep.fit_transform(tr);xev=prep.transform(ev)
        baseline_model=None
        for use_inventory in [False,True]:
            c=cv[cv['sample'].eq(name)&cv.inventory.eq(use_inventory)]
            alpha=float(c.groupby('alpha').standardized_mse.mean().idxmin())
            xx=sparse.hstack([xtr,inventory(tr)],format='csr') if use_inventory else xtr
            xe=sparse.hstack([xev,inventory(ev)],format='csr') if use_inventory else xev
            model=Ridge(alpha=alpha,solver='lsqr',tol=1e-7).fit(xx,y[:,ix])
            pp=model.predict(xe)*sd[ix]+mu[ix]
            if not use_inventory:
                joblib.dump(dict(preprocessor=prep,model=model,outcomes=outcomes,sd=sd[ix],mu=mu[ix]),OUT/('nuisance_'+name+'.joblib'))
            for j,o in enumerate(outcomes):
                raw=pp[:,j].copy()
                pred[name+'_'+('inventory_' if use_inventory else 'base_')+o]=raw
                if o in BINARY:raw=np.clip(raw,0,1)
                losses[(use_inventory,o)]=(ev[o].to_numpy()-raw)**2
            print('Prediction final',name,use_inventory,alpha,flush=True)
        for o in outcomes:
            a=losses[(False,o)];b=losses[(True,o)];gain=a-b
            by=pd.DataFrame(dict(game=ev.game_pk.to_numpy(),gain=gain,base=a)).groupby('game').agg(gain=('gain','sum'),base=('base','sum'),n=('gain','size'))
            draws=rng.integers(0,len(by),(2000,len(by)))
            boot=by.gain.to_numpy()[draws].sum(axis=1)/by.n.to_numpy()[draws].sum(axis=1)
            allperf.append(dict(sample=name,outcome=o,pitches=len(ev),games=ev.game_pk.nunique(),baseline_mse=a.mean(),inventory_mse=b.mean(),mse_improvement=gain.mean(),relative_improvement=gain.mean()/a.mean(),ci_low=np.quantile(boot,.025),ci_high=np.quantile(boot,.975)))
    save('prediction_cv',pd.DataFrame(scores));save('prediction_performance',pd.DataFrame(allperf))
    pred.to_pickle(OUT/'exploration_predictions.pkl.gz',compression={'method':'gzip','mtime':0,'compresslevel':1})
    preserve();print(pd.DataFrame(allperf).to_string(index=False),flush=True)
if __name__=='__main__':main()
