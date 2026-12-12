"""Actual official review labels, training-only fit and game-grouped checks."""
from common import *
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,log_loss,roc_auc_score
from scipy.stats import norm

def features(q,rich=False):
 m=q.M.clip(-6,6).to_numpy()/3
 if not rich:return m[:,None],['margin/3in']
 x=np.column_stack([m,np.maximum(m,0),np.maximum(m-1/3,0),np.maximum(-m-1/3,0),q.xn.clip(-2,2),q.zn.clip(-.5,1.5),(q.sz_top-q.sz_bot),q.release_speed.fillna(90)/100,q.release_speed.isna()]+[q.edge.eq(s) for s in ['Inside','Outside','Above','Below','Corner']])
 return x,['margin','positive_hinge','overturn_1in_hinge','call_1in_hinge','mirrored_x','normalized_z','zone_height','speed','speed_missing']+['edge_'+s for s in ['Inside','Outside','Above','Below','Corner']]
def fit(q,rich=False,weights=None):
 x,names=features(q,rich);mu=x.mean(0);sd=x.std(0);sd[sd<1e-10]=1;model=LogisticRegression(C=1,max_iter=2000,tol=1e-9,solver='lbfgs').fit((x-mu)/sd,q.official_success.astype(int),sample_weight=weights)
 return dict(beta=np.r_[model.intercept_,model.coef_.ravel()],mean=mu,scale=sd,rich=rich,names=['intercept']+names)
def predict(q,f):
 x,_=features(q,f['rich']);return expit(f['beta'][0]+((x-f['mean'])/f['scale'])@f['beta'][1:])
def perceived(q,f,sigma=0):
 """Scenario uncertainty in latent margin, only for the margin-only model.
 No coordinates are held fixed in a richer incompatible geometry intervention.
 """
 assert not f['rich']
 if not sigma:return predict(q,f)
 a,w=np.polynomial.hermite.hermgauss(15);m=q.M.to_numpy();ans=np.zeros(len(q))
 for z,ww in zip(a,w):
  eta=f['beta'][0]+((np.clip(m+np.sqrt(2)*sigma*z,-6,6)/3-f['mean'][0])/f['scale'][0])*f['beta'][1];ans+=ww*expit(eta)/np.sqrt(np.pi)
 return ans
