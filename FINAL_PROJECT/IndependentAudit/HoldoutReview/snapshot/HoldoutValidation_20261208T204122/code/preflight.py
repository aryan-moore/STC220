"""Development-only pipeline equality, eligibility consistency and model freeze inputs."""
from support import *
import os,sys,pickle
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import model_core as model
from pipeline import cohort,RAW_COLUMNS,K,ANOMALY_KEYS
from inference import result
import pandas as pd,numpy as np

def main():
 assert not (OUT/'pre_analysis/FREEZE.json').exists() and not (OUT/'audit/UNLOCK_STARTED.json').exists()
 split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');dev=set(split.loc[split.split.eq('exploration'),'game_pk']);hold=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk']);assert len(dev)==1339 and len(hold)==483 and not dev&hold
 parent=pd.read_pickle(ROOT/'results/four_new_candidates_2026_11_29/authorized_2026.pkl.gz');reviews=pd.read_pickle(ROOT/'results/early_abs_coordination_2026_11_28/authorized_challenges.pkl.gz');assert not set(parent.game_pk)&hold and not set(reviews.game_pk)&hold;raw=parent[parent.game_pk.isin(dev)][RAW_COLUMNS];reviews=reviews[reviews.game_pk.isin(dev)]
 identities=pd.read_csv(ROOT/'ChallengeSides/tables/eligibility_identity_evidence.csv');ids=identities.loc[identities.identified_position_player,'pitcher'].astype(int).sort_values().tolist();assert len(ids)==30
 write_json(OUT/'pre_analysis/position_player_policy_ids.json',ids);pd.DataFrame(sorted(ANOMALY_KEYS),columns=K).to_csv(OUT/'pre_analysis/excluded_count_anomaly_keys.csv',index=False)
 q,old,flow,info=cohort(raw,reviews,ids);canonical=model.load();keys=pd.MultiIndex.from_frame(canonical[K]);ix=pd.MultiIndex.from_frame(old[K]).get_indexer(keys);assert (ix>=0).all() and len(old)==len(canonical)==188289;old=old.iloc[ix].reset_index(drop=True);canonical=canonical.reset_index(drop=True)
 checks={}
 for c in ['role','team','own_inventory','other_inventory','attempt','count','inning','bases','stand','p_throws','edge','home','opportunities_before','since_review_opportunities','own_successes','opp_successes']:
  checks[c]=bool(np.array_equal(old[c].to_numpy(),canonical[c].to_numpy()));assert checks[c],c
 for c in ['M','x_norm','z_norm','day','score_own']:
  checks[c]=float(np.max(abs(old[c].to_numpy()-canonical[c].to_numpy())));assert checks[c]<1e-10,c
 assert len(q)==188046 and q.attempt.sum()==5707 and info['known_position_rows_excluded']==240 and info['known_count_rows_excluded']==3
 d=model.Design(q);f=model.fit(q,design=d);res,scores=result(f,'Development_matched_frozen_policy');pd.DataFrame([res]).to_csv(OUT/'tables/development_comparator.csv',index=False);scores.to_csv(OUT/'tables/development_game_scores.csv',index=False)
 pd.DataFrame({'name':d.names,'beta_development':f.b,'mean':d.mean,'scale':d.scale,'penalty':d.pen}).to_csv(OUT/'pre_analysis/frozen_features.csv',index=False)
 with (OUT/'pre_analysis/frozen_design.pkl').open('wb') as g:pickle.dump(d,g)
 write_json(OUT/'pre_analysis/frozen_design.json',dict(cats=d.cats,category_levels=[list(x) for x in d.enc.categories_],nums=d.nums,imputation_medians=d.med,raw_keep=d.keep,names=d.names,means=d.mean,scales=d.scale,penalties=d.pen))
 flow.to_csv(OUT/'tables/development_pipeline_funnel.csv',index=False);q.groupby(['role','own_inventory']).attempt.agg(['size','sum']).reset_index().rename(columns={'size':'opportunities','sum':'requests'}).to_csv(OUT/'tables/development_role_inventory_counts.csv',index=False)
 write_json(OUT/'pre_analysis/development_consistency.json',dict(passed=True,all_historical_records_reproduced=True,column_checks=checks,clean_policy_counts=info,design_features=len(d.names),matched_development_result=res,reserved_outcomes_accessed=False,primary_holdout_fits=0))
 split.to_csv(OUT/'pre_analysis/all_game_ids_with_original_split.csv',index=False)
 for name,values in [('permitted_before_unlock',sorted(set(split.loc[split.split.ne('reserved_confirmation'),'game_pk']))),('protected_before_unlock',sorted(hold)),('permitted_primary_after_unlock',sorted(hold)),('prohibited_primary_fit',sorted(set(split.loc[split.split.ne('reserved_confirmation'),'game_pk'])))]:pd.DataFrame({'game_pk':values}).to_csv(OUT/'pre_analysis'/f'{name}_game_ids.csv',index=False)
 event('development_preflight_passed',development_records=len(q),holdout_records_read=0,features=len(d.names));print(json.dumps(res,indent=2),flush=True)
if __name__=='__main__':main()
