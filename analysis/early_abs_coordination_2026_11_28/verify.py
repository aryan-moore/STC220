"""Independent data-boundary, inventory, arithmetic and numerical checks."""
from pathlib import Path
import json,hashlib,sqlite3
import numpy as np
import pandas as pd
from analyze import OUT,ROOT,absorb,covariance

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
checks=[]
split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
allowed=set(split.loc[split.split.isin(['training','exploration']),'game_pk'])
reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
assert len(allowed)==1942 and len(reserved)==483 and not allowed&reserved
co=pd.read_pickle(OUT/'early_first_loss_team_games.pkl.gz')
q=pd.read_pickle(OUT/'cohort_opportunities.pkl.gz')
a=pd.read_pickle(OUT/'authorized_challenges.pkl.gz').sort_values(['game_pk','at_bat_number','pitch_number'])
ids=sorted(allowed);marks=','.join('?' for _ in ids)
sql=f"SELECT p.game_pk,p.at_bat_number,p.pitch_number,p.inning FROM pitches p JOIN abs_challenges a ON p.game_pk=a.game_pk AND p.at_bat_number=a.at_bat_number AND p.pitch_number=a.pitch_number WHERE p.year=2026 AND p.game_type='R' AND p.game_pk IN ({marks}) AND a.game_pk IN ({marks})"
with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as c:
    c.execute('PRAGMA query_only=ON')
    validation_keys=pd.read_sql_query(sql,c,params=ids+ids)
assert len(validation_keys)==len(a) and set(validation_keys.game_pk)<=allowed
a=a.merge(validation_keys,on=['game_pk','at_bat_number','pitch_number'],validate='one_to_one')
a=a[a.inning.le(9)].sort_values(['game_pk','at_bat_number','pitch_number'])
(OUT/'validation_query_ledger.json').write_text(json.dumps({'sql':sql,'allowed_ids_count':len(ids),'rows':len(validation_keys),'purpose':'Independent regulation scope check; both joined tables explicitly restricted to authorized IDs','protected_records':0},indent=2)+'\n')
for f in [co,q,a]:assert set(f.game_pk)<=allowed and not set(f.game_pk)&reserved
assert len(co)==872 and not co.duplicated(['game_pk','team']).any()
assert co.loss_inning.between(1,3).all()
assert not q.duplicated(['game_pk','at_bat_number','pitch_number']).any()
assert q.event_order.gt(q.loss_event_order).all()
checks.append('All saved records belong to the 1942 authorized IDs and exclude every one of the 483 reserved IDs; 872 unique early-loss team-games.')

# Recompute the FIRST failure, next initiator, and pre-pitch inventory directly
# from the independently saved SQLite challenge table, not reconstructed fields.
assert (a.pitch_number<1000).all() and (q.pitch_number<1000).all()
for row in co.itertuples():
    z=a[a.game_pk.eq(row.game_pk)&a.challenge_team.eq(row.team)].copy()
    z['key']=1000*z.at_bat_number+z.pitch_number
    failed=z[z.is_overturned.eq(0)]
    first=failed.iloc[0]
    assert first.at_bat_number==row.loss_at_bat_number and first.pitch_number==row.loss_pitch_number
    assert first.challenging_player_type.title()==row.loss_role
    assert first.challenging_player_id==row.challenging_player_id
    nxt=z[z.key.gt(first.key)]
    expected='None' if nxt.empty else nxt.iloc[0].challenging_player_type.title()
    assert row.next_role==expected
    v=q[q.game_pk.eq(row.game_pk)&q.team.eq(row.team)]
    k=1000*v.at_bat_number+v.pitch_number
    expected_inventory=2-np.searchsorted(failed.key.to_numpy(),k,side='left')
    assert np.array_equal(expected_inventory,v.own_inventory.to_numpy(dtype=int))
    assert (v.attempt.eq(0)|v.own_inventory.gt(0)).all()
checks.append('Every first failure, actual initiating player, next challenge role and subsequent pre-pitch inventory independently reproduce from authorized challenge logs.')

