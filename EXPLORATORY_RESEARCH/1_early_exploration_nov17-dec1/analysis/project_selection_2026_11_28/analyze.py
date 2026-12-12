"""Two small STC 220 pilots. All source database access is read-only and pre-2026.

Run: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python 
     analysis/project_selection_2026_11_28/analyze.py
Outputs are confined to the new dated result directory. See protocol.json.
"""
from pathlib import Path
import os
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'results/project_selection_2026_11_28'
OUT.mkdir(parents=True, exist_ok=True)
os.environ['MPLCONFIGDIR'] = str(OUT / '.mplconfig')
import hashlib
import json
import sqlite3
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm

SEED = 2201128
RNG = np.random.default_rng(SEED)
TYPES = ['FF', 'SI', 'FC', 'SL', 'ST', 'CH', 'CU', 'FS']
SWINGS = ['swinging_strike', 'swinging_strike_blocked', 'foul', 'foul_tip', 'hit_into_play']
WHIFFS = ['swinging_strike', 'swinging_strike_blocked']
KEY = ['game_pk', 'at_bat_number', 'pitch_number']
LEDGER = []

def write_json(name, data):
    (OUT/name).write_text(json.dumps(data, indent=2, default=lambda x: x.item() if hasattr(x, 'item') else str(x))+'\n')

def save(name, frame):
    frame.to_csv(OUT/(name+'.csv'), index=False)

def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(2**20), b''):
            h.update(chunk)
    return h.hexdigest()

def fingerprint():
    result = {}
    for p in ROOT.rglob('*'):
        rel = p.relative_to(ROOT)
        if not p.is_file() or any(s in rel.parts for s in ['.git', '.venv', '__pycache__', 'project_selection_2026_11_28']):
            continue
        st = p.stat()
        result[str(rel)] = {'size':st.st_size, 'mtime_ns':st.st_mtime_ns}
        if st.st_size < 10_000_000:
            result[str(rel)]['sha256'] = sha(p)
    return result

def query(con, sql, params):
    assert 'year' in sql and 'game_pk NOT IN' in sql and '2026' not in sql
    LEDGER.append({'sql':sql, 'parameter_count':len(params), 'excluded_games':483,
                   'excluded_ids_sha256':hashlib.sha256(','.join(map(str, params)).encode()).hexdigest()})
    return pd.read_sql_query(sql, con, params=params)

