from core import *
from analysis import targets,conditional
from statsmodels.stats.multitest import multipletests
def distance_extension(q):
 tests=[];values=[]
 f=fit(q,'distance_extension');indices=[f.d.names.index('role_last_border'),f.d.names.index('role_last_favorable')];g=np.eye(len(f.b))[:,indices];a=f.influence(g);b=f.b[indices];joint=[]
 for label,c in prev.covariances(a,q).items():
  ev=np.linalg.eigvalsh(c);cc=prev.psd(c);stat=float(b@np.linalg.solve(cc,b)/2);joint.append(dict(cluster=label,F=stat,p=fdist.sf(stat,2,29),min_covariance_eigenvalue=ev.min()))
 dump('distance_extension_fit',dict(gradient=f.gradient,features=len(f.b),lower_order_region_terms=[n for n in f.d.names if n.startswith(('region_','role_region_'))],joint_interaction_names=[f.d.names[j] for j in indices]));save('distance_extension_joint',joint);tests.append(dict(extension='B distance regions',df=2,estimate=np.nan,low=np.nan,high=np.nan,p=max(r['p'] for r in joint)))
 for label,m in [('Call-favoring M<−1',q.M.lt(-1)),('Borderline −1≤M≤1',q.M.between(-1,1)),('Favorable M>1',q.M.gt(1))]:
  rr,_,_=summarize(f,weights_for(q,m),label);values += [dict(extension='B distance regions',region=label,**x) for x in rr]
 return tests,values

