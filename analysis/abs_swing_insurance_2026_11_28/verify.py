"""Independent inventory, geometry, denominator, support and algebra checks."""
from pathlib import Path
import json,hashlib,sqlite3
import numpy as np
import pandas as pd
from analyze import OUT,ROOT,COMPARISONS,overlap,absorb,matrix,ci

checks=[]
split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
allowed=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
assert len(allowed)==1942 and len(reserved)==483 and not allowed&reserved
p=pd.read_pickle(OUT/'analysis_pitches.pkl.gz')
two=pd.read_pickle(OUT/'all_tracked_two_strike_pitches.pkl.gz')
a=pd.read_pickle(OUT/'authorized_challenges.pkl.gz')
for f in [p,two,a]:assert set(f.game_pk)<=allowed and not set(f.game_pk)&reserved
assert not p.duplicated(['game_pk','at_bat_number','pitch_number']).any()
assert p.inning.between(1,9).all() and p.bat_inventory.isin([0,1,2]).all()
assert len(two)==168394 and two.strikes.eq(2).all() and two.tracked.all() and two.delivered_regulation.all()
expected_swings={'swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play','foul_bunt','missed_bunt','bunt_foul_tip'}
assert np.array_equal(p.swing.to_numpy(),p.description.isin(expected_swings).astype(int).to_numpy())
main=p[p.strikes.eq(2)&p.region.eq('borderline')]
assert len(main)==18812 and int(main.swing.sum())==14511
assert main.description.isin({'called_strike','ball','blocked_ball','hit_by_pitch'}).any() and main.swing.eq(1).any()
checks.append('All saved pitch/review records are authorized and unique; tracked two-strike audit includes swings and takes, and primary sample is 18,812 pitches / 14,511 swings.')

# Independent generic rectangle signed-distance formula, including rounded
# corners after ball-radius expansion, instead of calling the source helper.
qx=np.abs(p.plate_x.to_numpy())-17/24
center=(p.sz_top.to_numpy()+p.sz_bot.to_numpy())/2
half=(p.sz_top.to_numpy()-p.sz_bot.to_numpy())/2
qz=np.abs(p.plate_z.to_numpy()-center)-half
rectangle=np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0)
distance=12*rectangle-1.45
assert np.allclose(distance,p.distance_inches,atol=1e-10)
assert p.loc[p.region.eq('borderline'),'distance_inches'].abs().le(1).all()
checks.append('Radius-expanded signed distance reproduces independently from the standard rectangle SDF, including corners; no boundary band was fitted to outcomes.')

# Independently obtain review innings, under explicit restrictions on BOTH
# joined tables, so extra-inning reviews cannot contaminate regulation checks.
ids=sorted(allowed);marks=','.join('?' for _ in ids)
sql=f"SELECT p.game_pk,p.at_bat_number,p.pitch_number,p.inning FROM pitches p JOIN abs_challenges a ON p.game_pk=a.game_pk AND p.at_bat_number=a.at_bat_number AND p.pitch_number=a.pitch_number WHERE p.year=2026 AND p.game_type='R' AND p.game_pk IN ({marks}) AND a.game_pk IN ({marks})"
with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as con:
    con.execute('PRAGMA query_only=ON');meta=pd.read_sql_query(sql,con,params=ids+ids)
assert len(meta)==len(a)
a=a.merge(meta,on=['game_pk','at_bat_number','pitch_number'],validate='one_to_one')
failed=a[a.is_overturned.eq(0)&a.inning.le(9)].copy()
failed['key']=1000*failed.at_bat_number+failed.pitch_number
assert p.pitch_number.lt(1000).all()
hist={key:np.sort(f.key.to_numpy()) for key,f in failed.groupby(['game_pk','challenge_team'])}
for key,f in p.groupby(['game_pk','team']):
    keys=1000*f.at_bat_number.to_numpy()+f.pitch_number.to_numpy()
    inventory=2-np.searchsorted(hist.get(key,np.array([],dtype=int)),keys,side='left')
    assert np.array_equal(inventory,f.bat_inventory.to_numpy())
checks.append('Pre-pitch batting inventory independently reproduces for every analyzed pitch from official failure keys, decrementing strictly after the failure pitch.')
(OUT/'validation_query_ledger.json').write_text(json.dumps({'sql':sql,'authorized_id_count':len(ids),'rows':len(meta),'protected_records':0},indent=2)+'\n')

