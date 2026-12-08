from common import *
from scipy import sparse
from scipy.ndimage import correlate1d
from scipy.stats import norm,wasserstein_distance,ks_2samp
MGRID=np.arange(-12,6.001,.5);SHAPE=(9,len(MGRID))
def kernel(sd):
 k=np.arange(-int(np.ceil(2.5*sd)),int(np.ceil(2.5*sd))+1);w=np.exp(-.5*(k/sd)**2);return w/w.sum()
def smooth(x,bw=1,squared=False):
 ki=kernel(1.5);km=kernel(bw/.5)
 if squared:ki=ki**2;km=km**2
 return correlate1d(correlate1d(x,ki,axis=-2,mode='constant'),km,axis=-1,mode='constant')
class Grid:
 def __init__(self,q,direction,bw=1):
  self.q=q.reset_index(drop=True);q=self.q;self.direction=direction;self.bw=bw;self.groups=4 if direction=='A' else 2;self.ns=36 if direction=='A' else 72
  self.group=(q.role.eq('Defense').astype(int)*2+q['last'].astype(int) if direction=='A' else q.exhausted).to_numpy(int)
  self.strata=(q.balls*3+q.strikes)*3+(q.score_band+1)
  if direction=='B':self.strata=self.strata+q['last'].astype(int)*36
  self.strata=self.strata.to_numpy(int);self.mi=np.clip(np.rint((q.M+12)/.5),0,len(MGRID)-1).astype(int);self.ii=q.inning.to_numpy()-1
  self.cols=((self.group*self.ns+self.strata)*9+self.ii)*len(MGRID)+self.mi;self.dim=self.groups*self.ns*9*len(MGRID)
  tg=pd.MultiIndex.from_frame(q[['game_pk','team']]);codes,keys=pd.factorize(tg);self.keys=keys;self.codes=codes
  self.N=sparse.coo_matrix((np.ones(len(q)),(codes,self.cols)),shape=(len(keys),self.dim)).tocsr();self.Y=sparse.coo_matrix((q.attempt,(codes,self.cols)),shape=self.N.shape).tocsr()
  self.rawN=np.asarray(self.N.sum(0)).reshape(self.groups,self.ns,*SHAPE);self.rawY=np.asarray(self.Y.sum(0)).reshape(self.rawN.shape)
  self.n=smooth(self.rawN,bw);self.y=smooth(self.rawY,bw);self.neff=self.n**2/np.maximum(smooth(self.rawN,bw,True),1e-20)
  gamecodes,games=pd.factorize(np.array([x[0] for x in keys]));self.gamecodes=gamecodes;self.G=len(games);self.teamcodes,teams=pd.factorize(np.array([x[1] for x in keys]));self.T=len(teams)
  gn=sparse.csr_matrix((np.ones(len(keys)),(gamecodes,np.arange(len(keys)))),shape=(self.G,len(keys)))@self.N
  squares=np.zeros(self.dim)
  for start in range(0,self.G,32):
   s=smooth(gn[start:start+32].toarray().reshape(-1,self.groups,self.ns,*SHAPE),bw);squares+=(s*s).sum(0).ravel()
  self.geff=self.n**2/np.maximum(squares.reshape(self.n.shape),1e-20);self.mask=((self.neff>=30)&(self.geff>=10)).all(0)
 def calc(self,n,y):
  p=smooth(y,self.bw)/np.maximum(smooth(n,self.bw),1e-20);target=n.sum(axis=-4)*self.mask # (..., strata, inning, margin)
  w=target/np.maximum(target.sum(axis=(-3,-2,-1),keepdims=True),1e-20);risks=(p*w[...,None,:,:,:]).sum(axis=(-3,-2,-1))
  surf=(p*target[...,None,:,:,:]).sum(axis=-3)/np.maximum(target.sum(axis=-3)[...,None,:,:],1e-20)
  if self.direction=='A':contrast=np.log(risks[...,3]/risks[...,2])-np.log(risks[...,1]/risks[...,0])
  else:contrast=risks[...,1]-risks[...,0]
  return risks,contrast,surf
 def run(self,B=1000):
  risks,value,surf=self.calc(self.rawN,self.rawY);draw=[];surfs=[];methods=[];rng=np.random.default_rng(SEED)
  for typ in ['game','game_team']:
   for start in range(0,B,16):
    n=min(16,B-start);gw=rng.multinomial(self.G,np.repeat(1/self.G,self.G),size=n)[:,self.gamecodes]
    if typ=='game_team':gw=gw*rng.poisson(1,size=(n,self.T))[:,self.teamcodes]
    a=(self.N.T@gw.T).T.reshape(n,self.groups,self.ns,*SHAPE);b=(self.Y.T@gw.T).T.reshape(a.shape);rr,vv,ss=self.calc(a,b);draw.extend(np.column_stack([rr,vv]));surfs.extend(ss);methods.extend([typ]*n)
   print(self.direction,self.bw,typ,'bootstrap complete',flush=True)
  draws=np.asarray(draw);surfs=np.asarray(surfs);rows=[]
  vals=np.r_[risks,value]
  for j,v in enumerate(vals):
   rr=[bootstrap_summary(v,draws[np.array(methods)==typ,j]) for typ in ['game','game_team']];se=max(x['se'] for x in rr);lo=min(x['low'] for x in rr);hi=max(x['high'] for x in rr);rows.append(dict(quantity=f'p{j}' if j<self.groups else 'contrast',estimate=v,se=se,low=lo,high=hi,p=2*t.sf(abs(v/se),29) if se else 1,game_low=rr[0]['low'],game_high=rr[0]['high']))
  return rows,surf,np.quantile(surfs,[.025,.975],axis=0),draws
