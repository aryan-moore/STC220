"""Secondary prespecified geometry strata, using the same fitted M1 model."""
import numpy as np,pandas as pd
from analysis import ROOT,T,sha,save,jsave,enrich,Fit,summarize_model,result

def main():
 f=enrich(pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz'));f['global_index']=np.arange(len(f));f['cluster_actor']=f.actor_id.astype(int)
 g=f[f.split.eq('exploration')&~f.catcher_mismatch].copy().reset_index(drop=True)
 fits={r:Fit.restore(g[g.role.eq(r)],False,1,'M1_context') for r in ['Batter','Defense']}
 allrows=[];effects={}
 for label,rule in [('unfavorable_near',lambda x:x.oriented_margin.ge(-3)&x.oriented_margin.lt(-.5)),('tracking_buffer',lambda x:x.oriented_margin.abs().le(.5)),('favorable_near',lambda x:x.oriented_margin.gt(.5)&x.oriented_margin.le(3))]:
  print('Selection target',label,flush=True);r,inf=summarize_model(g,fits,'geometry_'+label,target_rule=rule);allrows.append(r)
  v=r[(r.role=='Defense_minus_Batter')&r.contrast.eq('late_minus_early_score_gap')].estimate.iloc[0];effects[label]=(v,inf)
 save('geometry_selection_targets',pd.concat(allrows,ignore_index=True))
 a,ia=effects['unfavorable_near'];b,ib=effects['favorable_near'];save('geometry_target_interaction',pd.DataFrame([result(a-b,ia-ib,g,comparison='Unfavorable-near minus favorable-near triple risk contrast',limitation='Secondary target comparison under one fixed model; not causal or a perception test')]))
 jsave('selection_targets_manifest',dict(status='completed',reserved_records_accessed=False,script_sha256=sha(__file__),specification='Same M1 parameters; secondary target strata fixed at[-3,-0.5),[-0.5,0.5],(0.5,3] inches. No official ABS outcomes assigned to unreviewed calls.'))
 print(pd.concat(allrows).query("contrast=='late_minus_early_score_gap'").to_string(index=False))
if __name__=='__main__':main()