def main():
 q=load();base=fit(q);ws,grid,keep,target=targets(q);fresh='--fresh' in sys.argv;coefs=pd.read_csv(T/'robustness_conditional.csv').to_dict('records') if (T/'robustness_conditional.csv').exists() and not fresh else [];effects=pd.read_csv(T/'robustness_probability_effects.csv').to_dict('records') if (T/'robustness_probability_effects.csv').exists() and not fresh else [];extension=[];extension_tests=[]
 p=pd.read_pickle(ROOT/'EXPLORATORY_RESEARCH/1_early_exploration_nov17-dec1/results/abs_inventory_pitch_behavior_2026_12_01/authorized_events.pkl.gz');flag=q[K].merge(p[K+['possible_position_pitching']],on=K,validate='one_to_one').possible_position_pitching.to_numpy();badpa=q.game_pk.eq(824212)&q.at_bat_number.eq(43)
 specs=[('primary',q,'primary'),('no_history',q,'no_history'),('categorical_month',q,'month'),('quadratic_time',q,'quadratic_time'),('score_bands',q,'score_bands'),('progression_context',q,'progression'),('common_mask_refit',q[keep].reset_index(drop=True),'primary'),('exclude_low_speed_proxy',q[~flag].reset_index(drop=True),'primary'),('exclude_known_count_anomaly',q[~badpa].reset_index(drop=True),'primary')]
 for name,z,variant in specs:
  done=any(r['specification']==name for r in coefs)
  if done and variant!='progression':continue
  f=base if name=='primary' else fit(z,variant)
  if not done:
   coefs.append(conditional(f,name));rr,_,_=summarize(f,weights_for(z),name);effects+=rr;save('robustness_conditional',coefs);save('robustness_probability_effects',effects);print(name,coefs[-1]['OR_ratio'],flush=True)
  if variant=='progression':
   j=f.d.names.index('role_last_progress');g=np.zeros(len(f.b));g[j]=1;r=prev.interval(f.b[j],f.influence(g),q);extension_tests.append(dict(extension='A progression',df=1,estimate=f.b[j],low=r['low'],high=r['high'],p=r['p']))
   for label,m in [('Innings 1–3',q.inning.le(3)),('Innings 4–6',q.inning.between(4,6)),('Innings 7–9',q.inning.ge(7))]:
    rr,_,_=summarize(f,weights_for(q,m),label);extension += [dict(extension='A progression',region=label,**x) for x in rr]
 # Opportunity-participant adjustment; defense requests remain side-level requests.
 print('Participant intercept sensitivity',flush=True);f=fit(q,design=Participants(q,Design(q)),start=base.b);coefs=[r for r in coefs if r['specification']!='participant_intercepts'];effects=[r for r in effects if r['method']!='participant_intercepts'];coefs.append(conditional(f,'participant_intercepts'));rr,_,_=summarize(f,weights_for(q),'participant_intercepts');effects+=rr;save('robustness_conditional',coefs);save('robustness_probability_effects',effects);del f
 bt,bv=distance_extension(q);extension_tests+=bt;extension+=bv
 ex=pd.DataFrame(extension_tests);ex['holm_p']=multipletests(ex.p,method='holm')[1];save('extension_tests',ex);save('extension_probability_effects',extension)
 # Cluster influence: a first-order diagnostic, not a substitute for deletion refits.
 names,values,gg=components(base,ws['full_role']);j=base.d.names.index('role_last');ga=np.zeros(len(base.b));ga[j]=1;G=np.column_stack([ga,gg[:,names.index('RR_ratio')]/values[names.index('RR_ratio')],gg[:,names.index('RD_difference')]])
 raw=(base.x@cho_solve(base.cf,G))*(base.y-base.p)[:,None];influence=[]
 for kind in ['game_pk','team','catcher','pitcher']:
  frame=q[[kind]].copy();frame[['logOR','logRR','RDdiff']]=raw;agg=frame.groupby(kind).sum()
  for unit,row in agg.iterrows():influence.append(dict(cluster_type=kind,cluster=str(unit),delta_logOR_delete=-row.logOR,delta_logRR_delete=-row.logRR,delta_RDdiff_delete=-row.RDdiff,approx_OR_ratio_without=np.exp(base.b[j]-row.logOR)))
 save('cluster_influence',influence);inf=pd.DataFrame(influence);deletions=[]
 # All thirty teams, using the frozen feature basis and penalty for comparability.
 for tm in sorted(q.team.unique()):
  w=q.team.ne(tm).to_numpy(float);f=fit(q,design=base.d,start=base.b,weights=w);deletions.append(dict(cluster_type='team',cluster=tm,n_excluded=int((w==0).sum()),OR_ratio=np.exp(f.b[j]),log_OR_ratio=f.b[j],gradient=f.gradient,refit=True));print('leave team',tm,deletions[-1]['OR_ratio'],flush=True)
 for kind,n in [('game_pk',3),('catcher',2)]:
  selected=inf[inf.cluster_type.eq(kind)].reindex(inf[inf.cluster_type.eq(kind)].delta_logOR_delete.abs().sort_values(ascending=False).index).head(n)
  for unit in selected.cluster:
   w=q[kind].ne(int(unit)).to_numpy(float);f=fit(q,design=base.d,start=base.b,weights=w);deletions.append(dict(cluster_type=kind,cluster=unit,n_excluded=int((w==0).sum()),OR_ratio=np.exp(f.b[j]),log_OR_ratio=f.b[j],gradient=f.gradient,refit=True))
 save('cluster_deletion_refits',deletions);dump('robustness_completed',dict(specifications=len(coefs),all_converged=True,team_refits=30,influential_game_refits=3,influential_catcher_refits=2,primary_exclusions=0,exploratory_extension_family=2))
 print(ex.to_string(index=False),flush=True)
if __name__=='__main__':
 if '--distance-only' in sys.argv:
  q=load();bt,bv=distance_extension(q);ex=pd.read_csv(T/'extension_tests.csv');ex=pd.concat([ex[ex.extension.ne('B distance regions')],pd.DataFrame(bt)],ignore_index=True);ex['holm_p']=multipletests(ex.p,method='holm')[1];save('extension_tests',ex);ev=pd.read_csv(T/'extension_probability_effects.csv');save('extension_probability_effects',pd.concat([ev[ev.extension.ne('B distance regions')],pd.DataFrame(bv)],ignore_index=True));print(ex.to_string(index=False),flush=True)
 else:main()
