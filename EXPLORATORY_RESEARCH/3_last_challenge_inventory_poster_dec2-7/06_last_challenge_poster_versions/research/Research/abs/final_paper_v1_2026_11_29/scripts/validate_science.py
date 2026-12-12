"""Audit fixed saved results only; no SQL, model fits, or alternative specifications."""
from pathlib import Path
import hashlib,json,sys,os
import numpy as np
import pandas as pd
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parents[2]
EQ=ROOT/'results/abs_equity_feasibility';BD=ROOT/'results/abs_boundary_exploratory'
OLD=ROOT/'Research/abs/decision_2026_11_17/v2_instructor_review_2026-11-17'
checks=[]
def ck(v,label):
 assert bool(v),label
 checks.append(label)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,x):(BASE/'audit'/name).write_text(json.dumps(x,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v))+'\n')
def preservation():
 old=json.loads((BASE/'audit/preservation_before.json').read_text())
 for rel,v in old.items():
  p=ROOT/rel;s=p.stat();assert (s.st_size,s.st_mtime_ns)==(v['size'],v['mtime_ns']),rel
  if 'sha256' in v:assert sha(p)==v['sha256'],rel
 return len(old)

def cluster(inf,f):
 vals=[]
 for cols in [['game_pk'],['batter'],['game_pk','batter']]:
  tmp=f[cols].copy();tmp['s']=inf
  s=tmp.groupby(cols,observed=True).s.sum().to_numpy();G=len(s)
  vals.append(float(s@s*G/(G-1)))
 vg,vb,vi=vals;vt=vg+vb-vi
 return np.sqrt(max(0,vg,vb,vt)),dict(game=vg,batter=vb,two_way=vt)

def decomp(s,keys):
 s=s[s.height_group.isin(['Small','Large'])].copy().reset_index(drop=True)
 # Independent ratio derivatives in terms of each group's cell outcome means
 # q_gk = corrected events in cell k / all group errors; p_gk = cell share.
 labs=sorted(set(map(tuple,s[keys].itertuples(index=False,name=None))))
 idx=pd.Index(labs,tupleize_cols=False);codes=idx.get_indexer(list(map(tuple,s[keys].itertuples(index=False,name=None))))
 y=s.corrected.to_numpy();N=len(s);K=len(labs);P={};Q={};dP={};dQ={}
 for g in ['Small','Large']:
  mask=s.height_group.eq(g).to_numpy();ng=mask.sum()
  P[g]=np.bincount(codes[mask],minlength=K)/ng
  Q[g]=np.bincount(codes[mask],weights=y[mask],minlength=K)/ng
  dP[g]=np.column_stack([mask*((codes==k)-P[g][k])/ng for k in range(K)])
  dQ[g]=np.column_stack([mask*((codes==k)*y-Q[g][k])/ng for k in range(K)])
 ps,pl=P['Small'],P['Large'];qs,ql=Q['Small'],Q['Large'];rs,rl=qs/ps,ql/pl
 C=.5*np.sum((pl-ps)*(rl+rs));W=.5*np.sum((pl+ps)*(rl-rs))
 # Partial derivatives wrt p and q include the rate = q/p quotient.
 gpL=.5*(rl+rs-(pl-ps)*ql/pl**2);gpS=.5*(-rl-rs-(pl-ps)*qs/ps**2)
 gqL=.5*(pl-ps)/pl;gqS=.5*(pl-ps)/ps
 ic=dP['Large']@gpL+dP['Small']@gpS+dQ['Large']@gqL+dQ['Small']@gqS
 raw=ql.sum()-qs.sum();ir=dQ['Large'].sum(axis=1)-dQ['Small'].sum(axis=1)
 iw=ir-ic
 ck(np.isclose(C+W,raw,atol=1e-14),'Decomposition exact identity: '+str(len(keys)))
 rows=[]
 for label,value,inf in [('Location composition',C,ic),('Within location',W,iw),('Raw gap',raw,ir)]:
  se,var=cluster(inf,s)
  rows.append(dict(component=label,estimate=value,se=se,ci_low=value-1.96*se,ci_high=value+1.96*se,**var))
 return pd.DataFrame(rows)

