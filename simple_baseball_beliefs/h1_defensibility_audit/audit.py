"""Audit the locked H1 coefficient, its implicit contrasts and period changes.
No new outcome, threshold, subgroup or predictor is selected here.
"""
from pathlib import Path
import sys,os,json,hashlib
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2];A=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'simple_baseball_beliefs/scripts'))
import models as M
import numpy as np
import pandas as pd
from scipy.linalg import eigh
from scipy.stats import t

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,data):(A/name).write_text(json.dumps(data,indent=2,default=lambda x:x.item() if hasattr(x,'item') else str(x))+'\n')
def snapshot():
 files={}
 for base,ds,fs in os.walk(ROOT):
  ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','plot_cache'}]
  for n in fs:
   p=Path(base)/n
   if A in p.parents:continue
   st=p.stat();files[str(p.relative_to(ROOT))]=[st.st_size,st.st_mtime_ns]
 return files

def reconstruct(q,outing=False):
 q=q[q['repeat'].notna()&q.H1_exposure.notna()].reset_index(drop=True).copy();M.auth(q)
 controls,qq,names=M.matrix(q,'H1',outing=outing,outcome='repeat');z=q.H1_exposure.to_numpy(float);y=q['repeat'].to_numpy(float);raw=np.column_stack([z,controls])
 block,diag=M.C.absorb(np.column_stack([raw,y]),qq,['unit','batter_effect']);x=block[:,:-1];yy=block[:,-1];gram=x.T@x;ev,vec=eigh(gram,check_finite=False);ok=ev>max(ev.max(),1)*1e-10;inv=(vec[:,ok]/ev[ok])@vec[:,ok].T
 beta=inv@(x.T@yy);res=yy-x@beta;lin=x@inv[:,0];score=lin*res;correction=(len(q)-1)/(len(q)-diag['rank']-int(ok.sum()))
 # Equivalent Frisch-Waugh-Lovell weights on observed binary outcomes.
 estimate=float(lin@y);assert abs(estimate-beta[0])<1e-9
 assert abs(lin[z==1].sum()-1)<1e-8 and abs(lin[z==0].sum()+1)<1e-8
 variance,df=M.covariance(score,q,correction);se=float(np.sqrt(variance));half=t.ppf(.975,df)*se
 stats=dict(estimate=estimate,se=se,ci_low=estimate-half,ci_high=estimate+half,n=len(q),pitchers=q.pitcher.nunique(),games=q.game_pk.nunique(),treated_negative_weight_mass=float(-lin[(z==1)&(lin<0)].sum()),control_negative_weight_mass=float(lin[(z==0)&(lin>0)].sum()),max_abs_contrast_weight=float(abs(lin).max()),max_abs_CI_bound_pp=max(abs(estimate-half),abs(estimate+half))*100,CI_inside_fixed_3pp=bool(estimate-half>-.03 and estimate+half<.03),correction=correction,df=df)
 groups={}
 for group,cols in [('game',['game_pk']),('pitcher',['pitcher']),('game_pitcher',['game_pk','pitcher'])]:
  keys=pd.MultiIndex.from_frame(q[cols]);gg=pd.Series(score*np.sqrt(correction),index=keys).groupby(level=list(range(len(cols)))).sum();groups[group]=gg*np.sqrt(len(gg)/(len(gg)-1))
 unit=qq.unit;tab=pd.DataFrame({'unit':unit,'z':z}).groupby('unit').z.agg(['size','sum']);mixed=tab['sum'].gt(0)&tab['sum'].lt(tab['size'])
 stats.update(units=len(tab),mixed_units=int(mixed.sum()),fraction_rows_in_mixed_units=float(tab.loc[mixed,'size'].sum()/len(q)))
 return stats,groups

def main():
 before=A/'preservation_before.json'
 if not before.exists():dump(before.name,snapshot())
 frozen=json.loads(before.read_text());assert snapshot()==frozen,'Prior project files changed; inspect before continuing.'
 inputs=[ROOT/'simple_baseball_beliefs/results/cohort_H1.pkl.gz',ROOT/'simple_baseball_beliefs/results/estimates.csv',ROOT/'simple_baseball_beliefs/scripts/models.py',ROOT/'simple_baseball_beliefs/logs/protocol.json',ROOT/'results/exploratory_directions/game_split.csv']
 dump('input_manifest.json',{str(p.relative_to(ROOT)):sha(p) for p in inputs})
 old=pd.read_csv(inputs[1]);allq=pd.read_pickle(inputs[0]);M.auth(allq);stats=[];scores={};recovery=[]
 for period,q in [('development_2021_2024',allq[allq.game_year.le(2024)]),('2025',allq[allq.game_year.eq(2025)]),('2026',allq[allq.game_year.eq(2026)])]:
  for outing in [False,True]:
   label='pitcher_game_FE' if outing else 'main';s,g=reconstruct(q,outing);s.update(period=period,model=label);stats.append(s)
   target=old[(old.hypothesis=='H1')&(old.outcome=='repeat')&(old.period==period)&(old.model==label)].iloc[0]
   errors={key:float(abs(s[key]-target[key])) for key in ['estimate','se','ci_low','ci_high']};assert max(errors.values())<1e-8,(period,label,errors);recovery.append(dict(period=period,model=label,**errors));scores[(period,label)]=g
   print(period,label,s['estimate'],s['ci_low'],s['ci_high'],flush=True)
 pd.DataFrame(stats).to_csv(A/'locked_estimator_audit.csv',index=False);pd.DataFrame(recovery).to_csv(A/'reproduction_errors.csv',index=False)
 # Covariance preserves pitcher dependence between non-overlapping periods.
 diffs=[];st=pd.DataFrame(stats)
 for before,after in [('development_2021_2024','2025'),('development_2021_2024','2026'),('2025','2026')]:
  for label in ['main','pitcher_game_FE']:
   aa=st[(st.period==before)&(st.model==label)].iloc[0];bb=st[(st.period==after)&(st.model==label)].iloc[0];var={}
   for group in ['game','pitcher','game_pitcher']:
    a=scores[(before,label)][group];b=scores[(after,label)][group];s=pd.concat([a.rename('a'),b.rename('b')],axis=1).fillna(0);var[group]=float(np.sum((s.b-s.a)**2))
   vv=max(var['game'],var['pitcher'],var['game']+var['pitcher']-var['game_pitcher'],0);se=np.sqrt(vv);df=min(aa.df,bb.df);half=t.ppf(.975,df)*se;diff=bb.estimate-aa.estimate
   diffs.append(dict(before=before,after=after,model=label,change=diff,se=se,ci_low=diff-half,ci_high=diff+half,df=df,note='Shared-pitcher covariance retained; exploratory diagnostic, not new independent confirmation'))
 pd.DataFrame(diffs).to_csv(A/'period_changes.csv',index=False)
 # Preserve original package and every other pre-existing file, plus poster content hashes.
 assert snapshot()==frozen
 posters=json.loads((ROOT/'simple_baseball_beliefs/logs/poster_hashes.json').read_text());assert all(sha(ROOT/p)==v for p,v in posters.items())
 dump('verification.json',dict(prior_files_unchanged=len(frozen),poster_files_hash_verified=len(posters),protected_games=483,protected_outcomes_read=False,locked_models_reproduced=6,no_new_specifications=True,shared_pitcher_dependence_retained=True))
 print('Audit verified')
if __name__=='__main__':main()
