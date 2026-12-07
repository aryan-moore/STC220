"""Recover frozen coefficients; inspect balance and bounded new masks.

Existing design functions are extracted with AST to avoid importing scripts
whose globals or output side effects belong to previous analyses.
"""
from common import *
import ast, patsy
from scipy import sparse
from scipy.special import expit
from scipy.sparse.linalg import splu
from scipy.stats import t, spearmanr, pearsonr
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from mechanism import RELAX

def functions(path,names,namespace):
 tree=ast.parse((ROOT/path).read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
 assert {n.name for n in nodes}==set(names)
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(ROOT/path),'exec'),namespace)
 return namespace
NS=functions('analysis/abs_inventory_discovery_2026_12_01/methods.py',['exposure','design'],dict(np=np,pd=pd,patsy=patsy,BROAD_CONTRASTS={}))
CV=functions('finalist_validation/scripts/models.py',['codes','covariance'],dict(np=np,pd=pd,sparse=sparse))

def intervals(s,scores):
 if scores.ndim==1:scores=scores[:,None]
 mats=CV['covariance'](scores,s,1)
 vars=np.column_stack([np.diag(v) for v in mats.values()])
 se=np.sqrt(np.maximum(vars.max(axis=1),0));return se,t.ppf(.975,29)*se,mats