def prepare():
    split = pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    reserved = sorted(split.loc[split.split.eq('reserved_confirmation'), 'game_pk'].astype(int))
    assert len(reserved)==483 and len(set(reserved))==483
    ph = ','.join('?' for _ in reserved)
    base = f"game_type='R' AND year BETWEEN 2021 AND 2025 AND game_pk NOT IN ({ph})"
    db = ROOT/'Data/MLB.sqlite'
    st = db.stat()
    write_json('data_manifest.json', {'database':str(db), 'size':st.st_size, 'mtime_ns':st.st_mtime_ns,
        'split_sha256':sha(ROOT/'results/exploratory_directions/game_split.csv'),
        'years_queried':[2021,2022,2023,2024,2025], 'all_2026_records_excluded':True,
        'reserved_ids_used_only_for_exclusion':True})
    with sqlite3.connect(db.as_uri()+'?mode=ro', uri=True) as con:
        con.execute('PRAGMA query_only=ON')
        schema = con.execute('PRAGMA table_info(pitches)').fetchall()
        write_json('schema.json', schema)
        fields = ['pitch_type','release_speed','pfx_x','pfx_z','release_pos_x','release_pos_z',
                  'release_pos_y','release_extension','release_spin_rate','description','plate_x','plate_z',
                  'batter','pitcher','at_bat_number','pitch_number','on_1b','on_2b','on_3b',
                  'stand','p_throws','balls','strikes','outs_when_up','inning','bat_score','fld_score',
                  'delta_run_exp','estimated_woba_using_speedangle']
        assert set(fields) <= {r[1] for r in schema}
        expr = ','.join(f'SUM({f} IS NULL) AS {f}_missing' for f in fields)
        audit = query(con, f'SELECT year,COUNT(*) AS rows,COUNT(DISTINCT game_pk) AS games,'
            f'COUNT(DISTINCT pitcher) AS pitchers,COUNT(DISTINCT batter) AS batters,'
            f'MIN(game_date) AS first_date,MAX(game_date) AS last_date,{expr} '
            f'FROM pitches WHERE {base} GROUP BY year', reserved)
        save('season_audit', audit)
        cols = list(dict.fromkeys(KEY+['year','game_date','pitcher','batter','pitcher_name','pitch_type',
            'description','inning','inning_topbot','release_speed','pfx_x','pfx_z','release_pos_x',
            'release_pos_z','release_extension','release_pos_y','release_spin_rate','plate_x','plate_z',
            'stand','p_throws','balls','strikes','outs_when_up','on_1b','on_2b','on_3b','bat_score','fld_score']))
        for year in [2023,2024,2025]:
            sql = f'SELECT {",".join(cols)} FROM pitches WHERE {base} AND year={year}'
            if year==2023:
                sql += " AND pitch_type='FF'"
            frame = query(con, sql, reserved)
            assert not set(frame.game_pk)&set(reserved)
            assert frame.year.eq(year).all()
            frame.to_pickle(OUT/f'cache_{year}.pkl.gz')
            print('Extracted', year, len(frame), 'rows', flush=True)
    write_json('query_ledger.json', LEDGER)

def load(year):
    p = pd.read_pickle(OUT/f'cache_{year}.pkl.gz')
    assert p.year.eq(year).all() and year<2026
    assert not p.duplicated(KEY).any(), 'Resolve duplicate pitch keys before proceeding'
    return p.sort_values(KEY, kind='stable').reset_index(drop=True)

def bootstrap_mean(f, col, cluster='pitcher', b=2000):
    group = f.groupby(cluster)[col].agg(['sum','count'])
    sums, counts = group['sum'].to_numpy(), group['count'].to_numpy()
    draws = RNG.integers(0,len(group),(b,len(group)))
    means = sums[draws].sum(axis=1)/counts[draws].sum(axis=1)
    se = means.std(ddof=1)
    value = f[col].mean()
    return {'estimate':value, 'lo':np.quantile(means,.025), 'hi':np.quantile(means,.975),
            'se':se, 'pairs':len(f), 'pitchers':len(group),
            'exploratory_p_normal':2*norm.sf(abs(value/se)) if se else None}

def audit_support(p, year):
    tracked = p.dropna(subset=['pitch_type','release_speed','pfx_x','pfx_z','release_pos_x','release_pos_z'])
    swing = tracked[tracked.description.isin(SWINGS)]
    bt = swing.groupby(['batter','pitch_type']).size()
    pr = tracked.groupby(['pitcher','pitch_type']).size()
    arsenals = pr[pr.ge(100)].groupby('pitcher').size()
    return {'year':year,'rows':len(p),'games':p.game_pk.nunique(),'complete_tracking':len(tracked),
            'complete_nonbunt_swings':len(swing),'complete_ff':int(tracked.pitch_type.eq('FF').sum()),
            'batter_type_cells_ge50_swings':int(bt.ge(50).sum()),
            'batters_ge300_swings':int(swing.groupby('batter').size().ge(300).sum()),
            'pitcher_type_cells_ge100':int(pr.ge(100).sum()),
            'pitchers_ge2_types_ge100':int(arsenals.ge(2).sum())}