def main():
 q=load();results=[];supports=[];surfaces=[];drawlist=[]
 for direction,z in [('A',q),('B',q[q.role.eq('Defense')])]:
  for bw in [1.,.75,1.25]:
   g=Grid(z,direction,bw);rows,surf,ci,draws=g.run(B=1000 if bw==1 else 300)
   results += [dict(direction=direction,bandwidth=bw,**r) for r in rows]
   good=g.mask[g.strata,g.ii,g.mi]
   for group in range(g.groups):
    m=g.group==group;supports.append(dict(direction=direction,bandwidth=bw,group=group,n=int(m.sum()),events=int(g.q.loc[m,'attempt'].sum()),target_n=int((m&good).sum()),target_events=int(g.q.loc[m&good,'attempt'].sum()),target_coverage=(m&good).sum()/m.sum(),event_coverage=g.q.loc[m&good,'attempt'].sum()/max(g.q.loc[m,'attempt'].sum(),1),games=g.q.loc[m,'game_pk'].nunique(),supported_cells=int(g.mask.sum()),total_cells=g.mask.size))
   if bw==1:
    np.savez_compressed(R/f'grid_{direction}_primary_arrays.npz',raw_opportunities=g.rawN,raw_requests=g.rawY,smoothed_opportunities=g.n,smoothed_requests=g.y,effective_n=g.neff,effective_games=g.geff,common_mask=g.mask,margin_grid=MGRID)
    for a in range(g.groups):
     for inning in range(9):
      for mi,margin in enumerate(MGRID):surfaces.append(dict(direction=direction,group=a,inning=inning+1,margin=margin,probability=surf[a,inning,mi],low=ci[0,a,inning,mi],high=ci[1,a,inning,mi],supported=bool((g.rawN.sum(0)[:,inning,mi]*g.mask[:,inning,mi]).sum()>0)))
    np.savez_compressed(R/f'grid_{direction}_draws.npz',draws=draws)
   save('grid_results',results);save('grid_support',supports);save('grid_surfaces',surfaces)
 # Posterior-normal comparison: a secondary approximation, with prior sensitivity.
 b=pd.DataFrame(results);r=b[(b.direction=='B')&b.bandwidth.eq(1)&b.quantity.eq('contrast')].iloc[0];post=[]
 for sd in [.005,.01,.02]:
  var=1/(1/r.se**2+1/sd**2);mu=var*r.estimate/r.se**2;s=np.sqrt(var);post.append(dict(prior_sd=sd,mean=mu,sd=s,low=mu-1.959964*s,high=mu+1.959964*s,prob_within_margin=norm.cdf((.005-mu)/s)-norm.cdf((-.005-mu)/s),frequentist90_low=r.estimate-t.ppf(.95,29)*r.se,frequentist90_high=r.estimate+t.ppf(.95,29)*r.se))
 save('opponent_equivalence',post)
 # Prespecified descriptive comparisons: no iid KS significance tests.
 distribution=[]
 for label,a,b in [('role',q[q.role.eq('Batter')],q[q.role.eq('Defense')]),('opponent',q[q.role.eq('Defense')&q.exhausted.eq(0)],q[q.role.eq('Defense')&q.exhausted.eq(1)])]:
  for col,unit in [('M','inches'),('inning','innings')]:distribution.append(dict(comparison=label,variable=col,units=unit,n0=len(a),n1=len(b),mean0=a[col].mean(),mean1=b[col].mean(),median0=a[col].median(),median1=b[col].median(),KS_distance=ks_2samp(a[col],b[col]).statistic,Wasserstein=wasserstein_distance(a[col],b[col])))
 save('distributional_distances',distribution)
 print(pd.DataFrame(results).to_string(index=False),flush=True)
if __name__=='__main__':main()
