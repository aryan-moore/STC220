from core import *
from analysis import targets
from scipy.special import logit
def main():
 q=load();f=fit(q);ws,g,keep,target=targets(q);rows=[]
 for label,w in ws.items():
  names,v,der=components(f,w);b0,b1,d0,d1=v[:4];grad=der[:,3]/(d1*(1-d1))-der[:,2]/(d0*(1-d0))-der[:,1]/(b1*(1-b1))+der[:,0]/(b0*(1-b0));value=logit(d1)-logit(d0)-logit(b1)+logit(b0);r=prev.interval(value,f.influence(grad),q);rows.append(dict(method='Regression_'+label,quantity='marginal_OR_ratio',estimate=np.exp(value),low=np.exp(r['low']),high=np.exp(r['high'])))
 for role in ['Batter','Defense']:
  grad=np.zeros(len(f.b));grad[f.d.names.index('last')]=1
  if role=='Defense':grad[f.d.names.index('role_last')]=1
  r=prev.interval(grad@f.b,f.influence(grad),q);rows.append(dict(method=role,quantity='conditional_inventory_OR',estimate=np.exp(grad@f.b),low=np.exp(r['low']),high=np.exp(r['high'])))
 j=f.d.names.index('role_last');grad=np.zeros(len(f.b));grad[j]=1;raw=(f.x@cho_solve(f.cf,grad))*(f.y-f.p);qq=q.copy();qq['common_mask']=keep;qq['abs_influence']=abs(raw);qq['margin_region']=np.select([q.M.lt(-1),q.M.le(1)],['Call-favoring','Borderline'],default='Favorable');qq['game_phase']=np.select([q.inning.le(3),q.inning.le(6)],['1–3','4–6'],default='7–9');selection=[]
 for groupcols in [['role','own_inventory','margin_region'],['role','count'],['role','game_phase']]:
  for key,z in qq.groupby(groupcols,observed=True):
   if not isinstance(key,tuple):key=(key,)
   zz=z[z.common_mask];selection.append(dict(grouping='+'.join(groupcols),**dict(zip(groupcols,key)),n=len(z),requests=z.attempt.sum(),retained_n=len(zz),retained_requests=zz.attempt.sum(),event_retention=zz.attempt.sum()/max(z.attempt.sum(),1),abs_score_influence=z.abs_influence.sum(),retained_abs_score_influence=zz.abs_influence.sum(),influence_retention=zz.abs_influence.sum()/max(z.abs_influence.sum(),1e-20)))
 save('context_support_influence',selection)
 for label in ['full_role','shared_grid']:
  a=np.load(V/f'bayesian_probability_{label}.npz')['draws'];value=np.exp(logit(a[:,3])-logit(a[:,2])-logit(a[:,1])+logit(a[:,0]));rows.append(dict(method='Bayesian_completion_'+label,quantity='marginal_OR_ratio',estimate=np.median(value),low=np.quantile(value,.025),high=np.quantile(value,.975)))
 a=np.load(V/'empirical_probability_draws.npz');draw=a['draws'];types=a['types'];logs=logit(draw[:,3])-logit(draw[:,2])-logit(draw[:,1])+logit(draw[:,0]);ep=pd.read_csv(T/'empirical_probability_effects.csv').set_index('quantity');value=logit(ep.loc['def_one','estimate'])-logit(ep.loc['def_two','estimate'])-logit(ep.loc['bat_one','estimate'])+logit(ep.loc['bat_two','estimate']);se=max(logs[types==typ].std(ddof=1) for typ in ['game','game_team']);rows.append(dict(method='Empirical_shared_fixed',quantity='marginal_OR_ratio',estimate=np.exp(value),low=np.exp(value-t.ppf(.975,29)*se),high=np.exp(value+t.ppf(.975,29)*se)))
 save('scale_decomposition',rows)
 # Additional repeated-batter/participant inference audit; no model or null changes.
 names,vals,der=components(f,ws['full_role']);gg=np.zeros(len(f.b));gg[f.d.names.index('role_last')]=1;gr=der[:,names.index('RR_ratio')]/vals[names.index('RR_ratio')];aa=f.influence(np.column_stack([gg,gr]));game=prev.covariance(aa,q,['game_pk']);extra=[]
 for col in ['batter','actor']:
  cv=game+prev.covariance(aa,q,[col])-prev.covariance(aa,q,['game_pk',col]);extra.append(dict(cluster='game_'+col,conditional_logOR_se=np.sqrt(max(cv[0,0],0)),marginal_logRRratio_se=np.sqrt(max(cv[1,1],0))))
 save('additional_player_dependence',extra)
 # Verify the computationally efficient participant block solver on real game data.
 ids=q.game_pk.drop_duplicates().head(20);small=q[q.game_pk.isin(ids)].reset_index(drop=True);d=Participants(small,Design(small));sfit=fit(small,design=d);probe=np.sin(np.arange(len(sfit.b)));u=sfit.solve_hessian(probe);eta=sfit.A@u[:sfit.k]+u[sfit.k:][sfit.codes];w=sfit.p*(1-sfit.p);hu=np.r_[sfit.A.T@(w*eta),np.bincount(sfit.codes,weights=w*eta,minlength=sfit.Z.shape[1])]+sfit.d.pen*u;error=float(max(abs(hu-probe)));assert error<1e-7
 dump('participant_solver_check',dict(actual_games=len(ids),n=len(small),parameters=len(sfit.b),hessian_solve_max_error=error,gradient=sfit.gradient,same_logistic_objective=True))
 print(pd.DataFrame(rows).to_string(index=False),flush=True)
if __name__=='__main__':main()