def history(p):
    f = p[p.pitch_type.eq('FF') & p.release_speed.between(60,105)].copy()
    f['swings'] = f.description.isin(SWINGS).astype(int)
    f['whiffs'] = f.description.isin(WHIFFS).astype(int)
    h = f.groupby('pitcher').agg(hist_n=('release_speed','size'),hist_speed=('release_speed','mean'),
        hist_swings=('swings','sum'),hist_whiffs=('whiffs','sum'))
    league = f.whiffs.sum()/f.swings.sum()
    h['hist_rate'] = (h.hist_whiffs+100*league)/(h.hist_swings+100)
    return h[(h.hist_n>=100)&(h.hist_swings>=50)].reset_index()

def early_sample(p, h):
    # First tracked delivered pitch for each fielding team identifies its initial pitcher.
    delivered = p[p.release_speed.notna() & p.pitch_type.notna()]
    initial = delivered.groupby(['game_pk','inning_topbot'],sort=False).head(1)
    starter_keys = pd.MultiIndex.from_frame(initial[['game_pk','pitcher']])
    f = delivered[delivered.pitch_type.eq('FF') & delivered.release_speed.between(60,105)].copy()
    f = f[pd.MultiIndex.from_frame(f[['game_pk','pitcher']]).isin(starter_keys)]
    f['ff_n'] = f.groupby(['game_pk','pitcher']).cumcount()+1
    f['swing'] = f.description.isin(SWINGS).astype(int)
    f['whiff'] = f.description.isin(WHIFFS).astype(int)
    early = f[f.ff_n<=12].groupby(['game_pk','pitcher']).agg(early_n=('ff_n','size'),early_speed=('release_speed','mean'))
    rest = f[f.ff_n>12].groupby(['game_pk','pitcher']).agg(rest_ff=('ff_n','size'),rest_swings=('swing','sum'),rest_whiffs=('whiff','sum'))
    sample = early.join(rest).reset_index().merge(h,on='pitcher',validate='many_to_one')
    sample = sample[(sample.early_n==12)&(sample.rest_swings>=10)].copy()
    sample['early_speed_delta'] = sample.early_speed-sample.hist_speed
    sample['later_rate'] = sample.rest_whiffs/sample.rest_swings
    sample['relative_underperformance'] = sample.later_rate-sample.hist_rate
    return sample

def ols(X, y, weights=None):
    if weights is None:
        return np.linalg.lstsq(X,y,rcond=None)[0]
    return np.linalg.lstsq(X*np.sqrt(weights)[:,None], y*np.sqrt(weights), rcond=None)[0]

def idea1(p23,p24,p25):
    train = early_sample(p24,history(p23))
    test = early_sample(p25,history(p24))
    Xtr = np.column_stack([np.ones(len(train)), train.hist_rate, train.early_speed_delta])
    Xte = np.column_stack([np.ones(len(test)), test.hist_rate, test.early_speed_delta])
    ytr, yte = train.later_rate.to_numpy(), test.later_rate.to_numpy()
    b0,b1 = ols(Xtr[:,:2],ytr), ols(Xtr,ytr)
    pred0,pred1 = np.clip(Xte[:,:2]@b0,.001,.999),np.clip(Xte@b1,.001,.999)
    test['baseline_prediction'],test['early_prediction'] = pred0,pred1
    test['gain'] = (yte-pred0)**2-(yte-pred1)**2
    result = bootstrap_mean(test,'gain')
    ids = np.union1d(train.pitcher,test.pitcher)
    index = pd.Index(ids)
    tri,tei = index.get_indexer(train.pitcher),index.get_indexer(test.pitcher)
    draws=[]
    for _ in range(1000):
        w = np.bincount(RNG.integers(0,len(ids),len(ids)),minlength=len(ids))
        bb0,bb1=ols(Xtr[:,:2],ytr,w[tri]),ols(Xtr,ytr,w[tri])
        pp0,pp1=np.clip(Xte[:,:2]@bb0,.001,.999),np.clip(Xte@bb1,.001,.999)
        draws.append(np.average((yte-pp0)**2-(yte-pp1)**2,weights=w[tei]))
    result.update({'train_starts':len(train),'train_pitchers':train.pitcher.nunique(),
        'test_starts':len(test),'test_pitchers':test.pitcher.nunique(),
        'baseline_rmse_pp':100*np.sqrt(np.mean((yte-pred0)**2)),
        'early_rmse_pp':100*np.sqrt(np.mean((yte-pred1)**2)),
        'historical_only_rmse_pp':100*np.sqrt(np.mean((yte-test.hist_rate)**2)),
        'relative_mse_gain_pct':100*test.gain.mean()/np.mean((yte-pred0)**2),
        'refit_ci':[np.quantile(draws,.025),np.quantile(draws,.975)],
        'slope_per_mph_pp':100*b1[2], 'baseline_coefficients':b0.tolist(),
        'early_coefficients':b1.tolist(), 'test_total_rest_swings':int(test.rest_swings.sum()),
        'test_median_rest_swings':test.rest_swings.median(),
        'observed_underperform_fraction':float(test.relative_underperformance.lt(0).mean())})
    save('idea1_training_starts',train)
    save('idea1_evaluation_starts',test)
    write_json('idea1_results.json',result)
    print('Idea 1:',json.dumps(result,default=float),flush=True)

