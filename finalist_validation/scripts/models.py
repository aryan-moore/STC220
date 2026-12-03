"""OLS/HDFE associations, clustered uncertainty, information diagnostics and TOST."""
from common import *
from scipy import sparse
from scipy.linalg import eigh
from scipy.stats import t

def codes(v):return pd.factorize(v,sort=True)[0]
def absorb(block,q,groups):
 # Algebraically eliminate the largest one-hot block, then solve the small exact Schur system.
 # This is the same projection as a full dummy solve, including >2 FE dimensions.
 groups=sorted(groups,key=lambda name:q[name].nunique(),reverse=True)
 c0=codes(q[groups[0]]);k0=int(c0.max()+1);n=len(q)
 a=sparse.csr_matrix((np.ones(n),(np.arange(n),c0)),shape=(n,k0));counts=np.asarray(a.sum(axis=0)).ravel()
 residual=block-(a.T@block/counts[:,None])[c0]
 rr=[];cc=[];start=0
 for name in groups[1:]:
  c=codes(q[name]);assert (c>=0).all();rr.append(np.arange(n));cc.append(c+start);start+=int(c.max()+1)
 b=sparse.csr_matrix((np.ones(n*(len(groups)-1)),(np.concatenate(rr),np.concatenate(cc))),shape=(n,start))
 cross=a.T@b;weighted=cross.multiply(1/counts[:,None]);gram=(b.T@b-cross.T@weighted).toarray()
 ev,vec=eigh(gram,check_finite=False);ok=ev>max(ev.max(),1)*1e-11
 coef=(vec[:,ok]/ev[ok])@(vec[:,ok].T@(b.T@residual))
 residual-=b@coef;residual+=((cross@coef)/counts[:,None])[c0]
 err=max(float(np.max(np.abs((a.T@residual)/counts[:,None]))),float(np.max(np.abs((b.T@residual)/np.asarray(b.sum(axis=0)).ravel()[:,None]))))
 if err>1e-7:raise RuntimeError(f'FE residual mean {err}')
 return residual,dict(rank=k0+int(ok.sum()),levels=k0+start,max_group_mean=err)

def control(q,spatial='cubic',sequence=False,movement=True,probability=False,prior_family=True):
 arr=[];names=[]
 def add(v,n):
  a=np.asarray(v,float)
  if not np.isfinite(a).all():
   miss=~np.isfinite(a);arr.append(miss.astype(float));names.append(n+'_missing');a=np.where(miss,0,a)
  arr.append(a);names.append(n)
 cats=['count_stand','inning','outs_when_up','bases','month','pitch_type','stand','p_throws','own_inventory','other_inventory','team','venue_id','quadrant']
 for col in cats:
  if col not in q:continue
  v=q[col].fillna('Missing').astype(str)
  for level in sorted(v.unique())[1:]:add(v.eq(level),col+'='+level)
 for level in sorted(q.own_score.clip(-5,5).unique())[1:]:add(q.own_score.clip(-5,5).eq(level),'score='+str(level))
 for n,v in [('workload',q.workload/100),('workload2',(q.workload/100)**2),('starter',q.starter),('pa_pitch',q.pa_pitch/10),('zoneheight',(q.sz_top-q.sz_bot)/2)]:add(v,n)
 d=q.margin.clip(-8,8).to_numpy(float)
 add(d,'margin');add(d>0,'estimated_wrong')
 for knot in [-3,-1.25,-1,-.5,0,.5,1,1.25,3]:add(np.maximum(d-knot,0),'d_hinge'+str(knot))
 x=q.plate_x.to_numpy(float);z=q.z_norm.to_numpy(float)-.5
 for n,v in [('x',x),('z',z),('xx',x*x),('zz',z*z),('xz',x*z)]:add(v,n)
 if spatial=='cubic':
  for n,v in [('xxx',x**3),('zzz',z**3),('xxz',x*x*z),('xzz',x*z*z),('xxzz',x*x*z*z)]:add(v,n)
 speed=(q.release_speed.fillna(90)-90)/10
 if not sequence or movement:
  add(speed,'speed');add(speed**2,'speed2')
 if sequence:
  if prior_family:
   for level in sorted(q.prev_family.unique())[1:]:add(q.prev_family.eq(level),'prev_family='+str(level))
  if movement:
   add((q.prev_speed.fillna(90)-90)/10,'prior_speed')
   for col in ['arm_side_move','vertical_move','prev_arm_move','prev_vert_move']:
    add(q[col]/10,col)
  # Current and prior family effects distinguish a transition from just throwing a different family.
 if probability:
  v=q.review_score
  add(v,'review_score');add(v*(1-v),'review_score_curvature')
 return np.column_stack(arr),names

