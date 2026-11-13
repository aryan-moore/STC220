"""One predeclared opportunity-based follow-up, not a search for a positive result."""
import json
import numpy as np
import pandas as pd
from prepare_abs_candidates import ROOT,OUT,save,original_hashes,sha,write_json
from abs_candidates_methods import Context,clustered_ratio,fixed_effects


def main():
    f=pd.read_pickle(OUT/'mlb_opportunities.pkl.gz')
    rates=[];effects=[];flow=[]
    for role in ['Batter','Defense']:
        for truth,sign in [('estimated_wrong',1),('estimated_correct',-1)]:
            mask=f.role.eq(role)&f.oriented_margin.mul(sign).gt(.5)&~f.geometry_missing
            source=f[mask].copy()
            train=source[source.split.eq('training')]
            test=source[source.split.eq('exploration')&(source.inning.le(3)|source.inning.ge(7))].copy()
            builder=Context(train,geometry=True,phase=False,month=True)
            x=builder.transform(test);late=test.inning.ge(7).to_numpy(dtype=float)
            result,fit=fixed_effects(test,test.attempt,late[:,None],['late_minus_early'],x,builder.names)
            result['role']=role;result['geometric_call']=truth;effects.append(result)
            flow.append(dict(role=role,geometric_call=truth,training_n=len(train),evaluation_n=len(test),
                evaluation_attempts=int(test.attempt.sum()),LPM_outside_0_1=fit['outside_probability_range'],
                caveat='Working measured geometry, conditional support and selection; no causal perception claim'))
            for period,sub in [('early',test[test.inning.le(3)]),('late',test[test.inning.ge(7)])]:
                rates.append(dict(role=role,geometric_call=truth,period=period,**clustered_ratio(sub,'attempt')))
    save(pd.DataFrame(rates),'selected_branch_opportunity_rates')
    save(pd.concat(effects,ignore_index=True),'selected_branch_opportunity_associations')
    save(pd.DataFrame(flow),'selected_branch_sample_flow')
    assert original_hashes()==json.loads((OUT/'original_file_hashes.json').read_text())
    write_json(OUT/'followup_manifest.json',dict(status='completed',reserved_records_accessed=False,
        code_sha256=sha(__import__('pathlib').Path(__file__)),design_sha256=sha(OUT/'followup_design.json')))
    print(pd.concat(effects)[['role','geometric_call','estimate','ci_low','ci_high','n','events']].to_string(index=False),flush=True)


if __name__=='__main__':main()
