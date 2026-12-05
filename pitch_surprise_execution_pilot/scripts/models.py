from common import *
from scipy import sparse
from scipy.linalg import eigh
from scipy.stats import t
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss,brier_score_loss
import importlib.util,itertools
spec=importlib.util.spec_from_file_location('execution_existing_absorb',ROOT/'finalist_validation/scripts/models.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
CATS=['pitch_type','count_cat','stand','p_throws','inning','outs_when_up','bases']

def controls(q):
 x=q.plate_x.clip(-2.5,2.5).to_numpy();z=q.z_norm.clip(-.75,1.75).to_numpy()-.5;v=(q.release_speed.to_numpy()-90)/10;mx=q.pfx_x.to_numpy();mz=q.pfx_z.to_numpy()
 a=pd.DataFrame(dict(x=x,z=z,xx=x*x,zz=z*z,xz=x*z,xxx=x**3,zzz=z**3,xxz=x*x*z,xzz=x*z*z,v=v,vv=v*v,mx=mx,mz=mz,mxx=mx*mx,mzz=mz*mz,mxz=mx*mz,score=q.score.clip(-10,10).to_numpy()/5,x_out=q.plate_x.abs().gt(2.5).to_numpy(float),z_out=((q.z_norm<-.75)|(q.z_norm>1.75)).to_numpy(float)))
 for fam in ['Breaking','Offspeed','Other']:
  mask=q.family.eq(fam).to_numpy(float)
  for name,value in [('x',x),('z',z),('xx',x*x),('zz',z*z)]:a[f'{fam}_{name}']=mask*value
 return a

def clustered_cov(score,q,correction=1):
 mats=[];one=[];counts=[]
 for k in [1,2,3]:
  for dims in itertools.combinations(['game_pk','pitcher','batter'],k):
   ix=pd.factorize(pd.MultiIndex.from_frame(q[list(dims)]))[0];ng=ix.max()+1;gg=np.zeros((ng,score.shape[1]));np.add.at(gg,ix,score);mat=gg.T@gg*ng/(ng-1)*correction;mats.append((1 if k%2 else -1)*mat)
   if k==1:one.append(mat);counts.append(ng)
 return [sum(mats)]+one,min(counts)-1

def associations(q,miss,label,extra_direction=False,return_info=False):
 q=q.reset_index(drop=True);base=controls(q);base=(base-base.mean())/base.std(ddof=0).replace(0,1)
 ss=q.surprise.to_numpy()-q.surprise.mean();ee=(np.asarray(miss)-10)/10
 extras=np.column_stack([ss,ee,ee**2,ss*ee]);names=['surprise','miss10','miss10_squared','surprise_x_miss10']
 if extra_direction:
  dx=q.miss_x.to_numpy()/10;dz=q.miss_z.to_numpy()/10;extras=np.column_stack([extras,dx,dz,ss*dx,ss*dz]);names+=['signed_x10','signed_z10','surprise_x_signed_x10','surprise_x_signed_z10']
 oh=OneHotEncoder(drop='first',sparse_output=False).fit_transform(q[CATS].astype(str));xx=np.column_stack([base.to_numpy(),oh,extras]);nbase=xx.shape[1]-len(names);y=q[['whiff','swing']].to_numpy(float)
 block,diag=C.absorb(np.column_stack([xx,y]),q,['pitcher','batter']);x=block[:,:xx.shape[1]];yy=block[:,xx.shape[1]:];gram=x.T@x;ev,vec=eigh(gram);good=ev>max(ev.max(),1)*1e-10;inv=(vec[:,good]/ev[good])@vec[:,good].T;beta=inv@(x.T@yy);res=yy-x@beta;rows=[]
 for j,name in enumerate(names):
  ix=nbase+j;v=np.eye(x.shape[1])[ix];assert np.linalg.norm(v-inv@gram@v)<1e-6,(label,name,'unidentified');score=(x@(inv@v))[:,None]*res;cv,df=clustered_cov(score,q,(len(q)-1)/(len(q)-diag['rank']-good.sum()));se=np.sqrt(np.maximum.reduce([np.diag(m) for m in cv]));crit=t.ppf(.975,df)
  for k,outcome in enumerate(['whiff','swing']):rows.append(dict(specification=label,outcome=outcome,term=name,estimate=beta[ix,k],se=se[k],ci_low=beta[ix,k]-crit*se[k],ci_high=beta[ix,k]+crit*se[k],n=len(q),events=int(y[:,k].sum()),games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),batters=q.batter.nunique(),df=df))
 primary_idx=nbase+3;linear=x@(inv@np.eye(x.shape[1])[primary_idx]);primary_score=linear*res[:,0]
 if return_info:return pd.DataFrame(rows),dict(primary_score=primary_score,projection_error=float(np.linalg.norm(np.eye(x.shape[1])[primary_idx]-inv@gram@np.eye(x.shape[1])[primary_idx])),residual_interaction_information=float(1/inv[primary_idx,primary_idx]),rank=int(good.sum()),FE=diag)
 return pd.DataFrame(rows)

