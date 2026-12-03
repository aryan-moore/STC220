"""Independent full-design checks of the absorbed LPMs and source selections."""
import json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse,linalg
from scipy.sparse.linalg import lsmr
sys.path.insert(0,str(Path(__file__).resolve().parent))
import analyze as a
from prepare import OUT,ROOT,KEY,dump,save,protect,auth,sha

def main():
 p=pd.read_pickle(OUT/'authorized_2026.pkl.gz');split,yes,no=auth(p)
 h=[pd.read_pickle(OUT/f'historical_{y}.pkl.gz') for y in [2024,2025]]
 checks=[]
 def check(name,value,detail=''):
  checks.append(dict(check=name,passed=bool(value),detail=detail));assert value,name
 check('1942 authorized games',p.game_pk.nunique()==1942)
 check('603 training games',p.loc[p.split.eq('training'),'game_pk'].nunique()==603)
 check('1339 exploration games',p.loc[p.split.eq('exploration'),'game_pk'].nunique()==1339)
 check('no protected outcomes queried',not set(p.game_pk)&no)
 check('pitch keys unique',not p.duplicated(KEY).any())
 challenges=pd.read_csv(OUT/'authorized_challenges.csv')
 joined=challenges.merge(p[KEY+['fielder_2','human_call','review']],on=KEY,validate='one_to_one')
 check('all official original calls recovered',joined.original_call.eq(joined.human_call).all())
 catcher_reviews=joined[joined.challenging_player_type.eq('catcher')]
 catcher_mismatch=catcher_reviews[catcher_reviews.catcher.ne(catcher_reviews.fielder_2)]
 save('catcher_id_disagreements',catcher_mismatch)
 check('official review count reconciles',len(challenges)==int(p.review.sum()))
 f1=a.next_pitch(p);f2=a.familiarity(p,h);f3=a.home_challenge(p);f4=[a.hard_contact(x) for x in h]
 source={'C1':f1,'C2':f2,'C3':f3,'C4_2024':f4[0],'C4_2025':f4[1]}
 numerical=[];contact_audit=[]
 for label,f in source.items():
  meta=json.loads((OUT/(label+'_model_metadata.json')).read_text());r=meta['results'];cats=r['categories'];nums=r['numeric'];fes=r['fixed_effects']
  rows=pd.read_csv(OUT/(label+'_analysis_rows.csv'))
  if label=='C2':check(label+' no ambiguous catcher IDs in analysis',rows.merge(catcher_mismatch,on=KEY,how='inner').empty)
  check(label+' key uniqueness',not rows.duplicated(KEY).any())
  z=rows[KEY].merge(f,on=KEY,validate='one_to_one');check(label+' n',len(z)==r['n'])
  check(label+' saved exposures',np.array_equal(z.t,rows.t));check(label+' saved outcomes',np.array_equal(z.y,rows.y))
  if label.startswith('C4'):
   ref=f4[0];year=int(label[-4:]);check(label+' chronological source',z.year.eq(year).all())
   check(label+' 0-0 next batter',z.balls.eq(0).all() and z.strikes.eq(0).all())
   check(label+' same pitcher',z.pitcher.eq(z.prev_pitcher).all())
   check(label+' no half-inning breaks',z.inning.eq(z.prev_inning).all() and z.inning_topbot.eq(z.prev_inning_topbot).all())
   check(label+' measured contact threshold',z.t.eq(z.prev_launch_speed.ge(95).astype(int)).all())
   eligible=f.groupby(['prev_events','t']).size().unstack('t',fill_value=0).reindex(columns=[0,1],fill_value=0)
   analyzed=z.groupby(['prev_events','t']).size().unstack('t',fill_value=0).reindex(columns=[0,1],fill_value=0)
   eventtab=eligible.rename(columns={0:'eligible_soft',1:'eligible_hard'}).join(analyzed.rename(columns={0:'analyzed_soft',1:'analyzed_hard'}),how='left').fillna(0).astype(int).reset_index();eventtab['year']=year;contact_audit.append(eventtab)
   cells=z.groupby(['cell','t']).size().unstack('t',fill_value=0).reindex(columns=[0,1],fill_value=0)
   check(label+' final cells contain both exposure groups',cells.gt(0).all().all(),f'{len(cells)} cells; smallest soft/hard groups {int(cells[0].min())}/{int(cells[1].min())}')
   check(label+' home-run exclusion disclosed',not z.prev_events.eq('home_run').any())
  else:
   ref=f[f.split.eq('training')]
   check(label+' exploration only',z.split.eq('exploration').all())
   check(label+' authorized outcomes',set(z.game_pk)<=yes and not set(z.game_pk)&no)
   check(label+' regulation',z.inning.between(1,9).all())
   if label=='C1':check(label+' final count consistency',z.count_consistent.all())
   if label=='C2':check(label+' familiarity predates 2026',z.prior_shared_pitches.eq(0).where(z.t.eq(0),z.prior_shared_pitches.ge(300)).all())
   if label in ['C2','C3']:
    check(label+' beyond geometry margin',z.distance.abs().gt(.5).all())
    check(label+' positive inventory',z['def_inventory' if label=='C2' else 'bat_inventory'].gt(0).all())
  X,_,_=a.controls(z,ref,cats,nums)
  pieces=[sparse.csr_matrix(z.t.to_numpy(float)[:,None]),sparse.csr_matrix(X)]
  for g in fes:
   codes,lev=pd.factorize(z[g],sort=True);pieces.append(sparse.coo_matrix((np.ones(len(z)),(np.arange(len(z)),codes)),shape=(len(z),len(lev))).tocsr())
  design=sparse.hstack(pieces,format='csr');scales=np.sqrt(np.asarray(design.power(2).sum(axis=0)).ravel());scales[scales<1e-10]=1
  design=design@sparse.diags(1/scales)
  sol=lsmr(design,z.y.to_numpy(float),atol=1e-11,btol=1e-11,maxiter=20000)
  b=sol[0]/scales;delta=abs(b[0]*100-r['effect_pp'])
  check(label+' independent full-design coefficient',delta<.00001,f'absolute difference {delta:.3g} pp, lsmr stop {sol[1]}, iterations {sol[2]}')
  residual=z.y.to_numpy(float)-design@sol[0]
  # Independently project treatment on the unabsorbed nuisance design.
  nu=design[:,1:];st=lsmr(nu,z.t.to_numpy(float),atol=1e-11,btol=1e-11,maxiter=20000);rt=z.t.to_numpy(float)-nu@st[0]
  influence=rt*residual/(rt@rt)
  def v(g):
   code,lev=pd.factorize(g,sort=True);G=len(lev);s=np.bincount(code,weights=influence)
   return G/(G-1)*(len(z)-1)/(len(z)-r['rank_full'])*(s@s)
  vg=v(z.game_pk);vp=v(z[r['player_cluster']]);vi=v(pd.MultiIndex.from_frame(z[['game_pk',r['player_cluster']]]));se=100*np.sqrt(max(vg,vp,vg+vp-vi))
  check(label+' independent clustered standard error',abs(se-r['se_pp'])<.00001,f'absolute difference {abs(se-r["se_pp"]):.3g} pp')
  check(label+' raw denominators',int(rows.t.sum())==r['n1'] and int(rows.y.sum())==r['y0']+r['y1'])
  numerical.append(dict(candidate=label,absorbed_effect_pp=r['effect_pp'],full_design_effect_pp=b[0]*100,absorbed_se_pp=r['se_pp'],full_design_se_pp=se,absolute_difference_pp=delta))
  if label in ['C2','C3']:
   official=z[z.review.eq(1)]
   checks.append(dict(check=label+' geometry agreement with official reviews (descriptive audit)',passed=True,detail=f'{len(official)} estimated-error reviews, {int(official.is_overturned.eq(0).sum())} official confirmations; not silently recoded'))
 check('earlier artifacts preserved',protect()>0)
 manifest=json.loads((OUT/'source_manifest.json').read_text());st=Path(manifest['database']).stat();check('database unchanged',(st.st_size,st.st_mtime_ns)==(manifest['size'],manifest['mtime_ns']))
 check('protocol unchanged since model execution',sha(Path(__file__).parent/'protocol.json')==json.loads((OUT/'protocol_hash_before_models.json').read_text())['sha256'])
 save('C4_contact_events',pd.concat(contact_audit,ignore_index=True));save('numerical_crosscheck',pd.DataFrame(numerical));save('verification_checks',pd.DataFrame(checks));dump('verification_summary.json',dict(checks=len(checks),passed=sum(c['passed'] for c in checks),protected_games_accessed=False,existing_artifacts_preserved=True))
 print(json.dumps(dict(checks=len(checks),passed=sum(c['passed'] for c in checks))),flush=True)

if __name__=='__main__':main()
