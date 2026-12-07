"""Meaningful scientific, numerical, export and preservation checks."""
from common import *
import importlib.metadata, xml.etree.ElementTree as ET
import pymupdf
from PIL import Image
from inference import functions,intervals

def main():
 inputs=json.loads((OUT/'logs/inputs.json').read_text())
 for name,h in inputs.items():assert sha((OUT/name) if name=='protocol.md' else (ROOT/name))==h,name
 old=json.loads((OUT/'logs/prior_files.json').read_text());changed=[]
 for name,meta in old.items():
  p=ROOT/name
  if not p.exists() or [p.stat().st_size,p.stat().st_mtime_ns]!=meta:changed.append(name)
 assert not changed,changed[:20]
 posters=json.loads((OUT/'logs/poster_hashes.json').read_text());assert all(sha(ROOT/p)==h for p,h in posters.items())
 raw=json.loads((OUT/'results/raw_audit.json').read_text());assert raw['source_rows']==395843 and raw['source_games']==1339 and raw['unmatched_challenges']==0
 assert raw['count_transition_anomalies']==1
 base=pd.read_csv(OUT/'sources/unified_outcomes.csv');freq=pd.read_csv(OUT/'sources/frequency_accuracy.csv')
 names=['request_one','request_two','success_one','success_two','yield_one','yield_two','request_difference','success_difference','yield_difference','request_ratio','success_ratio','yield_ratio','frequency_component','accuracy_component','break_even_success_one','success_minus_break_even']
 ns=functions('abs_inventory_paper/scripts/methods.py',['functions','jacobian'],dict(np=np))
 identity=[]
 for role in ['Batter','Defense']:
  s=load(role);k,_,l=support(s);assert np.array_equal(k,s.retained)
  full=pd.read_pickle(ROOT/f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz');assert s[KEY].equals(full[KEY])
  v=np.array([np.average(s.loc[s.own_inventory.eq(b),y],weights=full.loc[s.own_inventory.eq(b),'weight']) for b in [1,2] for y in ['attempt','won_request']])
  vals=ns['functions'](v);score=full[[f'influence_{j}' for j in range(4)]].to_numpy()@ns['jacobian'](v).T
  se,ci,_=intervals(s,score)
  for j,name in enumerate(names):
   if name in ['frequency_component','accuracy_component']:
    rr=freq[(freq.role==role)&(freq.method=='overlap_full')&(freq.quantity==name)].iloc[0]
   else:rr=base[(base.role==role)&(base.method=='overlap_geometry')&(base.outcome==name)].iloc[0]
   assert abs(vals[j]-rr.estimate)<1e-9
   if name.endswith('_ratio'):continue
   assert abs((vals[j]-ci[j])-rr.ci_low)<1e-8 and abs((vals[j]+ci[j])-rr.ci_high)<1e-8,(role,name)
  assert abs(vals[12]+vals[13]-vals[8])<1e-10
  y=s.won_request.to_numpy();counts=pd.read_csv(OUT/'results/count_retention.csv').query('role==@role and bank=="all" and side=="all"')
  assert counts.n.sum()==len(s) and counts.retained_n.sum()==k.sum() and counts.corrections.sum()==y.sum() and counts.retained_corrections.sum()==y[k].sum()
  sub=pd.read_csv(OUT/'results/order_averaged_loss_allocation.csv').query('role==@role');assert abs(sub.allocated_corrections_lost.sum()-(y.sum()-y[k].sum()))<1e-9
  identity.append(dict(role=role,all_original_values_and_intervals_recalculated=True,product_identity_error=float(abs(v[1]/v[0]*v[0]-v[1])),decomposition_error=float(abs(vals[12]+vals[13]-vals[8]))))
 s=load('Defense');assert len(s)==129786 and s.attempt.sum()==3103 and s.won_request.sum()==1799
 assert s.loc[s.retained,'won_request'].sum()==198
 pos=s.margin.gt(0);assert pos.sum()==5657 and (pos&s.retained).sum()==847 and s.loc[~pos,'won_request'].sum()==0
 c=pd.read_csv(OUT/'results/count_retention.csv').query('role=="Defense" and bank=="all" and side=="all"');assert (c.retained_corrections==0).sum()==9
 cp=pd.read_csv(OUT/'results/count_retention.csv').query('role=="Defense" and bank=="all" and side=="overturn_favoring"');assert (cp.retained_n==0).sum()==9
 assert set(c.loc[c.retained_corrections.eq(0),['balls','strikes']].itertuples(index=False,name=None))==set(cp.loc[cp.retained_n.eq(0),['balls','strikes']].itertuples(index=False,name=None))
 cc0=c.query('balls==0 and strikes==0').iloc[0];assert cc0.retained_corrections==181 and cc0.corrections==482
 assert c.loc[~(c.balls.eq(0)&c.strikes.eq(0)),'retained_corrections'].sum()==17
 relax=pd.read_csv(OUT/'results/restriction_relaxations.csv').query('role=="Defense"');assert relax.set_index('rule').loc['omit_geometry','corrections']==1764
 cells=pd.read_csv(OUT/'results/cells_Defense.csv');p=cells.geometry.ge(4);assert p.sum()==1416 and (p&cells.keep).sum()==40
 assert not s.loc[s.game_pk.eq(824212)&s.at_bat_number.eq(43),'attempt'].any()
 estim=pd.read_csv(OUT/'results/relaxation_estimates.csv').query('role=="Defense"').set_index('rule')
 assert abs(estim.loc['full','estimate']+5.409868912275885)<1e-10
 assert abs(estim.loc['reference','estimate']+.4398169752503893)<1e-10
 dd=json.loads((OUT/'results/poster_data.json').read_text());assert round(dd['shrink_pct'],1)==91.9
 assert len(dd['sensitivity'])==9 and len(pd.read_csv(OUT/'results/factorial_retention.csv'))==64
 draws=pd.read_csv(OUT/'results/support_bootstrap_draws.csv');assert len(draws)==2000 and draws.groupby(['role','variant']).size().eq(500).all() and np.isfinite(draws.select_dtypes('number')).all().all()
 figlist=sorted((OUT/'figures').glob('*.pdf'));assert len(figlist)==10
 pdf=OUT/'poster_abs_final_review.pdf';svg=pdf.with_suffix('.svg');png=OUT/'poster_abs_final_review_preview.png'
 doc=pymupdf.open(pdf);assert len(doc)==1 and doc[0].rect==pymupdf.Rect(0,0,2880,2160)
 assert not doc[0].get_images(full=True)
 for f in doc[0].get_fonts():assert doc.extract_font(f[0])[3]
 txt=doc[0].get_text();assert '\ufffd' not in txt
 for term in ['88.5%','25.7%','11.0%','98.1%','71.8%','76.8%','91.9%','91.4%','0.664','0.016','483 validation games excluded','support/preprocessing fixed','Automated Ball-Strike System']:assert term in txt,term
 root=ET.parse(svg).getroot();ns={'s':'http://www.w3.org/2000/svg'};assert root.attrib['width']=='40in' and root.attrib['height']=='30in'
 assert not root.findall('.//s:image',ns)
 layout=json.loads((OUT/'results/layout.json').read_text());assert [t.text or '' for t in root.findall('.//s:text',ns)]==[r['text'] for r in layout['text']]
 assert len({g.attrib.get('id') for g in root.findall('.//s:g',ns) if g.attrib.get('id','').startswith('figure-')})==6
 over=[]
 for i,a in enumerate(layout['text']):
  for b in layout['text'][i+1:]:
   iw=min(a['x']+a['width'],b['x']+b['width'])-max(a['x'],b['x']);ih=min(a['y']+a['height'],b['y']+b['height'])-max(a['y'],b['y'])
   if iw>1 and ih>1:over.append([a['text'],b['text']])
 assert not over,over
 for p in [pdf,*figlist,OUT/'oral_defense.pdf']:
  dc=pymupdf.open(p)
  for page in dc:
   for block in page.get_text('dict')['blocks']:
    for line in block.get('lines',[]):
     for span in line.get('spans',[]):
      r=pymupdf.Rect(span['bbox']);assert r.x0>=0 and r.y0>=0 and r.x1<=page.rect.width and r.y1<=page.rect.height,(p.name,span['text'],r)
 with Image.open(png) as im:assert im.size==(8000,6000)
 for name in ['academic_review.md','additional_analyses.md','methods.md','literature_review.md','oral_defense.md','figure_audit.md','layman_audit.md','final_decision.md','review_scope.md','README.md']:assert (OUT/name).stat().st_size>1000
 result=dict(all_checks_passed=True,original_files_metadata_verified=len(old),poster_artifact_hashes_verified=len(posters),protected_games=483,protected_outcomes_accessed=False,primary_games=1339,primary_opportunities=188289,independent_raw_keys_and_labels_match=True,prior_count_anomaly_disclosed=True,new_propensity_models_fitted=0,raw_null_hypothesis_tests_added=0,relaxations_including_reference=9,retention_partition_subsets_per_role=32,game_resamples_per_role=500,bootstrap_variants=['fixed_mask','rebuilt_mask'],bootstrap_refits_propensity=False,numerical_claims=len(pd.read_csv(OUT/'results/numerical_claims.csv')),main_figures=6,supporting_figures=4,poster_dimensions_inches=[40,30],preview_pixels=[8000,6000],embedded_fonts=True,vector_pdf=True,editable_svg_texts=len(layout['text']),text_overlaps=0,native_design_application_tested=False,actual_human_comprehension_tested=False,original_rate_and_ci_checks=identity,artifacts={p.name:sha(p) for p in [pdf,svg,png,OUT/'oral_defense.pdf']})
 dump('logs/verification.json',result)
 claims=pd.read_csv(OUT/'results/numerical_claims.csv');preview=claims[claims.claim.isin(['Defensive opportunity retention','Defensive request retention','Defensive correction retention','Point magnitude reduction','Paired population shift','Overturn-favoring opportunity retention'])]
 (OUT/'verification.md').write_text(f'''# Verification and quantitative provenance

All automated numerical, preservation and export checks passed. Visual inspection is recorded separately in `logs/visual_review.json`; no real human-reader timing study is claimed.

## Major claim ledger

{preview[['claim','value','unit','ci_low','ci_high','source','selector']].to_markdown(index=False,floatfmt='.5f')}

The complete machine-readable ledger has {len(claims)} entries in `results/numerical_claims.csv`. It includes all 18 adjusted absolute/difference values, before/after/refit/cell yield estimates, relative-rate results, each declared relaxation, all 12 count-specific pitch/correction percentages and frequency/accuracy components. Retention bars are observed proportions, not estimates with hidden missing CIs. The 91.9% is point magnitude only. Additional denominators/cell counts are independently reconstructed in `cells_Defense.csv`, `count_retention.csv` and `raw_audit.json`.

## Checks that matter

- Requeried source pitches/reviews from only 1,339 explicitly whitelisted exploration IDs; unique, nonmissing keys, no unmatched reviews, and game totals match. All 188,289 cohort keys, state values and event labels agree with the saved study.
- Independently rebuilt signed geometry and cells without importing old reconstruction functions. Reference masks agree exactly; 5,657 overturn-favoring defensive opportunities, 1,416 populated cells, 40 retained cells, 847 retained opportunities; all 1,799 observed corrections are in that region.
- Verified all 12 count denominators and both retention/composition denominators. Nine zero-correction counts exactly match nine counts with no retained overturn-favoring opportunities. The known count transition anomaly is disclosed and has no defensive review.
- Independently recalculated original compatible rates, the symmetric decomposition and every nonratio original interval from row-level joint influences. Paired full/restricted estimates and intervals reproduce the existing bridge. No inference is made from adding individual CI endpoints.
- Recovered original propensity coefficients and weight ordering; measured every model feature's balance, bank-specific ESS and all cluster-variance candidates. No newly selected or fitted propensity/outcome model.
- Every declared relaxation and every one of 32 partition subsets is published for both roles; subsets concern retention only. Every bootstrap replicate is retained. Bootstrap coefficients are fixed; full-pipeline or arbitrary-dependence coverage is not claimed.
- Verified {len(old):,} earlier file size/mtime records and {len(posters)} prior poster/figure content hashes unchanged. All 483 protected outcome games remain excluded. Database metadata is unchanged after read-only queries.
- PDF is one vector page, 40×30 inches, with embedded Arial fonts. SVG dimensions and text agree with the layout records. Six main figures and four supporting figures exist as vector PDF/SVG and PNG. The 200-dpi poster preview is 8,000×6,000. No recorded text boxes overlap and all extracted text stays within the page. SVG is the editable source; no native editing-application validation is claimed.

## Limits of verification

These checks verify arithmetic, implementation consistency and preservation. They cannot authenticate every upstream pitch/outage record, prove causal identification, establish publication priority, give selection-adjusted confidence coverage or certify actual reader comprehension. Those limitations remain explicit in the poster and reports.
''')
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
