from common import *
from sklearn.preprocessing import StandardScaler,OneHotEncoder
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.special import expit
from scipy.stats import t

q=pd.read_pickle(PAPER/'logs/analysis_rows.pkl.gz');auth(q)
rows=[];cells_all=[];profiles=[];people=[];bridge=[];base_rows=[];support=[];checks=[]
margin_labels=['≤−3','−3 to −1','−1 to −0.5','−0.5 to 0','0 to 0.5','0.5 to 1','1 to 3','>3']

def record(s,v,inf,label):
 result,_=P.summarize(s,v,inf,label);bridge.append(result);base_rows.append(dict(role=s.role.iloc[0],method=label,r1=v[0],c1=v[1],r2=v[2],c2=v[3]))
 save('tables/bridge_results.csv',pd.concat(bridge,ignore_index=True))
 return result

def save_score(s,inf,label):
 f=s[KEY+['role','actor','pitcher','batter','team']].copy()
 for j in range(4):f['influence_'+str(j)]=inf[:,j]
 f.to_pickle(OUT/('logs/bridge_influence_'+label+'_'+s.role.iloc[0]+'.pkl.gz'),compression={'method':'gzip','mtime':0})

def recover(s,restrict):
 # Rebuild the frozen full-data design without any coefficient refit.
 raw,names,_,_=M.design(s,'challenge',True,False);raw=raw[:,1:];names=names[1:];x0=StandardScaler().fit_transform(raw)
 cats=s[['batter','pitcher','catcher','team','home_team']].fillna('Missing').astype(str);enc=OneHotEncoder(handle_unknown='ignore',sparse_output=True,dtype=float).fit(cats)
 x=sparse.hstack([sparse.csr_matrix(x0),enc.transform(cats),np.ones((len(s),1))],format='csr');names+=list(enc.get_feature_names_out(cats.columns))+['intercept']
 model=json.loads((PAPER/('logs/model_overlap_geometry_'+s.role.iloc[0]+'.json')).read_text());assert names==model['feature_names'];beta=np.array(model['beta']);eta=x@beta;e=expit(eta);complement=expit(-eta);z=s.own_inventory.eq(1).to_numpy(float);w=np.where(z==1,complement,e)
 old=pd.read_pickle(PAPER/('logs/weights_overlap_geometry_'+s.role.iloc[0]+'.pkl.gz'));assert old[KEY].equals(s[KEY]);assert np.max(abs(w-old.weight))<1e-12
 curv=e*complement;pen=np.ones(x.shape[1]);pen[-1]=0;h=(x.T@x.multiply(curv[:,None])+sparse.diags(pen)).tocsc();v=[];direct=[];grads=[]
 for bank in [1,2]:
  mask=s.own_inventory.eq(bank).to_numpy()*restrict;ww=mask*w;den=ww.sum();dw=mask*curv*(-1 if bank==1 else 1)
  for outcome in ['attempt','won_request']:
   y=s[outcome].to_numpy();b=float(ww@y/den);v.append(b);direct.append(ww*(y-b)/den);grads.append(np.asarray(x.T@(dw*(y-b))).ravel()/den)
 g=np.column_stack(grads);u=spsolve(h,g);f=np.where(z==1,complement,-e)[:,None]*(x@u);f-=f.mean(axis=0);inf=np.column_stack(direct)+f
 return np.array(v),inf,w,e,dict(recovered_weight_max_difference=float(np.max(abs(w-old.weight))),solve_error=float(np.max(abs(h@u-g))),full_model_refitted=False)

