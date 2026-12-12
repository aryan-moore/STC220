"""Read frozen exploration data and fits; write only this review directory.

Run: PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_SPATIAL_REVIEW_2026_12_08/scripts/review.py
No optimizer, database connection, reserved outcomes, or original-file writes.
"""
from pathlib import Path
import os, sys, json, hashlib, gc, importlib.metadata
OUT = Path(__file__).resolve().parents[1]
REVIEW = OUT
ROOT = OUT.parent
OLD = ROOT / 'abs_spatial_challenge_extension'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['MPLCONFIGDIR'] = str(OUT / 'build/mplconfig')
for p in ['results', 'figures', 'build']:
    (OUT / p).mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(OLD / 'scripts'))
from common import *
from model import Fit, Design, expit, splu
from analyze import targets
OUT = REVIEW
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch
from scipy.stats import chi2

def write(name, df):
    df.to_csv(OUT / 'results' / (name + '.csv'), index=False)

def dump_review(name, obj):
    (OUT / 'results' / (name + '.json')).write_text(json.dumps(obj, indent=2, default=lambda v: v.item() if isinstance(v, np.generic) else str(v)) + '\n')

def fingerprint():
    paths = list(OLD.rglob('*')) + list((ROOT / 'ABS_RESEARCH_HANDOFF').rglob('*'))
    paths += list((ROOT / 'FINAL PRESENTATION').rglob('*'))
    return {str(p.relative_to(ROOT)): [p.stat().st_size, p.stat().st_mtime_ns] for p in paths if p.is_file() and '__pycache__' not in p.parts}

def frozen_fit(q, spec, factor=False):
    """Restore exact saved coefficients; deliberately contains no fitting call."""
    f = Fit.__new__(Fit)
    f.q = q.reset_index(drop=True); f.spec = spec; f.design = Design(f.q, spec)
    f.fixed, f.effect, fn, en = f.design.transform(f.q)
    f.nfixed = f.fixed.shape[1]; f.names = fn + en
    saved = np.load(OLD / 'results' / f'model_{spec}_{q.role.iloc[0]}.npz')
    assert saved['names'].tolist() == f.names
    assert np.max(abs(saved['means'] - f.design.means)) < 1e-12
    assert np.max(abs(saved['scales'] - f.design.scales)) < 1e-12
    f.beta = saved['beta']
    f.x = sparse.hstack([f.fixed, f.effect.multiply(q.last.to_numpy()[:, None])], format='csr')
    f.p = expit(f.x @ f.beta); f.res = q.attempt.to_numpy() - f.p
    pen = np.ones(len(f.beta)); pen[0] = 0
    grad = np.asarray(f.x.T @ (-f.res)).ravel() + pen * f.beta
    assert abs(grad).max() < 1e-5
    f.group = grouping(q)
    f.locations = [i for i,n in enumerate(f.names) if n.startswith(('availability:margin','availability:hinge','availability:edge','availability:spatial'))]
    f.lu = splu((f.x.T @ f.x.multiply((f.p*(1-f.p))[:,None]) + sparse.diags(pen)).tocsc()) if factor else None
    return f, float(abs(grad).max())

def ratio_result(p2, p1, sums):
    if min(p2, p1) <= 0:
        return dict(risk_ratio=np.nan, rr_ci_low=np.nan, rr_ci_high=np.nan, relative_change_pct=np.nan, relative_ci_low_pct=np.nan, relative_ci_high_pct=np.nan)
    z = {name: v[:,1:2]/p1 - v[:,:1]/p2 for name,v in sums.items()}
    r = inference([np.log(p1/p2)], z)[0]
    rr,lo,hi = np.exp([r['estimate'], r['ci_low'], r['ci_high']])
    return dict(risk_ratio=rr, rr_ci_low=lo, rr_ci_high=hi, relative_change_pct=100*(rr-1), relative_ci_low_pct=100*(lo-1), relative_ci_high_pct=100*(hi-1))

