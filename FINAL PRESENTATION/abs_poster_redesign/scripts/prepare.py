"""Freeze already audited ABS results for a visual redesign. No raw-data access.

Run from the STC220 root with analysis/.venv/bin/python.
"""
from pathlib import Path
import hashlib
import json
import shutil
import pandas as pd

OUT=Path(__file__).resolve().parents[1]
ROOT=OUT.parents[1]
S=OUT/'sources';R=OUT/'results'
S.mkdir(exist_ok=True);R.mkdir(exist_ok=True)
FILES={
 'unified_outcomes.csv':'abs_inventory_paper/tables/unified_outcomes.csv',
 'bridge_results.csv':'abs_poster_final/tables/bridge_results.csv',
 'retention_totals.csv':'abs_poster_final/tables/retention_totals.csv',
 'profile_summary.csv':'abs_poster_final/tables/profile_summary.csv',
 'selection_bridge_changes.csv':'abs_methods_extension/results/selection_bridge_changes.csv',
 'matching_sensitivity.csv':'FINAL PRESENTATION/final_robustness_audit/results/matching_sensitivity.csv',
 'support_protocol.md':'FINAL PRESENTATION/final_robustness_audit/protocol.md',
 'claims_and_limitations.md':'FINAL PRESENTATION/final_robustness_audit/claims_and_limitations.md',
 'schedule.json':'FINAL PRESENTATION/roster_analytics_poster/sources/schedule.json',
 'original_poster_content.md':'abs_poster_final/poster_content.md'}
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[ROOT/f for f in FILES.values()]
paths += list((ROOT/'FINAL PRESENTATION/poster').glob('*'))
paths += [ROOT/'FINAL PRESENTATION/final_robustness_audit'/f for f in ['poster_revised.pdf','poster_revised.pptx','poster_revised_preview.png']]
hashes={str(p.relative_to(ROOT)):digest(p) for p in paths if p.is_file()}
manifest=R/'preserved_inputs.json'
if manifest.exists():assert json.loads(manifest.read_text())==hashes,'Source changed; explicitly reconcile before rebuilding.'
else:manifest.write_text(json.dumps(hashes,indent=2)+'\n')
for dest,src in FILES.items():
    target=S/dest
    if target.exists():assert digest(target)==digest(ROOT/src)
    else:shutil.copy2(ROOT/src,target)

unified=pd.read_csv(S/'unified_outcomes.csv')
primary=unified[(unified.method=='overlap_geometry') & unified.outcome.isin(['request_difference','success_difference','yield_difference'])].copy()
assert len(primary)==6
bridge=pd.read_csv(S/'bridge_results.csv')
bridge=bridge[(bridge.role=='Defense')&(bridge.outcome=='yield_difference')].copy()
assert len(bridge)==4
ret=pd.read_csv(S/'retention_totals.csv').set_index('role')
d=ret.loc['Defense']
assert (d['n'],d.retained,d.requests,d.requests_retained,d.corrections,d.corrections_retained)==(129786,114908,3103,797,1799,198)
assert ret['n'].sum()==188289 and ret.requests.sum()==5707 and ret.corrections.sum()==3093
profiles=pd.read_csv(S/'profile_summary.csv')
counts=profiles[(profiles.role=='Defense') & (profiles.dimension=='count_label')]
first=counts[counts.group=='0-0'].iloc[0]
assert first.corrections==482 and first.corrections_retained==181
assert counts.corrections.sum()==1799 and counts.corrections_retained.sum()==198
sens=pd.read_csv(S/'matching_sensitivity.csv')
sens=sens[sens.role=='Defense'].copy()
assert len(sens)==9 and sens.attenuated_magnitude.all()
reference=sens[sens.rule=='F5'].iloc[0]
assert abs(reference.contrast-bridge.loc[bridge.method=='full_fit_matched_target','estimate'].iloc[0])<1e-10
paired=pd.read_csv(S/'selection_bridge_changes.csv')
paired=paired[(paired.role=='Defense')&(paired.before=='overlap_full')].iloc[0]
assert abs(paired['change']-reference.paired_change)<1e-10
assert abs(paired.ci_low-reference.paired_ci_low)<1e-10
assert abs(paired.ci_high-reference.paired_ci_high)<1e-10

def records(df):return json.loads(df.to_json(orient='records',double_precision=15))
data={'primary':records(primary),'bridge':records(bridge),'sensitivity':records(sens),
      'retention':{'opportunities':{'kept':114908,'total':129786},'requests':{'kept':797,'total':3103},'corrections':{'kept':198,'total':1799}},
      'count_composition':[{'target':'All corrections','first_pitch':482,'total':1799}, {'target':'Retained corrections','first_pitch':181,'total':198}],
      'paired_change':{'estimate':float(paired['change']),'ci_low':float(paired.ci_low),'ci_high':float(paired.ci_high)},
      'cohort':{'year':2026,'games':1339,'opportunities':188289,'batting':58503,'defense':129786,'requests':5707,'corrections':3093,'protected_games':483},
      'rules':['F5','F3','F10','M3','M5','M10','I5','S5','IM5']}
(R/'chart_data.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
primary.to_csv(R/'primary_contrasts.csv',index=False)
bridge.to_csv(R/'defense_bridge.csv',index=False)
sens.to_csv(R/'defense_sensitivity.csv',index=False)
print('Verified six contrasts, four bridge estimates, nine support rules and original retention/count denominators. No models or raw-data reads.')
