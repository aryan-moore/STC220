"""Validate sparse-record beta-binomial resampling; retain adverse diagnostics."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from abs_candidates_methods import beta_binomial
from prepare_abs_candidates import OUT,save,write_json,sha,original_hashes


def main():
    f=pd.read_pickle(OUT/'mlb_opportunities.pkl.gz')
    f=f[f.split.eq('training')&f.attempt.eq(1)]
    rng=np.random.default_rng(2202026+42);rows=[]
    for role in ['Batter','Catcher','Pitcher']:
        table=f[f.person_role.eq(role)].groupby('challenging_player_id').success.agg(['sum','size'])
        k,n=table['sum'].to_numpy(),table['size'].to_numpy();prior=beta_binomial(k,n)
        for replication in range(100):
            j=rng.integers(0,len(table),len(table));pfit=beta_binomial(k[j],n[j])
            theta=rng.beta(prior['alpha'],prior['beta'],len(table));sim=rng.binomial(n,theta);sfit=beta_binomial(sim,n)
            for method,fit in [('player_record_resample',pfit),('working_model_parametric',sfit)]:
                rows.append(dict(role=role,replication=replication,method=method,latent_sd=fit['latent_sd'],kappa=fit['kappa'],
                    optimization_success=fit['optimization_success'],near_binomial_limit=fit['near_binomial_limit']))
    draws=pd.DataFrame(rows);save(draws,'H4_heterogeneity_validation_draws')
    summary=draws.groupby(['role','method']).agg(latent_sd_mean=('latent_sd','mean'),latent_sd_low=('latent_sd',lambda x:x.quantile(.025)),
        latent_sd_high=('latent_sd',lambda x:x.quantile(.975)),near_binomial_fraction=('near_binomial_limit','mean'),optimization_success_fraction=('optimization_success','mean')).reset_index()
    save(summary,'H4_heterogeneity_validation_summary')
    assert original_hashes()==json.loads((OUT/'original_file_hashes.json').read_text())
    write_json(OUT/'heterogeneity_validation_manifest.json',dict(status='completed',reserved_records_accessed=False,code_sha256=sha(Path(__file__))))
    print(summary.to_string(index=False),flush=True)


if __name__=='__main__':main()
