"""Fixed, interpretable descriptive feasibility analysis; no database access.

Primary adjusted comparison uses the original exploration games only.
No model/specification selection, optimal-policy analysis or protected data.
"""
from pathlib import Path
import os,json,sys
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/early_abs_coordination_2026_11_28'
os.environ['MPLCONFIGDIR']=str(OUT/'.mplconfig')
import numpy as np
import pandas as pd
from scipy.stats import t as tdist
from scipy import sparse
from scipy.linalg import eigh

def save(n,f):f.to_csv(OUT/(n+'.csv'),index=False)
def write(n,x):(OUT/n).write_text(json.dumps(x,indent=2,default=lambda z:z.item() if hasattr(z,'item') else str(z))+'\n')

def cluster_part(v,ids):
    v=np.asarray(v)
    if v.ndim==1:v=v[:,None]
    code,levels=pd.factorize(ids)
    z=np.column_stack([np.bincount(code,weights=v[:,j]) for j in range(v.shape[1])])
    g=len(levels)
    return z.T@z*g/(g-1),g

def covariance(v,f):
    game,ng=cluster_part(v,f.game_pk)
    team,nt=cluster_part(v,f.team)
    cell,nc=cluster_part(v,pd.MultiIndex.from_frame(f[['game_pk','team']]))
    return game+team-cell,game,team,{'games':ng,'teams':nt,'team_games':nc,'df':min(ng,nt)-1}

def interval(est,influence,f):
    c,cg,ct,info=covariance(influence,f)
    v=float(c[0,0]);se=np.sqrt(v) if v>=0 else np.nan
    crit=tdist.ppf(.975,info['df'])
    return dict(estimate=float(est),se=float(se),ci_low=float(est-crit*se),ci_high=float(est+crit*se),
        game_only_se=float(np.sqrt(cg[0,0])),team_only_se=float(np.sqrt(ct[0,0])),
        two_way_variance=v,**info)

def ratio(f,y):
    if not len(f):return dict(n=0,events=0,rate=np.nan)
    y=np.asarray(y,float);mean=y.mean()
    return dict(n=len(f),events=int(y.sum()),rate=mean,**interval(mean,(y-mean)/len(f),f))

def descriptive(co,q):
    allocation=[];rates=[];fates=[]
    for sn in ['training','exploration','combined']:
        c=co if sn=='combined' else co[co.split.eq(sn)]
        f=q if sn=='combined' else q[q.split.eq(sn)]
        for level,col in [('three_roles','loss_role'),('batter_vs_defense','loss_group')]:
            for role,z in c.groupby(col):
                for nxt in ['Batter','Catcher','Pitcher','None']:
                    r=ratio(z,z.next_role.eq(nxt));r.update(split=sn,grouping=level,first_loss_role=role,next_role=nxt)
                    allocation.append(r)
                v=f[f[col].eq(role)&f.supported]
                for subsequent in ['Batter','Defense','Catcher','Pitcher']:
                    current='Batter' if subsequent=='Batter' else 'Defense'
                    w=v[v.role.eq(current)]
                    y=w.attempt if subsequent in ['Batter','Defense'] else (w.attempt.eq(1)&w.challenging_player_type.eq(subsequent.lower())).astype(int)
                    r=ratio(w,y);r.update(split=sn,grouping=level,first_loss_role=role,subsequent_role=subsequent,
                        players=w.batter.nunique() if current=='Batter' else w.catcher.nunique(),
                        pitchers=w.pitcher.nunique(),opportunity_denominator='Initially adverse strike' if current=='Batter' else 'Same initially adverse ball denominator for catcher AND pitcher')
                    rates.append(r)
                fates.append(dict(split=sn,grouping=level,first_loss_role=role,team_games=len(z),
                    no_next=int(z.next_role.eq('None').sum()),same_half_next=int(z.next_same_half.sum()),
                    next_attempts=int(z.next_role.ne('None').sum())))
    save('A_next_challenge_allocation',pd.DataFrame(allocation))
    save('B_attempt_rates',pd.DataFrame(rates))
    save('A_same_half_diagnostic',pd.DataFrame(fates))
    save('first_loss_timing',co.groupby(['split','loss_group','loss_inning']).size().reset_index(name='team_games'))
    # First 20 follow-up calls: zero inventory stays in the denominator.
    z=q[q.first20]
    save('fixed_window_inventory',z.groupby(['split','loss_group','role','own_inventory']).agg(
        calls=('attempt','size'),attempts=('attempt','sum'),games=('game_pk','nunique')).reset_index())
    stats=q.groupby(['split','loss_group','role']).agg(potential_calls=('attempt','size'),supported=('supported','sum'),
        wrong_share=('robust_wrong','mean'),mean_inning=('inning','mean'),mean_score=('score_diff','mean'),
        same_half_share=('same_half_as_loss','mean')).reset_index()
    save('followup_composition',stats)
    later=q[q.inning.between(7,9)].copy()
    late=[]
    for sn in ['training','exploration','combined']:
        c=co if sn=='combined' else co[co.split.eq(sn)]
        l=later if sn=='combined' else later[later.split.eq(sn)]
        for group in ['Batter','Defense']:
            denom=int(c.loss_group.eq(group).sum())
            for role in ['Batter','Defense']:
                for inv in [1,0]:
                    f=l[l.loss_group.eq(group)&l.role.eq(role)&l.own_inventory.eq(inv)]
                    tracked=f[f.geometry_complete]
                    row=ratio(tracked,tracked.uncorrected)
                    row.update(split=sn,first_loss_group=group,subsequent_role=role,inventory=inv,
                        potential_adverse_calls=len(f),
                        cohort_team_games=denom,estimated_uncorrected=int(f.uncorrected.sum()),
                        nominal_uncorrected=int(f.uncorrected_nominal.sum()),
                        mean_per_cohort_team_game=f.uncorrected.sum()/denom,geometry_missing=int((~f.geometry_complete).sum()))
                    late.append(row)
    save('C_late_uncorrected',pd.DataFrame(late))
    # Fixed cohort count outcomes, including team-games without a given late component.
    z=co.copy()
    for role in ['Batter','Defense']:
        for inv in [0,1]:
            name=f'{role}_inv{inv}'
            counts=later[later.role.eq(role)&later.own_inventory.eq(inv)].groupby(['game_pk','team']).uncorrected.sum()
            ix=pd.MultiIndex.from_frame(z[['game_pk','team']])
            z[name]=counts.reindex(ix,fill_value=0).to_numpy()
    z['total_uncorrected']=z[['Batter_inv0','Batter_inv1','Defense_inv0','Defense_inv1']].sum(axis=1)
    z.to_pickle(OUT/'C_team_game_counts.pkl.gz')
    save('C_team_game_counts',z)
    # Official review agreement is a validation diagnostic, not an outcome label for unchallenged calls.
    ch=q[q.attempt.eq(1)&q.geometry_complete]
    write('geometry_audit.json',{'reviewed_followup':len(ch),'nominal_agreement_with_official_review':float(ch.estimated_wrong.eq(ch.is_overturned.eq(1)).mean()),
        'wrong_buffer_inches':.5,'missing_geometry_all_followup':int((~q.geometry_complete).sum()),
        'missing_geometry_late':int((~later.geometry_complete).sum()),'catcher_attribution_mismatches_followup':int(q.catcher_mismatch.sum())})