def covariance(score,q,correction):
 def meat(names):
  v=q[names[0]] if len(names)==1 else pd.MultiIndex.from_frame(q[names])
  c=codes(v);ng=int(c.max()+1);a=sparse.csr_matrix((np.ones(len(q)),(np.arange(len(q)),c)),shape=(len(q),ng));s=a.T@score
  return s.T@s*(ng/(ng-1))*correction if ng>1 else np.zeros((score.shape[1],score.shape[1]))
 mats={n:meat([n]) for n in ['game_pk','actor','pitcher','batter','team']}
 mats['game_actor']=mats['game_pk']+mats['actor']-meat(['game_pk','actor'])
 mats['game_team']=mats['game_pk']+mats['team']-meat(['game_pk','team'])
 if not q.actor.equals(q.pitcher):
  mats['game_actor_pitcher']=mats['game_pk']+mats['actor']+mats['pitcher']-meat(['game_pk','actor'])-meat(['game_pk','pitcher'])-meat(['actor','pitcher'])+meat(['game_pk','actor','pitcher'])
 return mats

def fit(q,features,label,outcomes=('attempt',),groups=('catcher','pitcher','batter'),spatial='cubic',sequence=False,movement=True,contrasts=None,prior_family=True):
 q=q.reset_index(drop=True).copy();ex=pd.DataFrame({k:np.asarray(v,float) for k,v in features.items()})
 good=np.isfinite(ex).all(axis=1)&np.isfinite(q[list(outcomes)]).all(axis=1)&np.isfinite(q[['margin','plate_x','z_norm']]).all(axis=1)
 q=q.loc[good].reset_index(drop=True);ex=ex.loc[good].reset_index(drop=True)
 if len(q)<100:return pd.DataFrame([dict(model=label,status='Insufficient sample',n=len(q))]),pd.DataFrame(),None
 z,names=control(q,spatial,sequence,movement,prior_family=prior_family)
 x=np.column_stack([ex.to_numpy(),z]);nx=x.shape[1]
 block,diag=absorb(np.column_stack([x,q[list(outcomes)].to_numpy(float)]),q,groups)
 x,y=block[:,:nx],block[:,nx:];scale=np.sqrt(np.mean(x*x,axis=0));scale=np.where(scale>1e-10,scale,1)
 x=x/scale;gram=x.T@x;ev,vec=eigh(gram,check_finite=False);ok=ev>max(ev.max(),1)*1e-10
 inv=(vec[:,ok]/ev[ok])@vec[:,ok].T;beta=inv@(x.T@y);res=y-x@beta
 rank=int(ok.sum());dfres=len(q)-diag['rank']-rank
 if dfres<30:
  return pd.DataFrame([dict(model=label,term=';'.join(ex.columns),outcome=';'.join(outcomes),status='Insufficient residual degrees of freedom under declared FE; no estimate',n=len(q),rank=rank,fe_rank=diag['rank'],residual_df=dfres,fixed_effects=';'.join(groups))]),pd.DataFrame(),None
 correction=(len(q)-1)/dfres;df=min(q[g].nunique() for g in ['game_pk','actor','pitcher','batter','team'])-1
 if contrasts is None:contrasts={name:np.eye(len(ex.columns))[i] for i,name in enumerate(ex.columns)}
 rows=[];info=[];audit=None
 for term,v0 in contrasts.items():
  v=np.r_[np.asarray(v0,float),np.zeros(nx-len(ex.columns))]/scale
  projection=float(np.linalg.norm(v-inv@gram@v))/max(np.linalg.norm(v),1e-12)
  if projection>1e-6:
   rows.append(dict(model=label,term=term,status='Not identified',projection_error=projection,n=len(q)));continue
  linear=x@(inv@v);score=linear[:,None]*res;mats=covariance(score,q,correction)
  se=np.sqrt(np.maximum.reduce([np.diag(m) for m in mats.values()]));b=v@beta
  for group in ['game_pk','catcher','pitcher','batter','team']:
   sums=pd.Series(linear**2).groupby(q[group]).sum();w=sums/sums.sum();info.append(dict(model=label,term=term,unit=group,nominal_units=len(w),information_effective_units=float(1/np.sum(w*w)),max_information_share=float(w.max())))
  for j,outcome in enumerate(outcomes):
   valid=df>=19 and se[j]>0
   crit=t.ppf(.975,df);crit90=t.ppf(.95,df)
   rows.append(dict(model=label,term=term,outcome=outcome,status='Estimated' if valid else 'Descriptive',n=len(q),games=q.game_pk.nunique(),catchers=q.catcher.nunique(),pitchers=q.pitcher.nunique(),batters=q.batter.nunique(),teams=q.team.nunique(),exposed=int(ex.iloc[:,0].sum()) if len(ex.columns)==1 else np.nan,events=int(q[outcome].sum()),base_rate=q[outcome].mean(),estimate=b[j],se=se[j],ci_low=b[j]-crit*se[j],ci_high=b[j]+crit*se[j],ci90_low=b[j]-crit90*se[j],ci90_high=b[j]+crit90*se[j],p_value=2*t.sf(abs(b[j]/se[j]),df) if valid else np.nan,df=df,mde80=(crit+.84)*se[j],rank=rank,fe_rank=diag['rank'],condition=float(ev[ok].max()/ev[ok].min()),projection_error=projection,fe_residual_mean=diag['max_group_mean'],fixed_effects=';'.join(groups),spatial=spatial,sequence=sequence,movement=movement,prior_family=prior_family))
  if len(contrasts)==1:
   audit=q[KEY+['team','actor','catcher','pitcher','batter']].copy();audit['linear_weight']=linear
   for j,outcome in enumerate(outcomes):audit['influence_'+outcome]=score[:,j]
 return pd.DataFrame(rows),pd.DataFrame(info),audit

