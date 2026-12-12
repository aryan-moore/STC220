"""Bounded expected-value extension; write only this new output folder."""
from pathlib import Path
import os,sys,json,hashlib,importlib.util
os.environ.setdefault('OPENBLAS_NUM_THREADS','1');os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np,pandas as pd
from scipy.special import expit
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent;R=OUT/'results';D=OUT/'data';S=OUT/'sources';F=OUT/'figures';B=OUT/'build';KEY=['game_pk','at_bat_number','pitch_number'];ROLES=['Batter','Defense'];SEED=2201208
for p in [R,D,S,F,B]:p.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR',str(B/'mplconfig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for a in iter(lambda:f.read(1048576),b''):h.update(a)
 return h.hexdigest()
def dump(name,obj):
 def cv(v):
  if isinstance(v,(np.integer,np.floating,np.bool_)):return v.item()
  if isinstance(v,np.ndarray):return v.tolist()
  return str(v)
 (R/(name+'.json')).write_text(json.dumps(obj,indent=2,default=cv)+'\n')
def save(name,q):q.to_csv(R/(name+'.csv'),index=False)
def auth(q,training=False):
 s=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');yes=set(s.loc[s.split.eq('training') if training else s.split.isin(['training','exploration']),'game_pk']);no=set(s.loc[s.split.eq('reserved_confirmation'),'game_pk']);assert len(no)==483 and len(yes)==(603 if training else 1942) and set(q.game_pk)<=yes and not set(q.game_pk)&no
def read():
 q=pd.read_pickle(D/'opportunities.pkl.gz');auth(q);return q
def module(name,path):
 sp=importlib.util.spec_from_file_location(name,ROOT/path);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def distance(q,r=1.45):
 x=np.abs(q.plate_x.to_numpy())*12-8.5;z=np.maximum(q.sz_bot.to_numpy()-q.plate_z.to_numpy(),q.plate_z.to_numpy()-q.sz_top.to_numpy())*12
 return np.hypot(np.maximum(x,0),np.maximum(z,0))+np.minimum(np.maximum(x,z),0)-r
def state_index(q):return ((q.bases.to_numpy(int)*3+q.outs_when_up.to_numpy(int))*4+q.balls.to_numpy(int))*3+q.strikes.to_numpy(int)
def walk(base):
 return base|1|(2 if base&1 else 0)|(4 if base&3==3 else 0),int(base==7)

def values(q,rv,params,tie=.48998822143698467):
 """Ball and strike counterfactual states; returns batting-side WP gain.
 Extra-inning baseline WP reuses ninth-inning coefficients and is labeled.
 A third out resets the count/bases; tied regulation ends use historical WP.
 """
 inn=q.inning.to_numpy(int);bot=q.inning_topbot.eq('Bot').to_numpy();tm=(inn-1)*2+bot;hd=(q.bat_score-q.fld_score).to_numpy()*np.where(bot,1,-1);base=q.bases.to_numpy(int);out=q.outs_when_up.to_numpy(int);ball=q.balls.to_numpy(int);strike=q.strikes.to_numpy(int);re=rv.RE.to_numpy();b=np.asarray(params)
 def wp(time,score,ba,ou,bb,ss):
  effective=np.minimum(time,17);effective=np.where(time>=18,16+(time%2),effective)
  st=((ba*3+ou)*4+bb)*3+ss
  return expit(b[effective]+b[18+effective]*np.clip(score,-10,10)+b[36+effective]*np.where(time%2==1,1,-1)*re[st])
 nb=np.array([walk(int(x))[0] for x in base]);forced=(base==7).astype(int);walked=ball==3;bs=np.where(walked,nb,base);bb=np.where(walked,0,ball+1);ss=np.where(walked,0,strike);hdb=hd+walked*forced*np.where(bot,1,-1)
 pb=wp(tm,hdb,bs,out,bb,ss);pb=np.where(bot&(inn>=9)&(hdb>0),1,pb)
 ko=strike==2;os=out+ko;end=os==3;newtm=tm+end;newout=np.where(end,0,os);newbase=np.where(end,0,base);newbase=np.where(end&(newtm>=18)&(newtm%2==0),2,newbase);newball=np.where(ko,0,ball);newstrike=np.where(ko,0,strike+1)
 ps=wp(newtm,hd,newbase,newout,newball,newstrike)
 ps=np.where(end&(inn>=9)&~bot&(hd>0),1,ps)
 ps=np.where(end&(inn>=9)&bot,np.where(hd>0,1,np.where(hd<0,0,tie)),ps)
 pre=wp(tm,hd,base,out,ball,strike);raw=(pb-ps)*np.where(bot,1,-1)
 return pd.DataFrame(dict(pre_home_wp=pre,home_wp_ball=pb,home_wp_strike=ps,raw_B_wp=raw,B_wp=np.maximum(raw,0),B_run=rv.run_stake.to_numpy()[state_index(q)],walkoff=bot&(inn>=9)&walked&(hdb>0),inning_ending_strikeout=end,extra_coefficient_proxy=inn>=10))
