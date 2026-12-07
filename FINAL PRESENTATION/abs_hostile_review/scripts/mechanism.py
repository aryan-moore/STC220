from common import *
from itertools import combinations
from math import factorial

RELAX=[('reference',DIMS,5,3,False)]+[(f'omit_{d}',[v for v in DIMS if v!=d],5,3,False) for d in DIMS]+[('minimum_opportunities_1',DIMS,1,3,False),('minimum_games_1',DIMS,5,1,False),('geometry_side_only',DIMS,5,3,True)]

def main():
 allrules=[];counts=[];profiles=[];factor=[];shap=[];status=[];cellsummary=[]
 for role in ['Batter','Defense']:
  s=load(role);mask,codes,cells=support(s);assert np.array_equal(mask,s.retained)
  s['audit_reason']=s.cell.map(s.groupby('cell').audit_reason.first()) if 'audit_reason' in s else pd.Series(codes).map(cells.set_index('cell').reason)
  # Independent cells may have different numeric IDs; attach only independent codes.
  s['audit_cell']=codes
  s['audit_reason']=s.audit_cell.map(cells.set_index('cell').reason)
  for name,dims,minn,mingames,side in RELAX:
   k,c,l=support(s,dims,minn,mingames,side)
   allrules.append(dict(role=role,rule=name,opportunities=int(k.sum()),requests=int(s.loc[k,'attempt'].sum()),corrections=int(s.loc[k,'won_request'].sum()),cells=int(l.keep.sum()),opportunity_pct=k.mean()*100,request_pct=s.loc[k,'attempt'].sum()/s.attempt.sum()*100,correction_pct=s.loc[k,'won_request'].sum()/s.won_request.sum()*100,count00_corrections=int(s.loc[k&s.balls.eq(0)&s.strikes.eq(0),'won_request'].sum())))
  for b in range(4):
   for z in range(3):
    for bank in ['all',1,2]:
     sel=s.balls.eq(b)&s.strikes.eq(z)
     if bank!='all':sel&=s.own_inventory.eq(bank)
     for side in ['all','overturn_favoring','original_favoring']:
      m=sel.copy()
      if side!='all':m&=s.margin.gt(0) if side=='overturn_favoring' else s.margin.le(0)
      q=s[m];r=q[q.retained]
      counts.append(dict(role=role,balls=b,strikes=z,bank=bank,side=side,n=len(q),retained_n=len(r),requests=int(q.attempt.sum()),retained_requests=int(r.attempt.sum()),corrections=int(q.won_request.sum()),retained_corrections=int(r.won_request.sum()),opportunity_pct=100*len(r)/len(q) if len(q) else None,correction_pct=100*r.won_request.sum()/q.won_request.sum() if q.won_request.sum() else None))
  # All partition subsets, retention only. No outcome-contrast search.
  vals={}
  for size in range(6):
   for ds in combinations(DIMS,size):
    k,_,l=support(s,list(ds));v=int(s.loc[k,'won_request'].sum());vals[frozenset(ds)]=v
    factor.append(dict(role=role,dimensions=' + '.join(ds) or 'none',dimension_count=size,opportunities=int(k.sum()),corrections=v,correction_pct=100*v/s.won_request.sum(),retained_cells=int(l.keep.sum())))
  for d in DIMS:
   contribution=0
   for ss,v in vals.items():
    if d in ss:continue
    weight=factorial(len(ss))*factorial(4-len(ss))/factorial(5)
    contribution+=weight*(v-vals[ss|{d}])
   shap.append(dict(role=role,dimension=d,allocated_corrections_lost=contribution,share_of_total_loss=contribution/(vals[frozenset()]-vals[frozenset(DIMS)])))
  assert abs(sum(v['allocated_corrections_lost'] for v in shap if v['role']==role)-(s.won_request.sum()-s.loc[s.retained,'won_request'].sum()))<1e-8
  for dim,levels in [('inning',s.inning.astype(str)),('count',s.balls.astype(int).astype(str)+'-'+s.strikes.astype(int).astype(str)),('availability',s.own_inventory.astype(int).astype(str)),('stance',s.stand),('score_band',cellframe(s).score.astype(str)),('margin_band',pd.cut(s.margin,EDGES).astype(str)),('geometry_side',np.where(s.margin>0,'overturn_favoring','original_favoring')),('pitch_type',s.pitch_type.fillna('Missing')),('reason',s.audit_reason)]:
   g=s.assign(level=np.asarray(levels)).groupby(['level','retained'],dropna=False).agg(n=('game_pk','size'),games=('game_pk','nunique'),requests=('attempt','sum'),corrections=('won_request','sum'),mean_inning=('inning','mean'),mean_margin=('margin','mean')).reset_index()
   g['role']=role;g['dimension']=dim;profiles.append(g)
  cf=cellframe(s);ss=s.assign(side=np.where(s.margin>0,'overturn_favoring','original_favoring'),count=s.balls.astype(str)+'-'+s.strikes.astype(str))
  for keys,q in ss.groupby(['count','side','audit_reason']):
   status.append(dict(role=role,count=keys[0],side=keys[1],reason=keys[2],n=len(q),requests=int(q.attempt.sum()),corrections=int(q.won_request.sum()),cells=q.audit_cell.nunique()))
  for side,q in cells.assign(side=np.where(cells.geometry>=4,'overturn_favoring','original_favoring')).groupby('side'):
   for reason,gg in q.groupby('reason'):
    cellsummary.append(dict(role=role,side=side,reason=reason,cells=len(gg),n1_median=float(gg.n_1.median()),n2_median=float(gg.n_2.median()),n1_max=int(gg.n_1.max()),n2_max=int(gg.n_2.max()),corrections=int((gg.corrections_1+gg.corrections_2).sum())))
  # All inning, count and signed margin views, not chosen after estimates.
  g=s.groupby(['inning','balls','strikes','own_inventory','margin_bin','retained'],observed=True).agg(n=('game_pk','size'),requests=('attempt','sum'),corrections=('won_request','sum')).reset_index();save(f'context_geometry_{role}.csv',g)
  # Weighted/unweighted identity and symmetric accounting, point diagnostics only.
  rr=[]
  for target,kk in [('full',np.ones(len(s),bool)),('reference',mask)]:
   for weighting,w in [('raw',np.ones(len(s))),('original_overlap',s.full_overlap_weight.to_numpy())]:
    for bank in [1,2]:
     m=kk&s.own_inventory.eq(bank).to_numpy();ww=w[m];r=ww@s.loc[m,'attempt']/ww.sum();c=ww@s.loc[m,'won_request']/ww.sum();p=c/r
     rr.append(dict(target=target,weighting=weighting,bank=bank,n=int(m.sum()),requests=int(s.loc[m,'attempt'].sum()),corrections=int(s.loc[m,'won_request'].sum()),request_per1000=1000*r,success_pct=100*p,yield_per1000=1000*c,identity_error=abs(r*p-c)))
  save(f'compatible_rates_{role}.csv',pd.DataFrame(rr))
 save('restriction_relaxations.csv',pd.DataFrame(allrules));save('count_retention.csv',pd.DataFrame(counts));save('retained_excluded_profiles.csv',pd.concat(profiles,ignore_index=True));save('factorial_retention.csv',pd.DataFrame(factor));save('order_averaged_loss_allocation.csv',pd.DataFrame(shap));save('count_side_exclusion.csv',pd.DataFrame(status));save('cell_sparsity_summary.csv',pd.DataFrame(cellsummary))
 print(pd.DataFrame(allrules).query('role=="Defense"').to_string(index=False),flush=True)
 print(pd.DataFrame(shap).query('role=="Defense"').to_string(index=False),flush=True)
if __name__=='__main__':main()