def support(f):
    f=f.copy()
    f['mbin']=pd.cut(f.oriented_margin,[-np.inf,-4,-2,-1,0,1,2,4,np.inf],labels=False)
    strata=['inning','sector','mbin']
    groups=f.groupby(strata+['early_batter']).agg(n=('attempt','size'),ng=('game_pk','nunique'))
    n=groups.n.unstack('early_batter',fill_value=0).reindex(columns=[0,1],fill_value=0)
    ng=groups.ng.unstack('early_batter',fill_value=0).reindex(columns=[0,1],fill_value=0)
    good=n.min(axis=1).ge(10)&ng.min(axis=1).ge(5)
    index=pd.MultiIndex.from_frame(f[strata])
    keep=index.isin(n.index[good])
    table=n.rename(columns={0:'defense_first_n',1:'batter_first_n'}).join(ng.rename(columns={0:'defense_first_games',1:'batter_first_games'}))
    table['retained']=good
    return f.loc[keep].copy().reset_index(drop=True),table.reset_index(),{'input':len(f),'retained':int(keep.sum()),'fraction':float(keep.mean()),'cells':int(good.sum())}

def matrix(f,followup=True):
    pieces=[];names=[]
    def add(v,n):pieces.append(np.asarray(v,float));names.append(n)
    def cat(v,levels,prefix):
        for level in levels[1:]:add(np.asarray(v)==level,prefix+str(level))
    add(f.early_batter,'early_batter')
    # Timing contrasts are also explicitly reported for the fixed-cohort late outcomes.
    cat(f.loss_inning,[1,2,3],'loss_inning_')
    if followup:
        cat(f.inning,list(range(1,10)),'inning_')
        d=f.oriented_margin.clip(-8,8).to_numpy();add(d,'margin')
        for knot in [-4,-2,-1,0,1,2,4]:add(np.maximum(0,d-knot),'margin_hinge_'+str(knot))
        add(f.oriented_margin.lt(-8),'margin_below8');add(f.oriented_margin.gt(8),'margin_above8')
        cat(f.sector,['bottom','top','left','right','corner'],'sector_')
        cat(3*f.balls+f.strikes,list(range(12)),'count_')
        cat(f.base_out,list(range(24)),'base_out_')
        cat(f.other_inventory,[2,1,0],'opposing_inventory_')
        add(f.score_diff,'score_diff');add(f.score_diff.gt(0),'leading');add(f.score_diff.lt(0),'trailing')
        cat(f.family,['Fastball','Breaking','Offspeed','Other'],'family_')
        add(f.release_speed.fillna(90),'speed');add(f.release_speed.isna(),'speed_missing')
        add(f.stand.eq('R'),'batter_R');add(f.p_throws.eq('R'),'pitcher_R')
        add(f.same_half_as_loss,'same_half_as_loss')
    cat(3*f.loss_balls+f.loss_strikes,list(range(12)),'loss_count_')
    cat(f.loss_base_out,list(range(24)),'loss_base_out_')
    add(f.loss_score_diff,'loss_score')
    add(f.loss_oriented_margin.fillna(0).clip(-8,8),'loss_margin');add(f.loss_oriented_margin.isna(),'loss_geometry_missing')
    add(f.loss_prior_team_attempts,'prior_team_attempts')
    add(f.loss_home,'home')
    cat(f.loss_month,[3,4,5,6,7,8,9],'month_')
    return np.column_stack(pieces),names

