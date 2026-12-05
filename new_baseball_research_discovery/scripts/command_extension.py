from common import *
import urllib.request,ssl,zlib,io,sqlite3
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
ctx=ssl.create_default_context(cafile='/etc/ssl/cert.pem')
dump('logs/command_extension_plan.json',dict(reason='Small source/coordinate pilot passed95.4% unique matching, duplicate keys dropped. Before expanding, variables and leakage risk verified. Bounded2025-only expansion, max20MiB compressed; no2026 data.',target='Next complete10-FF block mean distance from pre-pitch naive glove target, not certified intended target',features='Current naive miss/dispersion/velocity/change/movement/workload/initial miss baseline; add release drift. Then movement-loss comparator. No exported inferred target used for forecasting.',split='Nonheld pitchers with target-end date before2025-09-15 train; hash-held pitchers with current date September15+ and target end bySep28 evaluate; known pitchers secondary. This short nonrepresentative prefix is exploratory feasibility, not season confirmation.',joint_reason='2026 realized location forecast is nearly null; target-miss is a different endpoint, not a favorable subgroup of that endpoint. All results reported.'))
downloads=[];frames=[]
for name,remote,limit in [('command_targets_prefix','targets.csv.gz',8*1024**2),('command_pbp_prefix','pbp_info.csv.gz',12*1024**2)]:
 path=OUT/'sources'/(name+'.gz');url='https://huggingface.co/datasets/tomdoyo/open-command/resolve/main/2025/'+remote+'?download=true'
 if not path.exists():
  req=urllib.request.Request(url,headers={'Range':f'bytes=0-{limit-1}','User-Agent':'STC220-bounded-command-feasibility'})
  with urllib.request.urlopen(req,context=ctx,timeout=50) as r:path.write_bytes(r.read(limit))
 raw=path.read_bytes();assert len(raw)<=limit;dec=zlib.decompressobj(16+zlib.MAX_WBITS).decompress(raw).decode();q=pd.read_csv(io.StringIO('\n'.join(dec.splitlines()[:-1])+'\n'));assert not set(q.game_pk)&auth()[1];frames.append(q);downloads.append(dict(file=str(path.relative_to(OUT)),url=url,bytes=len(raw),rows=len(q),sha256=sha(path),partial=True,season=2025))
 print(name,len(raw),len(q),'games',q.game_pk.nunique(),flush=True)
dump('logs/command_extension_downloads.json',downloads)
a,b=frames;b=b.rename(columns={'pitcher':'pitcher_name','pitcher_id':'pitcher','batter_id':'batter'});j=a.merge(b,on=['game_pk','play_id'],validate='one_to_one');j=j[j.plausible.eq(True)].copy();j['miss']=np.hypot(j.plate_x_in-j.naive_x_in,j.plate_z_in-j.naive_z_in);j['x_key']=j.plate_x.round(2);j['z_key']=j.plate_z.round(2)
ids=sorted(j.game_pk.unique().tolist());assert not set(ids)&auth()[1]
c=sqlite3.connect(f'file:{ROOT}/Data/MLB.sqlite?mode=ro',uri=True);c.execute('PRAGMA query_only=ON');cols=['game_pk','at_bat_number','pitch_number','pitcher','batter','pitch_type','plate_x','plate_z','release_speed','release_pos_x','release_pos_z','pfx_z','pfx_x','inning','inning_topbot','description']
f=pd.read_sql_query(f'SELECT {",".join(cols)} FROM pitches WHERE game_year=2025 AND game_pk IN ({",".join("?" for _ in ids)})',c,params=ids);c.close();f=f.sort_values(KEY);f['pg']=f.game_pk.astype(str)+':'+f.pitcher.astype(str);f['workload']=f.groupby('pg').cumcount()+1;first=f.groupby(['game_pk','inning_topbot']).pitcher.transform('first');f['starter']=f.pitcher.eq(first);f['x_key']=f.plate_x.round(2);f['z_key']=f.plate_z.round(2)
keys=['game_pk','pitcher','batter','pitch_type','x_key','z_key'];dups=[int(q.duplicated(keys,keep=False).sum()) for q in [j,f]];jj=j[~j.duplicated(keys,keep=False)].merge(f[~f.duplicated(keys,keep=False)],on=keys,validate='one_to_one',suffixes=('','_local'));jj['date']=pd.to_datetime(jj.date)
save('results/command_matched_pitch_keys.csv',jj[['game_pk','play_id','at_bat_number','pitch_number','pitcher','date','miss']])
# Complete target coverage is important: do not concatenate across missing original FFs.
ff=f[f.pitch_type.eq('FF')&f.starter&f.inning.le(9)].copy();ff['block']=ff.groupby('pg').cumcount()//10
z=ff.merge(jj[['game_pk','at_bat_number','pitch_number','miss','date']],on=KEY,how='left',validate='one_to_one')
t=z.groupby(['pg','block'],sort=False).agg(n=('game_pk','size'),targets=('miss','count'),player=('pitcher','first'),game_pk=('game_pk','first'),date=('date','max'),miss=('miss','mean'),v=('release_speed','mean'),rx=('release_pos_x','mean'),rz=('release_pos_z','mean'),mz=('pfx_z','mean'),mx=('pfx_x','mean'),sx=('plate_x','std'),sz=('plate_z','std'),workload=('workload','max')).reset_index();t=t[t.n.eq(10)].copy();t['disp']=np.hypot(t.sx,t.sz)
for col in ['v','rx','rz','mz','miss']:
 t['early_'+col]=t.groupby('pg')[col].transform('first');t['prev_'+col]=t.groupby('pg')[col].shift()
