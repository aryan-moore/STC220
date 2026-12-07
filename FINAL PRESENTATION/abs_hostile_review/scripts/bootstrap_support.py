"""500 game resamples. Propensity fixed; support frozen versus rebuilt.

Distinct-game requirements count distinct source games actually sampled, not
copies of the same source game. No propensity refitting is claimed.
"""
from common import *

def main():
 rows=[];summary=[];rng=np.random.default_rng(2201206)
 for role in ['Batter','Defense']:
  s=load(role);mask,codes,cells=support(s);G,ids=pd.factorize(s.game_pk,sort=True);ng=len(ids)
  b=s.own_inventory.eq(2).to_numpy(int);ci=codes*2+b;nc=codes.max()+1
  pair=pd.DataFrame(dict(cb=ci,game=G)).drop_duplicates();pc=pair.cb.to_numpy();pg=pair.game.to_numpy()
  w=s.full_overlap_weight.to_numpy();y=s.won_request.to_numpy();a=s.attempt.to_numpy();z=s.own_inventory.eq(1).to_numpy()
  fullpoint=1000*(np.average(y[z],weights=w[z])-np.average(y[~z],weights=w[~z]))
  restrictedpoint=1000*(np.average(y[z&mask],weights=w[z&mask])-np.average(y[~z&mask],weights=w[~z&mask]))
  for j in range(500):
   mult=np.bincount(rng.integers(0,ng,size=ng),minlength=ng);rm=mult[G];bw=w*rm
   n=np.bincount(ci,weights=rm,minlength=nc*2).reshape(nc,2)
   games=np.bincount(pc,weights=(mult[pg]>0).astype(int),minlength=nc*2).reshape(nc,2)
   keep=(n.min(axis=1)>=5)&(games.min(axis=1)>=3);rebuilt=keep[codes]
   full=1000*(bw[z]@y[z]/bw[z].sum()-bw[~z]@y[~z]/bw[~z].sum())
   for label,mm in [('fixed_mask',mask),('rebuilt_mask',rebuilt)]:
    contrast=1000*(bw[z&mm]@y[z&mm]/bw[z&mm].sum()-bw[~z&mm]@y[~z&mm]/bw[~z&mm].sum())
    rows.append(dict(role=role,replicate=j,variant=label,full=full,restricted=contrast,paired_change=contrast-full,opportunity_pct=100*rm[mm].sum()/rm.sum(),correction_pct=100*(rm[mm]@y[mm])/(rm@y),retained_corrections=float(rm[mm]@y[mm]),distinct_sampled_games=int((mult>0).sum())))
  for variant in ['fixed_mask','rebuilt_mask']:
   dat=pd.DataFrame(rows).query('role==@role and variant==@variant')
   for value in ['full','restricted','paired_change','opportunity_pct','correction_pct']:
    v=dat[value].to_numpy();lo,hi=np.quantile(v,[.025,.975]);summary.append(dict(role=role,variant=variant,quantity=value,replicates=len(v),mean=float(v.mean()),sd=float(v.std(ddof=1)),percentile_low=lo,percentile_high=hi,original_full=fullpoint,original_restricted=restrictedpoint,scope='Fixed coefficients/preprocessing; game sampling only. Rebuilt support counts distinct sampled source games. Not full-pipeline or multiway uncertainty.'))
  print('Completed',role,'500 paired game resamples',flush=True)
 save('support_bootstrap_draws.csv',pd.DataFrame(rows));save('support_bootstrap_summary.csv',pd.DataFrame(summary))
if __name__=='__main__':main()
