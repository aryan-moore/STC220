"""One bounded failure-origin check. Cached exploration outcomes only; no model fitting.
Run with PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python from repository root.
"""
from pathlib import Path
import os,json,hashlib
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
os.environ['MPLCONFIGDIR']=str(OUT/'build/mplconfig')
for folder in ['results','figures','build']:(OUT/folder).mkdir(parents=True,exist_ok=True)
import numpy as np,pandas as pd
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
K=['game_pk','at_bat_number','pitch_number'];OLD=ROOT/'results/early_abs_coordination_2026_11_28'
def save(n,q):pd.DataFrame(q).to_csv(OUT/'results'/f'{n}.csv',index=False)
def dump(n,q):(OUT/'results'/f'{n}.json').write_text(json.dumps(q,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x))+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def interval(est,inf,q):
    a=np.asarray(inf);a=a[:,None] if a.ndim==1 else a;cov={}
    for label,cols in [('game',['game_pk']),('team',['team']),('actor',['actor']),('game_team',['game_pk','team'])]:
        ids=pd.MultiIndex.from_frame(q[cols]) if len(cols)>1 else q[cols[0]];codes,levels=pd.factorize(ids,sort=True);b=np.zeros((len(levels),a.shape[1]));np.add.at(b,codes,a);cov[label]=b.T@b*len(b)/(len(b)-1)
    cov['two_way']=cov['game']+cov['team']-cov['game_team'];se=np.sqrt(np.maximum.reduce([np.maximum(np.diag(c),0) for c in cov.values()]));h=t.ppf(.975,29)*se
    return [dict(estimate=float(v),se=float(s),ci_low=float(v-l),ci_high=float(v+l)) for v,s,l in zip(np.atleast_1d(est),se,h)]
def support(q,cols,min_n=5,min_g=3):
    g=q.groupby(cols+['cross'],observed=True).agg(n=('attempt','size'),games=('game_pk','nunique')).unstack('cross').fillna(0)
    good=(g['n'].min(axis=1)>=min_n)&(g['games'].min(axis=1)>=min_g)
    return pd.MultiIndex.from_frame(q[cols]).isin(g.index[good]),g,good
def contrast(q,cols=None):
    q=q.reset_index(drop=True);z=q.cross.to_numpy();y=q.attempt.to_numpy();n=len(q);vals=[];ifs=[]
    if cols:
        c,levels=pd.factorize(pd.MultiIndex.from_frame(q[cols]),sort=True);nc=np.bincount(c,minlength=len(levels));w=nc/n
        for state in [1,0]:
            m=z==state;ns=np.bincount(c[m],minlength=len(levels));assert ns.min()>0;mu=np.bincount(c[m],weights=y[m],minlength=len(levels))/ns;v=w@mu
            inf=(mu[c]-v)/n+m*(y-mu[c])*w[c]/ns[c];vals.append(v);ifs.append(inf)
    else:
        for state in [1,0]:
            m=z==state;v=y[m].mean();vals.append(v);ifs.append(m*(y-v)/m.sum())
    ci=interval([*vals,vals[0]-vals[1]],np.column_stack([*ifs,ifs[0]-ifs[1]]),q)
    out=dict(n=n,n_cross=int(z.sum()),n_same=int((1-z).sum()),requests_cross=int(y[z==1].sum()),requests_same=int(y[z==0].sum()),games=q.game_pk.nunique(),team_games=len(q[['game_pk','team']].drop_duplicates()))
    for name,r in zip(['cross','same','difference'],ci):out.update({name+'_'+k:v for k,v in r.items()})
    return out
def snapshot():
    roots=[ROOT/'abs_spatial_challenge_extension',OLD,ROOT/'FINAL PRESENTATION']
    return {str(p.relative_to(ROOT)):[p.stat().st_size,p.stat().st_mtime_ns] for root in roots for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'build' not in p.parts}
