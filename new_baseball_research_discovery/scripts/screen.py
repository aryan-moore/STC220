from common import *
from scipy import sparse
from scipy.sparse.linalg import lsqr
from scipy.stats import t as tdist
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.linear_model import Ridge
from statsmodels.stats.multitest import multipletests
import itertools
import sys
only=set(map(int,sys.argv[1].split(','))) if len(sys.argv)>1 else None

p=pd.read_pickle(OUT/'results/permitted_features.pkl.gz');auth(p)
p=p[p.game_date.lt('2026-09-01')&p.delivered&~p.possible_position_pitching].copy().sort_values(KEY).reset_index(drop=True)
p['x']=p.plate_x;p['z']=(p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot)
p['outside']=(p.x.abs()>17/24)|(p.z<0)|(p.z>1)
p['swing']=p.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play'])
p['whiff']=p.description.isin(['swinging_strike','swinging_strike_blocked'])
p['contact']=p.swing&~p.whiff;p['two_strikes']=p.strikes.eq(2).astype(float)
p['count_cat']=p.balls.astype(str)+'-'+p.strikes.astype(str)
p['pa_key']=p.game_pk.astype(str)+':'+p.at_bat_number.astype(str)+':'+p.batter.astype(str)
p['pg']=p.game_pk.astype(str)+':'+p.pitcher.astype(str)
grp=p.groupby('pa_key',sort=False)
for col in ['x','z','release_speed','description','human_call','pitch_type','pfx_x','pfx_z','swing_length','attack_angle','batter','pitcher','whiff','swing']:
 p['prev_'+col]=grp[col].shift()
p['same_pair']=p.pitcher.eq(p.prev_pitcher)&p.batter.eq(p.prev_batter)
p['prev_z3']=grp.z.transform(lambda x:x.shift().rolling(3,min_periods=3).mean())
p['prev_called_strike']=p.prev_description.eq('called_strike').astype(float)
p['prev_whiff']=p.prev_description.isin(['swinging_strike','swinging_strike_blocked']).astype(float)
p['repeat']=p.pitch_type.eq(p.prev_pitch_type).astype(float)
p['velocity_contrast5']=(p.prev_release_speed-p.release_speed)/5
p['previous_high']=p.prev_z
p['previous_inside']=np.where(p.stand.eq('R'),-p.prev_x,p.prev_x)
p['inside2']=(p.previous_inside>.4)&(grp.x.shift(2)*np.where(p.stand.eq('R'),-1,1)>.4)
p['repeat_fouls']=p.prev_description.eq('foul').astype(float)*(1+grp.description.shift(2).eq('foul').astype(float))
p['favorable_ball']=(p.prev_human_call.eq('B')&p.prev_x.abs().le(17/24)&p.prev_z.between(0,1)).astype(float)
p['pa_pitch5']=p.pitch_number/5
p['alignment10']=(p.attack_angle+p.vaa_deg).abs()/10
p['bat_speed5']=p.bat_speed/5
p['type_change']=1-p.repeat
p['location_change']=(np.hypot(p.x-p.prev_x,p.z-p.prev_z)>.7).astype(float)
p['shape_change']=np.hypot(p.pfx_x-p.prev_pfx_x,p.pfx_z-p.prev_pfx_z)*12
p['next_swing']=grp.swing.shift(-1)
p['log_pitch_number']=np.log1p(p.pitch_number)
meta=pd.read_csv(OUT/'results/permitted_game_metadata.csv');p=p.merge(meta[['game_pk','temperature','day_night','venue_id','is_dome_closed']],on='game_pk',validate='many_to_one')
p['night']=p.day_night.eq('night').astype(float);p['temperature10']=p.temperature/10;p['roof_closed']=p.is_dome_closed
# Previous same-game completed PA, not the previous available game.
pa=p.groupby(['game_pk','batter','pa_key'],sort=False).agg(at_bat_number=('at_bat_number','first'),event=('events','last'),pa_length=('pitch_number','max')).reset_index().sort_values(['game_pk','batter','at_bat_number'])
pa['prior_event']=pa.groupby(['game_pk','batter']).event.shift();pa['prior_pa_length']=pa.groupby(['game_pk','batter']).pa_length.shift()
pa['prior_walk']=pa.prior_event.eq('walk').astype(float);pa['prior_long_k']=(pa.prior_event.eq('strikeout')&pa.prior_pa_length.ge(7)).astype(float)
p=p.merge(pa[['pa_key','prior_event','prior_walk','prior_long_k']],on='pa_key',validate='many_to_one')