def runner_sample(p):
    p=p.copy()
    p['appearance_pitch'] = p.groupby(['game_pk','pitcher']).cumcount()+1
    complete = ['release_speed','pfx_x','pfx_z','release_pos_x','release_pos_z','balls','strikes',
                'outs_when_up','inning','stand','p_throws','bat_score','fld_score']
    eligible = p[p.inning.between(1,9)&p.on_2b.isna()&p.on_3b.isna()&p.pitch_type.isin(TYPES)].copy()
    flow = {'eligible_state_and_types':len(eligible)}
    f = eligible.dropna(subset=complete).copy()
    flow['complete_required_columns'] = len(f)
    valid = f.release_speed.between(60,105)&f.pfx_x.abs().le(3)&f.pfx_z.abs().le(3)&f.release_pos_x.abs().le(6)&f.release_pos_z.between(.5,8.5)&f.balls.between(0,3)&f.strikes.between(0,2)&f.outs_when_up.between(0,2)&f.stand.isin(['L','R'])&f.p_throws.isin(['L','R'])
    f=f[valid].copy()
    flow['physical_and_context_quality'] = len(f)
    f['runner'] = f.on_1b.notna().astype(int)
    f['group'] = f.groupby(['pitcher','game_pk','pitch_type'],sort=False).ngroup()
    n = f.groupby(['group','runner']).size().unstack(fill_value=0).reindex(columns=[0,1],fill_value=0)
    groups=n.index[n.min(axis=1).ge(5)]
    f=f[f.group.isin(groups)].copy().reset_index(drop=True)
    f['group']=f.groupby(['pitcher','game_pk','pitch_type'],sort=False).ngroup()
    f['hmove'] = 12*f.pfx_x*np.where(f.p_throws.eq('R'),-1,1)
    f['vmove'] = 12*f.pfx_z
    f['rx'],f['rz']=12*f.release_pos_x,12*f.release_pos_z
    flow.update({'supported_pitches':len(f),'supported_pairs':f.group.nunique(),
                 'supported_pitchers':f.pitcher.nunique(),'games':f.game_pk.nunique(),
                 'empty_pitches':int(f.runner.eq(0).sum()),'first_only_pitches':int(f.runner.eq(1).sum())})
    return f,flow