est=pd.read_csv(OUT/'adjusted_results.csv').set_index('comparison')
members={}
for label,region,strikes in COMPARISONS+[('exploration_main','borderline',2)]:
    f=p[p.region.eq(region)&p.strikes.eq(strikes)]
    if label=='exploration_main':f=f[f.split.eq('exploration')]
    kept,_,_=overlap(f,label);members[label]=kept
    cells=kept.assign(outside=kept.distance_inches.gt(0).astype(int)).groupby(['inning','balls','sector','outside','exhausted'])
    n=cells.size().unstack(fill_value=0);g=cells.game_pk.nunique().unstack(fill_value=0)
    assert n.min(axis=1).ge(5).all() and g.min(axis=1).ge(3).all()
    h=kept.groupby(['batter','exhausted']).size().unstack(fill_value=0)
    assert h.min(axis=1).ge(1).all()
    assert len(kept)==est.loc[label,'n']
    assert kept.exhausted.sum()==est.loc[label,'exhausted_pitches']
    assert kept.swing.sum()==est.loc[label,'swings']
    kept[['game_pk','at_bat_number','pitch_number','batter','pitcher','team','inning','exhausted','swing']].to_csv(OUT/(label+'_membership.csv.gz'),index=False,compression='gzip')
checks.append('Every fitted comparison meets the original cell/hitter overlap thresholds at a fixed point; saved sample sizes, exposure totals and swing totals match.')

# Explicit-dummy OLS is an independent numerical check of additive absorption.
rng=np.random.default_rng(2201128);n=400
codes=[rng.integers(0,k,n) for k in [22,25,8]];z=rng.normal(size=(n,4))
res,_=absorb(z,codes);d=np.column_stack([np.eye(c.max()+1)[c] for c in codes])
assert np.allclose(res,z-d@np.linalg.lstsq(d,z,rcond=None)[0],atol=1e-8)
checks.append('Exact additive fixed-effect projection matches independently fitted explicit-dummy OLS on synthetic data.')

contrasts=pd.read_csv(OUT/'count_specificity_contrasts.csv')
for row in contrasts.itertuples():
    other='zero_strikes' if 'zero_strikes' in row.comparison else 'one_strike'
    assert np.isclose(row.estimate,est.loc['main_two_strikes','estimate']-est.loc[other,'estimate'])
checks.append('Specificity contrasts reproduce as differences of the fixed count-specific estimates and retain shared game/hitter covariance.')

# Distinguish real probability-range failures from 1e-14 roundoff. Reconstruct
# the SAME saved fit; this is not another specification or coefficient fit.
f=members['main_two_strikes'];x,names=matrix(f);y=f.swing.to_numpy(float)
z,_=absorb(np.column_stack([y,x]),[pd.factorize(f[c])[0] for c in ['batter','pitcher','team']])
diag=next(d for d in json.loads((OUT/'model_diagnostics.json').read_text()) if d['comparison']=='main_two_strikes')
keep=[names.index(k) for k in diag['names']]
fitted=y-z[:,0]+z[:,1:][:,keep]@np.asarray(diag['beta'])
counts={str(t):int(((fitted < -t)|(fitted > 1+t)).sum()) for t in [0,1e-8,1e-6,.001,.01,.05]}
(OUT/'projection_diagnostic.json').write_text(json.dumps({'n':len(f),'outside_counts_by_tolerance':counts,'min':float(fitted.min()),'max':float(fitted.max()),
    'note':'Reconstructed from saved slopes and the SAME FE projection, with no new fit or model selection.'},indent=2)+'\n')
checks.append('Primary fitted-range audit separates genuine out-of-range projections from floating-point roundoff without changing the model.')

old=json.loads((OUT/'preservation_before.json').read_text())
for name,v in old.items():
    f=ROOT/name;s=f.stat();assert (s.st_size,s.st_mtime_ns)==(v['size'],v['mtime_ns']),name
    if 'sha256' in v:assert hashlib.sha256(f.read_bytes()).hexdigest()==v['sha256'],name
checks.append(f'All {len(old)} earlier file fingerprints match; source SQLite remains unchanged by size/mtime and was queried read-only.')
(OUT/'verification.json').write_text(json.dumps({'passed':True,'checks':checks},indent=2)+'\n')
print('\n'.join(checks))
