"""Freeze audited numerical inputs for an editorial revision; fit no models."""
from pathlib import Path
import os,json,hashlib,shutil
import numpy as np
import pandas as pd
OUT=Path(__file__).resolve().parents[1];ROOT=OUT.parents[1];OLD=ROOT/'FINAL PRESENTATION/abs_hostile_review'
for n in ['results','sources','figures','build']:(OUT/n).mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,x):(OUT/p).write_text(json.dumps(x,indent=2)+'\n')
def main():
 inputs=['results/poster_data.json','results/relaxation_estimates.csv','results/restriction_relaxations.csv','results/count_retention.csv','results/inference_recovery.json','results/raw_audit.json','sources/unified_outcomes.csv','sources/bridge_results.csv','sources/matching_sensitivity.csv','sources/selection_bridge_changes.csv','sources/frequency_accuracy.csv','sources/raw_counts_rates.csv','logs/verification.json','literature_review.md','methods.md','poster_abs_final_review.pdf','poster_abs_final_review.svg']
 manifest={str((OLD/f).relative_to(ROOT)):sha(OLD/f) for f in inputs}
 if (OUT/'results/input_hashes.json').exists():
  assert json.loads((OUT/'results/input_hashes.json').read_text())==manifest,'Audited sources changed'
 else:write('results/input_hashes.json',manifest)
 if not (OUT/'results/preservation_before.json').exists():
  old={};posters={}
  for base,ds,fs in os.walk(ROOT):
   ds[:]=[d for d in ds if d not in {'.git','.venv','__pycache__','.mplconfig','mplconfig','plot_cache'} and Path(base)/d!=OUT]
   for n in fs:
    if n=='.DS_Store':continue
    p=Path(base)/n;st=p.stat();rel=str(p.relative_to(ROOT));old[rel]=[st.st_size,st.st_mtime_ns]
    if 'poster' in rel.lower() and p.suffix.lower() in {'.pdf','.svg','.pptx'}:posters[rel]=sha(p)
  write('results/preservation_before.json',old);write('results/prior_poster_hashes.json',posters)
 for f in inputs:
  if Path(f).suffix in {'.csv','.json'}:shutil.copyfile(OLD/f,OUT/'sources'/Path(f).name)
 data=json.loads((OLD/'results/poster_data.json').read_text())
 extra=pd.read_csv(OLD/'results/relaxation_estimates.csv').query('role=="Defense" and rule in ["omit_inning","omit_count","omit_geometry"]')
 recovery=json.loads((OLD/'results/inference_recovery.json').read_text());assert all(r['max_recovered_weight_error']<1e-12 and r['max_full_influence_error']<1e-9 for r in recovery)
 audit=json.loads((OLD/'logs/verification.json').read_text());assert audit['all_checks_passed'] and not audit['protected_outcomes_accessed'] and audit['new_propensity_models_fitted']==0
 base=pd.read_csv(OLD/'sources/unified_outcomes.csv')
 for r in data['baseline']:
  s=base[(base.method=='overlap_geometry')&(base.role==r['role'])&(base.outcome==r['outcome'])].iloc[0]
  for k in ['estimate','ci_low','ci_high']:assert abs(r[k]-s[k])<1e-10
 allrules=[]
 for i,r in enumerate(data['sensitivity'],1):
  allrules.append(dict(label=str(i),rule=r['rule'],retention_pct=100*r['correction_retention'],estimate=r['contrast'],ci_low=r['ci_low'],ci_high=r['ci_high'],type='original_nine'))
 for label,key in [('A','omit_inning'),('B','omit_count'),('C','omit_geometry')]:
  r=extra[extra.rule.eq(key)].iloc[0]
  allrules.append(dict(label=label,rule=key,retention_pct=r.correction_retention_pct,estimate=r.estimate,ci_low=r.ci_low,ci_high=r.ci_high,type='previously_audited_individual_relaxation'))
 assert len(allrules)==12
 # The old audit uses one fitted function and the same analytic influence/
 # maximum-cluster-candidate t(29) procedure for original and added points.
 ref=pd.read_csv(OLD/'results/relaxation_estimates.csv').query('role=="Defense" and rule=="reference"').iloc[0]
 first=allrules[0]
 for k in ['estimate','ci_low','ci_high']:assert abs(first[k]-ref[k])<1e-9
 data['scatter']=allrules
 data['scatter_consistency']='Same recovered C=1 ridge propensity function, full original fit, fit-aware influence intervals, maximum cluster candidates with t(29), masks/preprocessing conditional. Previously calculated; no new fit.'
 write('results/chart_data.json',data)
 pd.DataFrame(allrules).to_csv(OUT/'results/scatter_data.csv',index=False)
 pd.DataFrame(data['counts']).to_csv(OUT/'results/count_figure_data.csv',index=False)
 brief=Path('/Users/aryanmoore/.codex/attachments/283ed5aa-a59b-48c7-8b04-1df09dc168b1/Pasted text.txt');shutil.copyfile(brief,OUT/'sources/user_brief.txt')
 print('Frozen',len(inputs),'audited inputs; 12 consistently calculated sensitivity points; no new analysis/model.')
if __name__=='__main__':main()
