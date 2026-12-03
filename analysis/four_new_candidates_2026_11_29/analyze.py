"""Four frozen feasibility contrasts. No specification search.

The support filters use exposure and covariates, never the outcome. ABS models
use exploration games only. Historical development/evaluation use separate years.
"""
from pathlib import Path
import sys,json
import numpy as np
import pandas as pd
from scipy import linalg,stats,sparse
from scipy.sparse.csgraph import connected_components
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from prepare import ROOT,OUT,KEY,AUTOMATIC,base_features,save,dump,protect,auth,sha

AUDIT=[];SUPPORT=[];RESULTS=[];RAW=[]

def stage(label,name,f):
 AUDIT.append(dict(candidate=label,stage=name,n=len(f),games=f.game_pk.nunique(),pitchers=f.pitcher.nunique(),batters=f.batter.nunique(),catchers=f.fielder_2.nunique(),treated=int(f.t.sum()) if 't' in f else None,outcomes=int(f.y.sum()) if 'y' in f else None))

def cell(f,cols):return f[cols].astype(str).agg('|'.join,axis=1)

def eligible_cells(f,nmin,gmin):
 s=f.groupby(['cell','t'],observed=True).agg(n=('game_pk','size'),games=('game_pk','nunique')).unstack('t').fillna(0)
 if not len(s):return set(),pd.DataFrame()
 for stat in ['n','games']:
  for t in [0,1]:
   if (stat,t) not in s:s[stat,t]=0
 if isinstance(nmin,int):nmin=[nmin,nmin]
 ok=(s['n'][0]>=nmin[0])&(s['n'][1]>=nmin[1])&(s.games[0]>=gmin)&(s.games[1]>=gmin)
 tab=s.copy();tab.columns=[f'{a}_{b}' for a,b in tab.columns];tab['keep']=ok;tab=tab.reset_index()
 return set(s.index[ok]),tab

def overlap(label,f,cols,nmin,gmin,actor,amin):
 f=f.copy();f['cell']=cell(f,cols);iteration=0
 while len(f):
  n=len(f);ok,tab=eligible_cells(f,nmin,gmin);tab['iteration']=iteration;tab['candidate']=label;SUPPORT.append(tab)
  f=f[f.cell.isin(ok)].copy()
  ss=f.groupby([actor,'t'],observed=True).size().unstack('t',fill_value=0).reindex(columns=[0,1],fill_value=0)
  threshold=[amin,amin] if isinstance(amin,int) else amin
  keep=ss.index[(ss[0]>=threshold[0])&(ss[1]>=threshold[1])]
  f=f[f[actor].isin(keep)].copy();stage(label,f'common support iteration {iteration}',f)
  iteration+=1
  if len(f)==n:break
  assert iteration<100
 return f.reset_index(drop=True)

def controls(f,reference,cats,nums):
 # Training/development fixes categories and speed imputation. Unknown categories
 # are represented by a predeclared Unknown level, not inferred from outcomes.
 f=f.copy();meta={};blocks=[];names=[]
 for c in cats:
  levels=sorted(reference[c].fillna('Missing').astype(str).unique().tolist())
  v=f[c].fillna('Missing').astype(str);unknown=~v.isin(levels)
  v=v.where(~unknown,'Unknown');lev=levels+['Unknown']
  mat=pd.get_dummies(pd.Categorical(v,categories=lev),dtype=float)
  blocks.append(mat.to_numpy());names += [c+'='+s for s in lev]
  meta[c]=dict(levels=lev,unknown_rows=int(unknown.sum()))
 for c in nums:
  v=pd.to_numeric(f[c],errors='coerce').to_numpy(dtype=float,copy=True);r=pd.to_numeric(reference[c],errors='coerce').to_numpy(dtype=float)
  med=float(np.nanmedian(r));assert np.isfinite(med)
  missing=~np.isfinite(v);v[missing]=med
  # A missing speed flag is fixed in advance; geometry is complete by inclusion.
  blocks.append(v[:,None]);names.append(c)
  if c=='release_speed':blocks.append(missing.astype(float)[:,None]);names.append(c+'_missing')
  meta[c]=dict(imputed=int(missing.sum()),reference_median=med)
 return np.column_stack(blocks),names,meta

