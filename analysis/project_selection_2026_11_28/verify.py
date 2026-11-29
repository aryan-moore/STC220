"""Independent arithmetic and protection checks; reads only new saved samples."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'results/project_selection_2026_11_28'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

checks=[]
split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
protected=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
assert len(protected)==483
for year in [2023,2024,2025]:
    p=pd.read_pickle(OUT/f'cache_{year}.pkl.gz')
    assert p.year.eq(year).all()
    assert not set(p.game_pk)&protected
    assert not p.duplicated(['game_pk','at_bat_number','pitch_number']).any()
checks.append('All new cached data are pre-2026, unique by game/at-bat/pitch, and disjoint from all 483 reserved IDs.')

r1=json.loads((OUT/'idea1_results.json').read_text())
f=pd.read_csv(OUT/'idea1_evaluation_starts.csv')
gain=((f.later_rate-f.baseline_prediction)**2-(f.later_rate-f.early_prediction)**2).mean()
assert np.isclose(gain,r1['estimate'],atol=1e-12)
assert len(f)==r1['test_starts']
assert (f.early_n==12).all() and (f.rest_swings>=10).all()
assert np.allclose(f.later_rate,f.rest_whiffs/f.rest_swings)
checks.append('Idea 1 held-out MSE, pitch-window sizes and non-bunt swing denominators reproduce from saved starts.')

r2=json.loads((OUT/'idea2_results.json').read_text())
t=pd.read_csv(OUT/'idea2_paired_training.csv')
e=pd.read_csv(OUT/'idea2_paired_evaluation.csv')
pred=pd.read_csv(OUT/'idea2_evaluation_predictions.csv')
for a in [t,e]:
    assert (a[['n_empty','n_first']]>=5).all().all()
    assert not a.duplicated(['pitcher','game_pk','pitch_type']).any()
    assert not set(a.game_pk)&protected
    assert np.allclose(a.scatter,a.scatter_first-a.scatter_empty)
    assert (a[['scatter_empty','scatter_first']]>=0).all().all()
h=t[t.pitch_type.eq('FF')].groupby('pitcher').speed.agg(['mean','size'])
common=t[t.pitch_type.eq('FF')].speed.mean()
allowed=h.index[h['size']>=5]
assert set(pred.pitcher)<=set(allowed)
assert np.isclose(common,r2['train_common_ff_effect_mph'])
expected=pred.pitcher.map(common+h['size']/(h['size']+10)*(h['mean']-common))
assert np.allclose(expected,pred.prediction)
gain2=(pred.speed-common)**2-(pred.speed-pred.prediction)**2
assert np.allclose(pred.gain,gain2)
assert np.isclose(gain2.mean(),r2['estimate'])
assert np.isclose(1-r2['individual_rmse_mph']**2/r2['baseline_rmse_mph']**2,r2['relative_mse_gain_pct']/100)
assert len(pred)==r2['pairs'] and pred.pitcher.nunique()==r2['pitchers']
checks.append('Idea 2 paired membership, state-specific variance, 2024-only shrinkage forecasts and 2025 error improvement reproduce independently.')

# Independently recompute several paired values from pitch-level cache, including
# context adjustment and state-specific release centering, rather than the pair table.
p=pd.read_pickle(OUT/'cache_2025.pkl.gz').sort_values(['game_pk','at_bat_number','pitch_number'])
p['appearance_pitch']=p.groupby(['game_pk','pitcher']).cumcount()+1
b=pd.read_csv(OUT/'idea2_training_coefficients.csv').set_index('feature')
contexts=[f'count_{j//3}_{j%3}' for j in range(1,12)]+['batter_L','outs1','outs2','inning','pitch_index_100','pitch_index_100_sq','score']
for row in e.iloc[[0,len(e)//2,-1]].itertuples():
    z=p[p.pitcher.eq(row.pitcher)&p.game_pk.eq(row.game_pk)&p.pitch_type.eq(row.pitch_type)&p.on_2b.isna()&p.on_3b.isna()&p.inning.between(1,9)].copy()
    z=z.dropna(subset=['release_speed','pfx_x','pfx_z','release_pos_x','release_pos_z','balls','strikes','outs_when_up','inning','stand','p_throws','bat_score','fld_score'])
    z=z[z.release_speed.between(60,105)&z.pfx_x.abs().le(3)&z.pfx_z.abs().le(3)&z.release_pos_x.abs().le(6)&z.release_pos_z.between(.5,8.5)]
    count=z.balls*3+z.strikes
    C=np.column_stack([*[count==j for j in range(1,12)],z.stand.eq('L'),z.outs_when_up.eq(1),z.outs_when_up.eq(2),z.inning,z.appearance_pitch/100,(z.appearance_pitch/100)**2,(z.bat_score-z.fld_score).clip(-10,10)]).astype(float)
    speed=z.release_speed-C@b.loc[contexts,'release_speed'].to_numpy()
    first=z.on_1b.notna().to_numpy()
    assert first.sum()==row.n_first and (~first).sum()==row.n_empty
    assert np.isclose(speed[first].mean()-speed[~first].mean(),row.speed)
    rx=12*z.release_pos_x-C@b.loc[contexts,'rx'].to_numpy()
    rz=12*z.release_pos_z-C@b.loc[contexts,'rz'].to_numpy()
    variance=rx[first].var(ddof=1)+rz[first].var(ddof=1)-rx[~first].var(ddof=1)-rz[~first].var(ddof=1)
    assert np.isclose(variance,row.scatter)
checks.append('Three evaluation pairs independently recomputed from cached pitches: counts, adjusted speed and unbiased release variance match.')

original=json.loads((OUT/'preservation_before.json').read_text())
for name,info in original.items():
    p=ROOT/name
    st=p.stat()
    assert st.st_size==info['size'] and st.st_mtime_ns==info['mtime_ns'],name
    if 'sha256' in info:assert digest(p)==info['sha256'],name
checks.append(f'All {len(original)} earlier file fingerprints still match; large files including source SQLite verified by size/mtime, small files also by SHA-256.')

(OUT/'independent_verification.json').write_text(json.dumps({'passed':True,'checks':checks},indent=2)+'\n')
print('\n'.join(checks))