def absorb(z,codes):
    # Exact projection onto the SAME additive FE space avoids slow alternating
    # demeaning when player/team indicators are nearly nested. This changes
    # numerical implementation, not the model, sample, estimand or covariates.
    offsets=np.cumsum([0]+[int(c.max()+1) for c in codes])
    rows=np.tile(np.arange(len(z)),len(codes))
    cols=np.concatenate([c+offsets[j] for j,c in enumerate(codes)])
    d=sparse.csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(z),offsets[-1]))
    val,vec=eigh((d.T@d).toarray(),check_finite=False)
    good=val>max(val.max(),1)*1e-10
    basis=vec[:,good]
    coefficients=basis@((basis.T@(d.T@z))/val[good,None])
    out=z-d@coefficients
    for c in codes:
        m=np.column_stack([np.bincount(c,weights=out[:,j])/np.bincount(c) for j in range(out.shape[1])])
        assert np.max(np.abs(m))<1e-7,'FE projection accuracy failed'
    return out,1

def fit(f,Y,absorb_fields,followup=True,label=''):
    f=f.copy().reset_index(drop=True)
    Y=np.asarray(Y,float)
    if Y.ndim==1:Y=Y[:,None]
    X,names=matrix(f,followup)
    codes=[pd.factorize(f[field])[0] for field in absorb_fields]
    z,it=absorb(np.column_stack([Y,X]),codes)
    yr,xr=z[:,:Y.shape[1]],z[:,Y.shape[1]:]
    # Exposure/timing columns kept first; only exact numerical redundancies omitted.
    keep=[];basis=[];omitted=[]
    for j,name in enumerate(names):
        v=xr[:,j].copy()
        for _ in range(2):
            for b in basis:v-=b*np.dot(b,v)
        length=np.linalg.norm(v)
        if length>1e-7:keep.append(j);basis.append(v/length)
        else:omitted.append(name)
    assert 'early_batter' not in omitted
    xr=xr[:,keep];used=[names[j] for j in keep]
    beta=np.linalg.lstsq(xr,yr,rcond=None)[0]
    residual=yr-xr@beta
    bread=np.linalg.inv(xr.T@xr)
    rank_upper=sum(len(np.unique(c)) for c in codes)+len(keep)
    assert len(f)>rank_upper+30
    correction=(len(f)-1)/(len(f)-rank_upper)
    rows=[];influences={}
    for j,outcome in enumerate(range(Y.shape[1])):
        for term in ['early_batter','loss_inning_2','loss_inning_3']:
            if term not in used:continue
            k=used.index(term)
            influence=(xr@bread[:,k])*residual[:,j]*np.sqrt(correction)
            result=interval(beta[k,j],influence,f)
            result.update(model=label,outcome_index=j,term=term,n=len(f),events=float(Y[:,j].sum()),
                parameters=len(used),absorbed_levels_upper=rank_upper-len(used),absorption_iterations=it,
                mde80=2.80*result['se'],condition_number=float(np.linalg.cond(xr)))
            rows.append(result);influences[(j,term)]=influence
    diagnostics={'label':label,'n':len(f),'absorbed':absorb_fields,'names':used,'beta':beta.tolist(),'omitted_redundant_columns':omitted,
        'outside_linear_probability_range':int(((Y-residual<0)|(Y-residual>1)).sum()) if followup else None,
        'variance_note':'Two-way game/team CR1 with conservative upper-bound nuisance df; t reference 29 df when 30 teams. LPM is an adjusted probability projection, not a bounded individual forecast.'}
    return pd.DataFrame(rows),influences,f,diagnostics

