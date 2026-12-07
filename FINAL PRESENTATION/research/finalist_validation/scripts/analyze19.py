from common import *
from models import fit,overlap,rate
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss,roc_auc_score
from scipy.stats import t
from statsmodels.stats.multitest import multipletests
o=pd.read_pickle(OUT/'logs/authorized_opportunities.pkl.gz');auth(o)
e=o[o.split.eq('exploration')&o.own_inventory.isin([1,2])].copy();q=subset19(e)
existing=pd.read_csv(OUT/'results/project19_models.csv') if (OUT/'results/project19_models.csv').exists() else pd.DataFrame()
rows=[existing] if len(existing) else [];infos=[]
def run(s,label,outcomes=('attempt',),features=None,**kw):
 if len(existing) and label in set(existing.model):
  print(label,'reused identical completed fit',flush=True)
  return existing[existing.model.eq(label)]
 print(label,len(s),flush=True)
 if features is None:features={'corner':s.corner_exposure}
 r,inf,audit=fit(s,features,label,outcomes=outcomes,**kw);rows.append(r);infos.append(inf)
 save('results/project19_models.csv',pd.concat(rows,ignore_index=True))
 if audit is not None and label=='primary':audit.to_pickle(OUT/'logs/project19_primary_influence.pkl.gz',compression={'method':'gzip','mtime':0})
 return r
run(q,'primary',outcomes=('attempt','won_request','lost_request'))
for definition in ['broad','strict','vertex2']:run(subset19(e,definition),definition)
run(subset19(e,buffer=.25),'buffer_quarter')
run(q,'quadratic_spatial',spatial='quadratic')
run(q,'game_fixed_effects',groups=('catcher','pitcher','batter','game_fe'))
for column,label in [('catcher','exclude_top3_catchers'),('team','exclude_top3_teams')]:
 top=q[q.corner_exposure.eq(1)].groupby(column).size().nlargest(3).index
 dump('logs/'+label+'.json',dict(ids=top.tolist(),selection='largest corner opportunity counts, not outcomes'))
 run(q[~q[column].isin(top)],label)
for wrong,label in [(True,'estimated_error_stratum'),(False,'estimated_correct_stratum')]:
 s=q[q.margin.gt(0).eq(wrong)];run(s,label)
quadrants=sorted(q.quadrant.unique());features={a:q.corner_exposure*q.quadrant.eq(a) for a in quadrants}
run(q,'four_corners',features=features)

# Review-calibrated score: trained only on reviewed defensive TRAINING pitches, distance input only.
tr=o[o.split.eq('training')&o.role.eq('Defense')&o.attempt.eq(1)&o.own_inventory.isin([1,2])].copy()
cal=LogisticRegression(C=1,solver='lbfgs',max_iter=1000).fit(tr[['margin']].clip(-4,4),tr.success_official)
q['review_score']=cal.predict_proba(q[['margin']].clip(-4,4))[:,1]
q['score_decile']=np.minimum((q.review_score*10).astype(int),9)
calib=[];rb=[]
te=e[e.role.eq('Defense')&e.attempt.eq(1)].copy();te['review_score']=cal.predict_proba(te[['margin']].clip(-4,4))[:,1]
for name,s in [('all',te),('arc',te[te.corner_arc]),('face',te[~te.corner_arc])]:
 calib.append(dict(sample=name,n=len(s),wins=int(s.success_official.sum()),mean_predicted=s.review_score.mean(),observed=s.success_official.mean(),brier=brier_score_loss(s.success_official,s.review_score),auc=roc_auc_score(s.success_official,s.review_score)))
for (corner,bin),s in te.groupby([te.corner_arc,np.minimum((te.review_score*10).astype(int),9)]):
 rb.append(dict(corner=corner,score_decile=bin,n=len(s),predicted=s.review_score.mean(),observed=s.success_official.mean()))
