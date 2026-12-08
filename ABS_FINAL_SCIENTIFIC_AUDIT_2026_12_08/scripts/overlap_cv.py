"""Game-grouped diagnostic of the unchanged original availability model."""
from baseline import *
import ast
from scipy import sparse
from scipy.sparse.linalg import spsolve
from sklearn.preprocessing import StandardScaler

def main():
 path=ROOT/'analysis/abs_inventory_discovery_2026_12_01/methods.py'
 tree=ast.parse(path.read_text());nodes=[v for v in tree.body if isinstance(v,ast.FunctionDef) and v.name in ['exposure','design']]
 ns={'np':np,'pd':pd,'patsy':patsy};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
 metrics=[];contrasts=[];cal=[];fitdiag=[];balance=[]
 folds=pd.read_csv(R/'fold_assignment.csv').set_index('game_pk').fold
 for role in ['Batter','Defense']:
  q=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz').reset_index(drop=True);auth(q)
  raw,names,_,_=ns['design'](q,'challenge',True,False);raw=raw[:,1:];names=names[1:]
  original=json.loads((ROOT/f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text())
  scaler=StandardScaler().fit(raw);catcols=['batter','pitcher','catcher','team','home_team'];cat=q[catcols].fillna('Missing').astype(str);enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True).fit(cat)
  fullnames=names+enc.get_feature_names_out(catcols).tolist()+['intercept'];assert fullnames==original['feature_names']
  xx=sparse.hstack([sparse.csr_matrix(scaler.transform(raw)),enc.transform(cat),np.ones((len(q),1))],format='csr');restored=expit(xx@np.array(original['beta']));assert abs(restored-q.full_propensity).max()<1e-10
  pred=np.empty(len(q));fold=q.game_pk.map(folds).to_numpy();z=q.own_inventory.eq(1).to_numpy(float)
  for k in range(5):
   tr=fold!=k;te=~tr;train=q.loc[tr]
   a,nn,_,_=ns['design'](train,'challenge',True,False);a=a[:,1:];nn=nn[1:]
   # Test dummies are evaluated using training-defined names/reference categories.
   vals={n:raw[te,j] for j,n in enumerate(names)}
   for n in nn:
    if '=' in n:
     c,value=n.split('=',1);vals[n]=q.loc[te,c].fillna('Missing').astype(str).eq(value).to_numpy(float)
   test=np.column_stack([vals[n] for n in nn]);sc=StandardScaler().fit(a);en=OneHotEncoder(handle_unknown='ignore',sparse_output=True).fit(cat.loc[tr])
   x=sparse.hstack([sparse.csr_matrix(sc.transform(a)),en.transform(cat.loc[tr]),np.ones((tr.sum(),1))],format='csr');xt=sparse.hstack([sparse.csr_matrix(sc.transform(test)),en.transform(cat.loc[te]),np.ones((te.sum(),1))],format='csr')
   pen=np.ones(x.shape[1]);pen[-1]=0;b=np.zeros(x.shape[1]);b[-1]=np.log(z[tr].mean()/(1-z[tr].mean()))
   def objective(b):
    eta=x@b;return np.where(z[tr]==1,np.logaddexp(0,-eta),np.logaddexp(0,eta)).sum()+.5*(pen*b)@b,np.asarray(x.T@(expit(eta)-z[tr])).ravel()+pen*b
   for it in range(40):
    loss,grad=objective(b)
    if abs(grad).max()<1e-5:break
    eta=x@b;p=expit(eta);h=(x.T@x.multiply((p*expit(-eta))[:,None])+sparse.diags(pen)).tocsc();step=spsolve(h,grad);rate=1
    while objective(b-rate*step)[0]>loss-1e-4*rate*(grad@step)+1e-8:rate/=2
    b-=rate*step
   assert abs(objective(b)[1]).max()<1e-4
   pred[te]=expit(xt@b);fitdiag.append({'role':role,'fold':k,'features':x.shape[1],'gradient':abs(objective(b)[1]).max(),'iterations':it})
   print(role,k,'propensity fit',flush=True)
  ci,cs=calibration(z,pred);metrics.append({'role':role,'outcome':'one remaining','n':len(q),'auc':roc_auc_score(z,pred),'brier':brier_score_loss(z,pred),'logloss':log_loss(z,pred),'calibration_intercept':ci,'calibration_slope':cs,'full_fit_max_recovery_error':abs(restored-q.full_propensity).max()})
  for label,ix in pd.Series(pred).groupby(pd.cut(pred,np.linspace(0,1,11),include_lowest=True),observed=True).groups.items():
   cal.append({'role':role,'bin':str(label),'n':len(ix),'predicted':pred[ix].mean(),'observed':z[ix].mean()})
  w=np.where(z==1,1-pred,pred)
  for event in ['attempt','won_request']:
   p1=np.average(q.loc[z==1,event],weights=w[z==1]);p2=np.average(q.loc[z==0,event],weights=w[z==0]);contrasts.append({'role':role,'outcome':event,'one_per1000':1000*p1,'two_per1000':1000*p2,'difference_per1000':1000*(p1-p2),'uncertainty':'not estimated; diagnostic point contrast with fold-fitted weights; target differs'})
  # Full original design: balance of numeric and identity columns after OOF weighting.
  mean=[];var=[];wm=[]
  for state in [1,0]:
   mask=(z==state).astype(float);ww=w*mask;mu=np.asarray(xx.T@mask).ravel()/mask.sum();mean.append(mu);var.append(np.maximum(np.asarray(xx.power(2).T@mask).ravel()/mask.sum()-mu**2,0));wm.append(np.asarray(xx.T@ww).ravel()/ww.sum())
  sd=np.sqrt((var[0]+var[1])/2);valid=sd>1e-8
  for j in np.flatnonzero(valid):balance.append({'role':role,'feature':fullnames[j],'smd_before':(mean[0][j]-mean[1][j])/sd[j],'smd_after_oof':(wm[0][j]-wm[1][j])/sd[j]})
  save('overlap_oof_'+role,{'game_pk':q.game_pk,'propensity':pred,'weight':w,'fold':fold})
 save('overlap_cv_metrics',metrics);save('overlap_cv_calibration',cal);save('overlap_cv_fit',fitdiag);save('overlap_cv_contrasts',contrasts);save('overlap_oof_balance',balance)
if __name__=='__main__':main()
