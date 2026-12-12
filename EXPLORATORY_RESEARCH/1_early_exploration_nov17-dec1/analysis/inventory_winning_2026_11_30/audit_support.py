"""Audit frozen reference contexts; no outcome-based selection or new fits."""
from common import *
from analyze import features
from scipy.optimize import linprog
from scipy.special import expit
import sqlite3

def main():
 l=pd.read_csv(OUT/'landmarks.csv');grid=pd.read_csv(OUT/'reference_probability_grid.csv');rows=[];ranges=[]
 for r in grid.itertuples(index=False):
  row=dict(home_inventory=r.home_inventory,home_margin=r.home_margin,count_supported=r.supported)
  for split in ['training','exploration']:
   z=l[l.landmark.eq(7)&l.home_sign.eq(1)&l.opp_inventory.eq(2)&l.inventory.eq(r.home_inventory)&l.margin.eq(r.home_margin)&l.split.eq(split)]
   cols=['prior_strength_diff','delivered_diff','opportunity_diff'];X=z[cols].to_numpy(float)
   if len(z):
    scale=np.maximum(np.max(abs(X),axis=0),1e-6);A=np.vstack([np.ones(len(z)),(X/scale).T]);res=linprog(np.zeros(len(z)),A_eq=A,b_eq=[1,0,0,0],bounds=(0,None),method='highs');ok=res.success
    ra=dict(split=split,inventory=r.home_inventory,margin=r.home_margin)
    for i,c in enumerate(cols):ra[c+'_min']=X[:,i].min();ra[c+'_max']=X[:,i].max()
    ra['reference_zero_in_all_marginal_ranges']=bool(np.all(X.min(axis=0)<=0)&np.all(X.max(axis=0)>=0));ranges.append(ra)
   else:ok=False
   row[split+'_reference_in_observed_context_hull']=bool(ok)
  row['figure_supported']=bool(row['count_supported'] and row['training_reference_in_observed_context_hull'] and row['exploration_reference_in_observed_context_hull']);rows.append(row)
 support=pd.DataFrame(rows);save('reference_context_range_audit',pd.DataFrame(ranges));save('reference_joint_context_support',support)
 final=grid.merge(support[['home_inventory','home_margin','figure_supported']],on=['home_inventory','home_margin'],validate='one_to_one');save('final_figure_points',final)
 a=grid[grid.home_margin.eq(0)].set_index('home_inventory');betas=np.load(OUT/'bootstrap_coefficients_7_B.npy');contrasts=[]
 for inv in [0,1]:
  q=pd.DataFrame([dict(home_sign=1,margin=0,prior_strength_diff=0,delivered_diff=0,opportunity_diff=0,inventory=k,opp_inventory=2,elapsed_zero_diff=0) for k in [inv,2]])
  x,_=features(q,'B');vals=100*(expit(x@betas.T)[0]-expit(x@betas.T)[1])
  contrasts.append(dict(own_inventory=inv,reference_own_inventory=2,opponent_inventory=2,margin=0,point_difference_pp=100*(a.loc[inv,'pB']-a.loc[2,'pB']),fit_lo95_pp=np.quantile(vals,.025),fit_hi95_pp=np.quantile(vals,.975),training_games=int(a.loc[inv,'training_games']),exploration_games=int(a.loc[inv,'exploration_games']),comparison_training_games=int(a.loc[2,'training_games']),comparison_exploration_games=int(a.loc[2,'exploration_games'])))
 save('supported_tie_inventory_contrasts',pd.DataFrame(contrasts))
 # Additional qualitative endpoint audit, limited to already-authorized IDs.
 ends=pd.read_csv(OUT/'game_endings_audit.csv');z=ends[ends.complete&~ends.terminal_by_baseball];_,yes,no=split_sets();er=[]
 sql="SELECT des FROM pitches WHERE year=2026 AND game_type='R' AND game_pk=? AND at_bat_number=? AND pitch_number=?"
 with sqlite3.connect((ROOT/'Data/MLB.sqlite').as_uri()+'?mode=ro',uri=True) as c:
  c.execute('PRAGMA query_only=ON')
  for x in z.itertuples(index=False):
   assert x.game_pk in yes and x.game_pk not in no
   val=c.execute(sql,(int(x.game_pk),int(x.at_bat_number),int(x.pitch_number))).fetchone()[0]
   er.append(dict(game_pk=x.game_pk,at_bat_number=x.at_bat_number,pitch_number=x.pitch_number,description_text=val,final_wp_endpoint=x.last_wp_endpoint))
 save('endpoint_only_endings_text_audit',pd.DataFrame(er));dump('endpoint_text_query_ledger.json',dict(sql=sql,params=z[KEY].astype(int).values.tolist(),rows=len(er)))
 dump('implementation_notes.json',dict(substantive_model_changes=False,notes=[
 'After the frozen count screen, the same reference context was checked against observed continuous-covariate combinations. Six count-supported grid points are outside a training-cell covariate hull and are omitted from the figure. No outcomes or model performance selected points; no model refit or coefficient changed. Nine points remain, including all three tied-score inventory comparisons.',
 'Eight 2026 endings rely on the stored0/1 final expectancy endpoint rather than a standard final-out event. Three have hit descriptions recording a runner thrown out; five are truncated plate appearances with terminal endpoints. The database has no independent official-final-status column. Three other endpoints cannot certify completion and remain quarantined.',
 'Final leakage audit corrected the baseline past-call counter: it previously inherited a whole-game position-player proxy. It now counts strictly past ordinary original calls without that proxy. The same fixed seven fits and bootstraps were rerun; no penalty, score basis or inventory specification changed. Twenty-eight landmark counters and480 called records were affected. Superseded outputs and original primary values are archived as implementation history, not as an alternative selected result.'
 ]))
 preserve();print(json.dumps(dict(count_supported=int(grid.supported.sum()),figure_supported=int(support.figure_supported.sum()),endpoint_only_games=len(er))),flush=True)

if __name__=='__main__':main()