def standardized_summary(f, w, keys):
    vals, sums, _, _ = f.standardize(w)
    k = len(keys); means = inference(vals, sums, bounded=True)
    diff = inference(vals[k:]-vals[:k], {n:v[:,k:]-v[:,:k] for n,v in sums.items()})
    rows = []
    for j,key in enumerate(keys):
        row = dict(key=key, adjusted_p_one=vals[k+j], adjusted_p_two=vals[j], adjusted_one_ci_low=means[k+j]['ci_low'], adjusted_one_ci_high=means[k+j]['ci_high'], adjusted_two_ci_low=means[j]['ci_low'], adjusted_two_ci_high=means[j]['ci_high'], adjusted_difference=diff[j]['estimate'], adjusted_difference_ci_low=diff[j]['ci_low'], adjusted_difference_ci_high=diff[j]['ci_high'])
        row.update({'adjusted_'+n:v for n,v in ratio_result(vals[j],vals[k+j],{n:v[:,[j,k+j]] for n,v in sums.items()}).items()})
        rows.append(row)
    return pd.DataFrame(rows), vals, sums

def figure_save(fig, name):
    for ext in ['png', 'svg', 'pdf']:
        fig.savefig(OUT/'figures'/f'{name}.{ext}', dpi=200, bbox_inches='tight')
    plt.close(fig)

def plots(role, table, meta):
    label = 'Batting' if role=='Batter' else 'Defense'
    cells = table[table.kind.eq('spatial')].copy()
    arrays = [np.full((len(ZE)-1,len(XE)-1),np.nan) for _ in range(3)]
    for _,r in cells.iterrows():
        if r.supported:
            for a,v in zip(arrays,[100*r.adjusted_p_one,100*r.adjusted_p_two,100*r.adjusted_difference]):
                a[int(r.zb),int(r.xb)] = v
    # The two inventory maps share an exact, unsaturated color scale.
    vmax=max(float(np.nanmax(a)) for a in arrays[:2]); dmax=float(np.nanmax(abs(arrays[2])))
    fig, axes = plt.subplots(1,3,figsize=(15,7.3),layout='constrained')
    for j,(ax,a,title) in enumerate(zip(axes,arrays,['One challenge remaining','Two challenges remaining','One minus two'])):
        ax.set_facecolor('#d6d6d6')
        im=ax.pcolormesh(XE,ZE,a,cmap='viridis' if j<2 else 'RdBu_r',vmin=0 if j<2 else -dmax,vmax=vmax if j<2 else dmax,shading='flat')
        ax.add_patch(Rectangle((-1,0),2,1,fill=False,lw=2,color='black'))
        for _,r in cells.iterrows():
            if not r.supported: continue
            x,z=XE[int(r.xb)],ZE[int(r.zb)]
            if min(r.requests_one,r.requests_two)<5:
                ax.add_patch(Rectangle((x,z),.25,.125,fill=False,hatch='///',edgecolor='#777777',lw=0))
            if j==2 and r.adjusted_difference_ci_low<=0<=r.adjusted_difference_ci_high:
                ax.plot(x+.125,z+.0625,'o',ms=2,color='black')
        ax.set(title=title,xlabel='Horizontal position / 8.5 inches\nnegative = away; positive = toward batter',ylabel='Height / batter zone height\n0 = bottom; 1 = top',xlim=(XE[0],XE[-1]),ylim=(ZE[0],ZE[-1]))
        ax.set_aspect(1.6)
        fig.colorbar(im,ax=ax,shrink=.75,label='Challenge probability (%)' if j<2 else 'Difference (percentage points)')
    fig.suptitle(f'{label}: adjusted challenge probability by pitch location',fontsize=17)
    fig.text(.5,-.045,'Gray: <20 opportunities or <5 games at either inventory. Hatching: <5 actual challenges at either inventory.\nDots: pointwise 95% difference interval includes zero. Rectangle: reported plate zone, before ball-radius expansion.\nSame pooled covariates within each cell; no smoothing into unsupported cells. Exploratory working intervals.',ha='center',fontsize=10)
    figure_save(fig,'01_heatmaps_'+role)

    fig,axes=plt.subplots(2,1,figsize=(9,8),sharex=True,gridspec_kw={'height_ratios':[3,1]},layout='constrained')
    curve=table[table.kind.eq('curve')].sort_values('center')
    for bank,color in [(1,'#b33f35'),(2,'#24679a')]:
        side='one' if bank==1 else 'two'; ok=curve.supported
        y=curve['adjusted_p_'+side]*100; lo=curve['adjusted_'+side+'_ci_low']*100; hi=curve['adjusted_'+side+'_ci_high']*100
        axes[0].plot(curve.center,np.where(ok,y,np.nan),color=color,label=f'{bank} remaining',lw=2.4)
        axes[0].fill_between(curve.center,np.where(ok,lo,np.nan),np.where(ok,hi,np.nan),color=color,alpha=.18)
        axes[1].plot(curve.center,curve['opportunities_'+side],color=color,label=f'{bank} remaining')
    for ax in axes: ax.axvline(0,color='#555555',ls='--'); ax.grid(alpha=.18)
    axes[0].set(title=f'{label}: challenge probability along the zone boundary',ylabel='Adjusted challenge probability (%)'); axes[0].legend()
    axes[1].set(ylabel='Opportunities\nper window',xlabel='Challenger-oriented signed distance M (inches)\nPositive favors overturn; defense M = −D, batting M = D')
    fig.text(.5,-.035,'Each point averages observed pitches within ±0.5 inch; adjacent windows overlap. Shading: pointwise 95% working intervals.\nPredictions change inventory only; pitch coordinates and distance remain jointly consistent.',ha='center',fontsize=10)
    figure_save(fig,'02_distance_'+role)