save('results/project19_score_validation.csv',pd.DataFrame(calib));save('results/project19_score_reliability.csv',pd.DataFrame(rb))
dump('logs/review_calibrator.json',dict(training_reviews=len(tr),training_games=tr.game_pk.nunique(),intercept=float(cal.intercept_[0]),slope=float(cal.coef_[0,0]),clip_in=4,inputs=['margin'],C=1,warning='P(official success|measured distance,selected reviewed training opportunities), not validated unchallenged truth or player private probability'))
cellcols=['score_decile','count_stand','own_inventory','family','stand','p_throws','phase']
r,cells=overlap(q,q.corner_exposure,cellcols,'review_score_overlap');rows.append(r);save('results/project19_probability_overlap_cells.csv',cells)
# Support-only disclosure for estimated-error region in the matched target.
q[KEY+['corner_exposure','review_score','score_decile','margin','quadrant','attempt','success_official']].to_csv(OUT/'results/project19_probability_comparison_rows.csv',index=False)

# Raw selected spatial distribution and opportunity rates; official outcomes on selected reviews only.
spatial=[]
for definition in ['primary','broad']:
 a=subset19(e,definition)
 for (exposure,quad),s in a.groupby(['corner_exposure','quadrant']):
  requests=s[s.attempt.eq(1)]
  spatial.append(dict(definition=definition,corner=exposure,quadrant=quad,opportunities=len(s),requests=len(requests),wins=int(s.won_request.sum()),estimated_errors=int(s.margin.gt(0).sum()),selected_success=s.won_request.sum()/len(requests) if len(requests) else np.nan,corrections_per100=100*s.won_request.mean(),mean_distance=s.distance.mean(),geometry_review_agreement=float(requests.margin.gt(0).eq(requests.success_official.eq(1)).mean()) if len(requests) else np.nan))
save('results/project19_spatial_distribution.csv',pd.DataFrame(spatial))
raw=[]
for definition in ['primary','broad']:
 a=subset19(e,definition)
 for exposure,s in a.groupby('corner_exposure'):
  for y in ['attempt','won_request','lost_request']:
   raw.append(dict(definition=definition,corner=exposure,outcome=y,**rate(s,y)))
save('results/project19_raw_rates.csv',pd.DataFrame(raw))
consistency=[]
for unit in ['catcher','team']:
 for ident,s in q.groupby(unit):
  a=s[s.corner_exposure.eq(1)];b=s[s.corner_exposure.eq(0)]
  if not len(a) or not len(b):continue
  diff=a.attempt.mean()-b.attempt.mean()
  influence=np.where(s.corner_exposure.eq(1),(s.attempt-a.attempt.mean())/len(a),-(s.attempt-b.attempt.mean())/len(b))
  ng=s.game_pk.nunique();scores=pd.Series(influence,index=s.index).groupby(s.game_pk).sum();se=float(np.sqrt((scores*scores).sum()*ng/(ng-1))) if ng>1 else np.nan
  consistency.append(dict(unit=unit,id=ident,corner_n=len(a),face_n=len(b),corner_requests=int(a.attempt.sum()),face_requests=int(b.attempt.sum()),games=ng,raw_difference=diff,ci_low=diff-t.ppf(.975,ng-1)*se,ci_high=diff+t.ppf(.975,ng-1)*se,qualification='Raw conditional-geometry difference, not adjusted player skill or evidence of universal effect'))
save('results/project19_consistency.csv',pd.DataFrame(consistency))
allr=pd.concat(rows,ignore_index=True);allr['holm_p']=np.nan;mask=allr.p_value.notna();allr.loc[mask,'holm_p']=multipletests(allr.loc[mask,'p_value'],method='holm')[1]
save('results/project19_models.csv',allr)
audit=pd.read_pickle(OUT/'logs/project19_primary_influence.pkl.gz')
primary_info=[]
for group in ['game_pk','catcher','pitcher','batter','team']:
 w=(audit.linear_weight**2).groupby(audit[group]).sum();w=w/w.sum();primary_info.append(dict(model='primary',term='corner',unit=group,nominal_units=len(w),information_effective_units=float(1/np.sum(w*w)),max_information_share=float(w.max())))
save('results/project19_information.csv',pd.concat([pd.DataFrame(primary_info)]+infos,ignore_index=True))
dump('logs/project19_run.json',dict(models=allr.model.nunique(),scalar_results=len(allr),primary_n=len(q),plan_sha256=sha(OUT/'logs/protocol.json'),preserved_files=preserve(),protected_outcomes_accessed=False))
print(allr[['model','term','outcome','n','estimate','ci_low','ci_high','holm_p']].to_string(index=False),flush=True)