def design(f):
    runner=np.column_stack([f.runner.to_numpy()*f.pitch_type.eq(t).to_numpy() for t in TYPES])
    cols=[f'runner_{t}' for t in TYPES]
    count=(f.balls*3+f.strikes).to_numpy()
    C=np.column_stack([*[count==j for j in range(1,12)],f.stand.eq('L'),f.outs_when_up.eq(1),f.outs_when_up.eq(2),
        f.inning.to_numpy(),f.appearance_pitch.to_numpy()/100,(f.appearance_pitch.to_numpy()/100)**2,
        (f.bat_score-f.fld_score).clip(-10,10).to_numpy()])
    cols += [*[f'count_{j//3}_{j%3}' for j in range(1,12)],'batter_L','outs1','outs2','inning','pitch_index_100','pitch_index_100_sq','score']
    return np.column_stack([runner,C]).astype(float),C.astype(float),cols

def demean(a,g):
    counts=np.bincount(g)
    means=np.zeros((len(counts),a.shape[1]))
    np.add.at(means,g,a)
    means/=counts[:,None]
    return a-means[g]

def pair_table(f,Y,C):
    z=f[['pitcher','game_pk','pitch_type','group','runner']].copy()
    ys=['speed','hmove','vmove','rx','rz']
    for j,name in enumerate(ys):z[name]=Y[:,j]
    for j in range(C.shape[1]):z[f'c{j}']=C[:,j]
    names=ys+[f'c{j}' for j in range(C.shape[1])]
    means=z.groupby(['group','runner'])[names].mean().unstack('runner')
    diff=pd.DataFrame({name:means[name][1]-means[name][0] for name in names})
    meta=z.groupby('group').agg(pitcher=('pitcher','first'),game_pk=('game_pk','first'),pitch_type=('pitch_type','first'))
    n=z.groupby(['group','runner']).size().unstack()
    meta['n_empty'],meta['n_first']=n[0],n[1]
    return meta.join(diff).reset_index()

def adjusted_pairs(pairs,beta,nc):
    a=pairs.copy()
    D=a[[f'c{j}' for j in range(nc)]].to_numpy()
    for k,col in enumerate(['speed','hmove','vmove','rx','rz']):
        a['raw_'+col]=a[col]
        a[col]=a[col]-D@beta[len(TYPES):,k]
    return a

def predict_runner(train,test):
    tr=train[train.pitch_type.eq('FF')]
    te=test[test.pitch_type.eq('FF')].copy()
    h=tr.groupby('pitcher').speed.agg(['mean','size'])
    h=h[h['size'].ge(5)]
    common=tr.speed.mean()
    h['prediction']=common+h['size']/(h['size']+10)*(h['mean']-common)
    te=te.merge(h[['prediction']],on='pitcher',validate='many_to_one')
    te['baseline_prediction']=common
    te['gain']=(te.speed-common)**2-(te.speed-te.prediction)**2
    return te,h,common

