"""Re-evaluate affected saved quantities after numerical checks; no retuning."""
from common import *
from diagnostics import distances
from prediction import train,predict_x,CONFIGS
def main():
 q=load();d=q[q.role.eq('Defense')].reset_index(drop=True);te=d[d.game_date.ge('2026-08-01')].reset_index(drop=True);tr=d[d.game_date.lt('2026-08-01')].reset_index(drop=True);pred=pd.read_csv(R/'test_predictions.csv');assert pred[K].equals(te[K]);selected=json.loads((R/'prediction_selection.json').read_text())['chosen_baseline_class'];rows=[]
 for kind in CONFIGS:rows += [dict(primary_model_class=kind==selected,**r) for r in prediction_intervals(te,te.attempt.to_numpy(),pred[kind+'_B'].to_numpy(),pred[kind+'_C'].to_numpy(),kind+'_B_to_C')]
 save('prediction_comparisons',rows)
 selection=json.loads((R/'prediction_selection.json').read_text());choice=[a for a in selection['best_configs'] if a['model']==selected and a['block']=='C'][0];m,des=train(tr,selected,CONFIGS[selected][int(choice['config'])],True);x=des.transform(te);p=predict_x(m,x,selected);assert np.max(abs(p-pred[selected+'_C']))<1e-7
 jj=[i for i,n in enumerate(des.names) if n in PITCH or n.startswith('missing:') and n.split(':',1)[1] in PITCH or n.startswith('pitch_type_')];rng=np.random.default_rng(SEED);deltas=[];base=losses(te.attempt.to_numpy(),p);groups=list(te.groupby('game_pk').indices.values())
 for _ in range(20):
  perm=np.arange(len(te))
  for ix in groups:perm[ix]=rng.permutation(ix)
  xx=x.copy();xx[:,jj]=x[perm][:,jj];pp=predict_x(m,xx,selected);deltas.append(losses(te.attempt.to_numpy(),pp)-base)
 dd=np.mean(deltas,axis=0);row=interval(dd.mean(),(dd-dd.mean())/len(dd),te);game=pd.DataFrame({'game':te.game_pk,'d':dd,'n':1}).groupby('game').sum();ix=rng.integers(0,len(game),(2000,len(game)));draw=game.d.to_numpy()[ix].sum(1)/game.n.to_numpy()[ix].sum(1);row['low']=min(row['low'],np.quantile(draw,.025));row['high']=max(row['high'],np.quantile(draw,.975));dump('pitch_group_importance',dict(model=selected,features=[des.names[i] for i in jj],repeats=20,loss_increase=row,permutation_repeat_sd=np.std(np.mean(deltas,axis=1),ddof=1),interpretation='Within-game predictive perturbation; correlated predictors prevent a unique-information or causal interpretation.'))
 dist=pd.read_csv(R/'distributional_distances.csv');out=[]
 for _,rr in dist.iterrows():
  z=q.copy() if rr.comparison=='role' else d.copy();z['group']=z.role.eq('Defense').astype(int) if rr.comparison=='role' else z.exhausted;out.append({**rr.to_dict(),**distances(z,'group',rr.variable)})
 save('distributional_distances',out);print('Exact log-loss conventions, tied CDFs, and frozen selected predictions rechecked.',flush=True)
if __name__=='__main__':main()