def absorb(a,groups):
 a=a.copy().astype(float);codes=[pd.factorize(g,sort=True)[0] for g in groups];counts=[np.bincount(c) for c in codes]
 for iteration in range(10000):
  old=a.copy() if len(codes)>1 else None
  for c,n in zip(codes,counts):
   sums=np.zeros((len(n),a.shape[1]));np.add.at(sums,c,a);a-=sums[c]/n[c,None]
  if len(codes)==1 or np.max(np.abs(a-old))<1e-10:break
 else:raise RuntimeError('Fixed effects did not converge')
 if len(codes)==1:rank_fe=len(counts[0])
 else:
  assert len(codes)==2
  p=len(counts[0]);q=len(counts[1]);i=codes[0];j=codes[1]+p
  graph=sparse.coo_matrix((np.ones(2*len(i)),(np.r_[i,j],np.r_[j,i])),shape=(p+q,p+q)).tocsr()
  nc=connected_components(graph,directed=False,return_labels=False);rank_fe=p+q-nc
 return a,rank_fe,iteration+1

def model(label,f,reference,cats,nums,fes,cluster_player,headline=True):
 assert len(f)>0 and f.t.nunique()==2 and f.y.nunique()==2
 X,names,meta=controls(f,reference,cats,nums)
 a=np.column_stack([f.y.to_numpy(float),f.t.to_numpy(float),X]);a,rank_fe,iterations=absorb(a,[f[g] for g in fes])
 y=a[:,0];t=a[:,1];Z=a[:,2:]
 nonzero=np.linalg.norm(Z,axis=0)>1e-8;Z=Z[:,nonzero];names=[s for s,ok in zip(names,nonzero) if ok]
 cz,_,rankz,_=linalg.lstsq(Z,t,cond=1e-10);rt=t-Z@cz
 norm=float(rt@rt);assert norm>1e-7,'Exposure unidentified after adjustment'
 beta=float(rt@y/norm)
 gamma,_,rankz2,_=linalg.lstsq(Z,y-beta*t,cond=1e-10);assert rankz==rankz2
 resid=y-beta*t-Z@gamma;n=len(f);rank=rank_fe+rankz+1;assert rank<n
 influence=rt*resid/norm
 def cluster(c):
  code,levels=pd.factorize(c,sort=True);G=len(levels);assert G>1
  sums=np.bincount(code,weights=influence);return float(G/(G-1)*(n-1)/(n-rank)*(sums@sums)),G
 vg,ng=cluster(f.game_pk);vp,np_=cluster(f[cluster_player]);vi,ni=cluster(pd.MultiIndex.from_frame(f[['game_pk',cluster_player]]))
 v2=vg+vp-vi;v=max(vg,vp,v2);se=np.sqrt(v);df=min(ng,np_)-1
 q=stats.t.ppf(.975,df);qb=stats.t.ppf(1-.05/(2*4),df)
 ans=dict(candidate=label,headline=headline,n=n,games=ng,player_cluster=cluster_player,players=np_,pitchers=f.pitcher.nunique(),batters=f.batter.nunique(),catchers=f.fielder_2.nunique(),n0=int(f.t.eq(0).sum()),n1=int(f.t.eq(1).sum()),y0=int(f.loc[f.t.eq(0),'y'].sum()),y1=int(f.loc[f.t.eq(1),'y'].sum()),rate0=float(f.loc[f.t.eq(0),'y'].mean()),rate1=float(f.loc[f.t.eq(1),'y'].mean()),effect_pp=100*beta,se_pp=100*se,lo95_pp=100*(beta-q*se),hi95_pp=100*(beta+q*se),lo_family_pp=100*(beta-qb*se),hi_family_pp=100*(beta+qb*se),pvalue=float(2*stats.t.sf(abs(beta/se),df)),df=df,rank_full=rank,rank_context=rankz,rank_fixed_effects=rank_fe,absorption_iterations=iterations,variance_game=vg,variance_player=vp,variance_two_way=v2,variance_intersection=vi,variance_choice='maximum of game, player, two-way',treatment_partial_ss=norm,treatment_total_ss=float(np.sum((f.t-f.t.mean())**2)),fitted_outside_unit_interval=int(((f.y.to_numpy()-resid<0)|(f.y.to_numpy()-resid>1)).sum()),fixed_effects=fes,categories=cats,numeric=nums)
 dump(label+'_model_metadata.json',dict(results=ans,controls=meta,columns=names,protocol_sha256=sha(HERE/'protocol.json')))
 save(label+'_analysis_rows',f[KEY+['pitcher','batter','fielder_2','t','y','cell']])
 RESULTS.append(ans)
 for v,g in f.groupby('t'):
  RAW.append(dict(candidate=label,t=int(v),n=len(g),events=int(g.y.sum()),rate=float(g.y.mean()),games=g.game_pk.nunique(),pitchers=g.pitcher.nunique(),batters=g.batter.nunique(),catchers=g.fielder_2.nunique()))
 print(label,json.dumps({k:ans[k] for k in ['n','n0','n1','y0','y1','effect_pp','lo95_pp','hi95_pp']}),flush=True)
 return ans