def tost(row,delta):
 b,se,df=row['estimate'],row['se'],row['df']
 pl=t.sf((b+delta)/se,df);pu=t.cdf((b-delta)/se,df)
 return dict(bound=delta,tost_p=max(pl,pu),lower_test_p=pl,upper_test_p=pu,equivalent_05=max(pl,pu)<.05,ci95_inside=bool(row['ci_low']>-delta and row['ci_high']<delta))

def rate(q,y='attempt'):
 v=q[y].to_numpy(float);m=v.mean();score=(v-m)[:,None]/len(q);mats=covariance(score,q,1)
 se=float(np.sqrt(max(float(x[0,0]) for x in mats.values())));df=min(q[g].nunique() for g in ['game_pk','actor','team'])-1
 return dict(n=len(q),events=float(v.sum()),rate=m,se=se,ci_low=max(0,m-t.ppf(.975,df)*se),ci_high=min(1,m+t.ppf(.975,df)*se))

def overlap(q,exposure,cellcols,label,minn=5,mingames=3):
 """Exact shared cells, harmonic target weights; contrasts conditional on fixed support/weights."""
 z=q.copy();z['_x']=np.asarray(exposure,float);z['_cell']=pd.factorize(pd.MultiIndex.from_frame(z[cellcols].fillna('Missing').astype(str)))[0]
 a=z.groupby(['_cell','_x']).agg(n=('attempt','size'),events=('attempt','sum'),games=('game_pk','nunique')).unstack('_x')
 if not {0.,1.}<=set(a['n'].columns):return pd.DataFrame(),pd.DataFrame()
 good=(a['n'][0]>=minn)&(a['n'][1]>=minn)&(a['games'][0]>=mingames)&(a['games'][1]>=mingames)
 a=a[good].copy();keep=z._cell.isin(a.index);z=z[keep].reset_index(drop=True)
 if not len(z):return pd.DataFrame([dict(model=label,status='No overlap',n=0)]),pd.DataFrame()
 n0=a['n'][0];n1=a['n'][1];w=n0*n1/(n0+n1);w=w/w.sum();r0=a['events'][0]/n0;r1=a['events'][1]/n1
 b=float(np.sum(w*(r1-r0)))
 z['_w']=z._cell.map(w);nn=np.where(z._x.eq(1),z._cell.map(n1),z._cell.map(n0));rr=np.where(z._x.eq(1),z._cell.map(r1),z._cell.map(r0))
 influence=(z._w/nn*np.where(z._x.eq(1),1,-1)*(z.attempt-rr)).to_numpy()[:,None]
 mats=covariance(influence,z,1);se=float(np.sqrt(max(float(x[0,0]) for x in mats.values())));df=min(z[g].nunique() for g in ['game_pk','actor','team'])-1;crit=t.ppf(.975,df)
 row=dict(model=label,term='overlap_difference',outcome='attempt',status='Estimated',n=len(z),input_n=len(q),retained_fraction=len(z)/len(q),cells=len(a),corner_or_switch_n=int(z._x.sum()),games=z.game_pk.nunique(),catchers=z.catcher.nunique(),pitchers=z.pitcher.nunique(),batters=z.batter.nunique(),teams=z.team.nunique(),estimate=b,se=se,ci_low=b-crit*se,ci_high=b+crit*se,ci90_low=b-t.ppf(.95,df)*se,ci90_high=b+t.ppf(.95,df)*se,p_value=2*t.sf(abs(b/se),df),df=df,mde80=(crit+.84)*se,target_effective_cells=float(1/np.sum(w*w)))
 cells=pd.DataFrame(dict(cell=a.index,n0=n0,n1=n1,rate0=r0,rate1=r1,weight=w)).reset_index(drop=True)
 return pd.DataFrame([row]),cells