def cluster_se(score,f,denom,k):
 # Multiway sandwich, inclusion-exclusion. Conservative scalar floor at each one-way variance.
 dims=['game_pk','batter','pitcher'];terms=[];ones=[];counts=[]
 for m in range(1,4):
  for cols in itertools.combinations(dims,m):
   code=pd.factorize(pd.MultiIndex.from_frame(f[list(cols)]))[0];s=np.bincount(code,weights=score);G=len(s)
   v=(s@s)*G/max(G-1,1)*(len(f)-1)/max(len(f)-k,1)/denom**2
   terms.append((1 if m%2 else -1)*v)
   if m==1:ones.append(v);counts.append(G)
 return np.sqrt(max(sum(terms),*ones,0)),min(counts)-1

rows=[];specs=[]
def fit(idea,f,y,x,units,extra=(),omit_count=False,note=''):
 cols=['x','z','release_speed','pfx_x','pfx_z','inning','outs_when_up','score']+list(extra)
 cats=['pitch_type','stand','p_throws','month','batter','pitcher','venue_id']+(['balls'] if omit_count else ['count_cat'])
 cols=list(dict.fromkeys(c for c in cols if c not in [x,y]));cats=list(dict.fromkeys(c for c in cats if c not in [x,y]))
 f=f.replace([np.inf,-np.inf],np.nan).dropna(subset=list(dict.fromkeys([x,y]+cols+cats))).copy()
 if len(f)<500 or f[x].nunique()<2:
  specs.append(dict(id=idea,x=x,y=y,n=len(f),status='Insufficient/constant',note=note));return
 raw=np.column_stack([np.ones(len(f)),f[x].astype(float)]);rawcoef=np.linalg.lstsq(raw,f[y].astype(float),rcond=None)[0][1]
 a=f[cols].to_numpy(float);sc=StandardScaler();a=sc.fit_transform(a);a=np.column_stack([np.ones(len(f)),a,f.x**2,f.z**2,f.x*f.z])
 enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True);C=sparse.hstack([sparse.csr_matrix(a),enc.fit_transform(f[cats].astype(str))],format='csr');norm=np.sqrt(np.asarray(C.power(2).sum(axis=0)).ravel());C=C@sparse.diags(1/np.where(norm>0,norm,1))
 yy=f[y].to_numpy(float);xx=f[x].to_numpy(float)
 by=lsqr(C,yy,atol=1e-10,btol=1e-10,iter_lim=2000);bx=lsqr(C,xx,atol=1e-10,btol=1e-10,iter_lim=2000)
 assert by[1] in [1,2,4,5] and bx[1] in [1,2,4,5],('Rejected nonconverged fit',idea,by[1],bx[1])
 ry=yy-C@by[0];rx=xx-C@bx[0];denom=rx@rx
 if denom<1e-7:
  specs.append(dict(id=idea,x=x,y=y,n=len(f),status='No residual variation',note=note));return
 beta=float(rx@ry/denom);resid=ry-beta*rx;se,df=cluster_se(rx*resid,f,denom,C.shape[1]+1);crit=tdist.ppf(.975,df);pv=float(2*tdist.sf(abs(beta/se),df)) if se>0 else 1.
 rows.append(dict(id=idea,outcome=y,exposure=x,unit=units,n=len(f),games=f.game_pk.nunique(),batters=f.batter.nunique(),pitchers=f.pitcher.nunique(),outcome_mean=float(yy.mean()),raw_coefficient=float(rawcoef),estimate=beta,se=se,ci_low=float(beta-crit*se),ci_high=float(beta+crit*se),p_value=pv,nominal_mde80=float(2.8*se),residual_exposure_sd=float(np.std(rx)),lsqr_status_y=int(by[1]),lsqr_status_x=int(bx[1]),note=note))
 specs.append(dict(id=idea,outcome=y,exposure=x,n=len(f),numeric=cols,categorical=cats,extra_basis=['x^2','z^2','x*z'],method='Unpenalized sparse FWL linear conditional association; game/batter/pitcher multiway CR1 working sandwich, scalar floor at each one-way variance',note=note))
 print('Fit',idea,y,'n',len(f),'estimate',round(beta,5),'CI',round(beta-crit*se,5),round(beta+crit*se,5),flush=True)

