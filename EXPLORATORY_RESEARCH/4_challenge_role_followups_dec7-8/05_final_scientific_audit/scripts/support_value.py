"""Independent support reproduction and bounded descriptive value accounting."""
from baseline import *
def mask_for(q,drop=None,min_n=5,min_g=3,coarse=False):
 f=pd.DataFrame({'inning':q.inning,'count':q['count'],'stand':q.stand,'score':np.select([q.score_own.lt(-2),q.score_own.gt(2)],[-1,1],0),'band':pd.cut(q.M,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False),'bank':q.own_inventory,'game':q.game_pk})
 keys=['inning','count','stand','score','band']
 if coarse:
  f['inning']=(q.inning-1)//3;f['band']=pd.cut(q.M,[-np.inf,-1,1,np.inf],labels=False);keys=['inning','count','band']
 if drop:keys.remove(drop)
 g=f.groupby(keys+['bank'],observed=True).agg(n=('game','size'),games=('game','nunique')).unstack('bank').fillna(0)
 good=(g['n'][1]>=min_n)&(g['n'][2]>=min_n)&(g['games'][1]>=min_g)&(g['games'][2]>=min_g)
 keep=pd.MultiIndex.from_frame(f[keys]).isin(g.index[good])
 return keep,g,good
def summary(q,mask):
 s=q.loc[mask]
 return {'n':len(s),'games':s.game_pk.nunique(),'requests':int(s.attempt.sum()),'corrections':int(s.won_request.sum()),'request_per1000':1000*s.attempt.mean(),'correction_per1000':1000*s.won_request.mean(),'one_fraction':s.last.mean(),'count00_fraction':s['count'].eq('0-0').mean(),'M_gt1_fraction':s.M.gt(1).mean(),'borderline_fraction':s.M.abs().le(1).mean(),'mean_M':s.M.mean(),'mean_inning':s.inning.mean(),'mean_abs_score':s.score_own.abs().mean()}