def main():
 preserved=preservation()
 src=EQ/'called_sample.pkl.gz';meta=json.loads((EQ/'data_manifest.json').read_text())
 ck(sha(src)==meta['called_sample_sha256'],'Permitted cache SHA-256 matches original manifest')
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 yes=set(split.loc[split.split.isin(['training','exploration']),'game_pk']);no=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
 ck(len(yes)==1942 and len(no)==483 and not yes&no,'Frozen authorization counts and disjoint IDs')
 f=pd.read_pickle(src)
 ck(set(f.game_pk)<=yes and not set(f.game_pk)&no,'No protected or unknown game in cache')
 ck(not f.duplicated(['game_pk','at_bat_number','pitch_number']).any(),'Unique pitch keys')
 ck(f.game_pk.map(split.set_index('game_pk').split).eq(f.split).all(),'Cache split labels match frozen game partition')
 e=f[f.split.eq('exploration')].copy();t=f[f.split.eq('training')].copy()
 cuts=json.loads((EQ/'training_group_cutoffs.json').read_text());med=t.groupby('batter').zone_inches.median()
 ck(len(med)==633 and np.allclose(med.quantile([1/3,2/3]),[cuts['lower_inches'],cuts['upper_inches']],atol=1e-12,rtol=0),'Equal-batter training quantiles reproduced')
 expected=np.select([f.zone_inches.le(cuts['lower_inches']),f.zone_inches.le(cuts['upper_inches'])],['Small','Middle'],default='Large')
 ck(np.array_equal(expected,f.height_group),'Frozen profile assignments reproduced on every permitted row')
 ck(np.allclose(f.zone_inches,12*(f.sz_top-f.sz_bot),atol=1e-12),'Recorded span has correct feet-to-inches conversion')
 # True signed distance, including centers inside the unexpanded rectangle.
 x=12*e.plate_x.to_numpy();z=12*e.plate_z.to_numpy();top=12*e.sz_top.to_numpy();bot=12*e.sz_bot.to_numpy()
 dx=np.maximum(abs(x)-8.5,0);dz=np.maximum.reduce([z-top,bot-z,np.zeros(len(e))])
 d=np.hypot(dx,dz)-1.45;inside=(dx==0)&(dz==0)
 d[inside]=-np.minimum.reduce([x[inside]+8.5,8.5-x[inside],z[inside]-bot[inside],top[inside]-z[inside]])-1.45
 ck(np.allclose(d,e.distance,atol=1e-10),'Rounded-region signed distance independently reproduced')
 adverse=e.human_call.eq('S').to_numpy()&(d>.5);certain=abs(d)>.5
 ck(np.array_equal(adverse,e.adverse.eq(1)) and np.array_equal(certain,e.certain),'Adverse-error and classifiable-call definitions reproduced')
 a=e[adverse].copy();calls=e[certain]
 ck(len(e)==202937 and len(calls)==192370 and len(a)==4818,'Tracked/classifiable/error denominators reconcile')
 official=a.challenging_player_type.eq('batter')&a.is_overturned.eq(1)
 ck(np.array_equal(official,a.corrected.eq(1)) and official.sum()==986,'Official corrections require actual batter overturn')
 ck(a.attempt.sum()==986 and a.available.sum()==4461 and (1-a.available).sum()==357,'Primary attempts, inventory support and exhaustion reconcile')
 ck(not (official&a.bat_inventory.eq(0)).any(),'No corrected error has exhausted pre-pitch inventory')
 ck(a.game_pk.nunique()==1271 and a.batter.nunique()==571,'Error-sample games and batters reconcile')
 xx=a.plate_x.to_numpy()*12;zz=a.plate_z.to_numpy()*12
 upper=zz>a.sz_top.to_numpy()*12;lower=zz<a.sz_bot.to_numpy()*12;side=abs(xx)>8.5
 near=(xx<0)&a.stand.eq('R').to_numpy()|(xx>0)&a.stand.eq('L').to_numpy()
 boundary=np.where((upper|lower)&side,'Corner',np.where(upper,'Upper',np.where(lower,'Lower',np.where(near,'Inside','Outside'))))
 ck(np.array_equal(boundary,a.boundary),'Five boundaries use actual batting side and separate corners')
 # Every profile table rate and its clustered uncertainty, with original zero-event
 # classifiable rows included in the ratio influence exactly as in the saved equity table.
 rates=pd.read_csv(EQ/'group_rates.csv')
 for r in rates[rates.group_variable.eq('height_group')&rates.metric.isin(['realized_correction','inventory_correction','adverse_per_called'])].itertuples():
  q=calls[calls.height_group.eq(r.group)].copy()
  den=q.adverse.to_numpy() if r.metric=='realized_correction' else (q.adverse*q.available).to_numpy() if r.metric=='inventory_correction' else np.ones(len(q))
  num=(q.adverse*q.corrected).to_numpy() if r.metric!='adverse_per_called' else q.adverse.to_numpy()
  value=num.sum()/den.sum();se,_=cluster((num-value*den)/den.sum(),q)
  ck(np.isclose(value,r.estimate,atol=1e-12) and np.isclose(se,r.se,atol=1e-12),'Profile rate and cluster SE: '+r.group+'/'+r.metric)
 group=calls.groupby('height_group').agg(classifiable_calls=('batter','size'),estimated_errors=('adverse','sum'),corrections=('corrected','sum'))
 # Only errors enter correction numerators in the final presentation table.
 group['corrections']=a.groupby('height_group').corrected.sum()
 group['inventory_supported_errors']=a.groupby('height_group').available.sum()
 group.to_csv(BASE/'audit/group_counts_recomputed.csv')
 boundarycounts=a.groupby(['height_group','boundary']).agg(errors=('batter','size'),corrections=('corrected','sum'))
 boundarycounts.to_csv(BASE/'audit/boundary_counts_recomputed.csv')
 boundaryrates=pd.read_csv(BD/'boundary_rates.csv')
 for r in boundaryrates.itertuples():
  q=a[a.boundary.eq(r.group)]
  if r.metric in ['correction_inventory','attempt_inventory']:q=q[q.available.eq(1)]
  yy=q['available' if r.metric=='availability' else 'attempt' if r.metric=='attempt_inventory' else 'corrected'].to_numpy()
  value=yy.mean();se,_=cluster((yy-value)/len(q),q)
  ck(r.n==len(q) and r.events==yy.sum() and np.isclose(value,r.estimate,atol=1e-12) and np.isclose(se,r.se,atol=1e-12),'Boundary numerator/denominator/cluster SE: '+r.group+'/'+r.metric)
  ck(np.isclose(r.ci_low,value-1.96*se,atol=1e-12) and np.isclose(r.ci_high,value+1.96*se,atol=1e-12),'Boundary pointwise interval: '+r.group+'/'+r.metric)
 # Stability at imported precision, not a claim about measurement quality.
 profiles=[]
 for label,q in [('training',t),('exploration',e)]:
  zq=q.groupby('batter').agg(n=('batter','size'),top_n=('sz_top','nunique'),bot_n=('sz_bot','nunique'),min_span=('zone_inches','min'),max_span=('zone_inches','max'),groups=('height_group','nunique'))
  vary=zq.index[(zq.top_n>1)|(zq.bot_n>1)]
  profiles.append(dict(split=label,batters=len(zq),varying=len(vary),crossing=int(zq.groups.gt(1).sum()),varying_batters=list(map(int,vary))))
 ck(profiles[0]['varying']==0 and profiles[1]['varying']==2 and profiles[1]['crossing']==1,'Within-batter stability and two exceptions verified')
 unstable=profiles[1]['varying_batters']
 ck(not a[a.height_group.isin(['Small','Large'])].batter.isin(unstable).any(),'Varying profiles contribute no focal extreme-group errors')
 tm=t.groupby('batter').zone_inches.median();em=e.groupby('batter').zone_inches.median();shared=tm.index.intersection(em.index)
 ck(len(shared)==626 and np.allclose(tm[shared],em[shared],rtol=0,atol=1e-12),'626 shared hitters have identical partition medians')
 # Fixed support only, independently rebuilt from counts, without threshold search.
 s=a[a.height_group.isin(['Small','Large'])].copy();s['distance_bin']=pd.cut(s.distance,[.5,1,2,3,6,np.inf]).astype(str);s['two_strike']=s.strikes.eq(2).astype(int)
 keys=['boundary','distance_bin','two_strike','available']
 tab=s.groupby(keys+['height_group'],observed=True).agg(n=('batter','size'),games=('game_pk','nunique'))
 ns=tab.n.unstack('height_group').reindex(columns=['Small','Large']).fillna(0);gs=tab.games.unstack('height_group').reindex(columns=['Small','Large']).fillna(0)
 keep=ns.ge(10).all(axis=1)&gs.ge(3).all(axis=1)
 fine=s[pd.MultiIndex.from_frame(s[keys]).isin(ns.index[keep])].copy()
 ck(keep.sum()==23 and len(fine)==2843 and fine.height_group.value_counts()['Small']==1392,'23-cell support and retained counts reproduced')
 ck(int(fine[fine.height_group.eq('Small')].corrected.sum())==249 and int(fine[fine.height_group.eq('Large')].corrected.sum())==305,'Fine-cell correction numerators reproduced')
 decomp_rows=[]
 for label,frame,kk,filename in [('five_boundary',s,['boundary'],'boundary_decomposition.csv'),('23_shared_cells',fine,keys,'comparable_location_decomposition.csv')]:
  rec=decomp(frame,kk);saved=pd.read_csv(BD/filename).query("cell=='TOTAL'").set_index('component')
  for r in rec.itertuples():
   for col in ['estimate','se','ci_low','ci_high']:
    ck(np.isclose(getattr(r,col),saved.loc[r.component,col],atol=1e-11),label+'/'+r.component+'/'+col)
  rec.insert(0,'target',label);decomp_rows.append(rec)
 pd.concat(decomp_rows).to_csv(BASE/'audit/decompositions_and_uncertainty_recomputed.csv',index=False)
 # All geometry-grid rows must agree with raw accounting and variance labels.
 coarse=pd.read_csv(BD/'geometry_decompositions.csv');finegrid=pd.read_csv(BD/'geometry_detailed_decompositions.csv')
 geometry_summary=[]
 for name,grid in [('five_boundary',coarse),('detailed',finegrid)]:
  total=grid[grid.cell.eq('TOTAL')]
  ck(len(total)==36,name+' has all 12 geometries and 3 components')
  for (radius,buffer),q in total.groupby(['radius','buffer']):
   v=q.set_index('component')
   ck(np.isclose(v.loc['Location composition','estimate']+v.loc['Within location','estimate'],v.loc['Raw gap','estimate'],atol=1e-12),name+' grid identity '+str((radius,buffer)))
   ck(np.allclose(q.ci_low,q.estimate-1.96*q.se) and np.allclose(q.ci_high,q.estimate+1.96*q.se),name+' pointwise interval labels '+str((radius,buffer)))
  q=total[total.component.eq('Location composition')]
  geometry_summary.append(dict(target=name,min_composition_pp=float(100*q.estimate.min()),max_composition_pp=float(100*q.estimate.max()),intervals_cross_zero=int((q.ci_low.le(0)&q.ci_high.ge(0)).sum()),min_lower_pp=float(100*q.ci_low.min())))
 # Recompute the fixed 12 geometric error samples, their group counts and exact
 # decomposition point estimates. No regressions or candidate selection is run.
 grid_counts=[]
 for (radius,buffer),savedrows in coarse.groupby(['radius','buffer']):
  mask=e.human_call.eq('S').to_numpy()&(np.hypot(dx,dz)-radius>buffer)
  v=e[mask].copy();v['distance']=np.hypot(dx,dz)[mask]-radius
  ck(np.array_equal((v.challenging_player_type.eq('batter')&v.is_overturned.eq(1)).astype(int),v.corrected),'Official event definition retained throughout geometry grid')
  vv=v[v.height_group.isin(['Small','Large'])]
  c=vv.groupby(['height_group','boundary']).corrected.agg(['mean','size']);N=vv.height_group.value_counts()
  C=(((c.loc['Large','size']/N['Large'])-(c.loc['Small','size']/N['Small']))*(c.loc['Large','mean']+c.loc['Small','mean'])/2).sum()
  expected=savedrows.query("cell=='TOTAL' and component=='Location composition'").estimate.iloc[0]
  ck(np.isclose(C,expected,atol=1e-12),'Grid composition independently reproduced '+str((radius,buffer)))
  vv=vv.copy();vv['distance_bin']=pd.cut(vv.distance,[buffer,1,2,3,6,np.inf],duplicates='drop').astype(str);vv['two_strike']=vv.strikes.eq(2).astype(int)
  cell=vv.groupby(keys+['height_group'],observed=True).agg(n=('batter','size'),games=('game_pk','nunique'))
  nn=cell.n.unstack('height_group').reindex(columns=['Small','Large']).fillna(0);gg=cell.games.unstack('height_group').reindex(columns=['Small','Large']).fillna(0)
  retained=nn.ge(10).all(axis=1)&gg.ge(3).all(axis=1)
  ff=vv[pd.MultiIndex.from_frame(vv[keys]).isin(nn.index[retained])]
  recomputed=decomp(ff,keys).set_index('component')
  stored=finegrid[np.isclose(finegrid.radius,radius)&np.isclose(finegrid.buffer,buffer)&finegrid.cell.eq('TOTAL')].set_index('component')
  ck(np.allclose(recomputed.loc[stored.index,['estimate','se','ci_low','ci_high']],stored[['estimate','se','ci_low','ci_high']],atol=1e-11),'Detailed geometry estimates and cluster intervals independently reproduced '+str((radius,buffer)))
  grid_counts.append(dict(radius=radius,buffer=buffer,errors=len(v),attempts=int(v.attempt.sum()),corrected=int(v.corrected.sum())))
 pd.DataFrame(grid_counts).to_csv(BASE/'audit/geometry_samples_recomputed.csv',index=False)
 # Reviewed classification validation is selective and must not substitute for
 # error ground truth on all unreviewed pitches.
 rev=f[f.is_overturned.notna()];agreement=(rev.distance.le(0).map({True:'S',False:'B'})==rev.final_call)
 ck(len(rev)==8245 and agreement.sum()==8241,'8241/8245 selectively reviewed calls agree with modeled ruling')
 r=e[e.is_overturned.notna()];agree=(r.distance.le(0).map({True:'S',False:'B'})==r.final_call)
 ck(len(r)==5707 and agree.sum()==5705 and r.loc[~agree,'distance'].abs().max()<.003,'Exploration review disagreement confined to near-boundary cases')
 dump('scientific_verification.json',dict(passed=True,checks=len(checks),check_names=checks,prior_files_preserved=preserved,
  source_cache_sha256=sha(src),training_games=t.game_pk.nunique(),exploration_games=e.game_pk.nunique(),protected_games_excluded=483,
  protected_records_accessed=False,database_opened=False,new_model_fits=0,new_hypothesis_searches=0,confirmation=False,
  profile_summary=profiles,geometry_summary=geometry_summary))
 print(json.dumps(dict(passed=True,checks=len(checks),profiles=profiles,geometry=geometry_summary),indent=2))
 ck(preservation()==preserved,'Earlier files remain unchanged after validation')

if __name__=='__main__':main()
