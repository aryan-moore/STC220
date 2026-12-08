from common import *
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier,HistGradientBoostingClassifier
from sklearn.metrics import log_loss,brier_score_loss
CONFIGS={'logistic':[{}],'tree':[{'max_depth':3},{'max_depth':5}],'forest':[{'max_depth':8},{'max_depth':12}],'boosting':[{'max_leaf_nodes':7},{'max_leaf_nodes':15}]}
def train(tr,kind,params,pitch):
 d=Design(tr,pitch=pitch);x=d.transform(tr);y=tr.attempt.to_numpy()
 if kind=='logistic':m=Fit(tr,design=d)
 elif kind=='tree':m=DecisionTreeClassifier(**params,min_samples_leaf=100,random_state=SEED).fit(x,y)
 elif kind=='forest':m=RandomForestClassifier(**params,n_estimators=150,min_samples_leaf=50,max_features=.7,n_jobs=2,random_state=SEED).fit(x,y)
 else:m=HistGradientBoostingClassifier(**params,max_iter=150,learning_rate=.05,l2_regularization=10,min_samples_leaf=100,early_stopping=False,random_state=SEED).fit(x,y)
 return m,d
def predict_x(m,x,kind):
 if kind=='logistic':return expit(x@m.b)
 if kind=='tree':
  leaf=m.apply(x);n=m.tree_.weighted_n_node_samples[leaf];p=m.predict_proba(x)[:,1];return (p*n+.5)/(n+1)
 if kind=='forest':
  pred=np.zeros(len(x))
  for tree in m.estimators_:
   leaf=tree.apply(x);n=tree.tree_.weighted_n_node_samples[leaf];p=tree.predict_proba(x)[:,1];pred+=(p*n+.5)/(n+1)
  return pred/len(m.estimators_)
 return m.predict_proba(x)[:,1]
def main():
 q=load();q=q[q.role.eq('Defense')].reset_index(drop=True);tr=q[q.game_date.lt('2026-08-01')].reset_index(drop=True);te=q[q.game_date.ge('2026-08-01')].reset_index(drop=True);cv=[]
 for kind,configs in CONFIGS.items():
  for k,params in enumerate(configs):
   for block in ['B','C']:
    for cutoff,end in [('2026-06-01','2026-07-01'),('2026-07-01','2026-08-01')]:
     a=tr[tr.game_date.lt(cutoff)].reset_index(drop=True);b=tr[tr.game_date.ge(cutoff)&tr.game_date.lt(end)].reset_index(drop=True);m,d=train(a,kind,params,block=='C');p=predict_x(m,d.transform(b),kind);cv.append(dict(model=kind,config=k,parameters=json.dumps(params),block=block,cutoff=cutoff,n=len(b),games=b.game_pk.nunique(),logloss=log_loss(b.attempt,p),brier=brier_score_loss(b.attempt,p)))
     print('CV',kind,k,block,cutoff,cv[-1]['logloss'],flush=True)
    save('prediction_cv',cv)
 cvframe=pd.DataFrame(cv);sel=[]
 for (kind,block,k),g in cvframe.groupby(['model','block','config']):sel.append(dict(model=kind,block=block,config=k,logloss=np.average(g.logloss,weights=g.n)))
 sf=pd.DataFrame(sel);best=sf.sort_values('logloss').groupby(['model','block'],sort=False).head(1);baseline=best[best.block.eq('B')].sort_values('logloss').iloc[0];chosen=baseline.model;dump('prediction_selection',dict(chosen_baseline_class=chosen,selection_basis='opportunity-weighted June+July expanding-window validation log loss, B only',best_configs=best.to_dict('records')))
 metrics=[];comparisons=[];cal=[];predictions=te[K+['game_date','attempt']].copy();models={}
 for kind in CONFIGS:
  for block in ['B','C']:
   row=best[best.model.eq(kind)&best.block.eq(block)].iloc[0];params=CONFIGS[kind][int(row.config)];m,d=train(tr,kind,params,block=='C');x=d.transform(te);p=predict_x(m,x,kind);ci,cs=old.calibration(te.attempt.to_numpy(),p);models[(kind,block)]=(m,d,p);predictions[kind+'_'+block]=p
   size=len(m.b) if kind=='logistic' else m.tree_.node_count if kind=='tree' else sum(t.tree_.node_count for t in m.estimators_) if kind=='forest' else m.n_iter_*params['max_leaf_nodes']
   metrics.append(dict(model=kind,block=block,parameters=json.dumps(params),features=x.shape[1],size=size,size_units='coefficients' if kind=='logistic' else 'tree nodes' if kind in ['tree','forest'] else 'maximum total leaves',n=len(te),games=te.game_pk.nunique(),logloss=log_loss(te.attempt,p),brier=brier_score_loss(te.attempt,p),calibration_intercept=ci,calibration_slope=cs,predicted=p.mean(),observed=te.attempt.mean(),primary_model_class=kind==chosen))
   bins=pd.cut(p,[0,.001,.005,.01,.02,.05,.1,.2,.4,.7,1],include_lowest=True)
   for label,ix in pd.Series(np.arange(len(te))).groupby(bins,observed=True):cal.append(dict(model=kind,block=block,bin=str(label),n=len(ix),predicted=p[ix].mean(),observed=te.attempt.iloc[ix].mean()))
   print('TEST',kind,block,metrics[-1]['logloss'],flush=True)
  rr=prediction_intervals(te,te.attempt.to_numpy(),models[(kind,'B')][2],models[(kind,'C')][2],kind+'_B_to_C');comparisons += [dict(primary_model_class=kind==chosen,**r) for r in rr];save('prediction_metrics',metrics);save('prediction_comparisons',comparisons);save('prediction_calibration',cal);save('test_predictions',predictions)
 # Complete pitch-characteristic block perturbed together within held-out games.
 m,d,p=models[(chosen,'C')];x=d.transform(te);j=[i for i,n in enumerate(d.names) if n in PITCH or n.startswith('missing:') and n.split(':',1)[1] in PITCH or n.startswith('pitch_type_')];assert len(j)>0
 rng=np.random.default_rng(SEED);deltas=[];base=losses(te.attempt.to_numpy(),p);groups=list(te.groupby('game_pk').indices.values())
 for _ in range(20):
  perm=np.arange(len(te))
  for ix in groups:perm[ix]=rng.permutation(ix)
  xx=x.copy();xx[:,j]=x[perm][:,j];pp=predict_x(m,xx,chosen);deltas.append(losses(te.attempt.to_numpy(),pp)-base)
 dd=np.mean(deltas,axis=0);row=interval(dd.mean(),(dd-dd.mean())/len(dd),te);game=pd.DataFrame({'game':te.game_pk,'d':dd,'n':1}).groupby('game').sum();ix=rng.integers(0,len(game),(2000,len(game)));draw=game.d.to_numpy()[ix].sum(1)/game.n.to_numpy()[ix].sum(1);row['low']=min(row['low'],np.quantile(draw,.025));row['high']=max(row['high'],np.quantile(draw,.975));dump('pitch_group_importance',dict(model=chosen,features=[d.names[i] for i in j],repeats=20,loss_increase=row,permutation_repeat_sd=np.std(np.mean(deltas,axis=1),ddof=1),interpretation='Within-game predictive perturbation; correlated predictors prevent a unique-information or causal interpretation.'))
 print('Primary selected model class:',chosen,flush=True)
if __name__=='__main__':main()
