"""Fixed simple swing-decision feasibility, with overlap checked BEFORE fits."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import sparse
from scipy.linalg import eigh
from scipy.stats import t as tdist
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'results/abs_swing_insurance_2026_11_28'
COMPARISONS=[('main_two_strikes','borderline',2),('zero_strikes','borderline',0),('one_strike','borderline',1),
             ('far_inside_two','far_inside',2),('far_outside_two','far_outside',2)]

def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)
def write(n,v):(OUT/n).write_text(json.dumps(v,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
def cluster(v,ids):
    v=np.asarray(v,float)
    if v.ndim==1:v=v[:,None]
    c,lev=pd.factorize(ids)
    z=np.column_stack([np.bincount(c,weights=v[:,j]) for j in range(v.shape[1])]);g=len(lev)
    return z.T@z*g/(g-1),g
def ci(est,inf,f):
    gm,ng=cluster(inf,f.game_pk);bm,nb=cluster(inf,f.batter)
    joint,_=cluster(inf,pd.MultiIndex.from_frame(f[['game_pk','batter']]))
    tm,nt=cluster(inf,f.team)
    var=float((gm+bm-joint)[0,0]);se=np.sqrt(var) if var>=0 else np.nan
    df=min(ng,nb)-1;critical=tdist.ppf(.975,df)
    return dict(estimate=float(est),se=float(se),ci_low=float(est-critical*se),ci_high=float(est+critical*se),
        games=ng,hitters=nb,teams=nt,df=df,game_only_se=float(np.sqrt(gm[0,0])),
        team_only_se=float(np.sqrt(tm[0,0])),two_way_variance=var,mde80=float(2.8*se))

def overlap(f,label):
    f=f.copy();f['outside']=f.distance_inches.gt(0).astype(int)
    keys=['inning','balls','sector','outside'];trace=[]
    for step in range(100):
        before=len(f)
        if before==0:break
        n=f.groupby(keys+['exhausted']).size().unstack('exhausted',fill_value=0).reindex(columns=[0,1],fill_value=0)
        g=f.groupby(keys+['exhausted']).game_pk.nunique().unstack('exhausted',fill_value=0).reindex(columns=[0,1],fill_value=0)
        good=n.min(axis=1).ge(5)&g.min(axis=1).ge(3)
        keep=pd.MultiIndex.from_frame(f[keys]).isin(n.index[good]);f=f[keep].copy()
        h=f.groupby(['batter','exhausted']).size().unstack(fill_value=0).reindex(columns=[0,1],fill_value=0)
        hitters=h.index[h.min(axis=1).ge(1)];f=f[f.batter.isin(hitters)].copy()
        trace.append({'comparison':label,'iteration':step+1,'before':before,'after':len(f),'cells':int(good.sum()),'hitters':len(hitters),
            'exhausted':int(f.exhausted.sum())})
        if len(f)==before:break
    else:raise RuntimeError('Overlap did not reach a fixed point')
    if len(f):
        n=f.groupby(keys+['exhausted']).size().unstack('exhausted',fill_value=0).reindex(columns=[0,1],fill_value=0)
        g=f.groupby(keys+['exhausted']).game_pk.nunique().unstack('exhausted',fill_value=0).reindex(columns=[0,1],fill_value=0)
        assert n.min(axis=1).ge(5).all() and g.min(axis=1).ge(3).all()
        table=n.rename(columns={0:'available_n',1:'exhausted_n'}).join(g.rename(columns={0:'available_games',1:'exhausted_games'})).reset_index()
    else:table=pd.DataFrame()
    table['comparison']=label
    return f.reset_index(drop=True),pd.DataFrame(trace),table

def support_diagnostics(p):
    main=p[p.strikes.eq(2)&p.region.eq('borderline')]
    rows=[]
    groupings=[('hitter',['batter']),('inning',['inning']),('hitter_inning',['batter','inning']),
               ('hitter_game',['batter','game_pk']),('team_game_inning',['team','game_pk','inning'])]
    for sn in ['combined','training','exploration']:
        f=main if sn=='combined' else main[main.split.eq(sn)]
        for period in ['all_regulation','innings_7_9']:
            z=f if period=='all_regulation' else f[f.late]
            for name,keys in groupings:
                n=z.groupby(keys+['exhausted']).size().unstack('exhausted',fill_value=0).reindex(columns=[0,1],fill_value=0)
                for minimum in [1,5]:
                    both=n.min(axis=1).ge(minimum)
                    rows.append({'split':sn,'period':period,'unit':name,'minimum_each_state':minimum,'units':len(n),
                        'units_with_both_states':int(both.sum()),'available_pitches_in_those_units':int(n.loc[both,0].sum()),
                        'exhausted_pitches_in_those_units':int(n.loc[both,1].sum()),'total_exhausted':int(n[1].sum())})
    save('within_unit_support',pd.DataFrame(rows))

def matrix(f):
    a=[];names=[]
    def add(v,n):a.append(np.asarray(v,float));names.append(n)
    def cat(v,levels,prefix):
        for level in levels[1:]:add(np.asarray(v)==level,prefix+str(level))
    add(f.exhausted,'exhausted')
    cat(f.balls,[0,1,2,3],'balls_');cat(f.inning,list(range(1,10)),'inning_')
    cat(f.month,[3,4,5,6,7,8,9],'month_')
    cat(f.base_out,list(range(24)),'base_out_');cat(f.def_inventory,[2,1,0],'def_inventory_')
    add(f.home,'home');add(f.score_diff,'score');add(f.score_diff.gt(0),'leading');add(f.score_diff.lt(0),'trailing')
    pt=f.pitch_type.fillna('Unknown')
    cats=['FF']+[t for t in sorted(pt.unique()) if t!='FF'];cat(pt,cats,'pitch_type_')
    speed=(f.release_speed.fillna(90)-90)/10
    add(speed,'velocity');add(speed**2,'velocity_sq');add(f.release_speed.isna(),'velocity_missing')
    add(f.stand.eq('R'),'batter_R');add(f.p_throws.eq('R'),'pitcher_R');add(f.stand.eq(f.p_throws),'same_hand')
    d=f.distance_inches.to_numpy();add(d,'distance');add(d*d,'distance_sq')
    for sector in ['left','right','top','corner']:
        v=f.sector.eq(sector).to_numpy();add(v,'sector_'+sector);add(v*d,'distance_'+sector)
    for field in ['plate_x','z_norm']:
        add(f[field],field);add(f[field]**2,field+'_sq')
    for field in ['pfx_x','pfx_z']:
        add(f[field].fillna(0),field);add(f[field].isna(),field+'_missing')
    return np.column_stack(a),names

def absorb(z,codes):
    offsets=np.cumsum([0]+[int(c.max()+1) for c in codes])
    d=sparse.csr_matrix((np.ones(len(z)*len(codes)),(np.tile(np.arange(len(z)),len(codes)),
        np.concatenate([c+offsets[j] for j,c in enumerate(codes)]))),shape=(len(z),offsets[-1]))
    value,vec=eigh((d.T@d).toarray(),check_finite=False)
    good=value>max(value.max(),1)*1e-10;v=vec[:,good]
    beta=v@((v.T@(d.T@z))/value[good,None]);res=z-d@beta
    for c in codes:
        m=np.column_stack([np.bincount(c,weights=res[:,j])/np.bincount(c) for j in range(res.shape[1])])
        assert np.max(np.abs(m))<1e-7
    return res,int(good.sum())

def fit(f,label):
    f=f.copy().reset_index(drop=True);x,names=matrix(f);y=f.swing.to_numpy(float)
    fields=['batter','pitcher','team'];codes=[pd.factorize(f[c])[0] for c in fields]
    z,fe_rank=absorb(np.column_stack([y,x]),codes);yr,xr=z[:,0],z[:,1:]
    keep=[];basis=[];dropped=[]
    for j,name in enumerate(names):
        v=xr[:,j].copy()
        for _ in range(2):
            for b in basis:v-=b*np.dot(b,v)
        length=np.linalg.norm(v)
        if length>1e-7:keep.append(j);basis.append(v/length)
        else:dropped.append(name)
    assert 'exhausted' not in dropped
    xr=xr[:,keep];used=[names[j] for j in keep]
    beta=np.linalg.lstsq(xr,yr,rcond=None)[0];residual=yr-xr@beta
    bread=np.linalg.inv(xr.T@xr);idx=used.index('exhausted')
    fe_upper=sum(len(np.unique(c)) for c in codes);rank_upper=fe_upper+len(keep)
    if len(f)<=rank_upper+30:raise ValueError('Insufficient residual degrees of freedom; do not simplify post hoc')
    correction=(len(f)-1)/(len(f)-rank_upper)
    influence=(xr@bread[:,idx])*residual*np.sqrt(correction)
    result=ci(beta[idx],influence,f)
    fitted=y-residual
    result.update(comparison=label,n=len(f),swings=int(y.sum()),exhausted_pitches=int(f.exhausted.sum()),
        available_pitches=int(f.exhausted.eq(0).sum()),pitchers=f.pitcher.nunique(),fe_rank=fe_rank,
        upper_bound_fe_levels=fe_upper,slope_parameters=len(keep),condition_number=float(np.linalg.cond(xr)),
        fitted_outside_range=int(((fitted<0)|(fitted>1)).sum()),fitted_min=float(fitted.min()),fitted_max=float(fitted.max()))
    diagnostic={'comparison':label,'fixed_effects':fields,'names':used,'beta':beta.tolist(),'dropped_redundant':dropped,
        'fe_projection_rank':fe_rank,'variance_correction':'Conservative upper-bound nuisance df, two-way game/hitter clusters'}
    inf=f[['game_pk','batter','team']].copy();inf['influence']=influence
    inf.to_csv(OUT/(label+'_influence.csv.gz'),index=False,compression='gzip')
    return result,diagnostic,inf

def main():
    p=pd.read_pickle(OUT/'analysis_pitches.pkl.gz');support_diagnostics(p)
    rows=[];prepared={};traces=[];tables=[];supportrows=[]
    for label,region,strikes in COMPARISONS+[('exploration_main','borderline',2)]:
        f=p[p.region.eq(region)&p.strikes.eq(strikes)].copy()
        if label=='exploration_main':f=f[f.split.eq('exploration')]
        for state in [0,1]:
            z=f[f.exhausted.eq(state)]
            rows.append({'comparison':label,'inventory_group':'zero' if state else 'one_or_two','opportunities':len(z),
                'swings':int(z.swing.sum()),'swing_rate':float(z.swing.mean()),'hitters':z.batter.nunique(),
                'games':z.game_pk.nunique(),'pitchers':z.pitcher.nunique()})
        kept,trace,table=overlap(f,label);prepared[label]=kept;traces.append(trace);tables.append(table)
        for state in [0,1]:
            z=f[f.exhausted.eq(state)];k=kept[kept.exhausted.eq(state)]
            supportrows.append({'comparison':label,'inventory_group':'zero' if state else 'one_or_two','raw_pitches':len(z),
                'retained_pitches':len(k),'retention':len(k)/len(z) if len(z) else 0,'raw_swings':int(z.swing.sum()),'retained_swings':int(k.swing.sum()),
                'retained_hitters':k.batter.nunique(),'retained_games':k.game_pk.nunique(),'raw_hitters':z.batter.nunique(),'raw_games':z.game_pk.nunique()})
    # Save all support results BEFORE starting any adjusted estimation.
    save('raw_comparison_table',pd.DataFrame(rows));save('overlap_retention',pd.DataFrame(supportrows))
    save('overlap_iterations',pd.concat(traces,ignore_index=True));save('overlap_cells',pd.concat(tables,ignore_index=True))
    print('SUPPORT BEFORE MODEL FITS\n'+pd.DataFrame(supportrows).to_string(index=False),flush=True)
    results=[];diagnostics=[];infs={}
    for label,f in prepared.items():
        if len(f)<100 or f.exhausted.sum()<50 or f.game_pk.nunique()<30:
            results.append({'comparison':label,'status':'Not fitted: too little exposure or too few games after fixed overlap'});continue
        result,diag,inf=fit(f,label);results.append(result);diagnostics.append(diag);infs[label]=inf
        print(label,':',result['estimate'],'CI',result['ci_low'],result['ci_high'],flush=True)
    r=pd.DataFrame(results);save('adjusted_results',r);write('model_diagnostics.json',diagnostics)
    contrasts=[]
    for control in ['zero_strikes','one_strike']:
        if 'main_two_strikes' not in infs or control not in infs:continue
        f=pd.concat([infs['main_two_strikes'],infs[control]],ignore_index=True)
        inf=np.r_[infs['main_two_strikes'].influence,-infs[control].influence]
        est=float(r.set_index('comparison').loc['main_two_strikes','estimate']-r.set_index('comparison').loc[control,'estimate'])
        result=ci(est,inf,f);result.update(comparison='two_strikes_minus_'+control);contrasts.append(result)
    save('count_specificity_contrasts',pd.DataFrame(contrasts))
    comparison=pd.DataFrame(rows)
    comparison=comparison.merge(r[['comparison','estimate','ci_low','ci_high','se','mde80','n','hitters','games']],on='comparison',how='left',suffixes=('_raw','_adjusted'))
    save('comparison_table',comparison)
    write('analysis_manifest.json',{'design_sha256':__import__('hashlib').sha256(Path(__file__).with_name('design.json').read_bytes()).hexdigest(),
        'analysis_sha256':__import__('hashlib').sha256(Path(__file__).read_bytes()).hexdigest(),
        'protected_game_records_accessed':False,'all_outcomes_are_exploratory':True,'status':'Fixed feasibility comparisons completed'})

if __name__=='__main__':main()