plans=[
 (1,'swing','previous_high','Swing probability / previous zone-height unit','outside_pair'),
 (2,'swing','prev_called_strike','Swing probability / previous original called strike','pair'),
 (3,'swing','prev_z3','Chase probability / prior3 mean zone-height unit','outside_pair'),
 (4,'swing','previous_inside','Outside chase / foot of previous inside location','outside_away'),
 (5,'swing','velocity_contrast5','Chase probability /5mph previous-minus-current contrast','outside_pair'),
 (6,'swing','prev_whiff','Next swing: previous whiff minus foul','whiff_foul'),
 (8,'swing','favorable_ball','Next swing: prior original ball in-zone minus outside-zone ball','prior_ball'),
 (9,'swing','pa_pitch5','Chase probability /5 additional PA pitches','outside_pair'),
 (11,'swing_length','two_strikes','Swing length feet: two strikes minus earlier','tracked'),
 (12,'contact','bat_speed5','Contact probability /5mph bat speed','tracked'),
 (12,'launch_speed','bat_speed5','In-play exit velocity mph /5mph bat speed','bbe'),
 (13,'swing_length','two_strikes','Swing-length difference in high-velocity fastballs ≥95mph','highvelo'),
 (14,'swing_length','prev_whiff','Swing length after breaking-pitch whiff vs other prior breaking outcomes','breaking_tracked'),
 (15,'launch_speed','alignment10','In-play exit velocity mph /10deg angle-mismatch proxy','bbe'),
 (18,'swing_length','prev_whiff','Tracked swing length after whiff vs foul','tracked_whiff_foul'),
 (19,'swing_length','previous_high','Swing length feet / previous height','tracked_pair'),
 (24,'whiff','location_change','Whiff probability / location switch given type switch','swings_pair'),
 (26,'launch_speed','shape_change','Exit velocity / inch consecutive movement separation','bbe_pair'),
 (27,'whiff','velocity_contrast5','Changeup whiff /5mph prior-minus-current speed','changeup_after_fastball'),
 (28,'whiff','repeat','Whiff probability: repeated minus changed type','swings_pair'),
 (37,'whiff','prior_pa_length10','Whiff /10 pitches in preceding batter PA','next_batter'),
 (38,'whiff','previous_fast5','Whiff /5mph previous pitch speed given current speed','swings_pair'),
 (42,'release_speed','first_after_break','Velocity mph: first after half-inning break vs later same outing','all'),
 (57,'original_strike','shape_change','Original strike probability / consecutive movement separation inches','taken_pair'),
 (61,'pfx_z','roof_closed','Vertical induced movement feet: closed roof vs open/outdoor','all'),
 (65,'swing','night','Chase probability: night minus day','outside'),
 (69,'launch_speed','temperature10','Exit velocity mph /10F','bbe'),
 (72,'swing','prior_walk','Swing probability after walk vs other completed prior PA','prior_pa'),
 (75,'swing','repeat_fouls','Swing probability / immediately preceding foul in last2','pair'),
 (76,'swing','inside2','Swing probability after two inside pitches','pair'),
 (79,'swing','prior_long_k','Swing probability after ≥7pitch strikeout vs other prior PA','prior_pa')]