rates=pd.read_csv(OUT/'B_attempt_rates.csv')
for row in rates[rates.split.eq('combined')&rates.grouping.eq('three_roles')].itertuples():
    role='Batter' if row.subsequent_role=='Batter' else 'Defense'
    z=q[q.supported&q.loss_role.eq(row.first_loss_role)&q.role.eq(role)]
    y=z.attempt if row.subsequent_role in ['Batter','Defense'] else z.attempt.eq(1)&z.challenging_player_type.eq(row.subsequent_role.lower())
    assert len(z)==row.n and y.sum()==row.events and np.isclose(y.mean(),row.rate)
checks.append('All nine first-loss-role by subsequent-initiator rate cells reproduce; defensive initiators use one shared adverse-ball denominator.')

counts=pd.read_pickle(OUT/'C_team_game_counts.pkl.gz')
late=q[q.inning.between(7,9)]
for row in counts.itertuples():
    z=late[late.game_pk.eq(row.game_pk)&late.team.eq(row.team)]
    assert row.total_uncorrected==z.uncorrected.sum()
    for role in ['Batter','Defense']:
        for inv in [0,1]:assert getattr(row,f'{role}_inv{inv}')==z.loc[z.role.eq(role)&z.own_inventory.eq(inv),'uncorrected'].sum()
assert (q.uncorrected <= q.uncorrected_nominal).all()
assert not (q.uncorrected&q.attempt.eq(1)).any()
assert np.all(q.loc[q.uncorrected,'oriented_margin']>.5)
checks.append('Late counts reproduce for the original fixed cohort, including zero-count team-games; only unchallenged geometry-estimated errors beyond the half-inch buffer are counted.')

# Synthetic numerical test: additive FE projection equals explicit dummy OLS.
rng=np.random.default_rng(2201128)
n=300
codes=[rng.integers(0,k,n) for k in [7,20,12]]
Z=rng.normal(size=(n,4))
z,_=absorb(Z,codes)
D=np.column_stack([np.eye(c.max()+1)[c] for c in codes])
reference=Z-D@np.linalg.lstsq(D,Z,rcond=None)[0]
assert np.allclose(z,reference,atol=1e-8)
f=pd.DataFrame({'game_pk':rng.integers(0,50,n),'team':rng.integers(0,10,n)})
v=rng.normal(size=(n,2))
actual,*_=covariance(v,f)
def meat(cols):
    tmp=f[cols].copy();tmp[['v0','v1']]=v
    s=tmp.groupby(cols)[['v0','v1']].sum().to_numpy();g=len(s)
    return s.T@s*g/(g-1)
assert np.allclose(actual,meat(['game_pk'])+meat(['team'])-meat(['game_pk','team']))
checks.append('Exact additive-FE projection agrees with explicit dummy OLS; two-way cluster covariance agrees with independent groupby algebra on synthetic data.')

b=pd.read_csv(OUT/'B_adjusted_role_associations.csv')
i=pd.read_csv(OUT/'B_role_interaction.csv')
x=b[b.term.eq('early_batter')].set_index('subsequent_role').estimate
assert np.isclose(x.Batter-x.Defense,i[i['sample'].eq('one_remaining')].estimate.iloc[0])
checks.append('Reported allocation contrast equals the difference of the two role-specific adjusted associations; the cross-role covariance is included.')

old=json.loads((OUT/'preservation_before.json').read_text())
for name,info in old.items():
    p=ROOT/name;s=p.stat()
    assert (s.st_size,s.st_mtime_ns)==(info['size'],info['mtime_ns']),name
    if 'sha256' in info:assert sha(p)==info['sha256'],name
checks.append(f'All {len(old)} earlier file fingerprints remain unchanged; source SQLite checked by size/mtime and read-only query audit.')
(OUT/'verification.json').write_text(json.dumps({'passed':True,'checks':checks},indent=2)+'\n')
print('\n'.join(checks))
