from pathlib import Path
import os, json, hashlib, sys
import numpy as np
import pandas as pd
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[1]
KEY=['game_pk','at_bat_number','pitch_number']
for n in ['results','logs','sources','figures','build']:(OUT/n).mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def dump(name,a):
 (OUT/name).write_text(json.dumps(a,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x),allow_nan=False)+'\n')
def save(name,a):a.to_csv(OUT/'results'/name,index=False)
def split():
 a=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv')
 no=set(a.loc[a.split.eq('reserved_confirmation'),'game_pk'])
 yes=set(a.loc[a.split.isin(['training','exploration']),'game_pk'])
 explore=set(a.loc[a.split.eq('exploration'),'game_pk'])
 assert len(no)==483 and len(yes)==1942 and len(explore)==1339 and not yes&no
 return a,yes,no,explore
def auth(a,exploration=True):
 _,yes,no,ex=split();assert set(a.game_pk)<=(ex if exploration else yes) and not set(a.game_pk)&no
def load(role):
 a=pd.read_pickle(ROOT/f'abs_poster_final/logs/audited_rows_{role}.pkl.gz').reset_index(drop=True)
 auth(a);assert not a.duplicated(KEY).any();return a
EDGES=[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf]
DIMS=['inning','count','stance','score','geometry']
def cellframe(s):
 return pd.DataFrame(dict(inning=s.inning.astype(int),count=s.balls.astype(int)*3+s.strikes.astype(int),stance=s.stand,
             score=np.where(s.score<-2,-1,np.where(s.score>2,1,0)),geometry=pd.cut(s.margin,EDGES,labels=False)))
def support(s,dims=None,minn=5,mingames=3,side=False):
 a=cellframe(s)
 if side:a['geometry']=(s.margin>0).astype(int)
 dims=DIMS if dims is None else dims
 codes=pd.factorize(pd.MultiIndex.from_frame(a[dims]))[0] if dims else np.zeros(len(s),int)
 a=a.assign(cell=codes,bank=s.own_inventory.to_numpy(),game=s.game_pk.to_numpy(),attempt=s.attempt.to_numpy(),correction=s.won_request.to_numpy())
 g=a.groupby(['cell','bank']).agg(n=('game','size'),games=('game','nunique'),requests=('attempt','sum'),corrections=('correction','sum')).unstack('bank').fillna(0)
 keep=(g['n'][1]>=minn)&(g['n'][2]>=minn)&(g['games'][1]>=mingames)&(g['games'][2]>=mingames)
 reason=np.select([(g['n'][1]==0)|(g['n'][2]==0),(g['n'][1]<minn)|(g['n'][2]<minn),(g['games'][1]<mingames)|(g['games'][2]<mingames)],['no_opposite_group','insufficient_opportunities','insufficient_games'],default='retained')
 g.columns=[f'{c}_{int(b)}' for c,b in g.columns]
 g['reason']=reason;g['keep']=keep
 ledger=g.reset_index().merge(a[['cell']+dims].drop_duplicates(),on='cell',validate='one_to_one') if dims else g.reset_index()
 return np.isin(codes,g.index[keep]),codes,ledger