def main():
    before=snapshot();dump('preservation_before',before)
    dump('bounded_scope',dict(date='2026-12-08',prior='Direct early-first-failure comparison already performed November28; no claim that the question is new.',population='All cached audited exploration opportunities with exactly one remaining, after first failed team review in any regulation inning. No training observations in new estimates.',timing='Exclude same-half opportunities because opposite-role origin is impossible there. Compare elapsed physical pitches <=30 versus >30 since failure; do not interpret this as clock time.',primary='Nonparametric pooled empirical standardization on exact count, early/middle vs late inning, challenger margin <-1 / [-1,1] / >1 inch, elapsed-pitch band, own score <-2 / [-2,2] / >2. Keep cells only with >=5 opportunities in >=3 games in each origin group.',sensitivity='Omit score-band cells to quantify additional coverage/target change. Separate short/long elapsed bands; descriptive only.',stopping='No new regression or interaction search. Report origin associations only in empirical common cells. Assess event coverage, prior novelty and pointwise uncertainty, then stop; no expanded causal or player-level investigation.',uncertainty='Largest marginal variance among game, team, actor, game-team and two-way game/team cluster candidates; t29. Conditional on fixed support/bands and exploratory choices.'))
    split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(split.loc[split.split.eq('exploration'),'game_pk']);reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk']);assert len(yes)==1339 and len(reserved)==483
    path=ROOT/'results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz';p=pd.read_pickle(path);assert not set(p.game_pk)&reserved
    p=p[p.game_pk.isin(yes)].sort_values(K).reset_index(drop=True);p['ord']=p.groupby('game_pk').cumcount();p['physical_seq']=p.delivered.astype(int).groupby(p.game_pk).cumsum();p['half_index']=2*(p.inning-1)+p.inning_topbot.eq('Bot').astype(int)
    loss=p[p.inning.le(9)&p.is_overturned.eq(0)&p.is_in_progress.eq(0)].copy();first=loss.groupby(['game_pk','challenge_team'],sort=False).head(1)
    assert (first.bat_inventory.where(first.challenging_player_type.eq('batter'),first.def_inventory)==2).all()
    reviews=pd.read_pickle(OLD/'authorized_challenges.pkl.gz');assert not set(reviews.game_pk)&reserved
    first=first.merge(reviews[K+['challenging_player_id']],on=K,validate='one_to_one')
    meta=first[['game_pk','challenge_team','ord','physical_seq','half_index','challenging_player_type','inning','challenging_player_id']].rename(columns={'challenge_team':'team','ord':'failure_order','physical_seq':'failure_physical_seq','half_index':'failure_half','challenging_player_type':'failure_role','inning':'failure_inning','challenging_player_id':'failure_player'})
    raw=[];supports=[];cohorts=[];timing=[];keptdata=[];all_data=[];identity=[];peer_support=[]
    for role in ['Batter','Defense']:
        q=pd.read_pickle(ROOT/f'abs_spatial_challenge_extension/data/{role}.pkl.gz');assert set(q.game_pk)<=yes and not set(q.game_pk)&reserved
        q=q[q.own_inventory.eq(1)].copy();q=q.merge(meta,on=['game_pk','team'],how='left',validate='many_to_one');assert q.failure_role.notna().all()
        q=q.merge(p[K+['ord','physical_seq','half_index','bat_inventory','def_inventory']],on=K,how='left',validate='one_to_one');assert q.ord.gt(q.failure_order).all()
        assert q.own_inventory.eq(q.bat_inventory if role=='Batter' else q.def_inventory).all()
        q['same_half']=q.half_index.eq(q.failure_half);q['half_difference']=q.half_index-q.failure_half;q['cross']=(q.failure_role.ne('batter') if role=='Batter' else q.failure_role.eq('batter')).astype(int)
        # Parity of half-inning separation mechanically determines origin role.
        assert q.cross.eq(q.half_difference.mod(2)).all();assert not (q.same_half&q.cross.eq(1)).any()
        q['elapsed_pitches']=q.physical_seq-q.failure_physical_seq;assert q.elapsed_pitches.gt(0).all()
        q['elapsed_band']=np.where(q.elapsed_pitches.le(30),'1–30 pitches','31+ pitches');q['late']=q.inning.ge(7).astype(int);q['count']=q.balls.astype(str)+'-'+q.strikes.astype(str)
        q['margin_band']=pd.cut(q.M,[-np.inf,-1,1,np.inf],labels=['Unfavorable','Borderline','Favorable'],right=True);q['score_band']=np.select([q.score_own.lt(-2),q.score_own.gt(2)],[-1,1],0)
        cohorts.append(dict(role=role,n=len(q),requests=int(q.attempt.sum()),same_half_n=int(q.same_half.sum()),same_half_requests=int(q.loc[q.same_half,'attempt'].sum()),origins=q[['game_pk','team']].drop_duplicates().shape[0]))
        all_data.append(q);raw.append(dict(role=role,method='All one-remaining opportunities',**contrast(q)))
        q=q[~q.same_half].reset_index(drop=True);raw.append(dict(role=role,method='After half-inning change, raw',**contrast(q)))
        q=q.merge(reviews[K+['challenging_player_id']].rename(columns={'challenging_player_id':'current_request_player'}),on=K,how='left',validate='one_to_one')
        assert q.attempt.eq(q.current_request_player.notna().astype(int)).all()
        q['failure_player_eligible']=(q.failure_player.eq(q.batter) if role=='Batter' else q.failure_player.eq(q.catcher)|q.failure_player.eq(q.pitcher))
        q['origin_group']=np.where(q.failure_role.eq('batter'),'Batting','Defense')
        for (origin,eligible),z in q.groupby(['origin_group','failure_player_eligible'],observed=True):
            identity.append(dict(role=role,origin=origin,failure_player_still_eligible=bool(eligible),n=len(z),requests=int(z.attempt.sum()),same_player_requests=int((z.attempt.eq(1)&z.current_request_player.eq(z.failure_player)).sum()),different_player_requests=int((z.attempt.eq(1)&z.current_request_player.ne(z.failure_player)).sum()),games=z.game_pk.nunique()))
        # A strict distinct-reviewer support audit only, not a selected new model.
        distinct=q[~q.failure_player_eligible].copy();cols_peer=['count','late','margin_band','elapsed_band','score_band'];kp,_,_=support(distinct,cols_peer)
        for cross,z in distinct.groupby('cross'):
            zz=z.loc[kp[distinct.index.get_indexer(z.index)]]
            peer_support.append(dict(role=role,cross=int(cross),distinct_n=len(z),distinct_requests=int(z.attempt.sum()),common_distinct_n=len(zz),common_distinct_requests=int(zz.attempt.sum())))
        for label,cols in [('Context + geometry + elapsed',['count','late','margin_band','elapsed_band']),('Add score bands',['count','late','margin_band','elapsed_band','score_band'])]:
            keep,g,good=support(q,cols);z=q[keep].reset_index(drop=True);raw.append(dict(role=role,method=label,**contrast(z,cols)))
            favorable=q.M.gt(1);retained_favorable=z.M.gt(1)
            supports.append(dict(role=role,method=label,input_n=len(q),retained_n=len(z),opportunity_coverage=len(z)/len(q),input_requests=int(q.attempt.sum()),retained_requests=int(z.attempt.sum()),request_coverage=z.attempt.sum()/q.attempt.sum(),input_favorable_n=int(favorable.sum()),retained_favorable_n=int(retained_favorable.sum()),favorable_opportunity_coverage=retained_favorable.sum()/favorable.sum(),input_favorable_requests=int(q.loc[favorable,'attempt'].sum()),retained_favorable_requests=int(z.loc[retained_favorable,'attempt'].sum()),favorable_request_coverage=z.loc[retained_favorable,'attempt'].sum()/q.loc[favorable,'attempt'].sum(),qualified_cells=int(good.sum()),observed_cells=len(g)))
            if label=='Add score bands':
                keptdata.append(z)
                for band,zz in z.groupby('elapsed_band',observed=True):raw.append(dict(role=role,method='Score-adjusted | '+str(band),**contrast(zz,cols)))
        for (origin,band),z in q.groupby(['failure_role','elapsed_band'],observed=True):timing.append(dict(role=role,origin=origin,elapsed_band=band,n=len(z),requests=int(z.attempt.sum()),games=z.game_pk.nunique(),median_elapsed=float(z.elapsed_pitches.median())))
    save('comparisons',raw);save('support',supports);save('cohort',cohorts);save('timing',timing);save('reviewer_identity',identity);save('distinct_reviewer_support',peer_support)
    # Reproduce the prior study's support losses; no refitting its large FE model.
    prior=pd.read_pickle(OLD/'cohort_opportunities.pkl.gz');assert not set(prior.game_pk)&reserved;oldcheck=[]
    for role in ['Batter','Defense']:
        z=prior[prior.split.eq('exploration')&prior.supported&prior.role.eq(role)&prior.geometry_complete&~prior.catcher_mismatch].copy()
        z['mbin']=pd.cut(z.oriented_margin,[-np.inf,-4,-2,-1,0,1,2,4,np.inf],labels=False);cols=['inning','sector','mbin'];g=z.groupby(cols+['early_batter']).agg(n=('attempt','size'),games=('game_pk','nunique')).unstack('early_batter').fillna(0);ok=(g['n'].min(axis=1)>=10)&(g['games'].min(axis=1)>=5);keep=pd.MultiIndex.from_frame(z[cols]).isin(g.index[ok]);oldcheck.append(dict(role=role,n=len(z),retained_n=int(keep.sum()),requests=int(z.attempt.sum()),retained_requests=int(z.loc[keep,'attempt'].sum()),reconstructed_favorable=int(z.robust_wrong.sum()),retained_reconstructed_favorable=int(z.loc[keep,'robust_wrong'].sum())))
    assert [(r['retained_n'],r['retained_requests']) for r in oldcheck]==[(7662,147),(19088,117)]
    save('prior_support_reproduction',oldcheck)
    after=snapshot();assert all(after.get(k)==v for k,v in before.items())
    dump('verification',dict(passed=True,origin_assigned_to_all_one_inventory=True,inventory_held_at_one=True,prior_support_counts_reproduced=True,half_inning_parity_verified=True,first_failure_team_games=len(first),first_failure_batter=int(first.challenging_player_type.eq('batter').sum()),first_failure_defense=int(first.challenging_player_type.ne('batter').sum()),reserved_games=len(reserved),reserved_outcomes_read=False,raw_database_opened=False,new_regression_models_fitted=0,original_files_unchanged=len(before),source_hashes={str(path.relative_to(ROOT)):sha(path),str((OLD/'cohort_opportunities.pkl.gz').relative_to(ROOT)):sha(OLD/'cohort_opportunities.pkl.gz')}))
    figures(pd.DataFrame(raw),pd.DataFrame(supports));print(pd.DataFrame(raw).to_string(index=False));print(pd.DataFrame(supports).to_string(index=False));print(pd.DataFrame(identity).to_string(index=False));print(pd.DataFrame(peer_support).to_string(index=False))

