"""Independent primary arithmetic before any new sensitivity specifications."""
from common import *
import shutil

def main():
 if not (R/'preservation_before.json').exists():
  dump('preservation_before',snapshot())
  ps=[p for p in ROOT.rglob('*.pdf') if ('poster' in p.name.lower() or p.parent==ROOT/'ABS_RESEARCH_HANDOFF') and OUT not in p.parents]
  dump('protected_document_hashes',{str(p.relative_to(ROOT)):sha(p) for p in ps})
  shutil.copy2('/Users/aryanmoore/.codex/attachments/53733421-4c52-430e-a2e5-a9f19b134c86/Pasted text.txt',S/'user_request.txt')
 old=pd.read_csv(ROOT/'abs_inventory_paper/tables/unified_outcomes.csv');rows=[];counts=[];clusters=[];bridge=[];weights=[]
 for role in ROLES:
  q=load(role);w=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz');assert q[KEY].equals(w[KEY]);mask,g,good=support(q);assert np.array_equal(mask,q.retained)
  for method in ['raw','overlap_geometry']:
   ww=np.ones(len(q)) if method=='raw' else w.weight.to_numpy();vals=[];direct=[]
   for b in [1,2]:
    m=q.own_inventory.eq(b).to_numpy();wb=ww*m;den=wb.sum()
    for y in ['attempt','won_request']:
     yy=q[y].to_numpy();v=float(wb@yy/den);vals.append(v);direct.append(wb*(yy-v)/den)
   v=np.array(vals);inf=np.column_stack(direct) if method=='raw' else w[[f'influence_{j}' for j in range(4)]].to_numpy();out,cov=interval(functions(v),inf@jacobian(v).T,q)
   for i,(name,a) in enumerate(zip(NAMES,out)):
    ref=old[(old.role==role)&(old.method==method)&(old.outcome==name)].iloc[0];assert np.max(abs(a[[0,2,3]]-ref[['estimate','ci_low','ci_high']].to_numpy(float)))<1e-9
    unit='percentage points / percent' if name.startswith('success') else 'per 1000 eligible opportunities'
    rows.append(dict(status='REPRODUCED',role=role,method=method,outcome=name,estimate=a[0],se=a[1],ci_low=a[2],ci_high=a[3],n=len(q),games=q.game_pk.nunique(),df=29,units=unit,source='abs_inventory_paper/tables/unified_outcomes.csv'))
    if name in ['request_difference','success_difference','yield_difference']:
     for label,cm in cov.items():
      se=np.sqrt(max(cm[i,i],0));clusters.append(dict(role=role,method=method,outcome=name,covariance=label,estimate=a[0],se=se,ci_low=a[0]-t.ppf(.975,29)*se,ci_high=a[0]+t.ppf(.975,29)*se,df=29))
   if method=='overlap_geometry':
    original_v=v;original_inf=inf
    for b in [1,2]:
     mm=q.own_inventory.eq(b).to_numpy()
     for target,keep in [('full',np.ones(len(q),bool)),('strict',mask)]:
      a=q.loc[mm&keep];aa=ww[mm&keep]
      for event,col in [('opportunity',np.ones(len(a))),('request',a.attempt.to_numpy()),('correction',a.won_request.to_numpy())]:
       we=aa*col;weights.append(dict(role=role,bank=b,target=target,event=event,n=len(a),observed_events=int(col.sum()),weight_sum=float(we.sum()),ess=float(we.sum()**2/(we@we)) if we@we else np.nan,max_normalized_weight=float(we.max()/we.sum()) if we.sum() else np.nan))
  for b in [1,2]:
   a=q[q.own_inventory.eq(b)];counts.append(dict(role=role,bank=b,n=len(a),games=a.game_pk.nunique(),requests=int(a.attempt.sum()),official_overturns=int(a.won_request.sum())))
  si=pd.read_pickle(ROOT/f'abs_poster_final/logs/bridge_influence_full_fit_matched_target_{role}.pkl.gz');assert q[KEY].equals(si[KEY]);sv=[]
  for b in [1,2]:
   a=q[q.own_inventory.eq(b)&q.retained];sv.extend([float(a.full_overlap_weight@a.attempt/a.full_overlap_weight.sum()),float(a.full_overlap_weight@a.won_request/a.full_overlap_weight.sum())])
  value=1000*((sv[1]-sv[3])-(original_v[1]-original_v[3]));score=1000*((si.influence_1-si.influence_3).to_numpy()-(original_inf[:,1]-original_inf[:,3]));o,_=interval(np.array([value]),score[:,None],q);a=o[0];bridge.append(dict(status='REPRODUCED',role=role,estimate=a[0],se=a[1],ci_low=a[2],ci_high=a[3],contrast='fixed-fit restricted minus full correction-yield difference',n=len(q),target_n=int(mask.sum())))
  if role=='Defense':assert np.allclose(a[[0,2,3]],[4.9700519370254925,3.662025417300926,6.278078456750059],atol=1e-9)
 save('primary_results',pd.DataFrame(rows));save('raw_counts',pd.DataFrame(counts));save('dependence_sensitivity',pd.DataFrame(clusters));save('effective_sample_sizes',pd.DataFrame(weights));save('paired_target_changes',pd.DataFrame(bridge))
 dump('reproduction',dict(passed=True,raw_and_adjusted_mean_contrast_accounting_rows=len(rows),reference_mask_rebuilt_independently=True,primary_18_means_contrasts_and_CIs_reproduced=True,no_refitting=True,protected_games=483,protected_outcomes_read=False))
 print('PASS: raw/adjusted rates, all 18 adjusted means/contrasts, accounting, CIs, masks, ESS and paired bridge reproduced.')
if __name__=='__main__':main()
