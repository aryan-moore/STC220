"""Bounded defensive value check; only cached, authorized exploration pitches.
Run from repository root with PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python.
"""
from pathlib import Path
import os,sys,json,hashlib,gc
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parent
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1'
os.environ['MPLCONFIGDIR']=str(OUT/'build/mplconfig')
for n in ['results','figures','build']:(OUT/n).mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts'))
import baseline as old
import numpy as np,pandas as pd
from scipy.special import expit
from scipy.linalg import cho_factor,cho_solve
from scipy.stats import t
from scipy.optimize import minimize
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import KFold

KEY=['game_pk','at_bat_number','pitch_number']
def write(name,q):pd.DataFrame(q).to_csv(OUT/'results'/f'{name}.csv',index=False)
def dump(name,q):(OUT/'results'/f'{name}.json').write_text(json.dumps(q,indent=2,default=lambda x:x.item() if isinstance(x,np.generic) else str(x))+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def snapshot():
    dirs=['abs_spatial_challenge_extension','ABS_SPATIAL_REVIEW_2026_12_08','ABS_EXPECTED_VALUE_EXTENSION_2026_12_08','ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08','FINAL PRESENTATION']
    return {str(p.relative_to(ROOT)):[p.stat().st_size,p.stat().st_mtime_ns] for d in dirs for p in (ROOT/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'build' not in p.parts}

def groups(q):
    out={}
    for name,cols in [('game',['game_pk']),('team',['team']),('actor',['actor']),('game_team',['game_pk','team'])]:
        code,ids=pd.factorize(pd.MultiIndex.from_frame(q[cols]) if len(cols)>1 else q[cols[0]],sort=True)
        out[name]=(code,len(ids))
    return out
def sums(a,q):
    a=np.asarray(a);a=a[:,None] if a.ndim==1 else a
    out={}
    for name,(code,n) in groups(q).items():
        b=np.zeros((n,a.shape[1]));np.add.at(b,code,a);out[name]=b
    return out
def interval(v,a,q,bounded=False):
    ss=sums(a,q);cov={n:b.T@b*len(b)/(len(b)-1) for n,b in ss.items() if len(b)>1}
    cov['two_way']=cov['game']+cov['team']-cov['game_team']
    se=np.sqrt(np.maximum.reduce([np.maximum(np.diag(c),0) for c in cov.values()]));crit=t.ppf(.975,29)
    rows=[]
    for j,est in enumerate(np.atleast_1d(v)):
        lo=est-crit*se[j];hi=est+crit*se[j]
        if bounded and 0<est<1:
            h=crit*se[j]/(est*(1-est));eta=np.log(est/(1-est));lo=expit(eta-h);hi=expit(eta+h)
        rows.append(dict(estimate=float(est),se=float(se[j]),ci_low=float(lo),ci_high=float(hi)))
    return rows

def raw(q,outcomes):
    """State-specific means and per-row influences for a fixed cohort."""
    z=q.last.to_numpy();y=np.column_stack([np.asarray(x) for x in outcomes]);v=[];a=[]
    for s in [1,0]:
        m=z==s;n=m.sum();theta=y[m].mean(0);v.extend(theta);a.extend([(m*(y[:,j]-theta[j])/n) for j in range(y.shape[1])])
    return np.array(v),np.column_stack(a)

def coarse(q,cols,min_n=5,min_games=3):
    f=q[cols+['last','game_pk']].copy();g=f.groupby(cols+['last'],observed=True).agg(n=('game_pk','size'),games=('game_pk','nunique')).unstack('last').fillna(0)
    ok=(g['n'][0]>=min_n)&(g['n'][1]>=min_n)&(g['games'][0]>=min_games)&(g['games'][1]>=min_games)
    mask=pd.MultiIndex.from_frame(q[cols]).isin(g.index[ok]);return mask,g,ok

def cell_standardize(q,cols,outcomes):
    """Pooled empirical cell weights, fixed support; include target influences."""
    n=len(q);code,ids=pd.factorize(pd.MultiIndex.from_frame(q[cols]),sort=True);y=np.column_stack(outcomes);k=y.shape[1]
    nc=np.bincount(code,minlength=len(ids));w=nc/n;v=[];infs=[]
    for state in [1,0]:
        sel=q.last.eq(state).to_numpy();ns=np.bincount(code[sel],minlength=len(ids));assert (ns>0).all()
        mu=np.column_stack([np.bincount(code[sel],weights=y[sel,j],minlength=len(ids))/ns for j in range(k)])
        value=w@mu;inf=(mu[code]-value)/n+sel[:,None]*(y-mu[code])*w[code,None]/ns[code,None]
        v.extend(value);infs.append(inf)
    return np.array(v),np.column_stack(infs)

def summary_row(label,q,v,a,k,quantity):
    vals=[v[0],v[k],v[0]-v[k]];ifs=np.column_stack([a[:,0],a[:,k],a[:,0]-a[:,k]])
    result=interval(vals,ifs,q);row=dict(method=label,quantity=quantity,n=len(q),n_one=int(q.last.eq(1).sum()),n_two=int(q.last.eq(0).sum()),requests_one=int(q.loc[q.last.eq(1),'attempt'].sum()),requests_two=int(q.loc[q.last.eq(0),'attempt'].sum()))
    for name,r in zip(['one','two','difference'],result):row.update({name+'_'+key:val for key,val in r.items()})
    return row

def restore(q,spec):
    f=old.Fit.__new__(old.Fit);f.q=q;f.spec=spec;f.design=old.Design(q,spec);f.x=f.design.transform(q);f.y=q.attempt.to_numpy(float)
    coef=pd.read_csv(ROOT/'ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/results/model_coefficients.csv');c=coef[(coef.role=='Defense')&(coef.model==spec)]
    assert c.name.tolist()==f.design.names
    assert np.max(abs(c['mean'].to_numpy()-f.design.mean))<1e-10 and np.max(abs(c.scale.to_numpy()-f.design.scale))<1e-10
    f.b=c.coefficient_standardized.to_numpy();f.p=expit(f.x@f.b);f.res=f.y-f.p;pen=np.ones(len(f.b));pen[0]=0
    gradient=float(abs(f.x.T@(-f.res)+pen*f.b).max());assert gradient<1e-4
    f.cf=cho_factor(f.x.T@(f.x*(f.p*(1-f.p))[:,None])+np.diag(pen));return f,gradient

class Simple:
    """About 35 columns on favorable pitches; two requested effect modifiers."""
    def __init__(self,q,interaction=True,team=False):
        self.interaction=interaction;self.team=team;self.q=q
        self.cols=['count','late','outs_when_up','bases','edge']+(['team'] if team else [])
        self.enc=OneHotEncoder(drop='first',handle_unknown='ignore',sparse_output=False).fit(q[self.cols].astype(str))
        xx,self.names=self.raw(q);self.mean=xx.mean(0);self.scale=xx.std(0);self.scale[self.scale<1e-10]=1;self.mean[0]=0;self.scale[0]=1
        self.x=self.transform(q);self.y=q.attempt.to_numpy();pen=np.ones(self.x.shape[1]);pen[0]=0
        def objective(b):
            eta=self.x@b;p=expit(eta);return np.logaddexp(0,eta).sum()-self.y@eta+.5*np.dot(pen*b,b),self.x.T@(p-self.y)+pen*b
        beta=np.zeros(len(self.names));beta[0]=np.log(self.y.mean()/(1-self.y.mean()))
        result=minimize(objective,beta,jac=True,method='L-BFGS-B',options=dict(maxiter=500,ftol=1e-12,gtol=1e-7));self.b=result.x
        for _ in range(20):
            loss,g=objective(self.b)
            if abs(g).max()<1e-7:break
            p=expit(self.x@self.b);h=self.x.T@(self.x*(p*(1-p))[:,None])+np.diag(pen);step=np.linalg.solve(h,g);rate=1
            while objective(self.b-rate*step)[0]>loss-1e-4*rate*g@step+1e-8:rate/=2
            self.b-=rate*step
        self.p=expit(self.x@self.b);self.res=self.y-self.p;self.cf=cho_factor(self.x.T@(self.x*(self.p*(1-self.p))[:,None])+np.diag(pen));self.gradient=float(abs(objective(self.b)[1]).max());assert self.gradient<1e-4
    def raw(self,q,state=None):
        z=q.last.to_numpy() if state is None else np.repeat(state,len(q));m=q.M.clip(upper=6).to_numpy()
        num=np.column_stack([m,np.maximum(m-2,0),np.maximum(m-3,0),q.score_own.to_numpy(),(q.B_run.to_numpy()-.2)/.1])
        a=[np.ones((len(q),1)),self.enc.transform(q[self.cols].astype(str)),num,z[:,None]]
        names=['intercept']+self.enc.get_feature_names_out().tolist()+['margin','margin_gt2','margin_gt3','score','benefit_per_0.1','last']
        if self.interaction:
            a += [(z*((q.B_run.to_numpy()-.2)/.1))[:,None],(z*q.late.to_numpy())[:,None]];names+=['last:benefit_per_0.1','last:late']
        return np.column_stack(a),names
    def transform(self,q,state=None):return (self.raw(q,state)[0]-self.mean)/self.scale
    def predict(self,q):return expit(self.transform(q)@self.b)
    def influence(self,g,direct=None):
        a=(self.x@cho_solve(self.cf,g))*self.res[:,None]
        if direct is not None:a+=direct
        return a-a.mean(0)
    def standardize(self,mask,value_weight=False):
        w=np.asarray(mask,float);w=w/w.sum();x1=self.transform(self.q,1);x2=self.transform(self.q,0);p1=expit(x1@self.b);p2=expit(x2@self.b)
        b=self.q.B_run.to_numpy() if value_weight else np.ones(len(w))
        if value_weight:p1=(1-p1)*b;p2=(1-p2)*b;sign=-1
        else:sign=1
        v=np.array([w@p1,w@p2]);s1=expit(x1@self.b);s2=expit(x2@self.b)
        g=np.column_stack([x1.T@(w*sign*b*s1*(1-s1)),x2.T@(w*sign*b*s2*(1-s2))]);d=np.column_stack([w*(p1-v[0]),w*(p2-v[1])]);a=self.influence(g,d)
        return v,a

def run_values_verify(q,ev):
    rv=pd.read_csv(ROOT/'Research/abs/score_role_phase2/tables/historical_run_values.csv');re=rv.RE.to_numpy();computed=[]
    for state in range(288):
        base=state//36;outs=(state//12)%3;balls=(state//3)%4;strikes=state%3
        def ix(ba,ou,bb,ss):return ((ba*3+ou)*4+bb)*3+ss
        if balls==3:
            nb=base|1|(2 if base&1 else 0)|(4 if base&3==3 else 0);vb=int(base==7)+re[ix(nb,outs,0,0)]
        else:vb=re[ix(base,outs,balls+1,strikes)]
        if strikes==2:vs=0 if outs==2 else re[ix(base,outs+1,0,0)]
        else:vs=re[ix(base,outs,balls,strikes+1)]
        computed.append(vb-vs)
    saved=pd.read_csv(ROOT/'ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/results/all_288_run_transitions.csv');assert np.max(abs(saved.raw_stake-np.array(computed)))<1e-10
    state=((q.bases.to_numpy(int)*3+q.outs_when_up.to_numpy(int))*4+q.balls.to_numpy(int))*3+q.strikes.to_numpy(int)
    independent=np.maximum(computed,0)[state];assert np.max(abs(independent-ev.B_run))<1e-10
    return independent

def main():
    before=snapshot();dump('preservation_before',before)
    dump('bounded_plan',dict(date='2026-12-08',population='Existing 129786 defensive opportunities, 1339 explored games; favorable M>1 primary, M>1.5 and M>0.5 sensitivities.',primary='Reuse frozen simple M2/M3 fits; compare raw and pooled empirical common cells by 12 counts x innings1-6/7-9. Five pitches and three games per inventory; 3/2 and 10/5 floors, extra 1-2 versus >2 inch margin bands, and existing inning-thirds coarse rule are sensitivity checks.',value='Historical fixed RE288 B_run; compare value of unrequested favorable pitches, potential stakes per favorable and per all opportunities, and unrequested shares of potential stakes. No official errors or realized runs lost imputed.',value_bands='Descriptive low <0.10, medium 0.10-<0.30, high >=0.30 potential run benefit; >=0.20 sensitivity. Not optimized policy thresholds.',modifiers='One simple favorable-only request model: count, early/late, outs, bases, edge, three margin pieces, own score, run benefit; inventory interactions only with benefit and late innings. Team indicators as sensitivity, 3 game folds main vs two interactions.',uncertainty='Paired analytic game/actor/team and two-way game/team cluster influences; max candidate marginal SE with t29; fixed support/penalty/run ruler/exploratory choices. Conditional game-fold comparison.',excluded='No new probability calibration, dynamic policy, raw database, held-out games, fine player/edge subgroup search, poster edit.'))
    q=old.load('Defense');ev=pd.read_pickle(ROOT/'ABS_EXPECTED_VALUE_EXTENSION_2026_12_08/data/calibrated_probabilities.pkl.gz');splits=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');reserved=set(splits.loc[splits.split.eq('reserved_confirmation'),'game_pk']);assert not set(ev.game_pk)&reserved
    a=q.merge(ev.loc[ev.role.eq('Defense'),KEY+['B_run','p_iso0','p_iso1','p_iso2']],on=KEY,how='left',validate='one_to_one');assert a.B_run.notna().all();a['B_run']=run_values_verify(a,a)
    a['late']=a.inning.ge(7).astype(int);a['phase3']=(a.inning-1)//3;a['margin2']=np.where(a.M.le(2),'1-2','>2')
    f=a[a.M.gt(1)].reset_index(drop=True);write('cohort',[dict(n=len(a),games=a.game_pk.nunique(),favorable=len(f),one=int(f.last.eq(1).sum()),two=int(f.last.eq(0).sum()))])
    models=[];diagnostics=[]
    for spec in [2,3]:
        print('Restore existing simpler model',spec,flush=True);fit,grad=restore(a,spec);v,inf=fit.summarize(a.M.gt(1).to_numpy());models.append(summary_row('Existing simple '+('additive' if spec==2 else 'interaction'),a,v,inf,1,'challenge_probability'))
        ref=pd.read_csv(ROOT/'ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/results/model_estimates.csv');ref=ref[(ref.role=='Defense')&(ref.model==spec)&(ref.region=='Overturn-favoring')&ref.quantity.eq('difference')].iloc[0];assert abs((v[0]-v[1])-ref.estimate)<1e-10
        diagnostics.append(dict(model='saved_M'+str(spec),parameters=len(fit.b),gradient_max=grad));del fit;gc.collect()
    # Existing rich model result, exactly the two probabilities in the question.
    rr=pd.read_csv(ROOT/'abs_spatial_challenge_extension/results/adjusted_rates_Defense.csv');dd=pd.read_csv(ROOT/'abs_spatial_challenge_extension/results/adjusted_differences_Defense.csv');r1=rr.query('spec == "primary" and key == "region_3" and bank == 1').iloc[0];r2=rr.query('spec == "primary" and key == "region_3" and bank == 2').iloc[0];d=dd.query('spec == "primary" and key == "region_3"').iloc[0]
    models.append(dict(method='Existing rich interaction',quantity='challenge_probability',n=len(f),n_one=int(f.last.sum()),n_two=int((1-f.last).sum()),requests_one=219,requests_two=743,one_estimate=r1.estimate,two_estimate=r2.estimate,difference_estimate=d.estimate,difference_ci_low=d.ci_low,difference_ci_high=d.ci_high))
    v,inf=raw(f,[f.attempt]);models.insert(0,summary_row('Raw favorable pitches',f,v,inf,1,'challenge_probability'))
    cellrows=[];support=[];value=[]
    configurations=[('Coarse count × early/late',['count','late'],5,3),('Coarse floor 3 pitches / 2 games',['count','late'],3,2),('Coarse floor 10 pitches / 5 games',['count','late'],10,5),('Add two broad margin bands',['count','late','margin2'],5,3),('Count × inning thirds',['count','phase3'],5,3)]
    for label,cols,mn,mg in configurations:
        keep,g,ok=coarse(f,cols,mn,mg);z=f[keep].reset_index(drop=True);support.append(dict(method=label,n=len(z),coverage=len(z)/len(f),requests=int(z.attempt.sum()),cells=int(ok.sum()),possible_cells=len(g)))
        v,inf=cell_standardize(z,cols,[z.attempt]);row=summary_row(label,z,v,inf,1,'challenge_probability');models.append(row);cellrows.append(row)
        v,inf=cell_standardize(z,cols,[(1-z.attempt)*z.B_run]);value.append(summary_row(label,z,v,inf,1,'unrequested_potential_stakes_per_favorable'))
    write('frequency_comparisons',models);write('coarse_support',support)
    # Value comparisons, plus denominator contrast per all eligible called balls.
    for label,z in [('All favorable',f),('All eligible',a)]:
        burden=(1-z.attempt)*z.B_run*z.M.gt(1);v,inf=raw(z,[burden]);value.append(summary_row(label,z,v,inf,1,'unrequested_potential_stakes_per_opportunity'))
    for label,z in [('All favorable',f),('Early/middle 1-6',f[f.late.eq(0)].reset_index(drop=True)),('Late 7-9',f[f.late.eq(1)].reset_index(drop=True))]:
        v,inf=raw(z,[z.attempt]);models.append(summary_row(label,z,v,inf,1,'challenge_probability'))
        v,inf=raw(z,[(1-z.attempt)*z.B_run,1-z.attempt,z.B_run]);k=3
        for target,func,grads in [('mean_B_among_passes',lambda x:x[0]/x[1],lambda x:np.array([1/x[1],-x[0]/x[1]**2,0])),('unrequested_share_of_potential_stakes',lambda x:x[0]/x[2],lambda x:np.array([1/x[2],0,-x[0]/x[2]**2]))]:
            v1,v2=func(v[:k]),func(v[k:]);i1=inf[:,:k]@grads(v[:k]);i2=inf[:,k:]@grads(v[k:]);value.append(summary_row(label,z,np.array([v1,v2]),np.column_stack([i1,i2]),1,target))
    # Descriptive value bins: counts and potential stakes both matter.
    bins=[];f['value_band']=pd.cut(f.B_run,[-np.inf,.1,.3,np.inf],right=False,labels=['Low: <0.10','Medium: 0.10–<0.30','High: ≥0.30'])
    for (band,bank),z in f.groupby(['value_band','own_inventory'],observed=True):
        passed=z.attempt.eq(0);bins.append(dict(band=str(band),inventory=int(bank),n=len(z),requests=int(z.attempt.sum()),passes=int(passed.sum()),potential_stakes_unrequested=float(z.loc[passed,'B_run'].sum()),potential_stakes_all=float(z.B_run.sum()),mean_B_unrequested=z.loc[passed,'B_run'].mean()))
    write('value_bands',bins)
    for threshold in [.2,.3]:
        z=f[f.B_run.ge(threshold)].reset_index(drop=True);v,inf=raw(z,[z.attempt]);models.append(summary_row('High value ≥'+str(threshold),z,v,inf,1,'challenge_probability'))
    # Simple favorable-only model; report all prespecified models and interactions.
    effects=[];pred=[]
    for interactions,team,label in [(False,False,'Simple favorable additive'),(True,False,'Simple favorable value/late interactions'),(True,True,'Add team indicators')]:
        print('Fit',label,flush=True);fit=Simple(f,interactions,team);diagnostics.append(dict(model=label,parameters=len(fit.b),gradient_max=fit.gradient))
        for maskname,mask in [('all',np.ones(len(f),bool)),('Early/middle 1-6',f.late.eq(0).to_numpy()),('Late 7-9',f.late.eq(1).to_numpy())]:
            v,inf=fit.standardize(mask);models.append(summary_row(label+' | '+maskname,f,v,inf,1,'challenge_probability'))
            v,inf=fit.standardize(mask,value_weight=True);value.append(summary_row(label+' | '+maskname,f,v,inf,1,'model_unrequested_potential_stakes_per_favorable'))
        if interactions:
            for term in ['last:benefit_per_0.1','last:late']:
                j=fit.names.index(term);grad=np.zeros((len(fit.b),1));grad[j,0]=1/fit.scale[j];ci=interval([fit.b[j]/fit.scale[j]],fit.influence(grad),f)[0];effects.append(dict(model=label,term=term,**ci,odds_multiplier=np.exp(ci['estimate']),odds_low=np.exp(ci['ci_low']),odds_high=np.exp(ci['ci_high'])))
            # Paired early-minus-late change in scarcity probability gap.
            vals=[];ifs=[]
            for late in [0,1]:
                v,inf=fit.standardize(f.late.eq(late));vals.append(v[0]-v[1]);ifs.append(inf[:,0]-inf[:,1])
            ci=interval([vals[1]-vals[0]],(ifs[1]-ifs[0])[:,None],f)[0];effects.append(dict(model=label,term='late_minus_early_risk_difference',**ci))
        if not team:
            games=np.array(sorted(f.game_pk.unique()));mapping={g:k for k,(_,ix) in enumerate(KFold(3,shuffle=True,random_state=2201208).split(games)) for g in games[ix]};fold=f.game_pk.map(mapping).to_numpy();p=np.zeros(len(f))
            for k in range(3):
                tr=f[fold!=k].reset_index(drop=True);test=f[fold==k];ff=Simple(tr,interactions,False);p[fold==k]=ff.predict(test)
            pred.append(pd.DataFrame(dict(game_pk=f.game_pk,observed=f.attempt,probability=p,model=label)))
        del fit;gc.collect()
    # Counts describe each empirical prediction target, not the full fitting sample.
    for row in models+value:
        target=None
        if row['method'].startswith('Existing'):target=f
        elif ' | Early/middle' in row['method']:target=f[f.late.eq(0)]
        elif ' | Late' in row['method']:target=f[f.late.eq(1)]
        if target is not None:
            row.update(n=len(target),n_one=int(target.last.eq(1).sum()),n_two=int(target.last.eq(0).sum()),requests_one=int(target.loc[target.last.eq(1),'attempt'].sum()),requests_two=int(target.loc[target.last.eq(0),'attempt'].sum()))
    write('frequency_comparisons',models);write('value_comparisons',value);write('targeted_interactions',effects);write('fit_diagnostics',diagnostics)
    pp=pd.concat(pred);write('new_grouped_predictions',pp);metrics=[]
    for name,z in pp.groupby('model'):
        y=z.observed.to_numpy();p=np.clip(z.probability.to_numpy(),1e-10,1-1e-10);metrics.append(dict(model=name,logloss=np.mean(-y*np.log(p)-(1-y)*np.log1p(-p)),brier=np.mean((p-y)**2)))
    write('grouped_metrics',metrics)
    # Geometry and value-definition checks using fixed, simple empirical comparisons.
    sensitivity=[]
    for cut in [.5,1,1.5]:
        z=a[a.M.gt(cut)].reset_index(drop=True);keep,_,_=coarse(z,['count','late']);z=z[keep].reset_index(drop=True);v,inf=cell_standardize(z,['count','late'],[z.attempt]);sensitivity.append(summary_row('Favorable M>'+str(cut),z,v,inf,1,'challenge_probability'))
    write('margin_sensitivity',sensitivity)
    after=snapshot();assert all(after.get(p)==st for p,st in before.items()),'Original inputs changed during analysis'
    dump('verification',dict(passed=True,all_288_run_transitions_verified=True,all_values_joined=True,full_opportunities=len(a),favorable_opportunities=len(f),explored_games=a.game_pk.nunique(),reserved_games=len(reserved),reserved_outcomes_read=False,original_files_unchanged=len(before),new_model_scope='Only favorable-only simple models and their game-fold fits; all old models restored.',source_sha256={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'abs_spatial_challenge_extension/data/Defense.pkl.gz',ROOT/'Research/abs/score_role_phase2/tables/historical_run_values.csv',ROOT/'ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/results/model_coefficients.csv']}))
    print('Complete',flush=True)

if __name__=='__main__':main()
