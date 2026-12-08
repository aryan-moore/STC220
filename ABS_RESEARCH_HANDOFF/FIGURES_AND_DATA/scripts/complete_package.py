"""Curate supporting sources and write a usable directory/claim index.

This only writes the new handoff folder and copies existing evidence.
Run after the report and core-figure builders and spatial output checks.
"""
from pathlib import Path
import shutil,json,hashlib,importlib.metadata
import pandas as pd

OUT=Path(__file__).resolve().parents[2];ROOT=OUT.parent;BASE=OUT/'FIGURES_AND_DATA';EXTRA=BASE/'ADDITIONAL_SUPPORTING_MATERIAL'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def copy(src,dst):
 p=EXTRA/dst;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/src,p)

def main():
 for p in (ROOT/'abs_methods_extension/scripts').glob('*.py'):copy(str(p.relative_to(ROOT)),'research_notes/original_code/abs_methods_extension/scripts/'+p.name)
 for name in ['methods.md','numerical_report.md','decision_report.md','literature_comparison.md','requirements.txt']:
  copy('abs_methods_extension/'+name,'research_notes/methods_extension/'+name)
 for name in ['survival_spells.csv','survival_split_support.csv','outcome_fit_diagnostics.csv','selection_path_shares.csv']:
  copy('abs_methods_extension/results/'+name,'data/'+name)
 for name in ['survival_cohort.json','verification.json']:
  p=ROOT/'abs_methods_extension/logs'/name
  if p.exists():copy(str(p.relative_to(ROOT)),'research_notes/methods_extension/'+name)
 for name in ['analysis/abs_inventory_pitch_behavior_2026_12_01/methods.py','analysis/abs_inventory_discovery_2026_12_01/common.py','abs_inventory_paper/scripts/common.py']:
  copy(name,'research_notes/original_code/'+name)
 # A separate extension, kept below the principal evidence rather than mixed
 # into the published primary estimands and comparison targets.
 spatial=ROOT/'abs_spatial_challenge_extension';dest=EXTRA/'spatial_extension';dest.mkdir(exist_ok=True)
 for sub in ['scripts','data','figures','sources','results']:
  for p in (spatial/sub).rglob('*'):
   if p.is_file() and '__pycache__' not in p.parts and p.name not in ['prior_files.json','poster_hashes_before.json']:
    d=dest/sub/p.relative_to(spatial/sub);d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d)
 for name in ['protocol.json','protocol.txt','prior_analysis_audit.txt','literature_comparison.txt','results_and_interpretation.txt','decision.txt']:
  shutil.copy2(spatial/name,dest/name)
 shutil.copy2(ROOT/'results/abs_inventory_discovery_2026_12_01/challenge_models.csv',dest/'sources/earlier_request_models.csv')
 shutil.copy2(ROOT/'analysis/abs_inventory_discovery_2026_12_01/analyze.py',dest/'sources/earlier_request_analysis.py')
 shutil.copy2(ROOT/'analysis/abs_inventory_discovery_2026_12_01/followup.py',dest/'sources/earlier_subset_followup.py')
 (dest/'README.txt').write_text('''SPATIAL EXTENSION: SUPPORTING RESEARCH

Read decision.txt, then results_and_interpretation.txt. This is an exploratory extension of earlier direct coarse-region request analyses, not independent confirmation or the central novelty claim. Four figures have PDF, editable SVG and PNG versions. All cells/targets and model/CV checks are in results/.

Processed data in data/ contain only the 1,339 exploration games. sources/split_manifest.csv has split IDs, never reserved outcomes. To refit from these packaged processed data, execute scripts/analyze.py --role Batter, then --role Defense, with the documented Python packages. This is computationally substantial. To rebuild only postprocessing/figures and prose, execute scripts/finish_outputs.py and scripts/write_research_notes.py. Each locates its own local data/results. Existing full-fit caches are checked against feature names and score gradients; CV fits never use them.

scripts/prepare.py is the original workspace-dependent ingestion stage; it expects the original STC220 audited rows, not a new Statcast download. scripts/verify.py is the original full-workspace preservation check and expects its original pre-task inventories. The saved verification.json records that run. Those large metadata inventories are left in the original extension folder, not duplicated here. Use the handoff's verify_package.py for the delivered folder.

Geometry is reconstructed and is not an official ruling for unreviewed pitches. All probabilities use eligible adverse calls as denominator. The prechosen Feduccia sample is too small for an individual scarcity-response conclusion. Pointwise CIs, prior-failure endogeneity, shrinkage, sparse map coverage and no independent validation are disclosed. All 483 reserved games remain untouched. No poster was changed.
''')
 (EXTRA/'README.txt').write_text('''ADDITIONAL SUPPORTING MATERIAL

This contains useful but less central evidence. Start with the two reports and the first-level figures/data before using this archive.

figures/: all nine-rule sensitivity and additional weighting/balance/survival exhibits. Some are copied from earlier research packages; they are retained for scientific content, not as a recommended poster layout.
data/: estimator alternatives (full standardization and AIPW), event-selection profiles, balance/weight/calibration checks, complete actual-case evidence, and the survival supplement.
research_notes/: original protocols, longer prior reviews, case-selection explanation, prior verification and verbatim historical source code. Original code retains its old paths/imports; it is an audit source and expects the original STC220 workspace. Main primary-result reproduction is self-contained in ../scripts/reproduce_key_results.py, relative to this archive folder.
spatial_extension/: direct location-by-availability request analysis, all fixed specifications, four figures, raw/adjusted tables, case and an explicit originality/decision report. It is supporting evidence, not a replacement central discovery.
verification/: final report page counts/previews and package checks. Older verification files elsewhere are provenance; the new final package verification is authoritative for the delivered files.

IMPORTANT COHORT DISTINCTION
The primary and new spatial analyses use 1,339 exploration games. The older survival supplement uses 11,946 spells across 1,922 previously explored games: 595 training and 1,327 exploration games with usable post-review spells. Its opportunity-time curves describe a different selected population. It does not supply validation of the primary estimate. No reserved outcomes are present.
''')
 (OUT/'README.txt').write_text('''STC 220 ABS RESEARCH HANDOFF
Prepared December 7, 2026

START HERE
01_Research_Contribution_and_Literature.pdf - 3 pages, including references. What we asked, the observed findings, the narrower distinct contribution, baseball usefulness, existing research and limitations.
02_Technical_and_Statistical_Methods.pdf - 5 pages. Data/timing, denominators, geometry, weighting, support restrictions, estimator targets, dependence, uncertainty, diagnostics and extensions.
Matching .txt files are editable prose sources. Exact PDF builders are in FIGURES_AND_DATA/scripts/build_reports.py. The PDFs use 12-point body text; page limits were checked on the rendered final files.

FOLDER STRUCTURE
FIGURES_AND_DATA/
  figures/ - six core exhibits in print-quality PDF, editable SVG and PNG
  data/ - full audited exploration rows, compact CSVs, original weights/influences, estimates, counts, case and dictionary
  scripts/ - key-result reproduction, figure/report builders, curation and final checks
  file_index.csv - per-file purpose, original source where applicable, size and SHA-256
  ADDITIONAL_SUPPORTING_MATERIAL/
    figures/ - broader sensitivity and diagnostic exhibits
    data/ - supplementary estimators, selection, survival and case evidence
    research_notes/ - longer explanations and original research code
    spatial_extension/ - direct location-choice follow-up and decision
    verification/ - final checks and report previews

READING ORDER FOR FIGURES
01 challenge frequency, success among requests and correction yield: raw versus adjusted.
02 how opportunity/request/success coverage and the fixed-fit estimate change under selected support rules.
03 count-specific event coverage and the distinction between 181/482 retention and 181/198 composition.
04a the actual Feduccia pitch and comparison support; 04b the verified shared-team challenge history. These are one case in two complementary exhibits.
05 mathematically compatible request-frequency / selected-success accounting.

The research's strongest defensible distinct result is the audited event-coverage problem. Challenge conservation and location-sensitive decisions are already in prior ABS research. These are observational, exploratory results, with no causal scarcity claim and no independent confirmation.

REPRODUCTION
From the STC220 directory, run:
  analysis/.venv/bin/python ABS_RESEARCH_HANDOFF/FIGURES_AND_DATA/scripts/reproduce_key_results.py
  analysis/.venv/bin/python ABS_RESEARCH_HANDOFF/FIGURES_AND_DATA/scripts/verify_package.py
For standalone use, substitute a Python environment containing requirements.txt packages. The primary check uses only copied local data, weights and influences, without refitting or opening the raw database. All 18 primary means/contrasts and intervals are reproduced, along with the reference mask and paired target change. Historical full-source ingestion/fitting code is retained for audit with its original workspace paths; original raw databases are not duplicated.

Core and spatial data exclude the 483 reserved games. Only split IDs are included where needed to verify exclusion. The older survival supplement also includes earlier training games and is explicitly labeled separately. Existing posters and original research files were preserved; this folder contains no redesigned poster.

For provenance start with FIGURES_AND_DATA/data/claim_sources.csv and FIGURES_AND_DATA/file_index.csv. manifest_sha256.csv covers the delivered files. Rebuilding a file changes its manifest entry; regenerate the package index/checks when editing.
''')
 claims=[
 ('Primary sample, requests, official overturns','Research p1; Methods p1','data/eligible_opportunities_Batter.pkl.gz; data/eligible_opportunities_Defense.pkl.gz; data/cohort_and_balance.csv','All exploration; regulation proxy; no reserved outcomes.'),
 ('Six adjusted differences and intervals','Research p1','data/primary_six_contrasts.csv; data/reproduced_primary_estimates.csv','One minus two; original overlap target; pointwise working CIs.'),
 ('Raw/adjusted levels and compatible identity','Research p1; Methods p1','data/all_original_rate_estimates.csv; data/reproduced_primary_estimates.csv','Same opportunity weights for request and correction; success is their ratio.'),
 ('88.5%,25.7%,11.0%; alternative grouping coverage','Research p2','data/defensive_coverage_and_estimates.csv; data/reproduced_retention_counts.csv','Raw counts retained/original, not weight ESS.'),
 ('Retained/excluded rates and 4.4% positive geometry','Research p2','ADDITIONAL_SUPPORTING_MATERIAL/data/retained_vs_excluded_rates.csv; data/eligible_opportunities_Defense.pkl.gz','Official overturns only on actual reviews; positive margin is reconstructed.'),
 ('Fixed-fit full/restricted and paired target change','Research p2; Methods p3','data/target_bridge_estimates.csv; data/paired_target_changes.csv; data/reproduced_paired_target_changes.csv','Original fitted function fixed; masks/population/normalization change.'),
 ('26.8%,91.4%,37.6% count quantities','Research p2','data/count_specific_retention.csv','482/1799,181/198,181/482 have different denominators.'),
 ('Verified Feduccia case and Aranda history','Research p2; Methods p3','data/verified_case_details.json; data/case_support.csv; data/tb_case_chronology.csv','Actual reviews/game/pitch; illustrative post-result case.'),
 ('Balance and ESS','Methods p2,p4','data/cohort_and_balance.csv; data/effective_sample_sizes.csv; ADDITIONAL_SUPPORTING_MATERIAL/data/balance_by_family.csv','Fixed pooled-SD balance; ESS is weight concentration, not independent games.'),
 ('Frequency-success components and CIs','Methods p3; Figure05','data/frequency_accuracy_decomposition.csv','Compatible symmetric identity; joint covariance.'),
 ('Alternative estimators','Methods p3','ADDITIONAL_SUPPORTING_MATERIAL/data/alternative_estimators.csv','Full standardization and AIPW target the full empirical covariates; no causal identification.'),
 ('Survival supplement methods/cohort','Methods p4','ADDITIONAL_SUPPORTING_MATERIAL/data/survival_spells.csv; ADDITIONAL_SUPPORTING_MATERIAL/data/survival_summary.csv','11946 spells;1922 already-explored games; different selected cohort.'),
 ('Direct spatial findings, model checks and catcher precision','Methods p5','ADDITIONAL_SUPPORTING_MATERIAL/spatial_extension/results_and_interpretation.txt; ADDITIONAL_SUPPORTING_MATERIAL/spatial_extension/results/','New pooled within-region target; all fixed specifications and unfavorable checks retained.'),
 ('Literature/originality claims','Research p3','Research report references[1]-[6]; ADDITIONAL_SUPPORTING_MATERIAL/spatial_extension/literature_comparison.txt','Focused comparison, not proof of first publication.'),
 ]
 pd.DataFrame(claims,columns=['claim','location','evidence','interpretation_limit']).to_csv(BASE/'data/claim_sources.csv',index=False)
 versions=[]
 for pkg in ['numpy','pandas','scipy','scikit-learn','statsmodels','patsy','matplotlib','reportlab','PyMuPDF','Pillow']:versions.append(pkg+'=='+importlib.metadata.version(pkg))
 (OUT/'requirements.txt').write_text('\n'.join(versions)+'\n')
 # Reconcile all new figures/tables with the original provenance index.
 prior=pd.read_csv(BASE/'file_index.csv').set_index('file').to_dict('index');index=[]
 for p in sorted(BASE.rglob('*')):
  if not p.is_file() or any(s in p.parts for s in ['__pycache__','mplconfig']) or p.name=='file_index.csv':continue
  rel=str(p.relative_to(BASE));old=prior.get(rel,{})
  source=old.get('source','Generated in this handoff; see scripts and claim_sources.csv')
  if rel.startswith('ADDITIONAL_SUPPORTING_MATERIAL/spatial_extension/'):
   possible='abs_spatial_challenge_extension/'+str(p.relative_to(dest)) if p.is_relative_to(dest) else ''
   source=possible if possible and (ROOT/possible).exists() else 'Generated by complete_package.py from the frozen extension evidence'
   earlier={'earlier_request_models.csv':'results/abs_inventory_discovery_2026_12_01/challenge_models.csv','earlier_request_analysis.py':'analysis/abs_inventory_discovery_2026_12_01/analyze.py','earlier_subset_followup.py':'analysis/abs_inventory_discovery_2026_12_01/followup.py'}
   if p.name in earlier:source=earlier[p.name]
  why=old.get('purpose','')
  if not why:why=('Core scientific figure; see README reading order.' if rel.startswith('figures/') else 'Reproducible research evidence, code or verification; see folder README and claim sources.')
  index.append(dict(file=rel,source=source,purpose=why,sha256=sha(p),bytes=p.stat().st_size))
 pd.DataFrame(index).to_csv(BASE/'file_index.csv',index=False)
 print('Completed directory guides, source/claim index and supporting copies:',len(index),'indexed files.')

if __name__=='__main__':main()