def idea2(p24,p25):
    f,flow24=runner_sample(p24)
    g,flow25=runner_sample(p25)
    X,C,names=design(f)
    Xte,Cte,_=design(g)
    ycols=['release_speed','hmove','vmove','rx','rz']
    Y,Yte=f[ycols].to_numpy(),g[ycols].to_numpy()
    xd,yd=demean(X,f.group.to_numpy()),demean(Y,f.group.to_numpy())
    beta=np.linalg.lstsq(xd,yd,rcond=None)[0]
    save('idea2_training_coefficients',pd.DataFrame(beta,index=names,columns=ycols).reset_index(names='feature'))
    raw24,raw25=pair_table(f,Y,C),pair_table(g,Yte,Cte)
    adj24,adj25=adjusted_pairs(raw24,beta,C.shape[1]),adjusted_pairs(raw25,beta,C.shape[1])
    # Unbiased within-state release variance sum after fixed 2024 context adjustment.
    # Centers are state-specific, so a mean release shift is not counted as inconsistency.
    for pitches,yy,cc,adj in [(f,Y,C,adj24),(g,Yte,Cte,adj25)]:
        residual=yy-cc@beta[len(TYPES):,:]
        z=pitches[['group','runner']].copy()
        z['rx'],z['rz']=residual[:,3],residual[:,4]
        var=z.groupby(['group','runner'])[['rx','rz']].var(ddof=1).sum(axis=1).unstack('runner')
        adj['scatter_empty']=adj.group.map(var[0])
        adj['scatter_first']=adj.group.map(var[1])
        adj['scatter']=adj.scatter_first-adj.scatter_empty
    pred,h,common=predict_runner(adj24,adj25)
    result=bootstrap_mean(pred,'gain')
    # Sufficient statistics permit nuisance refitting in a joint pitcher bootstrap.
    ids=np.union1d(f.pitcher,g.pitcher)
    idx=pd.Index(ids)
    gi=idx.get_indexer(f.pitcher)
    P,K,L=len(ids),X.shape[1],Y.shape[1]
    xx=np.zeros((P,K,K));xy=np.zeros((P,K,L))
    for pi in np.unique(gi):
        xx[pi]=xd[gi==pi].T@xd[gi==pi]
        xy[pi]=xd[gi==pi].T@yd[gi==pi]
    tr=raw24[raw24.pitch_type.eq('FF')].copy()
    te=raw25[raw25.pitch_type.eq('FF')].copy()
    tr_i,te_i=idx.get_indexer(tr.pitcher),idx.get_indexer(te.pitcher)
    ntr=np.bincount(tr_i,minlength=P)
    eligible=ntr>=5
    te=te[eligible[te_i]].copy();te_i=idx.get_indexer(te.pitcher)
    Dtr=tr[[f'c{j}' for j in range(C.shape[1])]].to_numpy()
    Dte=te[[f'c{j}' for j in range(C.shape[1])]].to_numpy()
    draws=[]
    for _ in range(1000):
        w=np.bincount(RNG.integers(0,P,P),minlength=P)
        bb=np.linalg.lstsq(np.einsum('p,pij->ij',w,xx),np.einsum('p,pij->ij',w,xy),rcond=None)[0]
        vtr=tr.speed.to_numpy()-Dtr@bb[len(TYPES):,0]
        vte=te.speed.to_numpy()-Dte@bb[len(TYPES):,0]
        avg=np.average(vtr,weights=w[tr_i])
        pit=np.divide(np.bincount(tr_i,weights=vtr,minlength=P),ntr,out=np.zeros(P),where=ntr>0)
        individual=avg+ntr/(ntr+10)*(pit-avg)
        gain=(vte-avg)**2-(vte-individual[te_i])**2
        draws.append(np.average(gain,weights=w[te_i]))
    result.update({'train_supported_ff_pitchers_ge5':len(h),'train_common_ff_effect_mph':common,
        'baseline_rmse_mph':np.sqrt(np.mean((pred.speed-common)**2)),
        'individual_rmse_mph':np.sqrt(np.mean((pred.speed-pred.prediction)**2)),
        'relative_mse_gain_pct':100*pred.gain.mean()/np.mean((pred.speed-common)**2),
        'refit_ci':[np.quantile(draws,.025),np.quantile(draws,.975)],
        'training_flow':flow24,'evaluation_flow':flow25})
    means=[]
    for year,a in [(2024,adj24),(2025,adj25)]:
        for typ in TYPES:
            sub=a[a.pitch_type.eq(typ)]
            for col in ['speed','hmove','vmove','scatter']:
                row=bootstrap_mean(sub,col)
                row.update(year=year,pitch_type=typ,metric=col)
                if col=='scatter':
                    row['empty_mean_variance']=sub.scatter_empty.mean()
                    row['first_mean_variance']=sub.scatter_first.mean()
                means.append(row)
    means=pd.DataFrame(means)
    save('idea2_effects_by_type',means)
    # Reliability plot: all FF pitchers with 5 pairs in BOTH seasons, not selected by effect.
    agg24=adj24[adj24.pitch_type.eq('FF')].groupby('pitcher').speed.agg(['mean','size','std'])
    agg25=adj25[adj25.pitch_type.eq('FF')].groupby('pitcher').speed.agg(['mean','size','std'])
    both=agg24.join(agg25,lsuffix='_2024',rsuffix='_2025',how='inner')
    both=both[(both.size_2024>=5)&(both.size_2025>=5)].reset_index()
    r=both[['mean_2024','mean_2025']].corr().iloc[0,1]
    boot=[]
    for _ in range(2000):
        z=both.iloc[RNG.integers(0,len(both),len(both))]
        boot.append(z[['mean_2024','mean_2025']].corr().iloc[0,1])
    result['year_correlation']={'r':r,'lo':np.quantile(boot,.025),'hi':np.quantile(boot,.975),'pitchers':len(both)}
    save('idea2_paired_training',adj24)
    save('idea2_paired_evaluation',adj25)
    save('idea2_evaluation_predictions',pred)
    save('idea2_ff_pitcher_year_means',both)
    write_json('idea2_results.json',result)
    print('Idea 2:',json.dumps(result,default=float),flush=True)

