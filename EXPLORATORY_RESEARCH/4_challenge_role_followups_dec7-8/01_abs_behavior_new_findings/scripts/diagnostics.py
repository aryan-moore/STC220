from common import *
from grids import Grid
from catchers import UGRID,SGRID
from scipy.special import logsumexp,logit
from scipy import sparse
def distances(z,group,col,B=300):
 z=z.sort_values(col).reset_index(drop=True);v=z[col].to_numpy();dv=np.diff(v);g=z[group].to_numpy(int);games=sorted(z.game_pk.unique());teams=sorted(z.team.unique());gc=pd.Categorical(z.game_pk,categories=games).codes;tc=pd.Categorical(z.team,categories=teams).codes;rng=np.random.default_rng(SEED);draw=[]
 for kind in ['game','game_team']:
  out=[]
  for _ in range(B):
   w=np.bincount(rng.integers(0,len(games),len(games)),minlength=len(games))[gc].astype(float)
   if kind=='game_team':w*=rng.poisson(1,len(teams))[tc]
   p0=np.cumsum(w*(g==0))/np.sum(w*(g==0));p1=np.cumsum(w*(g==1))/np.sum(w*(g==1));diff=p1-p0;ends=np.r_[v[:-1]!=v[1:],True];out.append([np.max(abs(diff[ends])),np.sum(abs(diff[:-1])*dv)])
  draw.append(np.array(out))
 return dict(KS_low=min(np.quantile(a[:,0],.025) for a in draw),KS_high=max(np.quantile(a[:,0],.975) for a in draw),Wasserstein_low=min(np.quantile(a[:,1],.025) for a in draw),Wasserstein_high=max(np.quantile(a[:,1],.975) for a in draw))
def catcher_games(q,B=80):
 tr=q[q.role.eq('Defense')&q.game_date.lt('2026-08-01')].reset_index(drop=True);f=Fit(tr,y='catcher_attempt');eta=logit(np.clip(f.p,1e-9,1-1e-9));ids=sorted(tr.catcher.unique());games=sorted(tr.game_pk.unique());keys=pd.MultiIndex.from_frame(tr[['game_pk','catcher']]);codes,pairs=pd.factorize(keys);ng=len(pairs);ll=np.empty((ng,len(UGRID)))
 for i in range(ng):
  ix=codes==i;ll[i]=tr.loc[ix,'catcher_attempt'].sum()*UGRID-np.logaddexp(0,eta[ix,None]+UGRID[None,:]).sum(0);ll[i]-=ll[i,len(UGRID)//2]
 cc=pd.Categorical([p[1] for p in pairs],categories=ids).codes;gg=pd.Categorical([p[0] for p in pairs],categories=games).codes;aggregate=sparse.coo_matrix((np.ones(ng),(cc,np.arange(ng))),shape=(len(ids),ng)).tocsr();prior=-.5*(UGRID[None,:]/SGRID[:,None])**2-np.log(SGRID[:,None])-.5*np.log(2*np.pi);rng=np.random.default_rng(SEED);rows=[]
 for b in range(B):
  w=np.bincount(rng.integers(0,len(games),len(games)),minlength=len(games))[gg];like=aggregate@(ll*w[:,None]);like-=like.max(1,keepdims=True);ev=logsumexp(like[:,None,:]+prior[None,:,:],axis=2).sum(0)-.5*(SGRID/.5)**2;sw=np.exp(ev-logsumexp(ev));cdf=sw.cumsum();rows.append(dict(replicate=b,sigma_median=np.interp(.5,cdf,SGRID),sigma_low=np.interp(.025,cdf,SGRID),sigma_high=np.interp(.975,cdf,SGRID)))
 save('catcher_game_sensitivity',rows);dump('catcher_game_sensitivity_summary',dict(repetitions=B,median_of_medians=np.median([r['sigma_median'] for r in rows]),median_low=np.quantile([r['sigma_median'] for r in rows],.025),median_high=np.quantile([r['sigma_median'] for r in rows],.975),posterior_envelope_low=np.quantile([r['sigma_low'] for r in rows],.025),posterior_envelope_high=np.quantile([r['sigma_high'] for r in rows],.975),context_fit_held_fixed=True,interpretation='Resampling sensitivity, not a joint Bayesian credible interval.'))
def main():
 q=load();d=q[q.role.eq('Defense')].reset_index(drop=True);g=Grid(d,'B');mask=g.mask.copy();rows=[]
 for label,sub in [('own_two',np.arange(g.ns)<36),('own_one',np.arange(g.ns)>=36),('late',None),('late_close',None)]:
  g.mask=mask.copy()
  if sub is not None:g.mask&=sub[:,None,None]
  if label.startswith('late'):g.mask[:,:6,:]=False
  if label=='late_close':g.mask&=(np.arange(g.ns)%3==1)[:,None,None]
  rr,_,_,_=g.run(B=300);rows += [dict(subgroup=label,**r) for r in rr if r['quantity']=='contrast']
 save('opponent_subgroups',rows)
 edge=[]
 for sector,z in q.groupby('edge'):
  gg=Grid(z,'A');v,c,_=gg.calc(gg.rawN,gg.rawY)
  if gg.mask.sum() and (v>0).all():
   rr,_,_,_=gg.run(B=200);row=[r for r in rr if r['quantity']=='contrast'][0];edge.append(dict(edge=sector,n=len(z),supported_cells=int(gg.mask.sum()),feasible=True,**row))
  else:edge.append(dict(edge=sector,n=len(z),supported_cells=int(gg.mask.sum()),feasible=False))
  save('edge_sensitivity',edge)
 dist=pd.read_csv(R/'distributional_distances.csv');out=[]
 for _,row in dist.iterrows():
  z=q.copy() if row.comparison=='role' else d.copy();z['group']=z.role.eq('Defense').astype(int) if row.comparison=='role' else z.exhausted;out.append({**row.to_dict(),**distances(z,'group',row.variable)})
 save('distributional_distances',out);print('Distribution and subgroup diagnostics complete',flush=True)
 catcher_games(q);print('Catcher game sensitivity complete',flush=True)
if __name__=='__main__':main()
