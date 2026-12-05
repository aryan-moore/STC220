from common import *
from scipy import sparse
from scipy.linalg import eigh
from scipy.stats import t
from sklearn.preprocessing import OneHotEncoder
import importlib.util
sp=importlib.util.spec_from_file_location('beliefs_absorb',ROOT/'finalist_validation/scripts/models.py');C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C)
PRIMARY={'H1':'repeat','H2':'next_geo_zone','H3':'next_geo_zone'}
OUTCOMES={'H1':['repeat','next_geo_zone','next_release_speed'],'H2':['next_geo_zone','next_walk_y','next_spread_y'],'H3':['next_geo_zone','next_release_speed','next_walk_y']}
MARGINS={'repeat':.03,'next_geo_zone':.02,'next_walk_y':.01,'next_release_speed':.5,'next_spread_y':.1}

def covariance(score,q,correction=1):
 sums=[];counts=[]
 for cols in [['game_pk'],['pitcher'],['game_pk','pitcher']]:
  code=pd.factorize(pd.MultiIndex.from_frame(q[cols]))[0];G=int(code.max()+1);ag=np.bincount(code,weights=score);sums.append(ag@ag*G/(G-1)*correction);counts.append(G)
 return max(sums[0],sums[1],sums[0]+sums[1]-sums[2],0),min(counts[:2])-1

def matrix(q,h,extra=False,outing=False,outcome=''):
 n={k:q[k].astype(float).to_numpy() for k in ['delivered_n','workload_before','prior10_zone','prior10_speed','prior_walk_rate','score','release_speed']}
 n['pa_length_sq']=(q.delivered_n.to_numpy()/10)**2
 if h in ['H1','H3']:n['angle']=q.end_launch_angle.to_numpy(float);n['angle_squared']=(q.end_launch_angle.to_numpy(float)/90)**2
 if h=='H3':
  for k in ['end_launch_speed','temperature','wind_speed','is_dome_closed']:n[k]=q[k].to_numpy(float)
 if extra:n['anchor_zone_fraction']=q.pa_zone.to_numpy(float)
 numeric=[];num_names=[]
 for name,a in n.items():
  miss=~np.isfinite(a)
  if miss.any():numeric.append(miss.astype(float));num_names.append(name+'_missing')
  fill=np.nanmedian(a[np.isfinite(a)]) if np.isfinite(a).any() else 0.;a=np.where(miss,fill,a);sd=a.std();numeric.append((a-a.mean())/(sd if sd>1e-8 else 1));num_names.append(name)
 cats=['transition','end_family','next_stand','p_throws','inning','game_year','team_season']
 if h=='H1':cats+=['end_bb_type']
 if h=='H3':cats+=['venue_id','fielding_team','condition','day_night','end_hit_location']
 if outcome=='next_release_speed':cats+=['next_family']
 enc=OneHotEncoder(drop='first',sparse_output=False,handle_unknown='ignore');cat=enc.fit_transform(q[cats].astype('string').fillna('Missing').astype(str));controls=np.column_stack(numeric+[cat]);unit=q.pitcher_game if outing else q.pitcher_season
 if h=='H1':unit=unit.astype(str)+':'+q.end_family.astype(str)
 qq=q[['game_pk','pitcher','next_batter']].copy();qq['unit']=unit;qq['batter_effect']=q.next_batter.astype(str)
 return controls,qq,num_names+enc.get_feature_names_out(cats).tolist()

def fit(q,h,outcome,label='main',outing=False,extra=False,continuous=False):
 expo='H1_EV10' if continuous else h+'_exposure';q=q[q[outcome].notna()&q[expo].notna()].copy().reset_index(drop=True);auth(q);x=q[expo].to_numpy(float);y=q[outcome].to_numpy(float)
 if len(q)<100 or q[expo].nunique()<2:return []
 out=[]
 if not continuous:
  n1=x.sum();n0=len(x)-n1;m1=y[x==1].mean();m0=y[x==0].mean();score=x*(y-m1)/n1-(1-x)*(y-m0)/n0;v,df=covariance(score,q);se=np.sqrt(v);crit=t.ppf(.975,df);out.append(dict(hypothesis=h,model='raw',outcome=outcome,estimate=m1-m0,se=se,ci_low=m1-m0-crit*se,ci_high=m1-m0+crit*se,n=len(q),exposed=int(n1),comparison=int(n0),exposed_mean=m1,comparison_mean=m0,games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),df=df))
 controls,qq,names=matrix(q,h,extra,outing,outcome);xx=np.column_stack([x,controls]);block,diag=C.absorb(np.column_stack([xx,y]),qq,['unit','batter_effect']);xx=block[:,:-1];yy=block[:,-1];gram=xx.T@xx;ev,vec=eigh(gram,check_finite=False);good=ev>max(ev.max(),1)*1e-10;inv=(vec[:,good]/ev[good])@vec[:,good].T;cv=np.eye(xx.shape[1])[0];proj=float(np.linalg.norm(cv-inv@gram@cv));assert proj<1e-5,(h,outcome,label,proj)
 beta=inv@(xx.T@yy);res=yy-xx@beta;score=(xx@(inv@cv))*res;dof=len(q)-diag['rank']-int(good.sum());assert dof>30
 v,df=covariance(score,q,(len(q)-1)/dof);se=np.sqrt(v);crit=t.ppf(.975,df);b=beta[0]
 out.append(dict(hypothesis=h,model=label,outcome=outcome,estimate=b,se=se,ci_low=b-crit*se,ci_high=b+crit*se,n=len(q),exposed=int(x.sum()) if not continuous else np.nan,comparison=int((1-x).sum()) if not continuous else np.nan,games=q.game_pk.nunique(),pitchers=q.pitcher.nunique(),df=df,FE_levels=diag['levels'],FE_rank=diag['rank'],control_rank=int(good.sum()),projection_error=proj,absorption_error=diag['max_group_mean'],residual_information=1/inv[0,0],mde80=2.8*se,practical_margin=np.nan if continuous else MARGINS[outcome],CI_inside_practical_null=np.nan if continuous else bool(b-crit*se> -MARGINS[outcome] and b+crit*se<MARGINS[outcome])))
 return out

