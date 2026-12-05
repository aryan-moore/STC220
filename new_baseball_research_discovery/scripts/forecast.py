from common import *
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from scipy import sparse
from scipy.stats import t as tdist
from statsmodels.stats.multitest import multipletests

dump('logs/forecast_plan_before_fits.json',dict(pitcher='Nonoverlapping10 four-seam blocks in starter outings; first block reference; predict next complete block; conditional on observed continuation, not removal or injury',hitter='Nonoverlapping50 tracked swings per batter; prior-only personal baseline; residualization learned on nonheld batters through May31; predict next complete block',split='Regressions trained through July31 target completion; exploratory August evaluation. Main evaluation uses hash-held20% players absent from forecast fitting, known-player August secondary. September not analyzed.',baselines='Pitcher: current/previous velocity, current location dispersion, current whiff rate, workload, baseline movement and location. Hitter: recent exit velocity/contact, speed/length levels, current pitch mix/location/count; compare incremental variability/change.',models='Fixed ridge alpha1, train-only scales, no tuning. Paired MSE improvement and player-cluster bootstrap95%; effect coefficient OLS and cluster by player.',confirmation='All2026 results exploratory. Historical command target pilot is measurement feasibility only. Future confirmation must be separately locked.'))
p=pd.read_pickle(OUT/'results/permitted_features.pkl.gz');auth(p);p=p[p.game_date.lt('2026-09-01')&p.delivered&~p.possible_position_pitching].sort_values(KEY).copy()
p['x']=p.plate_x;p['z']=(p.plate_z-p.sz_bot)/(p.sz_top-p.sz_bot);p['whiff']=p.description.isin(['swinging_strike','swinging_strike_blocked']).astype(float)
p['contact']=p.description.isin(['foul','foul_tip','hit_into_play']).astype(float);p['two']=p.strikes.eq(2).astype(float)
def held(ids):return ids.map(lambda i:int(hashlib.sha256(f'220-player-hold-{int(i)}'.encode()).hexdigest()[:8],16)%5==0)
results=[];preds=[];associations=[]
def evaluate(idea,b,target,baseline,added,label):
 f=b.replace([np.inf,-np.inf],np.nan).dropna(subset=[target]+baseline+added).copy()
 train=f.target_end.le('2026-07-31')&~held(f.player)&f.date.ge('2026-06-01')
 dates=f.date.ge('2026-08-01')&f.target_end.le('2026-08-31')
 if train.sum()<50:return
 scaler=StandardScaler();X=scaler.fit_transform(f.loc[train,baseline+added]);yy=f.loc[train,target].to_numpy();models=[]
 for k in [len(baseline),len(baseline+added)]:
  m=Ridge(alpha=1,solver='cholesky').fit(X[:,:k],yy);models.append(m)
 # Train-only residualized partial slope for the single stated mechanical variable.
 xx=np.column_stack([np.ones(train.sum()),X]);coef=np.linalg.lstsq(xx,yy,rcond=None)[0];res=yy-xx@coef;bread=np.linalg.pinv(xx.T@xx);gs=f.loc[train,'player'].to_numpy();code=pd.factorize(gs)[0];scores=np.zeros((len(np.unique(code)),xx.shape[1]));np.add.at(scores,code,xx*res[:,None]);G=len(scores);V=bread@(scores.T@scores)@bread*G/(G-1)*(len(yy)-1)/(len(yy)-xx.shape[1]);j=len(baseline)+1;se=float(np.sqrt(max(V[j,j],0)));scale=scaler.scale_[len(baseline)];effect=float(coef[j]/scale);se/=scale;crit=tdist.ppf(.975,G-1)
 associations.append(dict(id=idea,target=target,exposure=added[0],n=int(train.sum()),players=G,estimate=effect,se=se,ci_low=effect-crit*se,ci_high=effect+crit*se,p_value=2*tdist.sf(abs(effect/se),G-1),nominal_mde80=2.8*se,unit=label))
 for cohort,mask in [('held_players',dates&held(f.player)),('known_players',dates&~held(f.player))]:
  te=f.loc[mask];n=len(te)
  if n<10:continue
  Z=scaler.transform(te[baseline+added]);y=te[target].to_numpy();pr=[m.predict(Z[:,:len(baseline) if j==0 else len(baseline+added)]) for j,m in enumerate(models)]
  d=(y-pr[0])**2-(y-pr[1])**2;rr=pd.DataFrame(dict(player=te.player.to_numpy(),gain=d));agg=rr.groupby('player').gain.agg(['sum','size']);a=agg['sum'].to_numpy();nn=agg['size'].to_numpy();rng=np.random.default_rng(2202026+idea);draw=rng.integers(0,len(a),size=(2000,len(a)));boot=a[draw].sum(axis=1)/nn[draw].sum(axis=1);ci=np.quantile(boot,[.025,.975]);rmse=[float(np.sqrt(np.mean((y-v)**2))) for v in pr]
  results.append(dict(id=idea,label=label,target=target,cohort=cohort,train_blocks=int(train.sum()),train_players=int(f.loc[train,'player'].nunique()),test_blocks=n,test_players=te.player.nunique(),baseline_rmse=rmse[0],augmented_rmse=rmse[1],mse_gain=float(d.mean()),gain_ci_low=float(ci[0]),gain_ci_high=float(ci[1]),relative_rmse_reduction=float(1-rmse[1]/rmse[0]),baseline_features=';'.join(baseline),added_features=';'.join(added)))
  for ix,a0,a1,y0,gain in zip(te.index,pr[0],pr[1],y,d):
   preds.append(dict(id=idea,cohort=cohort,player=int(f.loc[ix,'player']),date=str(f.loc[ix,'date'].date()),target=y0,baseline=a0,augmented=a1,squared_error_gain=gain))
  print('Forecast',idea,cohort,'blocks',n,'players',te.player.nunique(),'RMSE',rmse,'MSEgainCI',ci.tolist(),flush=True)