t['release_drift_in']=12*np.hypot(t.rx-t.early_rx,t.rz-t.early_rz);t['movement_loss_in']=12*(t.early_mz-t.mz);t['velocity_change']=t.v-t.early_v;t['velocity_step']=t.v-t.prev_v;t['next_miss']=t.groupby('pg').miss.shift(-1);t['next_targets']=t.groupby('pg').targets.shift(-1);t['target_end']=t.groupby('pg').date.shift(-1)
base=['miss','disp','v','velocity_change','velocity_step','workload','early_miss','early_mz'];r=[];pred=[]
def held(s):return s.map(lambda x:int(hashlib.sha256(f'220-player-hold-{int(x)}'.encode()).hexdigest()[:8],16)%5==0)
for idea,var in [(32,'release_drift_in'),(34,'movement_loss_in')]:
 q=t[t.targets.eq(10)&t.next_targets.eq(10)].dropna(subset=base+[var,'next_miss','target_end']);tr=q.target_end.lt('2025-09-15')&~held(q.player);valid=q.date.ge('2025-09-15')&q.target_end.le('2025-09-28')
 if tr.sum()<30:continue
 sc=StandardScaler().fit(q.loc[tr,base+[var]]);X=sc.transform(q[base+[var]]);m0=Ridge(alpha=1,solver='cholesky').fit(X[tr.to_numpy(),:-1],q.loc[tr,'next_miss']);m1=Ridge(alpha=1,solver='cholesky').fit(X[tr.to_numpy()],q.loc[tr,'next_miss'])
 for cohort,te in [('held_players',valid&held(q.player)),('known_players',valid&~held(q.player))]:
  if te.sum()<10:continue
  y=q.loc[te,'next_miss'].to_numpy();a0=m0.predict(X[te.to_numpy(),:-1]);a1=m1.predict(X[te.to_numpy()]);gain=(y-a0)**2-(y-a1)**2;ag=pd.DataFrame(dict(player=q.loc[te,'player'].to_numpy(),gain=gain)).groupby('player').gain.agg(['sum','size']);rng=np.random.default_rng(2202025+idea);draw=rng.integers(0,len(ag),size=(2000,len(ag)));bt=ag['sum'].to_numpy()[draw].sum(axis=1)/ag['size'].to_numpy()[draw].sum(axis=1);ci=np.quantile(bt,[.025,.975]);rm0=float(np.sqrt(np.mean((y-a0)**2)));rm1=float(np.sqrt(np.mean((y-a1)**2)))
  r.append(dict(id=idea,cohort=cohort,train_blocks=int(tr.sum()),train_players=q.loc[tr,'player'].nunique(),test_blocks=int(te.sum()),test_players=q.loc[te,'player'].nunique(),baseline_rmse_inches=rm0,augmented_rmse_inches=rm1,relative_rmse_reduction=1-rm1/rm0,mse_gain=float(gain.mean()),gain_ci_low=float(ci[0]),gain_ci_high=float(ci[1])))
  pred.extend([dict(id=idea,cohort=cohort,player=int(pl),target=yy,baseline=x0,augmented=x1,squared_error_gain=g) for pl,yy,x0,x1,g in zip(q.loc[te,'player'],y,a0,a1,gain)])
  print('Target-miss forecast',r[-1],flush=True)
save('results/command_forecast.csv',pd.DataFrame(r));save('results/command_forecast_predictions.csv',pd.DataFrame(pred));save('results/command_blocks.csv',t)
dump('results/command_extension_audit.json',dict(prefix_target_rows=len(a),prefix_pbp_rows=len(b),shared_rows=len(j),unique_matches=len(jj),join_fraction=float(len(jj)/len(j)),duplicate_rows=dups,matched_games=jj.game_pk.nunique(),dates=[str(jj.date.min().date()),str(jj.date.max().date())],matched_pitchers=jj.pitcher.nunique(),complete_ff_blocks=len(t),blocks_all10_targets=int(t.targets.eq(10).sum()),eligible_consecutive_block_pairs=int((t.targets.eq(10)&t.next_targets.eq(10)).sum()),all_exploratory=True,source='Public OpenCommand2025 raw glove targets; coordinate-rounded unique match. Inferred targets not used.',protected_accessed=False,scope='Conditional on observed next10 fastballs and all10 targets in both blocks. Coverage-selection diagnostic, not population fatigue effect.'))
print('Command extension finished; preserved',preserve())
