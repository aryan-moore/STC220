"""Fixed chronological ridge-logistic comparison; adding one flag only, paired evaluation."""
from common import *
from scipy import sparse
from scipy.optimize import minimize
from scipy.special import expit,logit
from scipy.stats import t
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.linear_model import LogisticRegression
import warnings

def frames(q,history=False):
 cat=q[['pitch_type','count_stand','inning','outs_when_up','bases','own_inventory','other_inventory','stand','p_throws','batter','pitcher','catcher','team','venue_id']].fillna('Missing').astype(str).copy();cat['score']=q.own_score.clip(-5,5).astype(str)
 d=q.margin.clip(-8,8);x=q.plate_x.clip(-2,2);z=q.z_norm.clip(-1,2)-.5
 num=pd.DataFrame({'margin':d,'estimated_wrong':(d>0).astype(float),'x':x,'z':z,'xx':x*x,'zz':z*z,'xz':x*z,'xxx':x**3,'zzz':z**3,'xxz':x*x*z,'xzz':x*z*z,'xxzz':x*x*z*z,'speed':q.release_speed,'move_h':q.arm_side_move,'move_v':q.vertical_move,'workload':q.workload/100,'workload2':(q.workload/100)**2,'pa_pitch':q.pa_pitch,'zone_height':q.sz_top-q.sz_bot,'starter':q.starter})
 for k in [-3,-1.25,-.5,0,.5,1,3]:num['d_hinge'+str(k)]=np.maximum(d-k,0)
 if history:
  cat['prev_family']=q.prev_family.astype(str)
  for k in ['prev_speed','prev_arm_move','prev_vert_move']:num[k]=q[k]
 return cat,num.replace([np.inf,-np.inf],np.nan)
def design(tr,te,history):
 c,n=frames(tr,history);ce,ne=frames(te,history)
 enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(c)
 med=n.median().fillna(0);missing=n.isna().astype(float);missing_e=ne.isna().astype(float)
 scale=StandardScaler().fit(n.fillna(med))
 a=sparse.hstack([enc.transform(c),sparse.csr_matrix(scale.transform(n.fillna(med))),sparse.csr_matrix(missing.to_numpy())],format='csr')
 b=sparse.hstack([enc.transform(ce),sparse.csr_matrix(scale.transform(ne.fillna(med))),sparse.csr_matrix(missing_e.to_numpy())],format='csr')
 m=float(tr.family_switch.mean());sd=float(tr.family_switch.std(ddof=0))
 ax=sparse.hstack([a,sparse.csr_matrix(((tr.family_switch-m)/sd).to_numpy()[:,None])],format='csr');bx=sparse.hstack([b,sparse.csr_matrix(((te.family_switch-m)/sd).to_numpy()[:,None])],format='csr')
 meta=dict(categorical=list(c.columns),numerical=list(n.columns),numeric_medians={k:float(v) for k,v in med.items()},columns=a.shape[1],switch_mean=m,switch_sd=sd,known_hitter_fraction=float(te.batter.isin(tr.batter).mean()),known_pitcher_fraction=float(te.pitcher.isin(tr.pitcher).mean()),known_receiver_fraction=float(te.catcher.isin(tr.catcher).mean()),train_dates=[str(tr.game_date.min()),str(tr.game_date.max())],evaluation_dates=[str(te.game_date.min()),str(te.game_date.max())])
 return a,b,ax,bx,meta
def fit_model(x,y,weight=None,start=None):
 model=LogisticRegression(C=1,solver='lbfgs',max_iter=1500,tol=1e-7,random_state=SEED,warm_start=start is not None)
 if start is not None:
  model.coef_=start.coef_.copy();model.intercept_=start.intercept_.copy();model.classes_=start.classes_.copy()
 with warnings.catch_warnings(record=True) as ww:
  warnings.simplefilter('always');model.fit(x,y,sample_weight=weight)
 if model.n_iter_[0]>=1500:raise RuntimeError('Fixed logistic fit did not converge; no result selected')
 return model,[str(w.message) for w in ww]
def losses(y,p):
 p=np.clip(p,1e-12,1-1e-12)
 return np.column_stack([-y*np.log(p)-(1-y)*np.log1p(-p),(y-p)**2])
def calibration(q,p):
 y=q.attempt.to_numpy();x=np.column_stack([np.ones(len(q)),logit(np.clip(p,1e-8,1-1e-8))])
 def fun(b):
  z=x@b;return float(np.sum(np.logaddexp(0,z)-y*z)),x.T@(expit(z)-y)
 res=minimize(lambda b:fun(b),[0.,1.],jac=True,method='BFGS',options={'gtol':1e-6,'maxiter':1000})
 z=x@res.x;pc=expit(z);h=x.T@(x*(pc*(1-pc))[:,None]);inv=np.linalg.pinv(h);score=(y-pc)[:,None]*(x@inv)
 mats=M.covariance(score,q,1);se=np.sqrt(np.maximum.reduce([np.diag(v) for v in mats.values()]));crit=t.ppf(.975,29)
 return dict(calibration_intercept=float(res.x[0]),intercept_ci_low=float(res.x[0]-crit*se[0]),intercept_ci_high=float(res.x[0]+crit*se[0]),calibration_slope=float(res.x[1]),slope_ci_low=float(res.x[1]-crit*se[1]),slope_ci_high=float(res.x[1]+crit*se[1]),calibration_gradient_max=float(np.max(abs(fun(res.x)[1]))),mean_prediction=float(np.mean(p)),observed_rate=float(np.mean(y)))

