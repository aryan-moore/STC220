"""One prespecified conditional log-OR interaction, game-clustered working inference."""
import numpy as np,pandas as pd
from scipy.stats import t

def result(f,label):
 j=f.d.names.index('role_last');g=np.zeros(len(f.b));g[j]=1;a=f.influence(g).ravel();codes,keys=pd.factorize(f.q.game_pk,sort=True);G=len(keys);scores=np.bincount(codes,weights=a,minlength=G);variance=float(scores@scores*G/(G-1))
 if G<2 or not np.isfinite(variance) or variance<=0:raise ValueError('Game-cluster variance unavailable')
 se=np.sqrt(variance);value=float(f.b[j]);df=G-1;crit=t.ppf(.975,df);lo=value-crit*se;hi=value+crit*se
 return dict(sample=label,n=len(f.q),requests=int(f.q.attempt.sum()),games=G,teams=int(f.q.team.nunique()),features=len(f.b),gradient=float(f.gradient),log_OR_ratio=value,se_game=se,df=df,OR_ratio=float(np.exp(value)),low=float(np.exp(lo)),high=float(np.exp(hi)),p_two_sided=float(2*t.sf(abs(value/se),df)),criterion_upper95_below1=bool(hi<0),inference='centered penalized-score game sandwich; G/(G-1), t(G-1)'),pd.DataFrame({'game_pk':keys,'logOR_influence':scores})
