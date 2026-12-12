from common import *
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
profiles=[];mass=[];nearest=[];totals=[];geometry=[];states=[]
for role in ['Batter','Defense']:
 s=pd.read_pickle(OUT/('logs/audited_rows_'+role+'.pkl.gz'));auth(s);s['count_label']=s.balls.astype(int).astype(str)+'-'+s.strikes.astype(int).astype(str)
 for col in ['margin_band','geometry_side','count_label','inning','own_inventory','score_band','pitch_type','sector']:
  for name,g in s.groupby(col,dropna=False):
   keep=g.retained;n=len(g);a=g.attempt.sum();c=g.won_request.sum()
   profiles.append(dict(role=role,dimension=col,group=str(name),n=n,retained=int(keep.sum()),excluded=int((~keep).sum()),retention_fraction=float(keep.mean()),requests=int(a),requests_retained=int(g.loc[keep,'attempt'].sum()),corrections=int(c),corrections_retained=int(g.loc[keep,'won_request'].sum())))
 for bank,g in s.groupby('own_inventory'):
  for subset,mask in [('full',np.ones(len(g),bool)),('retained',g.retained.to_numpy()),('excluded',~g.retained.to_numpy())]:
   h=g.loc[mask];w=h.full_overlap_weight.to_numpy();den=w.sum();mass.append(dict(role=role,bank=bank,subset=subset,n=len(h),weight_sum=float(den),weighted_requests=float(w@h.attempt),weighted_corrections=float(w@h.won_request),request_rate=float(w@h.attempt/den),correction_yield=float(w@h.won_request/den),weighted_target_fraction=float(den/g.full_overlap_weight.sum())))
 alln=len(s);keep=s.retained
 totals.append(dict(role=role,n=alln,retained=int(keep.sum()),excluded=int((~keep).sum()),requests=int(s.attempt.sum()),requests_retained=int(s.loc[keep,'attempt'].sum()),corrections=int(s.won_request.sum()),corrections_retained=int(s.loc[keep,'won_request'].sum()),teams=s.team.nunique(),retained_teams=s.loc[keep,'team'].nunique(),games=s.game_pk.nunique(),retained_games=s.loc[keep,'game_pk'].nunique()))
 for label,g in s.groupby('geometry_side'):
  geometry.append(dict(role=role,geometry_side=label,n=len(g),population_share=len(g)/len(s),retained=int(g.retained.sum()),retained_fraction=float(g.retained.mean()),requests=int(g.attempt.sum()),corrections=int(g.won_request.sum()),corrections_retained=int(g.loc[g.retained,'won_request'].sum())))
 # Local observed geometry distance,within the same pre-pitch count and inning.
 # This is an audit diagnostic,not a new model or a proof of structural positivity.
 features=StandardScaler().fit_transform(s[['margin','plate_x','z_norm']]);dist=np.full(len(s),np.nan)
 for _,idx in s.groupby(['inning','count_stand']).groups.items():
  idx=np.asarray(list(idx))
  for bank in [1,2]:
   ii=idx[s.loc[idx,'own_inventory'].eq(bank).to_numpy()];jj=idx[~s.loc[idx,'own_inventory'].eq(bank).to_numpy()]
   if len(ii) and len(jj):dist[ii]=NearestNeighbors(n_neighbors=1).fit(features[jj]).kneighbors(features[ii],return_distance=True)[0].ravel()
 s['opposite_geometry_distance']=dist
 for keep,g in s.groupby('retained'):
  nearest.append(dict(role=role,retained=bool(keep),n=len(g),missing_opposite_inning_count=int(g.opposite_geometry_distance.isna().sum()),median=float(g.opposite_geometry_distance.median()),p90=float(g.opposite_geometry_distance.quantile(.90)),p99=float(g.opposite_geometry_distance.quantile(.99)),note='Euclidean distance on pooled-standardized margin,x,z,within same inning/count-stance;not a positivity theorem'))
 save('tables/nearest_opposite_geometry_'+role+'.csv',s[KEY+['role','retained','opposite_geometry_distance']])
save('tables/profile_summary.csv',pd.DataFrame(profiles));save('tables/weighted_target_accounting.csv',pd.DataFrame(mass));save('tables/retention_totals.csv',pd.DataFrame(totals));save('tables/geometry_selection.csv',pd.DataFrame(geometry));save('tables/nearest_opposite_geometry_summary.csv',pd.DataFrame(nearest))
dump('logs/diagnostics.json',dict(new_fits=0,nearest_distance_scope='Within same inning and count/stance;pooled-standardized current margin/x/z;pure covariate support diagnostic',protected_outcomes_accessed=False,prior_files_preserved=preserve()))
print(pd.DataFrame(geometry).to_string(index=False));print(pd.DataFrame(nearest).to_string(index=False))