ff=p[p.pitch_type.eq('FF')&p.starter&p.inning.le(9)].dropna(subset=['release_pos_x','release_pos_z','release_speed','plate_x','plate_z','pfx_z','pfx_x']).copy();ff['pg']=ff.game_pk.astype(str)+':'+ff.pitcher.astype(str);ff['block']=ff.groupby('pg').cumcount()//10
b=ff.groupby(['pg','block'],sort=False).agg(n=('game_pk','size'),game_pk=('game_pk','first'),player=('pitcher','first'),date=('game_date','max'),v=('release_speed','mean'),rx=('release_pos_x','mean'),rz=('release_pos_z','mean'),mx=('pfx_x','mean'),mz=('pfx_z','mean'),x=('plate_x','mean'),z=('plate_z','mean'),sx=('plate_x','std'),sz=('plate_z','std'),whiff=('whiff','mean'),workload=('workload','max')).reset_index();b=b[b.n.eq(10)].copy();b['disp']=np.hypot(b.sx,b.sz)
for col in ['v','rx','rz','mx','mz','x','z']:
 b['early_'+col]=b.groupby('pg')[col].transform('first');b['prev_'+col]=b.groupby('pg')[col].shift()
b['release_drift_in']=12*np.hypot(b.rx-b.early_rx,b.rz-b.early_rz);b['release_step_in']=12*np.hypot(b.rx-b.prev_rx,b.rz-b.prev_rz);b['velocity_change']=b.v-b.early_v;b['velocity_step']=b.v-b.prev_v;b['movement_loss_in']=12*(b.early_mz-b.mz)
b['next_disp']=b.groupby('pg').disp.shift(-1);b['next_velocity_change']=b.groupby('pg').v.shift(-1)-b.v;b['target_end']=b.groupby('pg').date.shift(-1)
base=['disp','v','velocity_change','velocity_step','whiff','workload','early_mz','early_mx','x','z']
evaluate(32,b,'next_disp',base,['release_drift_in'],'Future realized-location SD feet per inch release drift; not target command')
evaluate(34,b,'next_velocity_change',base,['movement_loss_in'],'Next10 fastball velocity change mph per inch prior movement loss')
evaluate(39,b,'next_disp',base,['movement_loss_in'],'Future realized-location SD feet per inch prior movement loss')
base31=[x for x in base if x!='velocity_change'];evaluate(31,b,'next_disp',base31,['velocity_change'],'Future realized-location SD feet per mph velocity change')
save('results/pitcher_blocks.csv',b)
dump('results/pitcher_block_selection.json',dict(eligible_ff=len(ff),pitcher_outings=ff.pg.nunique(),complete_blocks=len(b),with_future_block=int(b.next_disp.notna().sum()),without_future_block=int(b.next_disp.isna().sum()),target='Complete subsequent10-FF blocks among continuing starters; no forecast after removal implied'))