def recover(s,role):
 a,names,_,_=NS['design'](s,'challenge',True,False);a=StandardScaler().fit_transform(a[:,1:]);names=names[1:]
 cats=s[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str)
 enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cats)
 b=sparse.hstack([enc.transform(cats),np.ones((len(s),1))],format='csr')
 x=sparse.hstack([sparse.csr_matrix(a),b],format='csr');names+=list(enc.get_feature_names_out(cats.columns))+['intercept']
 model=json.loads((ROOT/f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json').read_text());assert names==model['feature_names']
 eta=x@np.array(model['beta']);e=expit(eta);comp=expit(-eta);z=s.own_inventory.eq(1).to_numpy()
 w=np.where(z,comp,e);old=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz');assert s[KEY].equals(old[KEY]) and abs(w-old.weight).max()<1e-12
 cur=e*comp;wa=a*cur[:,None];aa=sparse.csr_matrix(a.T@wa);ba=sparse.csr_matrix(b.T@wa);bb=b.T@b.multiply(cur[:,None]);pen=np.ones(x.shape[1]);pen[-1]=0
 h=(sparse.bmat([[aa,ba.T],[ba,bb]],format='csc')+sparse.diags(pen)).tocsc()
 return x,names,z,w,e,comp,h,old

def main():
 allout=[];alless=[];bal=[];weight=[];clust=[];checks=[]
 for role in ['Batter','Defense']:
  s=load(role);print('Recover',role,flush=True);x,names,z,w,e,comp,h,old=recover(s,role)
  masks=[np.ones(len(s),bool)]+[support(s,ds,mi,mg,side)[0] for _,ds,mi,mg,side in RELAX]
  labels=['full']+[r[0] for r in RELAX];y=s.won_request.to_numpy(float);cur=e*comp
  vals=[];direct=[];grads=[];rates=[]
  for mask in masks:
   dd=np.zeros(len(s));gg=np.zeros(x.shape[1]);rr=[]
   for bank,bs,sign in [(1,z,1),(2,~z,-1)]:
    ww=w*mask*bs;den=ww.sum();mu=ww@y/den;rr.append(mu)
    dd+=sign*ww*(y-mu)/den;dw=bs*mask*cur*(-1 if bank==1 else 1);gg+=sign*np.asarray(x.T@(dw*(y-mu))).ravel()/den
   vals.append(1000*(rr[0]-rr[1]));direct.append(dd);grads.append(gg);rates.append(rr)
  G=np.column_stack(grads);u=splu(h).solve(G)
  fit=np.where(z,comp,-e)[:,None]*(x@u);fit-=fit.mean(axis=0);inf=1000*(np.column_stack(direct)+fit)
  assert abs(h@u-G).max()<1e-8
  original=1000*(old.influence_1-old.influence_3).to_numpy();assert abs(original-inf[:,0]).max()<1e-9
  se,ci,mats=intervals(s,inf);pair=inf-inf[:,[0]];pse,pci,pmats=intervals(s,pair)
  mus=[];vs=[];x2=x.power(2)
  for bs in [z,~z]:
   mu=np.asarray(x.T@bs.astype(float)).ravel()/bs.sum();mus.append(mu);vs.append(np.maximum(np.asarray(x2.T@bs.astype(float)).ravel()/bs.sum()-mu**2,0))
  sd=np.sqrt((vs[0]+vs[1])/2);valid=sd>1e-8
  for j,(label,mask) in enumerate(zip(labels,masks)):
   means=[]
   for bank,bs in [(1,z),(2,~z)]:
    ww=w*mask*bs;sel=mask&bs;means.append(np.asarray(x.T@ww).ravel()/ww.sum());evw=ww*y;rw=ww*s.attempt.to_numpy()
    alless.append(dict(role=role,rule=label,bank=bank,n=int(sel.sum()),requests=int(s.loc[sel,'attempt'].sum()),corrections=int(y[sel].sum()),ess=ww.sum()**2/(ww@ww),request_ess=rw.sum()**2/(rw@rw),correction_ess=evw.sum()**2/(evw@evw),sum_weights=ww.sum(),max_normalized_weight=ww.max()/ww.sum()))
   smd=(means[0]-means[1])[valid]/sd[valid];before=(mus[0]-mus[1])[valid]/sd[valid]
   bal.append(pd.DataFrame(dict(role=role,rule=label,feature=np.asarray(names)[valid],smd_before_full=before,smd_after=smd)))
   allout.append(dict(role=role,rule=label,n=int(mask.sum()),corrections=int(y[mask].sum()),correction_retention_pct=100*y[mask].sum()/y.sum(),estimate=vals[j],se=se[j],ci_low=vals[j]-ci[j],ci_high=vals[j]+ci[j],paired_change=vals[j]-vals[0],paired_se=pse[j],paired_ci_low=vals[j]-vals[0]-pci[j],paired_ci_high=vals[j]-vals[0]+pci[j],rate_one=1000*rates[j][0],rate_two=1000*rates[j][1],max_abs_smd=float(abs(smd).max()),features_over_01=int((abs(smd)>.1).sum())))
  for j,label in enumerate(labels):
   for name,m in mats.items():
    clust.append(dict(role=role,rule=label,cluster_candidate=name,se=float(np.sqrt(max(m[j,j],0))),selected=abs(float(np.sqrt(max(m[j,j],0)))-se[j])<1e-12,df=29))
  for bank,bs in [(1,z),(2,~z)]:
   for kind,v in [('propensity',e[bs]),('overlap_weight',w[bs]),('normalized_weight',w[bs]/w[bs].sum())]:
    row=dict(role=role,bank=bank,quantity=kind,n=int(bs.sum()),min=float(v.min()),max=float(v.max()),outside_05_95=float(((e[bs]<.05)|(e[bs]>.95)).mean()))
    row.update({f'q{q:g}':float(np.quantile(v,q)) for q in [.01,.05,.25,.5,.75,.95,.99]});weight.append(row)
  checks.append(dict(role=role,max_recovered_weight_error=float(abs(w-old.weight).max()),max_full_influence_error=float(abs(original-inf[:,0]).max()),features=x.shape[1],teams=s.team.nunique(),games=s.game_pk.nunique(),catchers=s.catcher.nunique(),pitchers=s.pitcher.nunique(),batters=s.batter.nunique()))
 save('relaxation_estimates.csv',pd.DataFrame(allout));save('target_ess.csv',pd.DataFrame(alless));save('balance_all_features.csv',pd.concat(bal,ignore_index=True));save('weight_distribution.csv',pd.DataFrame(weight));save('cluster_candidate_uncertainty.csv',pd.DataFrame(clust));dump('results/inference_recovery.json',checks)
 orig=pd.read_csv(ROOT/'FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv');relationships=[]
 for role,g in orig.groupby('role'):
  relationships.append(dict(role=role,rules=len(g),pearson_r=float(pearsonr(g.correction_retention,g.contrast).statistic),spearman_rho=float(spearmanr(g.correction_retention,g.contrast).statistic),interpretation='Descriptive relationship among dependent rules; no correlation p-value or causal interpretation.'))
 dump('results/rule_relationship.json',relationships)
 print(pd.DataFrame(allout).query('role=="Defense"')[['rule','correction_retention_pct','estimate','ci_low','ci_high','max_abs_smd']].to_string(index=False),flush=True)
if __name__=='__main__':main()
