"""Independent win-stake alignment and support diagnostics; no optimality claim."""
import numpy as np,pandas as pd
from analysis import ROOT,T,sha,save,jsave,enrich,values,RV,B,TIE,Fit,summarize_model

def main():
 f=enrich(pd.read_pickle(ROOT/'results/abs_research_candidates/mlb_opportunities.pkl.gz'))
 f['global_index']=np.arange(len(f));f['cluster_actor']=f.actor_id.astype(int)
 g=f[f.split.eq('exploration')&~f.catcher_mismatch].copy().reset_index(drop=True)
 rows=[];support=[]
 for role in ['Batter','Defense']:
  z=g[g.role.eq(role)&g.abs_margin.between(1,3)].reset_index(drop=True)
  sizes=z.abs_margin.value_counts();w=z.abs_margin.map({k:1/(3*n) for k,n in sizes.items()}).to_numpy()
  for phase in [0,1,2]:
   for sign in [-1,1]:
    meanwp=stake=run=0.;wpdiff=0.;diff10=0.
    for inning in range(phase*3+1,phase*3+4):
     bot=z.inning_topbot.eq('Bot').to_numpy();factor=np.full(len(z),1/3)
     if phase==2:
      factor=np.where(bot,.5,1/3)
      if inning==9:factor=np.where(bot,0,1/3)
     ok=factor>0;a=z.loc[ok].copy();a['inning']=inning;a['phase']=phase
     bm=sign*a.abs_margin*np.where(a.role.eq('Batter'),1,-1);a['bat_score']=np.maximum(bm,0);a['fld_score']=np.maximum(-bm,0)
     v=values(a,RV,B,TIE);ww=w[ok]*factor[ok]
     meanwp+=float(ww@v.pre_own_wp);stake+=float(ww@v.wp_stake);run+=float(ww@v.run_stake)
     discrepancy=np.abs(v.pre_own_wp.to_numpy()-z.loc[ok,'pre_own_wp'].to_numpy());wpdiff+=float(ww@discrepancy);diff10+=float(ww@(discrepancy>.10))
    rows.append(dict(role=role,phase=phase,status='Leading' if sign==1 else 'Trailing',pre_own_wp=meanwp,wp_stake=stake,run_stake=run,target_n=len(z),mean_held_vs_consistent_WP_gap=wpdiff,fraction_WP_discrepancy_gt10pp=diff10))
 save('matched_historical_value_alignment',pd.DataFrame(rows))
 # Actual score/phase state determines the historical value. Holding it fixed
 # under a changed score/phase is a functional-form sensitivity, not a supported
 # direct effect. Quantify how often that hypothetical value is inconsistent.
 q=pd.DataFrame(rows);jsave('value_held_support_warning',dict(weighted_mean_absolute_preWP_discrepancy=float(q.mean_held_vs_consistent_WP_gap.mean()),mean_fraction_discrepancy_gt10pp=float(q.fraction_WP_discrepancy_gt10pp.mean()),interpretation='Held-value counterfactuals frequently contradict the assigned score/inning state. Attenuation under this diagnostic cannot establish mediation, rationality or an identified residual behavioral effect.'))
 allow={}
 for role in ['Batter','Defense']:
  s=g[g.role.eq(role)&g.abs_margin.between(1,3)&g.phase.isin([0,2])].groupby(['actor_id','phase','status']).size().unstack(['phase','status'],fill_value=0)
  needed=[(p,st) for p in [0,2] for st in ['Leading','Trailing']]
  good=s.reindex(columns=needed,fill_value=0).ge(5).all(axis=1);allow[role]=set(s.index[good])
 fits={r:Fit.restore(g[g.role.eq(r)],False,1,'M1_context') for r in ['Batter','Defense']}
 rr,_=summarize_model(g,fits,'M1_common_actor_target',target_rule=lambda x:x.actor_id.isin(allow[x.role.iloc[0]]))
 save('common_actor_target',rr)
 jsave('value_explanation_manifest',dict(status='completed',reserved_records_accessed=False,common_actor_rule='At least5 observed opportunities in each early/late × leading/trailing cell, absolute margin1–3; target restriction only, same M1 fit',script_sha256=sha(__file__)))
 print(q.to_string(index=False));print(rr[rr.contrast.eq('late_minus_early_score_gap')].to_string(index=False))
if __name__=='__main__':main()