def main():
 allp=[]
 for year in range(2021,2027):
  p=event_states(pd.read_pickle(OUT/f'results/pairs_{year}.pkl.gz'));auth(p);allp.append(p.drop(columns=['end_des']))
 p=pd.concat(allp,ignore_index=True)
 for col in ['inning_topbot','home_team','away_team','family','end_family','next_family','pitcher_game','pitcher_season','team_season','park_season','batting_team','fielding_team','end_events','end_bb_type','transition','stand','next_stand','p_throws','condition','day_night']:
  if col in p:p[col]=p[col].astype('category')
 dev=p[p.game_year.le(2024)];rows=[];support=[]
 # Freeze common support using development covariates and exposure counts only.
 ct=dev[dev.H1].groupby(['end_bb_type','H1_exposure']).size().unstack(fill_value=0);types=ct.index[(ct.get(0,0)>=5)&(ct.get(1,0)>=5)].tolist()
 state=dev[dev.H3].groupby(['transition','H3_exposure']).size().unstack(fill_value=0);states=state.index[(state.get(0,0)>=5)&(state.get(1,0)>=5)].tolist()
 dump('logs/common_support.json',dict(H1_contact_types=types,H3_transitions=states,rule='At least5 observations per arm in development, fixed before outcome models; no tuning'))
 for h in ['H1','H2','H3']:
  flow=p[p[h+'_candidate']].assign(same_pitcher_next=lambda z:z.has_next&z.same_half&z.same_pitcher).groupby(['game_year',h+'_exposure']).agg(candidates=('game_pk','size'),next_same_half=('same_half','sum'),same_pitcher=('same_pitcher_next','sum'),valid_event_pairs=(h,'sum')).reset_index();save(f'event_state_flow_{h}.csv',flow)
  mask=p[h].copy()
  if h=='H1':mask&=p.end_bb_type.isin(types)
  if h=='H3':mask&=p.transition.isin(states)
  q=p[mask].copy();q.to_pickle(OUT/f'results/cohort_{h}.pkl.gz')
  for year,z in q.groupby('game_year'):
   for ex,g in z.groupby(h+'_exposure'):
    support.append(dict(hypothesis=h,year=year,exposure=ex,n=len(g),games=g.game_pk.nunique(),pitchers=g.pitcher.nunique(),primary_available=int(g[PRIMARY[h]].notna().sum()),next_PA_walk_available=int(g.next_walk_y.notna().sum()),next_spread_available=int(g.next_spread_y.notna().sum())))
  periods=[('development_2021_2024',q[q.game_year.le(2024)])]+[(str(year),q[q.game_year.eq(year)]) for year in range(2021,2027)]
  for period,z in periods:
   # All three prespecified outcomes for development and each later season; annual primary for early seasons.
   outcomes=OUTCOMES[h] if period in ['development_2021_2024','2025','2026'] else [PRIMARY[h]]
   for y in outcomes:
    rr=fit(z,h,y)
    for row in rr:row['period']=period
    rows+=rr
   if period in ['development_2021_2024','2025','2026']:
    for label,kwargs in [('pitcher_game_FE',dict(outing=True))]+([('anchor_zone_adjusted',dict(extra=True))] if h=='H2' else []):
     rr=fit(z,h,PRIMARY[h],label=label,**kwargs)
     for row in rr[1:]:row['period']=period
     rows+=rr[1:]
   save('estimates.csv',pd.DataFrame(rows));print(h,period,len(z),[r['estimate'] for r in rows if r['hypothesis']==h and r['period']==period and r['model']=='main' and r['outcome']==PRIMARY[h]],flush=True)
  if h=='H1':
   continuous=p[p.H1_continuous&p.end_bb_type.isin(types)]
   for period,z in [('development_2021_2024',continuous[continuous.game_year.le(2024)]),('2025',continuous[continuous.game_year.eq(2025)]),('2026',continuous[continuous.game_year.eq(2026)])]:
    rr=fit(z,h,'repeat',label='EV_per10mph',continuous=True)
    for row in rr:row['period']=period
    rows+=rr
 save('estimates.csv',pd.DataFrame(rows));save('sample_support.csv',pd.DataFrame(support));print(preserve());print('All prespecified models complete')
if __name__=='__main__':main()
