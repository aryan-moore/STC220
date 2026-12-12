"""Assignment-margin feasibility only; no subsequent-outcome RD or IV fit."""
from common import *
from scipy.stats import binomtest,t
sys.path.insert(0,str(ROOT/'analysis'))
from trajectory_features import abs_geometry
q=pd.read_pickle(OUT/'logs/first_reviews_unfiltered.pkl.gz');auth(q)
q=q[q.inning.le(9)].copy();assert q.own_bank_before.eq(2).all()
q['role']=np.where(q.challenge_team.eq(q.batting_team),'Batter','Defense')
assert q.role.eq('Batter').eq(q.human_call.eq('S')).all()
geo=abs_geometry(q.plate_x,q.plate_z,q.sz_bot,q.sz_top)
q['margin_proxy']=geo.distance_inches.to_numpy()*np.where(q.role.eq('Batter'),1,-1)
q['geometry_source']='Independent tracked coordinates and zone bounds; modeled 1.45-inch radius'
q['source_edge_inches']=q.edge_distance_ft*12
q['abs_margin_difference']=abs(q.margin_proxy.abs()-q.source_edge_inches)
q['assignment_disagrees']=q.margin_proxy.gt(0).ne(q.is_overturned.eq(1))
for rad in [1.40,1.50]:
 m=abs_geometry(q.plate_x,q.plate_z,q.sz_bot,q.sz_top,radius_inches=rad).distance_inches.to_numpy()*np.where(q.role.eq('Batter'),1,-1)
 q['sign_changes_radius_'+str(rad)]=(m>0)!=q.margin_proxy.gt(0)
summary=[];balance=[]
def local_linear(frame,y,h):
 f=frame[frame.margin_proxy.abs().lt(h)&frame[y].notna()].copy()
 x=f.margin_proxy.to_numpy();side=(x>=0).astype(float);w=1-abs(x)/h
 design=np.column_stack([np.ones(len(f)),side,x,side*x]);yy=f[y].to_numpy(float)
 bread=np.linalg.pinv(design.T@(w[:,None]*design));beta=bread@(design.T@(w*yy))
 influence=(design*(w*(yy-design@beta))[:,None])@bread[:,1]
 candidates=[]
 for field in ['game_pk','challenge_team']:
  sums=pd.Series(influence).groupby(f[field].to_numpy()).sum();ng=len(sums);candidates.append((sums.to_numpy()@sums.to_numpy())*ng/(ng-1))
 se=np.sqrt(max(candidates));crit=t.ppf(.975,29)
 return len(f),beta[1],se,beta[1]-crit*se,beta[1]+crit*se
q['score_pre']=(q.bat_score-q.fld_score)*np.where(q.role.eq('Batter'),1,-1)
q['runners_pre']=q[['on_1b','on_2b','on_3b']].notna().sum(axis=1)
save('tables/rd_first_reviews.csv',q)
variables=['inning','balls','strikes','outs_when_up','score_pre','runners_pre','release_speed']
for role,f in [('Pooled',q)]+list(q.groupby('role')):
 for h in [.25,.5,1.]:
  s=f[f.margin_proxy.abs().le(h)];left=int(s.margin_proxy.lt(0).sum());right=int(s.margin_proxy.ge(0).sum())
  x=s.margin_proxy.to_numpy();d=(x>=0).astype(float);w=np.maximum(1-abs(x)/h,0);xx=np.column_stack([np.ones(len(s)),d,x,d*x]);bread=np.linalg.pinv(xx.T@(w[:,None]*xx));equivalent_weights=w*(xx@bread[:,1])
  summary.append(dict(role=role,bandwidth_inches=h,n=len(s),left=left,right=right,games=s.game_pk.nunique(),
   won=int(s.is_overturned.sum()),geometry_assignment_disagreements=int(s.assignment_disagrees.sum()),
   source_margin_abs_difference_median=s.abs_margin_difference.median(),
   symmetric_count_p=binomtest(right,len(s),.5).pvalue,
   ideal_binary_mde_pp=100*2.8*.5*np.sqrt(1/left+1/right),
   local_linear_ideal_mde_pp=100*2.8*np.sqrt(.25*(equivalent_weights@equivalent_weights))))
  for variable in variables:
   n,delta,se,lo,hi=local_linear(f,variable,h)
   balance.append(dict(role=role,bandwidth_inches=h,covariate=variable,n=n,jump=delta,se=se,ci_low=lo,ci_high=hi))
save('tables/rd_bandwidth_support.csv',pd.DataFrame(summary));save('tables/rd_covariate_diagnostics.csv',pd.DataFrame(balance))
save('tables/rd_geometry_disagreements.csv',q[q.assignment_disagrees][KEY+['role','margin_proxy','source_edge_inches','is_overturned','plate_x','plate_z','sz_top','sz_bot']])
precision=[]
for field in ['margin_proxy','source_edge_inches','plate_x','plate_z','sz_bot','sz_top']:
 v=q[field].dropna().to_numpy();u=np.unique(v)
 precision.append(dict(field=field,n=len(v),unique=len(u),min_positive_step=float(np.diff(u).min()),on_001_grid_fraction=float(np.mean(abs(v/.01-np.round(v/.01))<1e-8)),on_0001_grid_fraction=float(np.mean(abs(v/.001-np.round(v/.001))<1e-8))))
save('tables/rd_precision.csv',pd.DataFrame(precision))
dump('logs/rd_gate.json',dict(first_reviews=len(q),games=q.game_pk.nunique(),two_before_verified=True,
 unsigned_source_edge=True,source_edge_missing=int(q.edge_distance_ft.isna().sum()),
 independent_proxy_available=True,proxy_signed_using_outcome=False,
 independent_official_signed_assignment_margin_verified=False,threshold_for_proxy=0,
 geometry_outcome_disagreements=int(q.assignment_disagrees.sum()),
 max_abs_source_difference=float(q.abs_margin_difference.max()),median_abs_source_difference=float(q.abs_margin_difference.median()),
 radius_140_sign_changes=int(q['sign_changes_radius_1.4'].sum()),radius_150_sign_changes=int(q['sign_changes_radius_1.5'].sum()),
 gate='NO-GO for causal RD now: source edge unsigned/provenance unknown; coordinate/radius reconstruction is a proxy and not a verified exact assignment measure.',
 outcome_RD_models_fit=0,inventory_IV_models_fit=0,followup_outcome_effect_estimated=False,
 density_note='Symmetric count test is only a bin-count diagnostic, not a valid McCrary/rddensity continuity test or evidence of randomization. Covariate intervals are descriptive and unadjusted for multiple comparisons.'))
print(pd.DataFrame(summary).to_string(index=False));print((OUT/'logs/rd_gate.json').read_text())
