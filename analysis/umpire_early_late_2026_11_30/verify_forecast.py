"""Independent arithmetic, cohort, split and history-timing verification; no fits."""
from audit import *
from scipy.special import expit,logit,xlogy
import joblib
from forecast import encode,NUM,CAT,PARAM,SEED

def main():
 checks=[]
 def ck(name,ok):
  assert ok,name;checks.append(dict(check=name,passed=bool(ok)))
 def close(a,b):return np.allclose(a,b,rtol=1e-10,atol=1e-12,equal_nan=True)
 m=json.loads((OUT/'source_manifest.json').read_text());d=json.loads((OUT/'forecast_decision.json').read_text())
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 allowed=set(split.loc[split.split.isin(['training','exploration']),'game_pk']);reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 ck('Authorized cache hash unchanged',sha(m['cache'])==m['cache_sha256'])
 p=pd.read_pickle(m['cache']);ck('Cache includes only1942 allowed games and zero protected games',set(p.game_pk)==allowed and not set(p.game_pk)&reserved)
 valid=p.description.isin(CALLED)&p.human_call.isin(['B','S'])&p.inning.between(1,9)&p.pitch_type.ne('PO')&np.isfinite(p[['plate_x','plate_z','sz_bot','sz_top']]).all(axis=1)&p.sz_bot.gt(0)&p.sz_top.gt(p.sz_bot)
 p=p.loc[valid].copy();p['margin']=(p.bat_score-p.fld_score).clip(-8,8);p['month']=pd.to_datetime(p.game_date).dt.month
 tr=p[p.split.eq('training')];te=p[p.split.eq('exploration')]
 l=pd.read_pickle(OUT/'exploration_later_predictions.pkl.gz');e=pd.read_pickle(OUT/'exploration_early_predictions.pkl.gz');t=pd.read_pickle(OUT/'training_crossfit_predictions.pkl.gz')
 ck('Exact ordinary-call cohort counts',len(p)==294063 and len(tr)==91126 and len(te)==202937)
 ck('Exploration later cohort exactly matches valid4-9 keys',len(l)==132733 and set(map(tuple,l[KEY].to_numpy()))==set(map(tuple,te.loc[te.inning.ge(4),KEY].to_numpy())))
 ck('All1339 exploration games have early and late observations',e.game_pk.nunique()==1339 and set(e.game_pk)==set(l.game_pk))
 ck('History contains only innings1-3; outcomes only4-9',e.inning.between(1,3).all() and l.inning.between(4,9).all() and len(e)==70204)
 ck('Training and exploration games disjoint',not set(t.game_pk)&set(l.game_pk) and t.game_pk.nunique()==603)
 ck('Each training game belongs to exactly one held-out fold',t.groupby('game_pk').fold.nunique().eq(1).all() and set(t.fold)==set(range(5)))
 joined=l.merge(te[KEY+['human_call']],on=KEY,validate='one_to_one')
 ck('Outcome is original human call, not final ABS ruling',joined.y.eq(joined.human_call.eq('S').astype(int)).all())
 forbidden={'ordinary','possible_position_pitcher','game_pk','final_call','final_human_call','review','is_overturned','post_bat_score','umpire'}
 ck('Features exclude future flags, final rulings, game identity and outcomes',not set(NUM+CAT)&forbidden and d['numeric_features']==NUM and d['categorical_features']==CAT)
 ck('One fixed specification with five crossfits and one final fit',d['baseline_fits']==6 and d['model_specifications']==1 and d['parameters']==PARAM)
 ck('Protocol file unchanged since prediction fit',sha(HERE/'prediction_protocol.json')==d['protocol_sha256'])
 bundle=joblib.load(OUT/'baseline_model.joblib');_,z,maps=encode(tr,te)
 pa=bundle['model'].predict_proba(z)[:,1]
 predicted=te[KEY].copy();predicted['fresh_pA']=pa
 j=l.merge(predicted,on=KEY,validate='one_to_one')
 ck('Saved baseline predictions reproduce from final model',close(j.pA,j.fresh_pA) and maps==bundle['categories'])
 s=pd.read_csv(OUT/'early_game_signal.csv')
 def summary(f):
  f=f[f.inning.le(3)].copy();f['r']=f.y-f.pA;f['info']=f.pA*(1-f.pA)
  return f.groupby('game_pk').agg(r=('r','sum'),information=('info','sum'),early_n=('y','size'))
 ts=summary(t);es=summary(e);mu=float(ts.r.sum()/ts.information.sum())
 tau=max(0,float((((ts.r-mu*ts.information)**2-ts.information).sum()/(ts.information**2).sum())))
 ck('Shrinkage hyperparameters reproduce using training early calls only',close(mu,d['mu']) and close(tau,d['tau2']))
 es['a']=tau*(es.r-mu*es.information)/(1+tau*es.information)
 j=l.join(es[['a']],on='game_pk')
 ck('Frozen offsets use exploration early calls only',close(j.offset,j.a) and l.groupby('game_pk').offset.nunique().eq(1).all())
 ck('Updated predictions reproduce fixed coefficient1 formula',close(l.pB,expit(logit(l.pA)+l.offset)))
 ck('All probabilities finite and strictly within0-1',np.isfinite(l[['pA','pB']]).all().all() and l[['pA','pB']].gt(0).all().all() and l[['pA','pB']].lt(1).all().all())
 for name in ['A','B']:
  yy=l.y.to_numpy();pp=l['p'+name].to_numpy()
  ck(name+' saved losses independently reproduce',close(l['ll'+name],-xlogy(yy,pp)-xlogy(1-yy,1-pp)) and close(l['bs'+name],(yy-pp)**2))
 metrics=pd.read_csv(OUT/'forecast_results_table.csv')
 games=np.array(sorted(l.game_pk.unique()));rng=np.random.default_rng(SEED+1);draws=rng.integers(0,len(games),size=(2000,len(games)))
 for target,f in [('all_later_calls',l),('baseline_borderline_p0.1_0.9',l[l.pA.between(.1,.9)])]:
  for metric in ['ll','bs']:
   g=f.groupby('game_pk').agg(n=('y','size'),a=(metric+'A','sum'),b=(metric+'B','sum')).reindex(games,fill_value=0)
   row=metrics[metrics.target.eq(target)&metrics.metric.eq(metric)].iloc[0]
   boot=(g.a.to_numpy()-g.b.to_numpy())[draws].sum(axis=1)/g.n.to_numpy()[draws].sum(axis=1)
   ck(target+' '+metric+' paired game CI and metrics reproduce',close(row.baseline,g.a.sum()/g.n.sum()) and close(row.early_history,g.b.sum()/g.n.sum()) and close([row.ci_low,row.ci_high],np.quantile(boot,[.025,.975])))
 cells=pd.read_csv(OUT/'spatial_common_support_cells.csv');sg=pd.read_csv(OUT/'spatial_standardized_game_metrics.csv').set_index('game_pk').reindex(games)
 ck('Common support retains14715 later pitches, all1339 games, with unit game weights',cells.n.sum()==14715 and cells.game_pk.nunique()==1339 and close(cells.groupby('game_pk').w.sum(),1))
 for metric in ['ll','bs']:
  row=metrics[metrics.target.eq('early_location_standardized')&metrics.metric.eq(metric)].iloc[0]
  diff=sg[metric+'A'].to_numpy()-sg[metric+'B'].to_numpy();ci=np.quantile(diff[draws].mean(axis=1),[.025,.975])
  ck('Spatial '+metric+' point estimate and game CI reproduce',close(row.gain,diff.mean()) and close([row.ci_low,row.ci_high],ci))
 ck('Unresolved identity criterion is explicitly a no-go',not d['identity_control_available'] and not d['go'])
 st=Path(m['database']).stat();ck('SQLite unchanged since data audit',st.st_size==m['size'] and st.st_mtime_ns==m['mtime_ns'])
 ck('2621 previous artifacts preserved',preserve()==2621)
 save('forecast_verification_checks',pd.DataFrame(checks));print(f'{len(checks)}/{len(checks)} forecast checks passed',flush=True)

if __name__=='__main__':main()