def models(co,q):
    counts=co[co.split.eq('exploration')].groupby('loss_group').agg(n=('game_pk','size'),teams=('team','nunique'))
    assert counts.n.min()>=100 and counts.teams.min()>=20
    all_rows=[];diagnostics=[];primary=[];supp=[];overlap=[]
    for sample,select in [('one_remaining',q.supported),('first20_fixed_window',q.first20)]:
        gate=q[select&q.split.eq('exploration')&q.geometry_complete&~q.catcher_mismatch].groupby('role').attempt.sum()
        if gate.reindex(['Batter','Defense'],fill_value=0).min()<100:
            assert sample=='first20_fixed_window'
            primary.append({'sample':sample,'contrast':'Batter RD minus Defense RD','status':'Not fitted: fixed-window batter attempts below predeclared 100-event model gate; raw window rates retained.'})
            continue
        influences=[];frames=[];estimates=[]
        for role,sign in [('Batter',1),('Defense',-1)]:
            f=q[select&q.split.eq('exploration')&q.role.eq(role)&q.geometry_complete&~q.catcher_mismatch].copy()
            assert f.attempt.sum()>=100
            before=len(f)
            f,table,flow=support(f)
            table['sample']=sample;table['subsequent_role']=role;supp.append(table)
            actors=f.groupby(['actor_id','early_batter']).size().unstack(fill_value=0)
            both=int(actors.reindex(columns=[0,1],fill_value=0).min(axis=1).gt(0).sum())
            overlap.append({'sample':sample,'role':role,**flow,'actors':f.actor_id.nunique(),'actors_in_both_first_loss_groups':both,
                'remaining_attempts':int(f.attempt.sum()),'remaining_cohort_games':f[['game_pk','team']].drop_duplicates().shape[0]})
            result,inf,frame,diag=fit(f,f.attempt,['team','actor_id','pitcher'],True,sample+'_'+role)
            result['sample']=sample;result['subsequent_role']=role
            all_rows.append(result);diagnostics.append(diag)
            est=result.loc[result.term.eq('early_batter'),'estimate'].iloc[0]
            influences.append(sign*inf[(0,'early_batter')]);frames.append(frame[['game_pk','team']]);estimates.append(sign*est)
        combined=pd.concat(frames,ignore_index=True)
        ir=interval(sum(estimates),np.concatenate(influences),combined)
        ir.update(sample=sample,contrast='Batter RD minus Defense RD',mde80=2.8*ir['se'])
        primary.append(ir)
    save('B_adjusted_role_associations',pd.concat(all_rows,ignore_index=True))
    save('B_role_interaction',pd.DataFrame(primary))
    save('B_support_cells',pd.concat(supp,ignore_index=True))
    save('B_support_summary',pd.DataFrame(overlap))
    write('B_model_diagnostics.json',diagnostics)
    c=pd.read_pickle(OUT/'C_team_game_counts.pkl.gz')
    c=c[c.split.eq('exploration')].copy()
    outcomes=['Batter_inv1','Defense_inv1','Batter_inv0','Defense_inv0','total_uncorrected']
    results,inf,frame,diag=fit(c,c[outcomes],['team'],False,'late_fixed_cohort_counts')
    results['outcome']=results.outcome_index.map(dict(enumerate(outcomes)))
    save('C_adjusted_count_associations',results)
    write('C_model_diagnostics.json',diag)
    # Components must sum to total under the same linear model and cohort.
    for term in ['early_batter','loss_inning_2','loss_inning_3']:
        a=results[results.term.eq(term)].set_index('outcome').estimate
        assert np.isclose(a['total_uncorrected'],a[outcomes[:4]].sum())
    print('B PRIMARY\n'+pd.DataFrame(primary).to_string(index=False),flush=True)
    print('B SUPPORT\n'+pd.DataFrame(overlap).to_string(index=False),flush=True)
    print('C MAIN\n'+results[results.term.eq('early_batter')][['outcome','estimate','ci_low','ci_high','n']].to_string(index=False),flush=True)

def main():
    co=pd.read_pickle(OUT/'early_first_loss_team_games.pkl.gz')
    q=pd.read_pickle(OUT/'cohort_opportunities.pkl.gz')
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
    allowed=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
    reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
    assert set(q.game_pk)<=allowed and not set(q.game_pk)&reserved
    assert co.loss_inning.between(1,3).all() and q.event_order.gt(q.loss_event_order).all()
    descriptive(co,q)
    models(co,q)
    write('analysis_manifest.json',{'design_sha256':__import__('hashlib').sha256(Path(__file__).with_name('design.json').read_bytes()).hexdigest(),
        'source_sha256':__import__('hashlib').sha256(Path(__file__).read_bytes()).hexdigest(),
        'protected_game_records_accessed':False,'primary_model_split':'exploration','status':'Exploratory fixed specification completed'})

if __name__=='__main__':main()