def figsave(fig,name):
    for ext in ['png','svg']:fig.savefig(OUT/'figures'/f'{name}.{ext}',dpi=190,bbox_inches='tight')
    plt.close(fig)
def figures(data,supports):
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    methods=['After half-inning change, raw','Context + geometry + elapsed','Add score bands']
    labels=['Unadjusted, after half change','Common count/context/location/time cells','Also require common score band']
    fig,axes=plt.subplots(1,2,figsize=(12,5.8),sharex=True);fig.subplots_adjust(left=.28,right=.98,wspace=.15,top=.80,bottom=.27)
    for ax,role,title in zip(axes,['Batter','Defense'],['Subsequent batting challenges','Subsequent defensive challenges']):
        for j,name in enumerate(methods):
            r=data[(data.role==role)&(data.method==name)].iloc[0];x=100*r.difference_estimate;lo=100*r.difference_ci_low;hi=100*r.difference_ci_high
            ax.errorbar(x,j,xerr=[[x-lo],[hi-x]],fmt='o',capsize=4,color='#25699b' if j==2 else '#667d8b',ms=7)
        ax.set_yticks(range(3),labels if role=='Batter' else ['']*3);ax.invert_yaxis();ax.axvline(0,color='#888888',ls='--');ax.grid(axis='x',alpha=.15);ax.set_title(title,pad=14);ax.set_xlim(-1.5,1.5);ax.set_xlabel('Opposite-role minus same-role failure\nChallenge probability difference (pp)')
    fig.suptitle('A small role-origin association does not isolate teammate behavior',fontsize=15,y=.98)
    fig.text(.5,.025,'Batting: prior defensive failure minus prior batting failure. Defense: prior batting failure minus prior defensive failure.\nCommon cells: count, innings 1–6/7–9, margin band, 1–30/31+ pitches since failure; score bands added last.\nBars: pointwise 95% working clustered intervals. The failed player can still be a subsequent reviewer.\nTargets change when unsupported cells are removed. No causal or distinct-teammate effect is established.',ha='center',fontsize=9.5,color='#526977')
    figsave(fig,'01_origin_associations')
    ident=pd.read_csv(OUT/'results/reviewer_identity.csv')
    fig,ax=plt.subplots(figsize=(12,6.1));fig.subplots_adjust(left=.30,right=.97,top=.82,bottom=.30)
    rows=[('Batter','Batting','Later batting · after batting failure'),('Batter','Defense','Later batting · after defensive failure'),('Defense','Batting','Later defense · after batting failure'),('Defense','Defense','Later defense · after defensive failure')]
    for j,(role,origin,_) in enumerate(rows):
        z=ident[(ident.role==role)&ident.origin.eq(origin)];other=z.loc[~z.failure_player_still_eligible,'n'].sum();total=z.n.sum();peer=100*other/total
        ax.barh(j,peer,color='#25699b',height=.55,label='Failed player is not a current eligible reviewer' if j==0 else None);ax.barh(j,100-peer,left=peer,color='#c9d3db',height=.55,label='Failed player remains an eligible reviewer' if j==0 else None)
        ax.text(peer/2,j,f'{peer:.0f}%',ha='center',va='center',color='white',fontweight='bold')
        if 100-peer>6:ax.text(peer+(100-peer)/2,j,f'{100-peer:.0f}%',ha='center',va='center',color='#273d4c',fontweight='bold')
    ax.set_yticks(range(4),[r[2] for r in rows]);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xlabel('Share of subsequent eligible opportunities (%)');ax.grid(axis='x',alpha=.15)
    fig.suptitle('The defensive-origin reference mostly re-exposes the player who failed',fontsize=16,y=.98)
    handles,labels=ax.get_legend_handles_labels();fig.legend(handles,['Failed player is not eligible','Failed player remains eligible'],loc='lower center',bbox_to_anchor=(.56,.16),ncol=2,frameon=False,fontsize=10)
    fig.text(.5,.025,'All opportunities have one remaining challenge and occur after a half-inning change.\nA batting reviewer is the batter; on defense the eligible reviewer pair is pitcher and catcher.\nExcluding the failed player from that pair leaves 1,184 opportunities / 25 requests after defensive failures, versus 16,153 / 360 after batting failures.\nCommon context/location/time/score cells reduce these distinct-reviewer groups to only 11 versus 77 requests. No teammate model was fitted.',ha='center',fontsize=9.5,color='#526977')
    figsave(fig,'02_teammate_support')

if __name__=='__main__':main()