CONTEXT=['bases','outs_when_up','phase','score','month']

def next_pitch(p):
 cols=['at_bat_number','pitcher','batter','balls','strikes','description','family','fastball','inning','inning_topbot','stand']+CONTEXT
 cols=list(dict.fromkeys(cols));n=p.groupby('game_pk',sort=False)[cols].shift(-1).add_prefix('next_')
 f=pd.concat([p,n],axis=1)
 mask=f.ordinary&f.tracked&f.distance.abs().le(3)&f.next_at_bat_number.eq(f.at_bat_number)&f.next_pitcher.eq(f.pitcher)&f.next_batter.eq(f.batter)&f.next_inning.le(9)&~f.next_description.isin(AUTOMATIC)&f.next_family.ne('Other')&f.next_family.notna()
 balls=f.balls+f.final_human_call.eq('B').astype(int);strikes=f.strikes+f.final_human_call.eq('S').astype(int)
 f['count_consistent']=f.next_balls.eq(balls)&f.next_strikes.eq(strikes)&balls.le(3)&strikes.le(2)
 f=f[mask&f.count_consistent].copy();f['t']=f.review;f['y']=f.next_fastball.astype(int)
 f['resulting_count']=f.next_balls.astype(int).astype(str)+'-'+f.next_strikes.astype(int).astype(str)
 f['x_norm']=f.plate_x/(17/24);f['x_sq']=f.x_norm**2;f['z_sq']=f.z_norm**2
 for c in CONTEXT+['stand','inning']:f[c]=f['next_'+c]
 return f

def familiarity(p,history):
 shared=pd.concat([h.loc[~h.description.isin(AUTOMATIC)&h.pitch_type.ne('PO')&h.fielder_2.notna(),['pitcher','fielder_2']] for h in history]).groupby(['pitcher','fielder_2']).size().rename('prior_shared_pitches')
 f=p[p.ordinary&p.tracked&p.human_call.eq('B')&p.distance.lt(-.5)&p.def_inventory.gt(0)&p.fielder_2.notna()&p.family.ne('Other')].copy()
 f=f.merge(shared,on=['pitcher','fielder_2'],how='left',validate='many_to_one');f.prior_shared_pitches=f.prior_shared_pitches.fillna(0).astype(int)
 f['t']=f.prior_shared_pitches.ge(300).astype(int);f['y']=f.catcher_attempt.astype(int)
 stage('C2','all estimated eligible errors before familiarity restriction',f)
 save('C2_familiarity_exposure',f.groupby(['split',pd.cut(f.prior_shared_pitches,[-1,0,299,np.inf],labels=['zero','1-299','300+'])],observed=True).agg(n=('game_pk','size'),events=('y','sum'),games=('game_pk','nunique')).reset_index())
 f=f[f.prior_shared_pitches.eq(0)|f.prior_shared_pitches.ge(300)].copy();f['depth']=-f.distance
 f['depth_bin']=pd.cut(f.depth,[.5,1,2,3,np.inf]).astype(str)
 f['depth_hinge1']=(f.depth-1).clip(lower=0);f['depth_hinge3']=(f.depth-3).clip(lower=0)
 return f

def home_challenge(p):
 f=p[p.ordinary&p.tracked&p.human_call.eq('S')&p.distance.gt(.5)&p.bat_inventory.gt(0)&p.family.ne('Other')].copy();f['t']=f.home;f['y']=f.batter_attempt
 f['distance_bin']=pd.cut(f.distance,[.5,1,2,3,np.inf]).astype(str)
 f['distance_hinge1']=(f.distance-1).clip(lower=0);f['distance_hinge3']=(f.distance-3).clip(lower=0)
 return f