for role in ['Batter','Defense']:
 s=q[q.role.eq(role)].reset_index(drop=True).copy();s['margin_bin']=pd.cut(s.margin,[-np.inf,-3,-1,-.5,0,.5,1,3,np.inf],labels=False);s['score_band']=np.select([s.score.lt(-2),s.score.gt(2)],[-1,1],default=0)
 cols=['inning','count_stand','margin_bin','score_band'];s['cell']=pd.factorize(pd.MultiIndex.from_frame(s[cols]))[0]
 a=s.groupby(['cell','own_inventory']).agg(n=('attempt','size'),games=('game_pk','nunique'),requests=('attempt','sum'),corrections=('won_request','sum')).unstack('own_inventory').fillna(0)
 reason=np.select([(a['n'][1]==0)|(a['n'][2]==0),(a['n'][1]<5)|(a['n'][2]<5),(a['games'][1]<3)|(a['games'][2]<3)],['No opposite-bank row','Fewer than5 per bank','Fewer than3 games per bank'],default='Retained')
 cell=pd.DataFrame({'cell':a.index,'reason':reason,'n1':a['n'][1],'n2':a['n'][2],'games1':a['games'][1],'games2':a['games'][2],'requests1':a['requests'][1],'requests2':a['requests'][2],'corrections1':a['corrections'][1],'corrections2':a['corrections'][2]}).reset_index(drop=True)
 cell=cell.merge(s[['cell']+cols].drop_duplicates(),on='cell',validate='one_to_one');cell['role']=role;cells_all.append(cell)
 s=s.merge(cell[['cell','reason']],on='cell',validate='many_to_one');s['retained']=s.reason.eq('Retained');s['geometry_side']=np.where(s.margin.gt(0),'Favors overturn in reconstruction','Favors original call in reconstruction');s['margin_band']=s.margin_bin.map(dict(enumerate(margin_labels)))
 prior=pd.read_pickle(PAPER/('logs/weights_exact_common_cells_'+role+'.pkl.gz'));prior_keys=set(map(tuple,prior[KEY].to_numpy()));assert prior_keys==set(map(tuple,s.loc[s.retained,KEY].to_numpy()))
 for reason,g in s.groupby('reason'):
  rows.append(dict(role=role,reason=reason,opportunities=len(g),requests=int(g.attempt.sum()),corrections=int(g.won_request.sum()),cells=g.cell.nunique(),games=g.game_pk.nunique()))
 for col in ['margin_band','geometry_side','count_stand','inning','own_inventory','score_band','pitch_type','sector','team','batter','pitcher','catcher']:
  group=s.groupby([col,'retained'],dropna=False).agg(opportunities=('attempt','size'),requests=('attempt','sum'),corrections=('won_request','sum')).reset_index().rename(columns={col:'group'});group['dimension']=col;group['role']=role;profiles.append(group)
  if col in ['team','batter','pitcher','catcher']:
   pp=group.pivot(index='group',columns='retained',values=['opportunities','requests','corrections']).fillna(0);pp=pp.reindex(columns=pd.MultiIndex.from_product([['opportunities','requests','corrections'],[False,True]]),fill_value=0)
   for person,zz in pp.iterrows():
    total=zz[('opportunities',False)]+zz[('opportunities',True)];people.append(dict(role=role,unit=col,id=str(person),opportunities=total,opportunities_retained=zz[('opportunities',True)],opportunity_retention=zz[('opportunities',True)]/total,requests=zz[('requests',False)]+zz[('requests',True)],requests_retained=zz[('requests',True)],corrections=zz[('corrections',False)]+zz[('corrections',True)],corrections_retained=zz[('corrections',True)]))
 oldfull=pd.read_pickle(PAPER/('logs/weights_overlap_geometry_'+role+'.pkl.gz'));assert oldfull[KEY].equals(s[KEY])
 full_v=np.array([float(g.weight@g[y]/g.weight.sum()) for bank in [1,2] for g in [oldfull[oldfull.own_inventory.eq(bank)]] for y in ['attempt','won_request']]);full_inf=oldfull[['influence_'+str(j) for j in range(4)]].to_numpy();record(s,full_v,full_inf,'full_overlap');save_score(s,full_inf,'full_overlap')
 v,inf,w,e,di=recover(s,s.retained.to_numpy());record(s,v,inf,'full_fit_matched_target');save_score(s,inf,'full_fit_matched_target');checks.append(dict(role=role,**di))
 # Save observations for retained/excluded diagnostics; no new source outcomes.
 s['full_propensity']=e;s['full_overlap_weight']=w
 for retain,g in s.groupby('retained'):
  for bank,zg in g.groupby('own_inventory'):
   ww=zg.full_overlap_weight.to_numpy();support.append(dict(role=role,retained=bool(retain),bank=bank,n=len(zg),requests=int(zg.attempt.sum()),corrections=int(zg.won_request.sum()),propensity_p01=float(zg.full_propensity.quantile(.01)),propensity_median=float(zg.full_propensity.median()),propensity_p99=float(zg.full_propensity.quantile(.99)),outside_05_95_fraction=float(((zg.full_propensity<.05)|(zg.full_propensity>.95)).mean()),effective_opportunities=float(ww.sum()**2/(ww@ww)),max_normalized_weight=float(ww.max()/ww.sum())))
 s.to_pickle(OUT/('logs/audited_rows_'+role+'.pkl.gz'),compression={'method':'gzip','mtime':0})
 ms=s[s.retained].reset_index(drop=True);print('Refit frozen rich overlap only on matched rows',role,len(ms),flush=True)
 mv,mi,mw,meta=P.overlap(ms,True,False);record(ms,mv,mi,'matched_refit_overlap');save_score(ms,mi,'matched_refit_overlap');save('tables/matched_refit_balance_'+role+'.csv',meta['balance']);dump('logs/matched_refit_'+role+'.json',meta['diagnostics'])
 cv=np.array([float(g.weight@g[y]/g.weight.sum()) for bank in [1,2] for g in [prior[prior.own_inventory.eq(bank)]] for y in ['attempt','won_request']]);ci=prior[['influence_'+str(j) for j in range(4)]].to_numpy();record(ms,cv,ci,'strict_cell_weighting');save_score(ms,ci,'strict_cell_weighting')
 save('tables/selection_reasons.csv',pd.DataFrame(rows));save('tables/cell_audit.csv',pd.concat(cells_all,ignore_index=True));save('tables/retained_excluded_profiles.csv',pd.concat(profiles,ignore_index=True));save('tables/participant_team_retention.csv',pd.DataFrame(people));save('tables/support_diagnostics.csv',pd.DataFrame(support));save('tables/bridge_base_probabilities.csv',pd.DataFrame(base_rows))
 print(pd.concat(bridge)[lambda f:f.role.eq(role)&f.outcome.eq('yield_difference')][['role','method','estimate','ci_low','ci_high']].to_string(index=False),flush=True)
dump('logs/matching_audit_run.json',dict(new_propensity_fits=2,full_model_recovery=checks,original_matching_keys_exactly_reproduced=True,code_error_found=False,protected_outcomes_accessed=False,prior_files_preserved=preserve()))
