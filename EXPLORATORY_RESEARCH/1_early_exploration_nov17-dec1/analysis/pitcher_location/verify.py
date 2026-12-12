"""Independent saved-data audit. Does not open SQLite or full-season audits."""
import json,re
import numpy as np
import pandas as pd
from scipy.linalg import lstsq
from prepare import ROOT,OUT,KEY,protect,whitelist,sha,jsave
from methods import Design,OUTCOMES
def close(a,b):np.testing.assert_allclose(a,b,rtol=2e-7,atol=2e-9,equal_nan=True)
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def main():
    checks=[];old=protect();p=pd.read_pickle(OUT/'permitted_pitch_events.pkl.gz');f=pd.read_pickle(OUT/'location_sample.pkl.gz');split,allowed=whitelist(p);whitelist(f)
    m=json.loads((OUT/'data_manifest.json').read_text());assert sha(OUT/'permitted_pitch_events.pkl.gz')==m['events_sha256'] and sha(OUT/'location_sample.pkl.gz')==m['location_sha256']
    assert not p.duplicated(KEY).any() and len(p[p.eligible])==len(f)
    ledger=json.loads((OUT/'query_ledger.json').read_text())
    for q in ledger:assert set(q['ids'])==allowed and q['sql'].count('?')==1942 and 'game_pk IN (' in q['sql']
    checks.append(f'{old} prior artifacts unchanged; sample hashes, keys, eligibility, split and every query whitelist verified. No SQLite or full-season record artifact opened by this verifier.')
    # Independent inventory from strictly earlier failed challenge positions.
    for game,s in p[p.inning.le(9)].groupby('game_pk',sort=False):
        for team,t in s.groupby('batting_team'):
            losses=s.loc[s.challenge_team.eq(team)&s.is_overturned.eq(0),'order'].sort_values().to_numpy()
            expected=2-np.searchsorted(losses,t.order.to_numpy(),side='left');close(expected,t.bat_inventory)
    checks.append('All regulation batting inventories reproduce from strictly earlier failed reviews, including shared offensive/defensive losses and pre-loss anchor state.')
    # Independent rectangle signed-distance formula and cache agreement.
    x=f.plate_x.to_numpy()*12;z=f.plate_z.to_numpy()*12;lo=f.sz_bot.to_numpy()*12;hi=f.sz_top.to_numpy()*12
    qx=abs(x)-8.5;qz=abs(z-(hi+lo)/2)-(hi-lo)/2
    d=np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0)-1.45
    close(d,f.distance);close((d>0)&(d<=2),f.outside2)
    close(f.horizontal_outside2+f.vertical_outside2+f.corner_outside2,f.outside2)
    oldsample=pd.read_pickle(ROOT/'results/late_game_abs_research/validated_opportunities.pkl.gz');whitelist(oldsample)
    j=f.merge(oldsample,on=KEY,suffixes=('_new','_old'),validate='one_to_one');assert len(j)==len(oldsample[~oldsample.geometry_missing])
    close(j.distance,j.distance_inches);close(j.bat_inventory_new,j.bat_inventory_old);close(j.def_inventory_new,j.def_inventory_old)
    checks.append('Every distance matches an independent signed-rectangle calculation; spatial shares add up; all tracked prior validated keys, inventories and geometry agree.')
    q=f[f.split.eq('exploration')].copy();tr=f[f.split.eq('training')]
    for r in read('descriptive_metrics').itertuples():
        a=q[q.bat_inventory.eq(r.bat_inventory)];assert len(a)==r.n and a.game_pk.nunique()==r.games
        close(a[OUTCOMES].mean().to_numpy(),np.array([getattr(r,n) for n in OUTCOMES]))
    for r in read('identity_overlap').itertuples():
        high=int(r.comparison[-1]);a=q.groupby([r.identifier,'bat_inventory']).size().unstack(fill_value=0).reindex(columns=[0.,1.,2.],fill_value=0)
        assert (a[0].gt(0)&a[high].gt(0)).sum()==r.both_states and (a[0].ge(5)&a[high].ge(5)).sum()==r.at_least5_each
    hist=read('distance_distributions_by_type_count')
    assert hist.pitches.sum()==len(q)
    close(hist.groupby(['bat_inventory','pitch_type','count']).share_within_state_type_count.sum(),1)
    expected=q.groupby(['bat_inventory','pitch_type','count']).size().sort_index()
    close(hist.groupby(['bat_inventory','pitch_type','count']).pitches.sum().sort_index(),expected)
    flow=read('strict_support_iterations');assert flow.iloc[-1].pitches==0
    checks.append('All raw location means, game/pitcher/pitcher-game overlap and declared joint-support failure reconcile.')
    # Independent full SVD least squares and FWL influence on the actual primary outcome.
    x,names=Design(tr).transform(q);groups=q.pitcher_game.to_numpy()
    for col in range(x.shape[1]):x[:,col]-=pd.Series(x[:,col]).groupby(groups).transform('mean').to_numpy()
    y=q.outside2.to_numpy()-q.groupby('pitcher_game').outside2.transform('mean').to_numpy()
    b,_,rank,_=lstsq(x,y,cond=1e-10,lapack_driver='gelsd')
    saved=read('adjusted_effects').query("model=='Pitcher-game FE + context' and outcome=='outside2' and term=='zero_vs_one'").iloc[0]
    close(b[0],saved.estimate);assert rank==saved['rank']
    rest=x[:,1:];c=lstsq(rest,x[:,0],cond=1e-10,lapack_driver='gelsd')[0];r=x[:,0]-rest@c
    score=r/(r@r)*(y-x@b);data=q[['game_pk','pitcher']].copy();data['score']=score
    variance=[];factor=(len(q)-1)/(len(q)-q.pitcher_game.nunique()-rank)
    for ids in [['game_pk'],['pitcher'],['game_pk','pitcher']]:
        sums=data.groupby(ids).score.sum();variance.append((sums@sums)*len(sums)/(len(sums)-1)*factor)
    close(np.sqrt(variance[0]+variance[1]-variance[2]),saved.se)
    checks.append('Actual pitcher-game outside2 coefficient matches independent full-design SVD; two-way SE matches an independently residualized treatment/grouped-score calculation.')
    # Rebuild all retained window means directly from delivered sequences.
    for k in [5,10]:
        e=read(f'event_windows_{k}')
        gamegroups={game:s[s.inning.le(9)&s.delivered].sort_values('order').reset_index(drop=True) for game,s in p[p.split.eq('exploration')].groupby('game_pk')}
        fi=f.set_index(KEY)
        for a in e.itertuples():
            s=gamegroups[a.game_pk];mask=s.at_bat_number.eq(a.at_bat_number)&s.pitch_number.eq(a.pitch_number);i=np.flatnonzero(mask)[0]
            w=s.iloc[i-k:i+k+1];assert len(w)==2*k+1 and w.pitcher.nunique()==1 and w.half.nunique()==1 and w.eligible.all() and w.is_overturned.notna().sum()==1
            pre=s.iloc[i-k:i];post=s.iloc[i+1:i+k+1]
            for label,z0 in [('pre',pre),('post',post)]:
                actual=fi.loc[pd.MultiIndex.from_frame(z0[KEY])]
                for out in OUTCOMES:close(actual[out].mean(),getattr(a,label+'_'+out))
        for control in ['first_loss','success_one']:
            pair=read(f'event_matches_{k}_{control}');ee=e.set_index('event_id')
            assert pair.treated.is_unique and pair.treated_game.ne(pair.control_game).all() and pair.inning_gap.le(1).all()
            tt=ee.loc[pair.treated];cc=ee.loc[pair.control]
            assert tt.event_type.eq('exhaustion').all() and cc.event_type.eq(control).all()
            for field in ['phase','score_bin','starter']:close(tt[field].to_numpy(),cc[field].to_numpy())
            close(tt.strikes.eq(2).to_numpy(),cc.strikes.eq(2).to_numpy());close(tt.balls.ge(2).to_numpy(),cc.balls.ge(2).to_numpy())
            effects=read('event_effects');effects=effects[effects.k.eq(k)&effects.control.eq(control)&effects.contrast.eq('post_minus_pre')]
            for r in effects.itertuples():
                td=(tt['post_'+r.outcome]-tt['pre_'+r.outcome]).to_numpy();cd=(cc['post_'+r.outcome]-cc['pre_'+r.outcome]).to_numpy();close(np.mean(td-cd),r.estimate)
                close(r.estimate-r.critical*r.se,r.ci_low);close(r.estimate+r.critical*r.se,r.ci_high)
    checks.append('Every retained ±5/±10 event window has unchanged pitcher/half, no extra review or anchor leakage; all window means, match rules and event contrast arithmetic reproduce.')
    package=json.loads((OUT/'package_manifest.json').read_text())
    for n,v in package['code_hashes'].items():assert sha(ROOT/n)==v,n
    for n,v in package['reports'].items():assert sha(OUT/n)==v,n
    for p0 in OUT.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',p0.read_text()):
            if not link.startswith('http') and link!='verification_report.md':assert (OUT/link).exists(),link
    assert len(list((OUT/'figures').glob('*.png')))==4
    for p0 in (OUT/'figures').glob('*.png'):assert p0.with_suffix('.svg').exists() and p0.with_suffix('.txt').exists()
    checks.append('Four PNG/SVG/caption figure sets, local links and all code/report hashes verified. No final proposal or reserved evaluation generated.')
    jsave('verification_results',dict(status='passed',checks=checks,reserved_records_accessed=False,earlier_artifacts_unchanged=True))
    md='# Independent verification\n\nAll checks passed.\n\n'+'\n'.join('- '+s for s in checks)+'\n\nSix synthetic tests cover protected-ID rejection, rounded geometry, explicit-versus-absorbed fixed effects, two-way cluster intersections, control reuse and event anchor/substitution handling. Computation checks do not establish causality, intended targeting, complete legal eligibility or universal novelty.\n'
    (OUT/'verification_report.md').write_text(md);print('PASS:',len(checks),'audit groups;',old,'earlier artifacts preserved.',flush=True)
if __name__=='__main__':main()