# Context residuals avoid interpreting raw swing-length variation as voluntary mechanics.
h=p[p.description.isin(['swinging_strike','swinging_strike_blocked','foul','foul_tip','hit_into_play'])].dropna(subset=['bat_speed','swing_length','x','z','release_speed','pitch_type']).copy()
nums=['x','z','release_speed','balls','strikes'];a=h[nums].to_numpy(float);cs=StandardScaler();ct=h.game_date.le('2026-05-31')&~held(h.batter);a=cs.fit(h.loc[ct,nums]).transform(h[nums]);enc=OneHotEncoder(handle_unknown='ignore');cats=enc.fit(h.loc[ct,['pitch_type','stand']].astype(str)).transform(h[['pitch_type','stand']].astype(str));C=sparse.hstack([sparse.csr_matrix(a),cats],format='csr');m=Ridge(alpha=1,solver='lsqr').fit(C[ct.to_numpy()],h.loc[ct,'swing_length']);h['length_residual']=h.swing_length-m.predict(C)
h=h.sort_values(['game_date']+KEY);h['block']=h.groupby('batter').cumcount()//50;h['ev_bbe']=h.launch_speed.where(h.description.eq('hit_into_play'))
hb=h.groupby(['batter','block'],sort=False).agg(n=('game_pk','size'),date=('game_date','max'),contact=('contact','mean'),whiff=('whiff','mean'),ev=('ev_bbe','mean'),bbe=('ev_bbe','count'),bs=('bat_speed','mean'),length=('swing_length','mean'),length_sd=('length_residual','std'),bs_sd=('bat_speed','std'),two=('two','mean'),speed=('release_speed','mean'),x=('x','mean'),z=('z','mean'),break_share=('breaking','mean')).reset_index().rename(columns={'batter':'player'});hb=hb[hb.n.eq(50)].copy()
for col in ['bs','length','ev','contact']:
 hb['early_'+col]=hb.groupby('player')[col].transform('first');hb['delta_'+col]=hb[col]-hb['early_'+col]
hb['next_ev']=hb.groupby('player').ev.shift(-1);hb['next_contact']=hb.groupby('player').contact.shift(-1);hb['target_end']=hb.groupby('player').date.shift(-1)
hb['next_ev_change']=hb.next_ev-hb.ev;hb['next_contact_change']=hb.next_contact-hb.contact
baseline=['ev','contact','bs','length','two','speed','x','z','break_share','early_ev','early_contact']
evaluate(17,hb,'next_ev',baseline,['length_sd'],'Next50-swing mean in-play EV mph per foot residual swing-length SD')
evaluate(81,hb,'next_contact',baseline,['delta_bs'],'Next50-swing contact probability per mph bat-speed change')
evaluate(83,hb,'next_contact',baseline,['bs_sd'],'Next50-swing contact probability per mph bat-speed SD; narrower proxy for later K')
save('results/hitter_blocks.csv',hb);save('results/forecast_screen.csv',pd.DataFrame(results));save('results/forecast_predictions.csv',pd.DataFrame(preds));ar=pd.DataFrame(associations);ar['q_bh_within_forecasts']=multipletests(ar.p_value,method='fdr_bh')[1];save('results/forecast_associations.csv',ar)
dump('logs/forecast_completion.json',dict(models_compared=len(associations),evaluation_rows=len(results),all_exploratory=True,protected_accessed=False,september_outcomes_used=False,preserved=preserve()))