def hard_contact(h):
 h=h.copy();h['pitcher_game_pitch']=h.groupby(['game_pk','pitcher']).cumcount()+1
 terminal=h.groupby(['game_pk','at_bat_number'],sort=False).tail(1).copy()
 first=h.groupby(['game_pk','at_bat_number'],sort=False).head(1).copy()
 # Explicit next numbered PA, never the next available selected contact.
 terminal['next_pa']=terminal.at_bat_number+1
 fields=['game_pk','at_bat_number','pitcher','inning','inning_topbot','events','description','launch_speed','launch_angle','bb_type','family']
 prev=terminal[fields+['next_pa']].rename(columns={c:'prev_'+c for c in fields if c!='game_pk'})
 f=first.merge(prev,left_on=['game_pk','at_bat_number'],right_on=['game_pk','next_pa'],how='inner',validate='one_to_one')
 f=f[f.pitcher.eq(f.prev_pitcher)&f.inning.eq(f.prev_inning)&f.inning_topbot.eq(f.prev_inning_topbot)&f.prev_description.eq('hit_into_play')&f.prev_launch_speed.notna()&f.prev_events.notna()&f.prev_bb_type.notna()&f.prev_family.ne('Other')&~f.description.isin(AUTOMATIC)&f.family.ne('Other')&f.balls.eq(0)&f.strikes.eq(0)].copy()
 f['t']=f.prev_launch_speed.ge(95).astype(int);f['y']=f.fastball.astype(int)
 f['cell']=cell(f,['prev_events','stand','outs_when_up','bases'])
 return f

def main():
 p=pd.read_pickle(OUT/'authorized_2026.pkl.gz');auth(p);assert p.split.isin(['training','exploration']).all()
 hist=[pd.read_pickle(OUT/f'historical_{y}.pkl.gz') for y in [2024,2025]]
 for f,y in zip(hist,[2024,2025]):assert f.year.eq(y).all()
 dump('protocol_hash_before_models.json',dict(sha256=sha(HERE/'protocol.json')))
 f1=next_pitch(p);stage('C1','eligible training preview',f1[f1.split.eq('training')]);stage('C1','eligible exploration',f1[f1.split.eq('exploration')])
 tr=f1[f1.split.eq('training')].copy();f=f1[f1.split.eq('exploration')].copy()
 f=overlap('C1',f,['resulting_count','family','final_human_call'],[20,5],3,'pitcher',[20,3])
 model('C1',f,tr,['resulting_count','final_human_call','family','stand']+[c for c in CONTEXT if c!='phase']+['inning'],['release_speed','x_norm','z_norm','x_sq','z_sq','distance'],['pitcher'],'pitcher')
 f2=familiarity(p,hist);stage('C2','eligible exploration zero or300+',f2[f2.split.eq('exploration')]);stage('C2','eligible training preview zero or300+',f2[f2.split.eq('training')])
 tr=f2[f2.split.eq('training')].copy();f=f2[f2.split.eq('exploration')].copy()
 f=overlap('C2',f,['boundary','depth_bin','two_strike'],5,3,'pitcher',2)
 model('C2',f,tr,['boundary','count','def_inventory','family','stand']+CONTEXT,['release_speed','depth','depth_hinge1','depth_hinge3'],['pitcher','fielder_2'],'fielder_2')
 f3=home_challenge(p);stage('C3','eligible exploration',f3[f3.split.eq('exploration')]);stage('C3','eligible training preview',f3[f3.split.eq('training')])
 tr=f3[f3.split.eq('training')].copy();f=f3[f3.split.eq('exploration')].copy()
 f=overlap('C3',f,['boundary','distance_bin','two_strike','bat_inventory'],10,3,'batter',2)
 model('C3',f,tr,['boundary','count','bat_inventory','family','p_throws']+CONTEXT,['release_speed','distance','distance_hinge1','distance_hinge3'],['batter'],'batter')
 f4=[hard_contact(h) for h in hist]
 for year,f in zip([2024,2025],f4):stage(f'C4_{year}','eligible immediate transitions',f)
 cells,tab=eligible_cells(f4[0],20,5);tab['candidate']='C4_2024_frozen_cells';tab['iteration']=0;SUPPORT.append(tab)
 for year,f in zip([2024,2025],f4):
  f=f[f.cell.isin(cells)].copy();stage(f'C4_{year}','2024 common cells',f)
  s=f.groupby(['pitcher','t']).size().unstack('t',fill_value=0).reindex(columns=[0,1],fill_value=0);keep=s.index[s.ge(10).all(axis=1)];f=f[f.pitcher.isin(keep)].copy();stage(f'C4_{year}','pitcher overlap',f)
  model(f'C4_{year}',f,f4[0],['prev_events','prev_bb_type','prev_family','stand']+CONTEXT,['pitcher_game_pitch'],['pitcher'],'pitcher',headline=year==2025)
 save('sample_funnel',pd.DataFrame(AUDIT));save('support_cells',pd.concat(SUPPORT,ignore_index=True));save('raw_rates',pd.DataFrame(RAW));save('effects',pd.DataFrame(RESULTS))
 dump('verification_analysis.json',dict(earlier_files_preserved=protect(),authorized_games=1942,protected_games_accessed=False,models=5,headline_models=4,specification_search=False,protocol_sha256=sha(HERE/'protocol.json')))

if __name__=='__main__':main()