def design_gate(q):
 # Outcome-free residual interaction information and a reference Bernoulli variance .1*.9.
 base=controls(q);base=(base-base.mean())/base.std(ddof=0).replace(0,1);s=q.surprise.to_numpy()-q.surprise.mean();e=(q.miss.to_numpy()-10)/10;oh=OneHotEncoder(drop='first',sparse_output=False).fit_transform(q[CATS].astype(str));xx=np.column_stack([base.to_numpy(),oh,s,e,e**2,s*e]);a,diag=C.absorb(xx,q,['pitcher','batter']);x=a[:,:-1];i=a[:,-1];r=i-x@np.linalg.lstsq(x,i,rcond=1e-10)[0];info=float(r@r);se=float(np.sqrt(.09/info));train=q.date.lt('2025-09-15');g=dict(n=len(q),train_n=int(train.sum()),evaluation_n=int((~train).sum()),games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),residual_interaction_information=info,reference_iid_se=se,reference_mde80_pp=2.8*se*100,reference_mde80_deff2_pp=2.8*se*np.sqrt(2)*100,gate='Proceed within existing bounded sample' if train.sum()>=5000 and (~train).sum()>=10000 and info>500 else 'STOP: insufficient support',note='Design calculation uses no whiff outcomes; .1 Bernoulli risk and design effect2 are reference assumptions, not measured power. No equivalence claim follows.')
 dump('logs/design_gate.json',g);return g

def predict(q,miss,label='raw'):
 q=q.reset_index(drop=True);tr=q.date.lt('2025-09-15').to_numpy();base=controls(q);sc=StandardScaler().fit(base[tr]);a=sc.transform(base);cats=CATS+['pitcher','batter'];oh=OneHotEncoder(handle_unknown='ignore',sparse_output=True).fit(q.loc[tr,cats].astype(str));cc=oh.transform(q[cats].astype(str));s=q.surprise.to_numpy();e=np.asarray(miss)/10
 extra=np.column_stack([s,e,e**2,s*e]);sx=StandardScaler().fit(extra[tr]);extra=sx.transform(extra)
 sets={'A':[],'B':[0],'C':[1,2],'D':[0,1,2,3],'D_additive':[0,1,2]};pred={};metrics=[];convergence=[]
 for name,idx in sets.items():
  x=sparse.hstack([sparse.csr_matrix(a),cc,sparse.csr_matrix(extra[:,idx])],format='csr');m=LogisticRegression(C=1,solver='lbfgs',max_iter=2000,tol=1e-7).fit(x[tr],q.loc[tr,'whiff']);assert m.n_iter_[0]<2000;pred[name]=m.predict_proba(x[~tr])[:,1];yy=q.loc[~tr,'whiff'].to_numpy();metrics.append(dict(target=label,model=name,train_n=int(tr.sum()),test_n=int((~tr).sum()),test_games=q.loc[~tr,'game_pk'].nunique(),logloss=log_loss(yy,pred[name]),brier=brier_score_loss(yy,pred[name])));convergence.append(dict(target=label,model=name,iterations=int(m.n_iter_[0]),converged=True))
 te=q.loc[~tr].copy().reset_index(drop=True);yy=te.whiff.to_numpy();pair=[];rng=np.random.default_rng(SEED)
 for before,after in [('A','B'),('A','C'),('A','D'),('C','D'),('D_additive','D')]:
  for loss in ['logloss','brier']:
   def losses(pr):return (yy-pr)**2 if loss=='brier' else -(yy*np.log(pr)+(1-yy)*np.log1p(-pr))
   diff=losses(pred[before])-losses(pred[after]);cis=[]
   for cluster in ['game_pk','pitcher']:
    ag=pd.DataFrame(dict(cluster=te[cluster],diff=diff)).groupby('cluster')['diff'].agg(['sum','size']);ix=rng.integers(0,len(ag),size=(1000,len(ag)));bt=ag['sum'].to_numpy()[ix].sum(axis=1)/ag['size'].to_numpy()[ix].sum(axis=1);cis.append(np.quantile(bt,[.025,.975]))
   pair.append(dict(target=label,before=before,after=after,loss=loss,gain=diff.mean(),ci_low=min(z[0] for z in cis),ci_high=max(z[1] for z in cis),relative_gain=diff.mean()/losses(pred[before]).mean(),n=len(te)))
 out=te[KEY+['pitcher','batter','date','whiff','surprise','miss']].copy()
 for name,v in pred.items():out[name]=v
 out.to_pickle(OUT/f'results/predictions_{label}.pkl.gz')
 # Relative gains and calibration are reported without choosing the best model.
 return pd.DataFrame(metrics),pd.DataFrame(pair),pd.DataFrame(convergence)