def main():
 support=[];composition=[];cells=[];rep=[];bridges=[];raw=[]
 history=[]
 for role in ['Batter','Defense']:
  q=load(role);keep,g,good=mask_for(q);assert np.array_equal(keep,q.retained.to_numpy())
  original=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz');auth(original)
  for bank,s in original.groupby('own_inventory'):
   history.append({'role':role,'bank':bank,'n':len(s),'prior_failure_values':','.join(map(str,sorted(s.prior_failures.unique()))),'share_expected_prior_failure':s.prior_failures.eq(2-bank).mean()})
  variants=[('reference_5p_3g',{}),('same_cells_1p_1g',{'min_n':1,'min_g':1}),('same_cells_10p_5g',{'min_n':10,'min_g':5})]+[(f'drop_{v}',{'drop':v}) for v in ['inning','count','stand','score','band']]+[('coarse',{'coarse':True})]
  for label,kw in variants:
   m,gg,ok=mask_for(q,**kw);r=summary(q,m)
   r.update({'role':role,'rule':label,'observed_cells':len(gg),'qualified_cells':int(ok.sum()),'pitch_coverage':m.mean(),'request_coverage':q.loc[m,'attempt'].sum()/q.attempt.sum(),'correction_coverage':q.loc[m,'won_request'].sum()/q.won_request.sum()});support.append(r)
  support.append({'role':role,'rule':'continuous_full_cohort','pitch_coverage':1,'request_coverage':1,'correction_coverage':1,**summary(q,np.ones(len(q),bool))})
  cell=g.copy();cell.columns=['_'.join(map(str,v)) for v in cell.columns];cell=cell.reset_index();cell['qualified']=good.to_numpy();cell['role']=role;cells.append(cell)
  for label,m in [('retained',keep),('excluded',~keep),('all',np.ones(len(q),bool))]:
   composition.append({'role':role,'dimension':'overall','group':'all','target':label,**summary(q,m)})
   for dim in ['count','region','edge','own_inventory','inning']:
    for value,idx in q.groupby(dim).groups.items():
     mm=m & q.index.isin(idx);composition.append({'role':role,'dimension':dim,'group':str(value),'target':label,**summary(q,mm)})
  w=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz');assert q[KEY].equals(w[KEY])
  src=pd.read_csv(ROOT/'ABS_METHODS_AUDIT_2026_12_08/results/primary_results.csv');vals={}
  for method,ww in [('raw',np.ones(len(q))),('overlap_geometry',w.weight.to_numpy())]:
   for bank in [1,2]:
    z=q.own_inventory.eq(bank).to_numpy();den=ww[z].sum()
    for event in ['attempt','won_request']:vals[(method,bank,event)]=ww[z]@q.loc[z,event]/den
   r1=vals[(method,1,'attempt')];r2=vals[(method,2,'attempt')];c1=vals[(method,1,'won_request')];c2=vals[(method,2,'won_request')]
   for outcome,value in [('request_difference',1000*(r1-r2)),('yield_difference',1000*(c1-c2)),('success_difference',100*(c1/r1-c2/r2))]:
    ref=src[(src.role==role)&(src.method==method)&(src.outcome==outcome)].iloc[0];assert abs(value-ref.estimate)<1e-9
    rep.append({'role':role,'method':method,'outcome':outcome,'estimate':value,'source_ci_low':ref.ci_low,'source_ci_high':ref.ci_high,'point_estimate_reproduced':True,'interval_status':'previous audit interval reused'})
   if method=='raw':
    v=np.array([r1,r2,r1-r2,r1/r2]);n=len(q);a=[]
    for bank,rate in [(1,r1),(2,r2)]:
     m=q.own_inventory.eq(bank).to_numpy();a.append(m*(q.attempt.to_numpy()-rate)/m.sum())
    a1,a2=a;a=np.column_stack([a1,a2,a1-a2,a1/r2-a2*r1/r2**2])
    for name,row in zip(['p_one','p_two','difference','ratio'],intervals(v,a,q)):raw.append({'role':role,'quantity':name,**row})
  full=1000*(vals[('overlap_geometry',1,'won_request')]-vals[('overlap_geometry',2,'won_request')]);sv=[]
  for bank in [1,2]:
   m=keep&q.own_inventory.eq(bank).to_numpy();ww=w.weight.to_numpy()[m];sv.append(ww@q.loc[m,'won_request']/ww.sum())
  restricted=1000*(sv[0]-sv[1]);ref=pd.read_csv(ROOT/'ABS_METHODS_AUDIT_2026_12_08/results/paired_target_changes.csv').query('role == @role').iloc[0];assert abs((restricted-full)-ref.estimate)<1e-9
  bridges.append({'role':role,'full':full,'restricted_fixed_fit':restricted,'target_shift':restricted-full,'shift_ci_low':ref.ci_low,'shift_ci_high':ref.ci_high,'scope':'original OW correction-yield; per1000; fixed fit; CIs reused'})
 save('support_ladder',support);save('support_composition',composition);save('support_cells',pd.concat(cells));save('primary_reproduction',rep);save('target_bridge',bridges);save('raw_request_estimates',raw)
 save('inventory_history_identification',history)
 events=pd.read_csv(ROOT/'abs_poster_final/tables/cell_audit.csv');sparsity=[]
 for role,g in events.groupby('role'):
  s=g[g.reason.eq('Retained')];assert len(s)==(661 if role=='Batter' else 916)
  sparsity.append({'role':role,'qualified_cells':len(s),'median_min_bank_n':s[['n1','n2']].min(axis=1).median(),'fraction_cells_zero_requests_both':((s.requests1+s.requests2)==0).mean(),'fraction_cells_zero_corrections_both':((s.corrections1+s.corrections2)==0).mean(),'median_min_bank_corrections':s[['corrections1','corrections2']].min(axis=1).median()})
 save('retained_cell_event_sparsity',sparsity)
 # Existing training-fitted calibration and run-value table, aligned to the exact cohort.
 ev=pd.read_pickle(ROOT/'ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/data/calibrated_probabilities.pkl.gz')
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');allowed=set(s.loc[s.split.isin(['training','exploration']),'game_pk']);reserved=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert set(ev.game_pk)<=allowed and not set(ev.game_pk)&reserved
 assert not ev.duplicated(KEY+['role']).any()
 value=[];scenarios=[];missing=[];contrasts=[]
 for role in ['Batter','Defense']:
  q=load(role);a=q.merge(ev[KEY+['role','B_run','p_sigma0','p_iso0','p_iso1','p_iso2','review_supported']],on=KEY+['role'],validate='one_to_one',how='left');assert a.B_run.notna().all();auth(a)
  assert np.isfinite(a.B_run).all() and a.B_run.ge(0).all()
  a['phase']=pd.cut(a.inning,[0,3,6,9],labels=['1-3','4-6','7-9']);a['potential']=a.M.gt(1)&a.attempt.eq(0)
  a['burden']=a.p_iso0*a.B_run*a.potential
  missing.append({'role':role,'matched':len(a),'unmatched':int(a.B_run.isna().sum()),'unsupported_review_transport':int((~a.review_supported).sum())})
  for dimension in ['overall','phase','count','edge','region']:
   work=a.assign(overall='all') if dimension=='overall' else a
   for (group,bank),g in work.groupby([dimension,'own_inventory'],observed=True):
    z=g.potential;v=g.loc[z,'B_run'];value.append({'role':role,'dimension':dimension,'group':str(group),'bank':bank,'n':len(g),'games':g.game_pk.nunique(),'favorable_n':int(g.M.gt(1).sum()),'potential_unchallenged':int(z.sum()),'potential_rate_per1000':1000*z.mean(),'mean_B_potential':v.mean(),'median_B_potential':v.median(),'sum_pB_potential':g.burden.sum(),'pB_per1000_opportunities':1000*g.burden.mean(),'note':'modeled potential, not official errors or realized lost runs'})
  for bank in [1,2]:
   m=a.own_inventory.eq(bank);v=a.loc[m,'burden'].mean();inf=m*(a.burden-v)/m.sum();ci=intervals([1000*v],(1000*inf.to_numpy())[:,None],a)[0];contrasts.append({'role':role,'bank':bank,'quantity':'modeled_pB_burden_per1000',**ci})
  m=a.own_inventory.eq(1);n=a.own_inventory.eq(2);v1=a.loc[m,'burden'].mean();v2=a.loc[n,'burden'].mean();inf=m*(a.burden-v1)/m.sum()-n*(a.burden-v2)/n.sum();contrasts.append({'role':role,'bank':'one_minus_two','quantity':'modeled_pB_burden_per1000',**intervals([1000*(v1-v2)],(1000*inf.to_numpy())[:,None],a)[0]})
  for pc in ['p_sigma0','p_iso0','p_iso1','p_iso2']:
   for cost in [0,.05,.20,.40]:
    for (phase,bank),g in a.groupby(['phase','own_inventory'],observed=True):
     p=g[pc];benefit=p*g.B_run-(1-p)*cost;z=g.attempt.eq(0)&benefit.gt(1e-12);scenarios.append({'role':role,'phase':str(phase),'bank':bank,'probability':pc,'future_cost':cost,'n':len(g),'positive_unchallenged':int(z.sum()),'positive_unchallenged_per1000':1000*z.mean(),'positive_local_EV_per1000':1000*(np.maximum(benefit,0)*g.attempt.eq(0)).mean(),'scope':'fixed-cost local scenario; no replay; no player information validation'})
 save('potential_value',value);save('potential_value_intervals',contrasts);save('value_scenarios',scenarios);save('value_join',missing)
 print('Support, estimates and bridge reproduced; value accounting complete.',flush=True)
if __name__=='__main__':main()