def support_only(p24,p25):
    rows=[audit_support(p24,2024),audit_support(p25,2025)]
    save('idea3_4_support',pd.DataFrame(rows))
    # Support for a FUTURE small movement-grid study; no predictions or whiff models.
    out=[];intersection=[]
    for year,p in [(2024,p24),(2025,p25)]:
        f=p[p.description.isin(SWINGS)].dropna(subset=['pfx_x','pfx_z','p_throws','stand']).copy()
        f['horizontal_batter_in']=12*f.pfx_x*np.where(f.stand.eq('R'),-1,1)
        f['vertical_inches']=12*f.pfx_z
        f['hcell']=pd.cut(f.horizontal_batter_in,[-np.inf,-6,6,np.inf],labels=False)
        f['vcell']=pd.cut(f.vertical_inches,[-np.inf,0,12,np.inf],labels=False)
        n=f.groupby(['batter','hcell','vcell']).size()
        out.append({'year':year,'swings':len(f),'batter_movement_cells':len(n),
            'cells_ge50_swings':int(n.ge(50).sum()),'fraction_swings_cells_ge50':n[n.ge(50)].sum()/n.sum()})
        intersection.append(set(n[n.ge(50)].index))
    out[1]['cells_ge50_both_years']=len(intersection[0]&intersection[1])
    save('idea3_movement_grid_support',pd.DataFrame(out))
    # Year-to-year arsenal eligibility only; not a classification/performance pipeline.
    eligible=[]
    for p in [p24,p25]:
        f=p.dropna(subset=['release_pos_x','release_pos_z','release_extension','pitch_type'])
        n=f.groupby(['pitcher','pitch_type']).size()
        eligible.append(n[n.ge(100)].reset_index(name='n'))
    shared=eligible[0].merge(eligible[1],on=['pitcher','pitch_type'])
    n=shared.groupby('pitcher').size()
    write_json('idea4_shared_arsenal_support.json',{'types_ge100_each_season':len(shared),
        'pitchers_two_shared_types_ge100_each':int(n.ge(2).sum())})

def main():
    pre=fingerprint()
    write_json('preservation_before.json',pre)
    prepare()
    p23,p24,p25=load(2023),load(2024),load(2025)
    support_only(p24,p25)
    idea1(p23,p24,p25)
    idea2(p24,p25)
    post=fingerprint()
    assert pre==post, 'Earlier project files changed; investigate'
    write_json('verification.json',{'original_files_unchanged':True,'existing_files_checked':len(pre),
        'no_2026_records_accessed':True,'no_duplicate_pitch_keys':[2023,2024,2025],
        'protocol_sha256':sha(Path(__file__).with_name('protocol.json')),
        'analysis_sha256':sha(Path(__file__)),'python':sys.version,'numpy':np.__version__,'pandas':pd.__version__})

if __name__=='__main__':main()