def main():
    before=fingerprint(); dump_review('preservation_before',before)
    dump_review('bounded_plan',dict(date='2026-12-08',scope='Reproduce frozen fits, targets, intervals and CV without optimization. Add relative risk CIs, coefficient CIs, paired conditional CV contrasts, and fixed-fit target-definition sensitivities.',sensitivities=['Symmetric margin thresholds ±0.5, ±1.0, ±1.5 inches','Modeled ball radii 1.25 and 1.65 inches, versus existing 1.45; redefine targets only, keep fitted function unchanged'],selection='All declared checks reported; no search for favorable thresholds; no new model, held-out outcomes or poster edits.'))
    audit={}; comparisons=[]; all_tables=[]; coefrows=[]; focalrows=[]; cvrows=[]; sensrows=[]; calibration=[]; local=[]
    for role in ROLES:
        print('Reading',role,flush=True)
        q=load(role); assert not q.duplicated(KEY).any()
        assert q.inning.between(1,9).all() and q.own_inventory.isin([1,2]).all()
        # Independently reconstruct geometry in inches, before normalization.
        a=abs(12*q.plate_x.to_numpy())-8.5
        b=np.maximum(12*(q.sz_bot-q.plate_z).to_numpy(),12*(q.plate_z-q.sz_top).to_numpy())
        D=np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-1.45
        geomerr=float(abs(D*(1 if role=='Batter' else -1)-q.M).max()); assert geomerr<1e-10
        canonical=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz')
        assert canonical[KEY].equals(q[KEY])
        for col in ['attempt','won_request','own_inventory','retained','plate_x','plate_z','sz_bot','sz_top']: assert canonical[col].equals(q[col])
        meta,raw,rawdiff,w,keys=targets(q)
        original_raw=pd.read_csv(OLD/'results'/f'raw_rates_{role}.csv')
        rawerr=float(abs(raw.estimate-original_raw.estimate).max()); assert rawerr<1e-12
        for c in ['n','requests','games','supported']: assert np.array_equal(raw[c],original_raw[c])
        for c in ['ci_low','ci_high']: assert np.nanmax(abs(raw[c]-original_raw[c]))<1e-10
        original_adj=pd.read_csv(OLD/'results'/f'adjusted_rates_{role}.csv')
        original_diff=pd.read_csv(OLD/'results'/f'adjusted_differences_{role}.csv')
        pack=np.load(OLD/'results'/f'primary_cluster_scores_{role}.npz')
        assert list(pack['keys'])==keys
        k=len(keys); saved_sums={n[4:]:pack[n] for n in pack.files if n.startswith('sum_')}
        vals=pack['values']; ci=inference(vals,saved_sums,bounded=True)
        dci=inference(vals[k:]-vals[:k],{n:v[:,k:]-v[:,:k] for n,v in saved_sums.items()})
        # Recompute every saved primary probability and interval from cluster influences.
        for j,key in enumerate(keys):
            for state,bank in [(0,2),(1,1)]:
                r=original_adj[(original_adj.spec=='primary')&(original_adj.key==key)&(original_adj.bank==bank)].iloc[0]
                for c in ['estimate','ci_low','ci_high']: assert abs(r[c]-ci[state*k+j][c])<1e-10
            r=original_diff[(original_diff.spec=='primary')&(original_diff.key==key)].iloc[0]
            for c in ['estimate','ci_low','ci_high']: assert abs(r[c]-dci[j][c])<1e-10
        # Complete joined reporting table, including unsupported raw cells.
        rows=[]; ki={x:j for j,x in enumerate(keys)}
        for _,m in meta.iterrows():
            row=dict(role=role,**m.to_dict())
            rr,rd,rs=raw_pair(q,mask_for_key(q,m))
            by={r['bank']:r for r in rr}
            for bank,side in [(1,'one'),(2,'two')]:
                for field,new in [('n','opportunities'),('requests','requests'),('games','games'),('estimate','raw_p'),('ci_low','raw_ci_low'),('ci_high','raw_ci_high')]: row[new+'_'+side]=by[bank].get(field,np.nan)
            row.update(raw_difference=rd['estimate'],raw_difference_ci_low=rd.get('ci_low',np.nan),raw_difference_ci_high=rd.get('ci_high',np.nan))
            if rs: row.update({'raw_'+n:v for n,v in ratio_result(by[2]['estimate'],by[1]['estimate'],{n:v[:,:2] for n,v in rs.items()}).items()})
            if m.key in ki:
                j=ki[m.key]
                for bank,side,idx in [(2,'two',j),(1,'one',k+j)]:
                    row['adjusted_p_'+side]=vals[idx]
                    row['adjusted_'+side+'_ci_low']=ci[idx]['ci_low'];row['adjusted_'+side+'_ci_high']=ci[idx]['ci_high']
                row.update(adjusted_difference=dci[j]['estimate'],adjusted_difference_ci_low=dci[j]['ci_low'],adjusted_difference_ci_high=dci[j]['ci_high'])
                row.update({'adjusted_'+n:v for n,v in ratio_result(vals[j],vals[k+j],{n:v[:,[j,k+j]] for n,v in saved_sums.items()}).items()})
            rows.append(row)
        table=pd.DataFrame(rows);write('comparisons_'+role,table);all_tables.append(table)
        specs={}; maxfiterr=0; maxscoreerr=0
        for spec in ['primary','additive','spatial','game']:
            print('Restoring',role,spec,flush=True)
            fit,grad=frozen_fit(q,spec,factor=spec in ['primary','additive']);p2,p1=fit.potentials()
            for bank,p in [(2,p2),(1,p1)]:
                actual=np.asarray(w.T@p).ravel()
                expect=original_adj[(original_adj.spec==spec)&(original_adj.bank==bank)].set_index('key').loc[keys,'estimate'].to_numpy()
                err=float(abs(actual-expect).max());maxfiterr=max(maxfiterr,err);assert err<1e-10
            specs[spec]=dict(gradient_max=grad,parameters=len(fit.beta))
            if spec in ['primary','additive']:
                use=[j for j,key in enumerate(keys) if not key.startswith('s_')]
                ks=[keys[j] for j in use]; summary,v,ss=standardized_summary(fit,w[:,use],ks)
                summary['role']=role;summary['spec']=spec;comparisons.append(summary)
                for j,key in enumerate(ks):
                    r=original_diff[(original_diff.spec==spec)&(original_diff.key==key)].iloc[0]
                    assert abs(r.ci_low-summary.iloc[j].adjusted_difference_ci_low)<1e-9
                    assert abs(r.ci_high-summary.iloc[j].adjusted_difference_ci_high)<1e-9
                if spec=='primary':
                    inds=use+[k+j for j in use]
                    for name,s in ss.items():
                        err=float(abs(s-saved_sums[name][:,inds]).max());maxscoreerr=max(err,maxscoreerr);assert err<1e-9
                    cs=fit.coefficient_influence(fit.locations); estimates=fit.beta[fit.locations]
                    cis=inference(estimates,cs)
                    for i,r in zip(fit.locations,cis):coefrows.append(dict(role=role,term=fit.names[i],**r,odds_multiplier=np.exp(r['estimate']),odds_ci_low=np.exp(r['ci_low']),odds_ci_high=np.exp(r['ci_high'])))
                    cov=component_cov(cs['game']);rank=np.linalg.matrix_rank(cov,tol=1e-10);wald=float(estimates@np.linalg.pinv(cov,rcond=1e-10)@estimates)
                    specs[spec].update(wald=wald,df=int(rank),p=float(chi2.sf(wald,rank)))
                    oldjoint=pd.read_csv(OLD/'results'/f'interaction_diagnostics_{role}.csv').set_index('spec').loc[spec]
                    assert abs(wald-oldjoint.working_wald)<1e-7
                    # Paired contrasts in actual location-only conditional odds shifts.
                    locpos=np.array(fit.locations)-fit.nfixed
                    eta=fit.effect[:,locpos]@fit.beta[fit.locations]
                    for keyA,keyB in [('region_3','region_2')]+[('edge_'+e,'edge_Above') for e in EDGES if e!='Above']:
                        va=w[:,ki[keyA]].toarray().ravel(); vb=w[:,ki[keyB]].toarray().ravel();vec=va-vb
                        gradvec=np.zeros((len(fit.beta),1));gradvec[fit.locations,0]=fit.effect[:,locpos].T@vec
                        direct=(va*(eta-va@eta)-vb*(eta-vb@eta))[:,None]
                        s=fit.influence(gradvec,direct);r=inference([vec@eta],s)[0]
                        focalrows.append(dict(role=role,contrast=keyA+'_minus_'+keyB,**r,odds_shift_ratio=np.exp(r['estimate']),ratio_ci_low=np.exp(r['ci_low']),ratio_ci_high=np.exp(r['ci_high'])))
                    # Sensitivity changes the empirical target, never the saved fitted geometry.
                    smasks=[];smeta=[]
                    for radius in [1.25,1.45,1.65]:
                        M=q.M.to_numpy()+(radius-1.45)*(-1 if role=='Batter' else 1)
                        for threshold in ([.5,1.,1.5] if radius==1.45 else [1.]):
                            for label,mask in [('Borderline',abs(M)<=threshold),('Overturn-favoring',M>threshold),('Unfavorable',M < -threshold)]:
                                smasks.append(mask);smeta.append(dict(radius_inches=radius,threshold_inches=threshold,region=label,n_one=int((mask&q.last.eq(1)).sum()),n_two=int((mask&q.last.eq(0)).sum()),requests_one=int(q.loc[mask&q.last.eq(1),'attempt'].sum()),requests_two=int(q.loc[mask&q.last.eq(0),'attempt'].sum())))
                    sw=sparse.csc_matrix(np.column_stack([m/m.sum() for m in smasks]));summ,_,_=standardized_summary(fit,sw,[str(j) for j in range(len(smasks))])
                    for m,r in zip(smeta,summ.to_dict('records')):sensrows.append(dict(role=role,**m,**r))
            del fit;gc.collect()
        # Recompute grouped held-out scores/calibration from frozen out-of-fold predictions.
        pred=pd.read_pickle(OLD/'results'/f'cv_predictions_{role}.pkl.gz')
        foldsets={f:set(s.game_pk) for f,s in pred.groupby('fold')}
        assert all(not foldsets[a]&foldsets[b] for a in foldsets for b in foldsets if a<b)
        for (spec,fold),s in pred.groupby(['spec','fold']):
            assert np.array_equal(s.fold,(s.game_pk%3))
            assert s.probability.between(0,1).all()
            test=s.merge(q[KEY+['attempt']],on=KEY,validate='one_to_one');assert test.observed.eq(test.attempt).all()
        for spec,s in pred.groupby('spec'):
            assert len(s)==len(q) and not s.duplicated(KEY).any()
            y=s.observed.to_numpy();p=s.probability.to_numpy()
            ll=float(np.mean(-y*np.log(p)-(1-y)*np.log1p(-p))); bs=float(np.mean((y-p)**2))
            cvrows.append(dict(role=role,spec=spec,logloss=ll,brier=bs))
            for (last,region),g in s.groupby(['last','region']):
                calibration.append(dict(role=role,spec=spec,bank=1 if last else 2,region=region,n=len(g),requests=int(g.observed.sum()),observed_rate=g.observed.mean(),prediction=g.probability.mean(),error_pp=100*(g.probability.mean()-g.observed.mean())))
        pp=pred.pivot(index=KEY+['observed'],columns='spec',values='probability').reset_index();y=pp.observed
        for metric in ['logloss','brier']:
            losses={s:-(y*np.log(pp[s])+(1-y)*np.log1p(-pp[s])) if metric=='logloss' else (y-pp[s])**2 for s in ['primary','additive']}
            delta=losses['primary']-losses['additive'];g=((delta-delta.mean())/len(delta)).groupby(pp.game_pk).sum().to_numpy()[:,None]
            r=inference([delta.mean()],{'game':g},only_game=True)[0]
            cvrows.append(dict(role=role,spec='primary_minus_additive',metric=metric,**r,scope='Conditional paired game-cluster interval; frozen OOF predictions; no model-retraining uncertainty.'))
        # Region-by-edge support to expose locations masked by broad pooling.
        for (region,edge,bank),s in q.groupby(['region','edge','own_inventory'],observed=True):
            local.append(dict(role=role,region=region,edge=edge,bank=int(bank),n=len(s),games=s.game_pk.nunique(),requests=int(s.attempt.sum()),official_overturns=int(s.won_request.sum()),retained_n=int(s.retained.sum()),retained_requests=int(s.loc[s.retained,'attempt'].sum()),retained_overturns=int(s.loc[s.retained,'won_request'].sum())))
        plots(role,table,meta)
        audit[role]=dict(n=len(q),games=q.game_pk.nunique(),requests=int(q.attempt.sum()),official_overturns=int(q.won_request.sum()),geometry_max_error=geomerr,raw_rate_max_error=rawerr,all_model_probability_max_error=maxfiterr,primary_broad_target_score_max_error=maxscoreerr,all_primary_saved_intervals_reproduced=True,broad_primary_and_additive_intervals_independently_reconstructed=True,specifications=specs)
        print('Verified',role,audit[role],flush=True)
    write('model_comparison',pd.concat(comparisons,ignore_index=True));write('interaction_coefficients',pd.DataFrame(coefrows));write('location_only_contrasts',pd.DataFrame(focalrows));write('cv_comparison',pd.DataFrame(cvrows));write('cv_calibration',pd.DataFrame(calibration));write('location_definition_sensitivity',pd.DataFrame(sensrows));write('region_edge_support',pd.DataFrame(local))
    assert before==fingerprint(),'An existing protected input changed during the review'
    audit.update(passed=True,existing_files_unchanged=len(before),reserved_outcomes_read=False,raw_database_opened=False,optimization_performed=False,reserved_games=483,environment={p:importlib.metadata.version(p) for p in ['numpy','pandas','scipy','scikit-learn','patsy','matplotlib']})
    dump_review('reproduction',audit)

def mask_for_key(q,m):
    if m.kind=='spatial': return q.spatial_cell.eq(int(m.xb)*(len(ZE)-1)+int(m.zb))
    if m.kind=='region': return q.region.eq(m.label)
    if m.kind=='edge': return q.edge.eq(m.label)
    if m.kind=='curve': return q.M.between(m.center-.5,m.center+.5)
    if m.key=='overall': return np.ones(len(q),bool)
    if m.key=='strict': return q.retained.to_numpy()
    if m.key=='border_no_buffer': return q.M.between(-1,1)&q.M.abs().gt(.25)
    if m.key=='tail_gt3': return q.M.gt(3)
    raise ValueError(m.key)

if __name__=='__main__': main()
