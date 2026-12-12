"""Independent arithmetic, alternative geometry, SVD/FWL and preservation checks."""
import json,re
import numpy as np
import pandas as pd
from scipy.linalg import lstsq
from scipy.optimize import minimize
from scipy.special import expit
from common import *
from methods import Design

def close(a,b):np.testing.assert_allclose(a,b,rtol=2e-6,atol=2e-8,equal_nan=True)
def read(n):return pd.read_csv(OUT/(n+'.csv'))
def main():
    checks=[];nold=protect();f=pd.read_pickle(OUT/'called_sample.pkl.gz');split,permit=allowed(f)
    manifest=json.loads((OUT/'data_manifest.json').read_text());assert sha(OUT/'called_sample.pkl.gz')==manifest['called_sample_sha256']
    assert not f.duplicated(KEY).any() and f.inning.between(1,9).all() and f.description.isin(CALLED).all()
    for entry in json.loads((OUT/'query_ledger.json').read_text()):
        assert entry['permitted_ids']==permit and entry['sql'].count('?')==1942 and 'game_pk IN (' in entry['sql']
    checks.append(f'All {nold} previous artifacts and database metadata unchanged; every query binds only the 1,942 permitted IDs. Sample hash, unique keys, regulation and ordinary-call inclusion verified.')
    p=pd.read_pickle(ROOT/'results/pitcher_location_abs/permitted_pitch_events.pkl.gz');allowed(p)
    # Independent strictly-earlier-loss reconstruction, shared across offense/defense.
    for game,s in p[p.inning.le(9)].groupby('game_pk',sort=False):
        for team,t in s.groupby('batting_team'):
            losses=s.loc[s.challenge_team.eq(team)&s.is_overturned.eq(0),'order'].sort_values().to_numpy()
            expected=2-np.searchsorted(losses,t.order.to_numpy(),side='left');close(expected,t.bat_inventory)
    initial=p.original_call.where(p.is_overturned.notna(),p.description.map({'ball':'B','blocked_ball':'B','called_strike':'S'}))
    j=f.merge(p[KEY+['order','bat_inventory']],on=KEY,suffixes=('','_prior'),validate='one_to_one');close(j.bat_inventory,j.bat_inventory_prior)
    expected=p[KEY].assign(initial=initial);j=f.merge(expected,on=KEY,validate='one_to_one');assert j.human_call.eq(j.initial).all()
    checks.append('All regulation batting inventories independently replayed from earlier failed reviews, including defensive losses. Every sampled initial human call matches original-call reconstruction, without final-call substitution.')
    # Signed rounded rectangle via a second formula, all in inches.
    x=f.plate_x.to_numpy()*12;z=f.plate_z.to_numpy()*12;lo=f.sz_bot.to_numpy()*12;hi=f.sz_top.to_numpy()*12
    dx=np.abs(x)-8.5;dz=np.abs(z-(lo+hi)/2)-(hi-lo)/2
    base=np.hypot(np.maximum(dx,0),np.maximum(dz,0))+np.minimum(np.maximum(dx,dz),0)
    d=base-1.45;close(d,f.distance);close(np.abs(d)>.5,f.certain)
    close((d>.5)&f.human_call.eq('S'),f.adverse)
    close(((d>.5)&f.human_call.eq('S'))|((d<-.5)&f.human_call.eq('B')),f.error)
    med=f[f.split.eq('training')].groupby('batter').zone_inches.median();cut=med.quantile([1/3,2/3]).to_numpy()
    stored=json.loads((OUT/'training_group_cutoffs.json').read_text());close(cut,[stored['lower_inches'],stored['upper_inches']])
    expected_group=np.where(f.zone_inches<=cut[0],'Small',np.where(f.zone_inches<=cut[1],'Middle','Large'));assert np.all(expected_group==f.height_group)
    checks.append('Every signed distance matches independent rounded-rectangle geometry; uncertainty band, adverse/any-error labels and equal-batter training tertiles reproduce.')
    q=f[f.split.eq('exploration')&f.certain].copy().reset_index(drop=True);a=q[q.adverse.eq(1)].copy()
    rates=read('group_rates');dec=read('error_decomposition').set_index('height_group')
    for g,s in q.groupby('height_group'):
        err=s[s.adverse.eq(1)];correct=int(err.corrected.sum());avail=err[err.bat_inventory.gt(0)]
        definitions={'adverse_per_called':(len(err),len(s)),'adverse_per_strike':(len(err),s.human_call.eq('S').sum()),'any_error_per_called':(s.error.sum(),len(s)),'realized_correction':(correct,len(err)),'inventory_correction':(avail.corrected.sum(),len(avail)),'inventory_attempt':(avail.attempt.sum(),len(avail)),'no_inventory':(err.bat_inventory.eq(0).sum(),len(err)),'weighted_correction':((err.run_stake*err.corrected).sum(),err.run_stake.sum()),'signed_weighted_correction':((err.run_stake_signed*err.corrected).sum(),err.run_stake_signed.sum())}
        for name,(n,den) in definitions.items():
            r=rates[rates.group.eq(g)&rates.metric.eq(name)].iloc[0];close(r.numerator,n);close(r.denominator,den);close(r.estimate,n/den)
        assert dec.loc[g].sum()==len(err) and dec.loc[g,'Corrected by ABS']==correct
    assert len(q)==192370 and len(a)==4818 and a.corrected.sum()==986 and a.available.sum()==4461
    assert a.corrected.le(a.attempt).all() and a.corrected.le(a.available).all()
    checks.append('Every reported group numerator/denominator and run-stake fraction independently reproduces; all error-decomposition categories sum correctly. 192,370 classifiable calls, 4,818 adverse errors, 4,461 inventory-supported errors, 986 corrections.')
    # Independent raw contrast variance: include covariance between groups in same game.
    r=read('raw_contrasts').query("metric=='realized_correction'").iloc[0]
    score=np.zeros(len(a));means={}
    for g,sign in [('Large',1),('Small',-1)]:
        mask=a.height_group.eq(g).to_numpy();means[g]=a.loc[mask,'corrected'].mean()
        score[mask]=sign*(a.loc[mask,'corrected'].to_numpy()-means[g])/mask.sum()
    def variance(frame,score):
        values=[]
        for keys in [['game_pk'],['batter'],['game_pk','batter']]:
            sums=frame[keys].assign(score=score).groupby(keys).score.sum();values.append(float(sums@sums)*len(sums)/(len(sums)-1))
        return max(values[0]+values[1]-values[2],values[0],values[1])
    full_score=np.zeros(len(q));full_score[a.index]=score
    close(means['Large']-means['Small'],r.estimate);close(np.sqrt(variance(q,full_score)),r.se)
    design=Design(f[f.split.eq('training')]);x,names=design.matrix(a,'group',False);y=a.corrected.to_numpy(float)
    b,_,rank,_=lstsq(x,y,cond=1e-10,lapack_driver='gelsd')
    saved=read('adjusted_models').query("stage=='Realized correction' and model=='Context' and term=='Large minus Small'").iloc[0]
    close(b[2],saved.estimate);assert rank==saved['rank']
    nuisance=np.delete(x,2,axis=1);nuis=lstsq(nuisance,x[:,2],cond=1e-10,lapack_driver='gelsd')[0]
    residual_target=x[:,2]-nuisance@nuis;influence=residual_target/(residual_target@residual_target)*(y-x@b)
    close(np.sqrt(variance(a,influence)*(len(a)-1)/(len(a)-rank)),saved.se)
    checks.append('Raw Large-minus-Small interval independently reproduces from grouped scores. Actual adjusted correction coefficient matches full-design SVD, and its SE matches independent FWL residualization plus clustered-score variance.')
    # Logistic independently optimized using a different algorithm.
    penalty=np.ones(x.shape[1]);penalty[0]=0
    def objective(beta):
        eta=x@beta;return np.logaddexp(0,eta).sum()-y@eta+.5*np.sum(penalty*beta*beta)
    def grad(beta):return x.T@(expit(x@beta)-y)+penalty*beta
    opt=minimize(objective,np.zeros(x.shape[1]),jac=grad,method='L-BFGS-B',options={'maxiter':2000,'ftol':1e-13,'gtol':1e-7,'maxcor':30})
    assert opt.success,opt.message
    x0=x.copy();x1=x.copy();x0[:,1:3]=0;x1[:,1:3]=0;x1[:,2]=1
    difference=np.mean(expit(x1@opt.x)-expit(x0@opt.x))
    logit=read('logistic_standardized_diagnostics').query("stage=='Realized correction'").iloc[0]
    np.testing.assert_allclose(difference,logit.estimate,atol=2e-6,rtol=2e-5)
    checks.append('Weak-ridge logistic correction contrast reproduces under independent L-BFGS optimization rather than the analysis Newton iteration.')
    cells=read('common_support_cells');keys=['boundary','dbin','two_strike','available'];a=a.copy()
    a['dbin']=pd.cut(a.distance,[.5,1,2,3,6,np.inf]).astype(str);a['two_strike']=a.strikes.eq(2).astype(int)
    keep=cells[cells.retained];a=a[pd.MultiIndex.from_frame(a[keys]).isin(pd.MultiIndex.from_frame(keep[keys]))]
    ns=a.groupby(keys+['height_group']).size().unstack();assert ns.min().min()>=10
    weights=a.groupby(keys).size()/len(a);means=a.groupby(keys+['height_group']).corrected.mean().unstack()
    expected=weights@means;sr=read('common_support_rates').set_index('group')
    for g in expected.index:close(expected[g],sr.loc[g,'estimate'])
    assert len(a)==4188 and len(weights)==22
    close(expected['Large']-expected['Small'],read('common_support_contrast').estimate.iloc[0])
    checks.append('Shared-cell support thresholds, 22 cells, 4,188 retained errors and all standardized rates/contrast independently reproduce.')
    e=f[f.split.eq('exploration')].copy();e_base=base[f.split.eq('exploration')]
    for r in read('geometry_sensitivity_contrasts').query("metric=='realized_correction'").itertuples():
        distance=e_base-r.radius;mask=(distance>r.buffer)&e.human_call.eq('S').to_numpy()
        v=e[mask];difference=v[v.height_group.eq('Large')].corrected.mean()-v[v.height_group.eq('Small')].corrected.mean();close(difference,r.estimate)
    checks.append('All 12 buffer/radius raw correction contrasts reproduce using the independent geometry formula; no sensitivity variant omitted.')
    package=json.loads((OUT/'package_manifest.json').read_text())
    for name,digest in package['code_hashes'].items():assert sha(ROOT/name)==digest,name
    for name,digest in package['reports'].items():assert sha(OUT/name)==digest,name
    for name,digest in package['figures'].items():assert sha(OUT/'figures'/name)==digest,name
    for path in OUT.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',path.read_text()):
            if not link.startswith('http') and link!='verification_report.md':assert (OUT/link).exists(),link
    png=list((OUT/'figures').glob('*.png'));assert len(png)==5
    for path in png:assert path.with_suffix('.svg').exists() and path.with_suffix('.txt').exists()
    protect();checks.append('Code/report/figure hashes, local report links and all five PNG/SVG/caption sets verified. No final confirmatory protocol or reserved evaluation generated.')
    jsave('verification_results',dict(status='passed',checks=checks,earlier_artifacts_unchanged=True,reserved_records_accessed=False))
    (OUT/'verification_report.md').write_text('# Independent verification\n\nAll checks passed.\n\n'+'\n'.join('- '+c for c in checks)+'\n\nFive synthetic tests separately cover reserved/unknown-ID rejection, batter-relative sides and rounded corners, unresolved boundary treatment, multiway cluster intersections and the two correction denominators. Figure layout was visually inspected. These checks verify computation and preservation; they do not establish universal originality, legal eligibility on every pitch, ground truth for unchallenged pitches, or causal identification.\n')
    print('PASS:',len(checks),'audit groups;',nold,'previous artifacts preserved.',flush=True)
if __name__=='__main__':main()
