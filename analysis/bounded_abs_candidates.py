"""Bounded H3 probability check and game-resampled H4 heterogeneity diagnostic."""
from pathlib import Path
import json
import pickle
import numpy as np
import pandas as pd
from scipy import sparse
from abs_candidates_methods import Context,two_way_meat,beta_binomial
from trajectory_models import RidgeLogit
from prepare_abs_candidates import OUT,ROOT,save,sha,write_json,original_hashes


class InningFeatures:
    def __init__(self,train):
        self.context=Context(train,geometry=True,phase=False,month=True)
        raw=self.innings(train.inning)
        self.mean=raw.mean(axis=0);self.scale=raw.std(axis=0);self.scale[self.scale<1e-8]=1
        self.players={int(v):i for i,v in enumerate(sorted(train.actor_id.unique()))}
        self.start=len(self.context.names)+8
        self.names=self.context.names+[f'inning_{i}' for i in range(2,10)]+[f'actor_{v}' for v in self.players]
    @staticmethod
    def innings(values):return np.column_stack([np.asarray(values)==i for i in range(2,10)]).astype(float)
    def transform(self,f,inning=None):
        values=f.inning.to_numpy() if inning is None else np.full(len(f),inning)
        dense=np.column_stack([self.context.transform(f),(self.innings(values)-self.mean)/self.scale])
        cols=f.actor_id.map(self.players).fillna(-1).to_numpy(dtype=int);valid=cols>=0
        actors=sparse.csr_matrix((np.ones(valid.sum()),(np.flatnonzero(valid),cols[valid])),shape=(len(f),len(self.players)))
        return sparse.hstack([sparse.csr_matrix(dense),actors],format='csr')


def bounded(f):
    rows=[];contrasts=[];models={};predictions=[]
    for role in ['Batter','Defense']:
        tr=f[f.split.eq('training')&f.role.eq(role)&f.attempt.eq(1)].copy()
        te=f[f.split.eq('exploration')&f.role.eq(role)&f.attempt.eq(1)].copy()
        builder=InningFeatures(tr);x=builder.transform(tr)
        model=RidgeLogit(x,tr.success,tr.game_pk,builder.names,lam=10,player_start=builder.start)
        means=[];gradients=[];pstars=[]
        for inning in range(1,10):
            z=builder.transform(te,inning);p=model.predict(z)
            means.append(float(p.mean()));pstars.append(p)
            gradients.append(np.asarray(z.T@(p*(1-p))).ravel()/len(te))
        gradients=np.column_stack(gradients)
        w=model.p*(1-model.p)
        h=(x.T@sparse.diags(w)@x).toarray()+np.diag(model.penalty)
        u=np.linalg.solve(h,gradients)
        fit_if=(x@u)*(tr.success.to_numpy()-model.p)[:,None]
        target_if=(np.column_stack(pstars)-np.asarray(means))/len(te)
        combined=np.vstack([fit_if,target_if])
        games=np.r_[tr.game_pk.to_numpy(),te.game_pk.to_numpy()];actors=np.r_[tr.actor_id.to_numpy(),te.actor_id.to_numpy()]
        covariance,clusters=two_way_meat(combined,games,actors)
        for j,inning in enumerate(range(1,10)):
            se=float(np.sqrt(covariance[j,j])) if covariance[j,j]>=0 else np.nan
            rows.append(dict(role=role,inning=inning,standardized_rate=means[j],se=se,
                ci_low=means[j]-1.96*se,ci_high=means[j]+1.96*se,training_challenges=len(tr),evaluation_challenges=len(te),
                actors_in_training=len(builder.players),**clusters,
                uncertainty='Approximate two-way training-fit plus exploration-target influence; fixed ridge/geometry choices, shrinkage bias omitted'))
        weights=np.zeros(9)
        for innings,sign in [([1,2,3],-1),([7,8,9],1)]:
            counts=te[te.inning.isin(innings)].inning.value_counts(normalize=True)
            for inning,weight in counts.items():weights[int(inning)-1]=sign*weight
        estimate=float(weights@means);variance=float(weights@covariance@weights);se=np.sqrt(variance) if variance>=0 else np.nan
        contrasts.append(dict(role=role,estimate=estimate,se=se,ci_low=estimate-1.96*se,ci_high=estimate+1.96*se,
            target='Common exploration challenge covariates/actors, weighted by each phase observed inning mix; not causal'))
        p=te[['game_pk','at_bat_number','pitch_number','success','role']].copy();p['bounded_prediction']=model.predict(builder.transform(te));predictions.append(p)
        models[role]=(builder,model)
    save(pd.DataFrame(rows),'H3_bounded_standardized_rates');save(pd.DataFrame(contrasts),'H3_bounded_standardized_contrasts')
    pd.concat(predictions,ignore_index=True).to_csv(OUT/'H3_bounded_exploration_predictions.csv.gz',index=False,compression='gzip')
    with (OUT/'H3_bounded_models.pkl').open('wb') as stream:pickle.dump(models,stream,protocol=5)


def heterogeneity(f):
    tr=f[f.split.eq('training')&f.attempt.eq(1)].copy()
    games=sorted(f.loc[f.split.eq('training'),'game_pk'].unique());rng=np.random.default_rng(2202026+41)
    arrays={}
    for role in ['Batter','Catcher','Pitcher']:
        sub=tr[tr.person_role.eq(role)];players=sorted(sub.challenging_player_id.unique())
        n=sub.groupby(['game_pk','challenging_player_id']).size().unstack(fill_value=0).reindex(index=games,columns=players,fill_value=0).to_numpy()
        k=sub.groupby(['game_pk','challenging_player_id']).success.sum().unstack(fill_value=0).reindex(index=games,columns=players,fill_value=0).to_numpy()
        arrays[role]=(n,k)
    rows=[]
    for replication in range(100):
        weights=rng.multinomial(len(games),np.full(len(games),1/len(games)))
        for role,(n,k) in arrays.items():
            fit=beta_binomial(weights@k,weights@n)
            rows.append(dict(replication=replication,role=role,mu=fit['mu'],kappa=fit['kappa'],latent_sd=fit.get('latent_sd',np.nan),
                optimization_success=fit.get('optimization_success',False),near_binomial_limit=fit.get('near_binomial_limit',False)))
    save(pd.DataFrame(rows),'H4_game_resampled_heterogeneity')
    summary=pd.DataFrame(rows).groupby('role').agg(latent_sd_mean=('latent_sd','mean'),latent_sd_low=('latent_sd',lambda x:x.quantile(.025)),
        latent_sd_high=('latent_sd',lambda x:x.quantile(.975)),near_binomial_fraction=('near_binomial_limit','mean'),
        optimization_success_fraction=('optimization_success','mean')).reset_index()
    save(summary,'H4_heterogeneity_resampling_summary')


if __name__=='__main__':
    f=pd.read_pickle(OUT/'mlb_opportunities.pkl.gz');bounded(f);heterogeneity(f)
    assert original_hashes()==json.loads((OUT/'original_file_hashes.json').read_text())
    write_json(OUT/'bounded_manifest.json',dict(status='completed',reserved_records_accessed=False,code_sha256=sha(Path(__file__))))
    print('Bounded probability check and 100 training-game heterogeneity resamples completed.',flush=True)