if not only:dump('logs/model_plan_before_fits.json',dict(plans=plans,cutoff='2026-08-31',primary_ids=sorted(set(a[0] for a in plans)),selection='Registered finite contrasts; remaining GREEN questions deferred when duplicate/known or require a separate valid model. No exposure threshold search.',confidence='Exploratory nominal working95% intervals; BH across all scalar association fits here, no confirmation.'))
else:dump('logs/screen_correction_plan.json',dict(ids=sorted(only),reasons='Correct catcher-perspective inside orientation (RHB inside has negative plate_x); correct immediate foul-run count capped2; execute registered idea8 instead of leaving an untested top15 row. No exposure-cutpoint search or selected subgroup.',new_primary=[x for x in plans if x[0] in only]))

p['original_strike']=p.human_call.eq('S').astype(float);p['previous_fast5']=p.prev_release_speed/5
pa2=p.groupby(['pg','pa_key'],sort=False).agg(n=('game_pk','size'),ab=('at_bat_number','first')).reset_index().sort_values(['pg','ab']);pa2['prior_pa_length10']=pa2.groupby('pg').n.shift()/10
p=p.merge(pa2[['pg','pa_key','prior_pa_length10']],on=['pg','pa_key'],validate='many_to_one')
half=p.groupby(['pg','inning'],sort=False).cumcount();p['first_after_break']=(half.eq(0)&p.workload.gt(1)).astype(float)
filters=dict(all=pd.Series(True,index=p.index),pair=p.same_pair,outside_pair=p.same_pair&p.outside,outside=p.outside,outside_away=p.same_pair&p.outside&(np.where(p.stand.eq('R'),-p.x,p.x)<-.4),whiff_foul=p.same_pair&p.prev_description.isin(['swinging_strike','swinging_strike_blocked','foul']),prior_ball=p.same_pair&p.prev_human_call.eq('B'),tracked=p.swing&p.swing_length.notna(),bbe=p.description.eq('hit_into_play'),highvelo=p.swing&p.pitch_type.isin(['FF','SI','FC'])&p.release_speed.ge(95),breaking_tracked=p.swing&p.same_pair&p.prev_pitch_type.isin(['SL','ST','CU','KC']),tracked_whiff_foul=p.swing&p.same_pair&p.prev_description.isin(['swinging_strike','swinging_strike_blocked','foul']),tracked_pair=p.swing&p.same_pair,swings_pair=p.swing&p.same_pair,bbe_pair=p.description.eq('hit_into_play')&p.same_pair,changeup_after_fastball=p.swing&p.same_pair&p.pitch_type.eq('CH')&p.prev_pitch_type.isin(['FF','SI','FC']),next_batter=p.swing&p.prior_pa_length10.notna(),taken_pair=~p.swing&p.same_pair&p.human_call.isin(['B','S']),prior_pa=p.prior_event.notna())
for idea,y,x,unit,mask in plans:
 if only is not None and idea not in only:continue
 extra=['prev_x','prev_z','prev_release_speed'] if idea in [1,2,3,4,6,9,14,18,19,24,26,28,57,75,76] else []
 if idea in [1,19]:extra.remove('prev_z')
 if idea in [24]:extra+=['type_change']
 fit(idea,p[filters[mask]],y,x,unit,extra=extra,omit_count=idea in [11,13])
r=pd.DataFrame(rows)
if only:
 old=pd.read_csv(OUT/'results/association_screen.csv');r=pd.concat([old[~old.id.isin(only)],r],ignore_index=True).sort_values('id',kind='stable');oldspec=json.loads((OUT/'logs/model_specifications.json').read_text());specs=[s for s in oldspec if s['id'] not in only]+specs
r['q_bh']=multipletests(r.p_value,method='fdr_bh')[1];save('results/association_screen.csv',r);dump('logs/model_specifications.json',specs)
save('results/screen_population.csv',p.groupby('month').agg(rows=('game_pk','size'),games=('game_pk','nunique'),swings=('swing','sum'),whiffs=('whiff','sum'),out_of_zone=('outside','sum')).reset_index())
dump('logs/screen_completion.json',dict(primary_scalar_tests=len(r),unique_ids=r.id.nunique(),protected_accessed=False,september_outcomes_used=False,prior_files_preserved=preserve()))
print('Completed',len(r),'scalar association screens across',r.id.nunique(),'ideas',flush=True)