def main():
 q=pd.read_pickle(OUT/'results/analysis.pkl.gz');auth(q);gate=design_gate(q);print(gate,flush=True)
 if gate['gate'].startswith('STOP'):return
 allrows=[];r,info=associations(q,q.miss,'primary_raw',return_info=True);allrows.append(r)
 swing=q[q.swing.eq(1)].copy();sr=associations(swing,swing.miss,'conditional_on_swing');allrows.append(sr[sr.outcome.eq('whiff')])
 allrows.append(associations(q,q.miss,'directional_miss',extra_direction=True));print('Primary and secondary associations complete',flush=True)
 # Measurement perturbations are deterministic in the frozen keyed row order and do not select any outcome.
 for sigma in [2,4]:
  rng=np.random.default_rng(SEED+sigma);dx=rng.normal(0,sigma,len(q));dz=rng.normal(0,sigma,len(q));miss=np.hypot(q.miss_x-dx,q.miss_z-dz);allrows.append(associations(q,miss,f'target_noise_{sigma}in'))
 # Training-only empirical-Bayes calibration: source function fitted exclusively before cutoff.
 ns={'__name__':'audited_opencommand_functions','__file__':str(OUT/'sources/target_inference.py.txt')};exec(compile((OUT/'sources/target_inference.py.txt').read_text(),'audited_target_inference','exec'),ns)
 j=pd.read_pickle(OUT/'results/joined.pkl.gz');j=j[j.usable].copy();j['pitcher_id']=j.pitcher;j['hand']=j.p_throws;tr=j.date.lt('2025-09-15');ix,iz=ns['infer_targets'](j[tr].copy(),j.copy());j['cal_miss']=np.hypot(j.plate_x_in-ix,j.plate_z_in-iz)
 cal=q.merge(j[KEY+['cal_miss']],on=KEY,validate='one_to_one');cal=cal[np.isfinite(cal.cal_miss)].copy();cal.to_pickle(OUT/'results/calibrated_analysis.pkl.gz');allrows.append(associations(cal,cal.cal_miss,'training_only_calibrated'));allrows.append(associations(cal,cal.miss,'raw_same_calibrated_rows'))
 dump('logs/calibration_coverage.json',dict(primary_n=len(q),calibrated_n=len(cal),train_n=int(cal.date.lt('2025-09-15').sum()),evaluation_n=int(cal.date.ge('2025-09-15').sum()),note='Unseen pitcher×type cells have no frozen calibration and are excluded only from this sensitivity; never substitute season exports.'))
 # Exact refits dropping the three most influential pitcher clusters, all reported.
 ag=pd.DataFrame(dict(pitcher=q.pitcher,score=info['primary_score'])).groupby('pitcher').score.sum().abs().sort_values(ascending=False)
 for pid in ag.index[:3]:
  g=q[q.pitcher.ne(pid)];rr=associations(g,g.miss,f'drop_influential_pitcher_{int(pid)}');allrows.append(rr[(rr.outcome=='whiff')&(rr.term=='surprise_x_miss10')])
 save('association_results.csv',pd.concat(allrows,ignore_index=True));dump('logs/association_diagnostics.json',{k:v for k,v in info.items() if k!='primary_score'})
 mets=[];pairs=[];convs=[]
 for f,miss,label in [(q,q.miss,'raw'),(cal,cal.cal_miss,'training_only_calibrated')]:
  met,pa,co=predict(f,miss,label);mets.append(met);pairs.append(pa);convs.append(co)
 save('predictive_metrics.csv',pd.concat(mets));save('predictive_gains.csv',pd.concat(pairs));save('predictive_convergence.csv',pd.concat(convs))
 # Diagnostics for generalization across pitcher identity, with no subgroup selection.
 pred=pd.read_pickle(OUT/'results/predictions_raw.pkl.gz');trainpitch=set(q.loc[q.date.lt('2025-09-15'),'pitcher']);pred['known_pitcher']=pred.pitcher.isin(trainpitch)
 save('pitcher_prediction_support.csv',pred.groupby('known_pitcher').agg(n=('whiff','size'),pitchers=('pitcher','nunique'),whiff_rate=('whiff','mean')).reset_index())
 print(preserve());print('Models complete',flush=True)
if __name__=='__main__':main()