def main():
 q=read();review=q[q.attempt.eq(1)].copy();tr=review[review.split.eq('training')];auth(tr,True);metrics=[];predrows=[];models={};coefs=[]
 for role in ROLES:
  train=tr[tr.role.eq(role)];eval_=review[review.split.eq('exploration')&review.role.eq(role)]
  for rich in [False,True]:
   label='geometry_comparator' if rich else 'margin_primary';f=fit(train,rich);models[(role,label)]=f
   for name,x in [('Training in-sample',train),('Previously explored evaluation',eval_)]:
    p=predict(x,f);y=x.official_success.to_numpy();metrics.append(dict(role=role,spec=label,evaluation=name,n=len(x),games=x.game_pk.nunique(),successes=int(y.sum()),brier=brier_score_loss(y,p),logloss=log_loss(y,p,labels=[0,1]),auc=roc_auc_score(y,p),mean_prediction=p.mean(),observed_success=y.mean()))
    if name.startswith('Previously'):
     a=x[KEY+['role','M','edge','margin_band','official_success']].copy();a['spec']=label;a['evaluation']=name;a['probability']=p;predrows.append(a)
   folds=train.game_pk.to_numpy()%3
   for fold in range(3):
    hold=train[folds==fold];f0=fit(train[folds!=fold],rich);p=predict(hold,f0);y=hold.official_success.to_numpy();metrics.append(dict(role=role,spec=label,evaluation='Training game-fold '+str(fold),n=len(hold),games=hold.game_pk.nunique(),successes=int(y.sum()),brier=brier_score_loss(y,p),logloss=log_loss(y,p,labels=[0,1]),auc=roc_auc_score(y,p),mean_prediction=p.mean(),observed_success=y.mean()))
    a=hold[KEY+['role','M','edge','margin_band','official_success']].copy();a['spec']=label;a['evaluation']='Training out-of-fold';a['probability']=p;predrows.append(a)
   for n,v in zip(f['names'],f['beta']):coefs.append(dict(role=role,spec=label,term=n,coefficient=v))
  f=models[(role,'margin_primary')];allrole=q.role.eq(role)
  for sig in [0,1,2]:q.loc[allrole,'p_sigma'+str(sig)]=perceived(q.loc[allrole],f,sig)
  q.loc[allrole,'p_rich']=predict(q.loc[allrole],models[(role,'geometry_comparator')])
 # Label support is reviewed-data support, distinct from opportunity support.
 support=tr.groupby(['role','margin_band']).agg(reviews=('game_pk','size'),games=('game_pk','nunique'),successes=('official_success','sum')).reset_index();support['review_supported']=(support.reviews>=20)&(support.games>=10)
 q=q.merge(support[['role','margin_band','reviews','games','review_supported']],on=['role','margin_band'],how='left',validate='many_to_one');q['review_supported']=q.review_supported.fillna(False)
 q.to_pickle(D/'valued_probabilities.pkl.gz',compression={'method':'gzip','mtime':0});save('overturn_model_metrics',pd.DataFrame(metrics));save('overturn_coefficients',pd.DataFrame(coefs));save('overturn_support',support)
 pred=pd.concat(predrows,ignore_index=True);pred.to_csv(R/'overturn_predictions.csv.gz',index=False,compression={'method':'gzip','mtime':0});cal=[]
 for (role,spec,ev),s in pred.groupby(['role','spec','evaluation']):
  s=s.copy();s['bin']=np.minimum((s.probability*10).astype(int),9)
  for bn,a in s.groupby('bin'):cal.append(dict(role=role,spec=spec,evaluation=ev,bin=bn,n=len(a),games=a.game_pk.nunique(),mean_prediction=a.probability.mean(),official_success=a.official_success.mean()))
 save('overturn_calibration',pd.DataFrame(cal));band=[]
 for (split,role,mb),a in review.groupby(['split','role','margin_band']):band.append(dict(split=split,role=role,margin_band=mb,n=len(a),games=a.game_pk.nunique(),official_successes=int(a.official_success.sum()),success_rate=a.official_success.mean(),minimum_M=a.M.min(),maximum_M=a.M.max()))
 save('reviewed_distance_bands',pd.DataFrame(band))
 # Game bootstrap of the tiny margin model; fit variation, not transport bias.
 rng=np.random.default_rng(SEED);curves=[];bootstrap=[]
 for role in ROLES:
  a=tr[tr.role.eq(role)].copy();ids=a.game_pk.unique();grid=pd.DataFrame({'M':np.linspace(-3,3,121)})
  for rep in range(200):
   counts=np.bincount(rng.integers(0,len(ids),len(ids)),minlength=len(ids));w=a.game_pk.map(dict(zip(ids,counts))).to_numpy();f=fit(a,False,w);bootstrap.append(dict(role=role,replicate=rep,b0=f['beta'][0],b1=f['beta'][1],mean=f['mean'][0],scale=f['scale'][0]));curves.append(pd.DataFrame(dict(role=role,replicate=rep,M=grid.M,probability=predict(grid,f))))
 save('probability_bootstrap_parameters',pd.DataFrame(bootstrap));c=pd.concat(curves);c=c.groupby(['role','M']).probability.agg(mean='mean',ci_low=lambda x:x.quantile(.025),ci_high=lambda x:x.quantile(.975)).reset_index();save('overturn_probability_curve',c)
 dump('probability_models',{str(k):{n:(v.tolist() if isinstance(v,np.ndarray) else v) for n,v in f.items()} for k,f in models.items()});print(pd.DataFrame(metrics).query('spec == "margin_primary"')[['role','evaluation','n','brier','logloss']].to_string(index=False))
if __name__=='__main__':main()
