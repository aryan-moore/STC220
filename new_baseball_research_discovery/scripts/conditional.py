from common import *
from scipy import sparse
from scipy.sparse.linalg import lsqr
from scipy.stats import t as tdist
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from itertools import combinations

def association(f,y,x,numeric,categorical):
 f=f.replace([np.inf,-np.inf],np.nan).dropna(subset=[x,y]+numeric+categorical).copy();a=StandardScaler().fit_transform(f[numeric]);a=np.column_stack([np.ones(len(f)),a]);enc=OneHotEncoder(handle_unknown='ignore');X=sparse.hstack([sparse.csr_matrix(a),enc.fit_transform(f[categorical].astype(str))],format='csr');norm=np.sqrt(np.asarray(X.power(2).sum(axis=0)).ravel());X=X@sparse.diags(1/np.where(norm>0,norm,1));yy=f[y].to_numpy(float);xx=f[x].to_numpy(float);fy=lsqr(X,yy,atol=1e-10,btol=1e-10,iter_lim=2000);fx=lsqr(X,xx,atol=1e-10,btol=1e-10,iter_lim=2000);assert fy[1] in [1,2,4,5] and fx[1] in [1,2,4,5],('Solver convergence failed',fy[1],fx[1]);ry=yy-X@fy[0];rx=xx-X@fx[0];d=rx@rx;be=float(rx@ry/d);u=ry-be*rx;score=rx*u
 terms=[];one=[];counts=[]
 for n in range(1,4):
  for cc in combinations(['game_pk','pitcher','batter'],n):
   codes=pd.factorize(pd.MultiIndex.from_frame(f[list(cc)]))[0];s=np.bincount(codes,weights=score);G=len(s);v=(s@s)/d**2*G/(G-1)*(len(f)-1)/(len(f)-X.shape[1]-1);terms.append(v*(1 if n%2 else -1))
   if n==1:one.append(v);counts.append(G)
 se=float(np.sqrt(max(sum(terms),*one)));df=min(counts)-1;crit=tdist.ppf(.975,df);raw=float(np.linalg.lstsq(np.column_stack([np.ones(len(f)),xx]),yy,rcond=None)[0][1])
 return dict(n=len(f),games=f.game_pk.nunique(),pitchers=f.pitcher.nunique(),batters=f.batter.nunique(),exposure=x,outcome=y,estimate=be,raw_estimate=raw,se=se,ci_low=be-crit*se,ci_high=be+crit*se,p_value=float(2*tdist.sf(abs(be/se),df)),nominal_mde80=2.8*se,lsqr_y=int(fy[1]),lsqr_x=int(fx[1]),residual_exposure_sd=float(np.std(rx))),f
