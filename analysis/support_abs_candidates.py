"""Fixed bounded probability/support check for the selected exploratory branch."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import sparse
from abs_candidates_methods import Context,two_way_meat
from trajectory_models import RidgeLogit
from prepare_abs_candidates import OUT,save,sha,write_json,original_hashes


class PhaseFeatures:
    def __init__(self,f):
        self.context=Context(f,geometry=True,phase=False,month=True)
        late=f.inning.ge(7).astype(float)
        self.mean=late.mean();self.scale=late.std(ddof=0)
        self.players={int(v):i for i,v in enumerate(sorted(f.actor_id.unique()))}
        self.start=len(self.context.names)+1
        self.names=self.context.names+['late']+[f'actor_{v}' for v in self.players]
    def transform(self,f,late=None):
        v=f.inning.ge(7).to_numpy(dtype=float) if late is None else np.full(len(f),late)
        x=np.column_stack([self.context.transform(f),(v-self.mean)/self.scale])
        cols=f.actor_id.map(self.players).fillna(-1).to_numpy(dtype=int);good=cols>=0
        a=sparse.csr_matrix((np.ones(good.sum()),(np.flatnonzero(good),cols[good])),shape=(len(f),len(self.players)))
        return sparse.hstack([sparse.csr_matrix(x),a],format='csr')


def main():
    # Specification is written before fitting. This is an added robustness check,
    # not a replacement selected by its sign or uncertainty interval.
    design=OUT/'opportunity_probability_check_design.json'
    spec=dict(status='exploratory robustness, fixed before these fits',population='Same >0.5-inch geometric strata, innings 1-3 and 7-9',
        model='Training603-only logistic, fixed Context controls, late indicator, receiver/batter ridge intercepts; lambda10 slopes, lambda50 actors',
        target='Common exploration covariates with late indicator toggled; association, not intervention',
        uncertainty='Approximate two-way game/actor training-fit plus exploration-target influence; penalization bias omitted',
        support='Report actors observed in both phases and training-known share; no outcome-dependent filtering')
    if not design.exists():write_json(design,spec)
    else:assert json.loads(design.read_text())==spec
    f=pd.read_pickle(OUT/'mlb_opportunities.pkl.gz');rows=[];support=[]
    for role in ['Batter','Defense']:
        for truth,sign in [('estimated_wrong',1),('estimated_correct',-1)]:
            sub=f[f.role.eq(role)&~f.geometry_missing&f.oriented_margin.mul(sign).gt(.5)&(f.inning.le(3)|f.inning.ge(7))].copy()
            tr=sub[sub.split.eq('training')];te=sub[sub.split.eq('exploration')]
            b=PhaseFeatures(tr);x=b.transform(tr)
            model=RidgeLogit(x,tr.attempt,tr.game_pk,b.names,lam=10,player_start=b.start)
            z0,z1=b.transform(te,0),b.transform(te,1);p0,p1=model.predict(z0),model.predict(z1)
            delta=p1-p0;estimate=float(delta.mean())
            gradient=np.asarray(z1.T@(p1*(1-p1))-z0.T@(p0*(1-p0))).ravel()/len(te)
            h=(x.T@sparse.diags(model.p*(1-model.p))@x).toarray()+np.diag(model.penalty)
            u=np.linalg.solve(h,gradient)
            influence=np.r_[(x@u)*(tr.attempt.to_numpy()-model.p),(delta-estimate)/len(te)]
            covariance,clusters=two_way_meat(influence,np.r_[tr.game_pk,te.game_pk],np.r_[tr.actor_id,te.actor_id])
            se=float(np.sqrt(covariance[0,0]))
            rows.append(dict(role=role,geometric_call=truth,training_n=len(tr),evaluation_n=len(te),
                early_standardized=p0.mean(),late_standardized=p1.mean(),estimate=estimate,se=se,
                ci_low=estimate-1.96*se,ci_high=estimate+1.96*se,**clusters))
            phases=te.groupby('actor_id').inning.agg(lambda v: bool(v.le(3).any() and v.ge(7).any()))
            support.append(dict(role=role,geometric_call=truth,actors=len(phases),actors_both_phases=int(phases.sum()),
                opportunity_share_both_phases=te.actor_id.isin(phases[phases].index).mean(),
                opportunity_share_known_training=te.actor_id.isin(tr.actor_id).mean(),
                training_early=int(tr.inning.le(3).sum()),training_late=int(tr.inning.ge(7).sum()),
                evaluation_early=int(te.inning.le(3).sum()),evaluation_late=int(te.inning.ge(7).sum())))
    save(pd.DataFrame(rows),'selected_branch_bounded_associations');save(pd.DataFrame(support),'selected_branch_phase_support')
    assert original_hashes()==json.loads((OUT/'original_file_hashes.json').read_text())
    write_json(OUT/'opportunity_probability_check_manifest.json',dict(status='completed',reserved_records_accessed=False,code_sha256=sha(Path(__file__))))
    print(pd.DataFrame(rows).to_string(index=False),flush=True)


if __name__=='__main__':main()
