"""Copy a focused evidence package. Originals and reserved outcomes are untouched."""
from pathlib import Path
import json,shutil,hashlib
import pandas as pd

OUT=Path(__file__).resolve().parents[2];ROOT=OUT.parent;BASE=OUT/'FIGURES_AND_DATA';DATA=BASE/'data';EXTRA=BASE/'ADDITIONAL_SUPPORTING_MATERIAL'
INDEX=[]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def copy(src,dst,reason):
 src=ROOT/src;dst=BASE/dst;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 INDEX.append(dict(file=str(dst.relative_to(BASE)),source=str(src.relative_to(ROOT)),purpose=reason,sha256=sha(dst),bytes=dst.stat().st_size))
def main():
 for role in ['Batter','Defense']:
  copy(f'abs_poster_final/logs/audited_rows_{role}.pkl.gz',f'data/eligible_opportunities_{role}.pkl.gz','Complete audited exploration-only opportunity rows; original fields retained for exact reproducibility.')
  copy(f'abs_inventory_paper/logs/weights_overlap_geometry_{role}.pkl.gz',f'data/primary_weights_and_influences_{role}.pkl.gz','Original propensity weights plus four fitted-estimator influence columns; reproduces primary rates and CIs.')
  copy(f'abs_inventory_paper/logs/model_overlap_geometry_{role}.json',f'data/model_inputs/availability_model_{role}.json','Original fixed C=1 coefficients, feature ordering and fit/balance diagnostics.')
  copy(f'abs_poster_final/logs/bridge_influence_full_fit_matched_target_{role}.pkl.gz',f'data/restricted_target_influences_{role}.pkl.gz','Paired full-fit restricted-target uncertainty; no coefficient refit.')
  q=pd.read_pickle(DATA/f'eligible_opportunities_{role}.pkl.gz')
  split=pd.read_csv(ROOT/'results/exploratory_directions/game_split.csv');allowed=set(split.loc[split.split.eq('exploration'),'game_pk']);reserved=set(split.loc[split.split.eq('reserved_confirmation'),'game_pk'])
  assert len(reserved)==483 and set(q.game_pk)<=allowed and not set(q.game_pk)&reserved
  cols=['game_pk','at_bat_number','pitch_number','game_date','role','team','actor','batter','pitcher','catcher','inning','balls','strikes','stand','own_inventory','other_inventory','human_call','plate_x','plate_z','sz_bot','sz_top','z_norm','distance','margin','attempt','won_request','lost_request','full_propensity','full_overlap_weight','retained','reason','pitch_type','release_speed','score','outs_when_up','bases']
  q[cols].to_csv(DATA/f'opportunities_compact_{role}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
  INDEX.append(dict(file=f'data/opportunities_compact_{role}.csv.gz',source=f'abs_poster_final/logs/audited_rows_{role}.pkl.gz',purpose='Compact interoperable CSV of keys, denominators, outcomes, geometry, weights and reference-mask membership.',sha256=sha(DATA/f'opportunities_compact_{role}.csv.gz'),bytes=(DATA/f'opportunities_compact_{role}.csv.gz').stat().st_size))
 primary=[
 ('abs_inventory_paper/tables/unified_outcomes.csv','all_original_rate_estimates.csv','Complete original raw and weighted outcome estimates and uncertainty; includes alternative targets.'),
 ('abs_inventory_paper/tables/primary_six_contrasts.csv','primary_six_contrasts.csv','Six primary role/outcome contrasts, pointwise CIs and existing six-comparison corrections.'),
 ('abs_inventory_paper/tables/accounting_decomposition.csv','frequency_accuracy_decomposition.csv','Compatible frequency-success accounting and joint uncertainty.'),
 ('FINAL PRESENTATION/abs_instructor_revision/results/plotted_coverage_and_estimates.csv','defensive_coverage_and_estimates.csv','Full plus all nine original restrictions and three single-field relaxations; counts and fixed-fit correction contrasts.'),
 ('FINAL PRESENTATION/abs_instructor_revision/results/count_denominators.csv','count_specific_retention.csv','All twelve defensive ball-strike counts with raw opportunity/request/official-success denominators.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/cases.json','verified_case_details.json','Verified Feduccia and retained Heineman example, coordinates and official outcomes.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/case_support.csv','case_support.csv','Raw comparison-group opportunities and distinct games at both availability levels.'),
 ('FINAL PRESENTATION/abs_instructor_revision/results/tb_case_chronology.csv','tb_case_chronology.csv','Actual Aranda failure then Feduccia success, same TB allowance, 2 to 1 to 1.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/case_plot_pitches.csv','case_comparison_pitches.csv','All context pitches, including observations outside the displayed case-plot limits.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/effective_sample_sizes.csv','effective_sample_sizes.csv','Full/strict opportunity, request and success-weight ESS by role and availability.'),
 ('FINAL PRESENTATION/abs_instructor_revision/results/recomputed_cohort_and_balance.csv','cohort_and_balance.csv','Independently rechecked cohort counts and maximum standardized feature gaps.'),
 ('abs_poster_final/tables/bridge_results.csv','target_bridge_estimates.csv','Full, fixed-fit restriction, refitting and cell-weighted bridge estimates and CIs.'),
 ('abs_methods_extension/results/selection_bridge_changes.csv','paired_target_changes.csv','Paired target/refit differences with their joint uncertainty.'),
 ]
 for src,name,why in primary:copy(src,'data/'+name,why)
 # Relevant original numerical details remain accessible, without dominating
 # the two concise reports or the first-level figure selection.
 extras=[
 ('abs_methods_extension/results/weighting_estimates.csv','data/alternative_estimators.csv','Full standardization, overlap, strict cells and doubly robust sensitivity.'),
 ('abs_methods_extension/results/target_diagnostics.csv','data/alternative_target_diagnostics.csv','Alternative targets, sample retention and effective sample sizes.'),
 ('abs_methods_extension/results/retained_excluded_rates.csv','data/retained_vs_excluded_rates.csv','Observed event-rate differences for retained/excluded populations.'),
 ('abs_methods_extension/results/exclusion_profiles.csv','data/exclusion_profiles.csv','Which covariate levels lose opportunities, requests and corrections.'),
 ('abs_methods_extension/results/exclusion_reasons.csv','data/exclusion_reasons.csv','No-opposite-level and insufficient-support reasons.'),
 ('abs_methods_extension/results/survival_curves.csv','data/survival_curves.csv','Exploratory opportunity-time survival supplement; different question from primary poster research.'),
 ('abs_methods_extension/results/survival_summary.csv','data/survival_summary.csv','Survival cohort sizes and competing-event summaries.'),
 ('abs_methods_extension/results/survival_hazard_model.csv','data/survival_hazard_model.csv','Existing discrete-hazard modeling supplement; no causal interpretation.'),
 ('abs_methods_extension/results/survival_calibration.csv','data/survival_calibration.csv','Existing hazard diagnostic.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/balance_by_family.csv','data/balance_by_family.csv','Measured balance by covariate family.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/weight_diagnostics.csv','data/weight_diagnostics.csv','Propensity and weight-concentration diagnostics.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/model_fit_diagnostics.csv','data/availability_model_fit.csv','In-sample availability prediction, not challenge-outcome validation.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/calibration_descriptive.csv','data/availability_calibration.csv','Same-cohort availability calibration; not fresh validation.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/all_case_candidates.csv','data/all_case_candidates.csv','Complete prechosen-cell candidate list; avoids implying random case selection.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/case_game_pitches.csv','data/case_game_pitches.csv','Selected exploration-game raw pitch evidence for the two cases.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/case_game_reviews.csv','data/case_game_reviews.csv','Official review evidence and identities for the two cases.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/case_games.csv','data/case_games.csv','Game metadata for verified case context.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/original_nine_rule_protocol.md','research_notes/original_nine_rule_protocol.md','Exact originally documented support alternatives and their exploratory status.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/underlying_literature_review.md','research_notes/previous_literature_audit.md','Detailed prior-source comparison; the new research report gives the concise synthesis.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/methods_evaluation.txt','research_notes/previous_methods_evaluation.txt','Longer methodological qualifications and diagnostic explanations.'),
 ('FINAL PRESENTATION/abs_instructor_revision/sources/case_study_analysis.txt','research_notes/full_case_study.txt','Detailed case-selection and geometry caveats.'),
 ('FINAL PRESENTATION/abs_instructor_revision/results/verification.json','research_notes/previous_verification.json','Prior numerical/source/layout verification, retained as provenance only.'),
 ]
 for src,name,why in extras:copy(src,'ADDITIONAL_SUPPORTING_MATERIAL/'+name,why)
 for stem,why in [('06_sensitivity','All original support specifications; same data and fitted weighting function.'),('07_weighting_diagnostics','Availability prediction and balance; not a validation of causal comparability.')]:
  for ext in ['pdf','svg','png']:
   src=f'FINAL PRESENTATION/abs_maloof_revision/figures/{stem}.{ext}'
   if (ROOT/src).exists():copy(src,f'ADDITIONAL_SUPPORTING_MATERIAL/figures/{stem}.{ext}',why)
 for stem in ['01_estimator_comparison','02_balance','04_survival','06_hazard_calibration']:
  for ext in ['pdf','png']:
   src=f'abs_methods_extension/figures/{stem}.{ext}'
   if (ROOT/src).exists():copy(src,f'ADDITIONAL_SUPPORTING_MATERIAL/figures/{stem}.{ext}','Existing supplementary analysis; see accompanying CSV and scope notes.')
 # Keep a useful actual-pitch exhibit and the larger team-history graphic.
 for srcstem,dststem in [('FINAL PRESENTATION/abs_maloof_revision/figures/03_individual_case','figures/04a_actual_pitch_and_support'),('FINAL PRESENTATION/abs_instructor_revision/figures/06_team_challenge_history','figures/04b_team_challenge_history')]:
  for ext in ['pdf','svg','png']:copy(srcstem+'.'+ext,dststem+'.'+ext,'Verified individual example, geometry, comparison support and shared-team review history.')
 # Scientific source code underlying the published uncertainty convention.
 for src in ['abs_inventory_paper/scripts/methods.py','abs_inventory_paper/scripts/unified.py','analysis/abs_inventory_discovery_2026_12_01/methods.py','finalist_validation/scripts/models.py']:
  copy(src,'ADDITIONAL_SUPPORTING_MATERIAL/research_notes/original_code/'+src,'Original coefficient/weight/uncertainty implementation, preserved verbatim for audit.')
 pd.DataFrame(INDEX).to_csv(BASE/'file_index.csv',index=False)
 defs={
 'game_pk':'MLB game identifier; all included game outcomes belong to the original exploration split.',
 'at_bat_number':'Within-game plate-appearance identifier. Together with game_pk and pitch_number, uniquely identifies a pitch.',
 'pitch_number':'Within-plate-appearance pitch identifier; not an independent observation number.',
 'role':'Batter = original called strike; Defense = original called ball, with that side able to request a review.',
 'own_inventory':'Eligible team challenges remaining BEFORE the current pitch/review; one or two.',
 'other_inventory':'Opposing team pre-pitch challenge allowance.',
 'attempt':'Observed request by the eligible side; 0/1. Defense includes catcher or pitcher initiation.',
 'won_request':'Observed official overturn; 0/1 and <= attempt. Not an imputed error label on unreviewed pitches.',
 'lost_request':'Observed unsuccessful request; attempt = won_request + lost_request.',
 'plate_x':'Physical horizontal pitch-center location in feet, as recorded by Statcast.',
 'plate_z':'Pitch-center height in feet.',
 'sz_bot':'Batter-specific reported lower zone height in feet.',
 'sz_top':'Batter-specific reported upper zone height in feet.',
 'z_norm':'(plate_z - sz_bot)/(sz_top - sz_bot). Geometry is calculated in physical units before this plotting normalization.',
 'distance':'Signed distance in inches to the rectangle expanded by a radius-1.45-inch ball, with rounded corners. Positive outside, negative inside.',
 'margin':'Oriented distance: distance for batting, minus distance for defense. Positive favors overturn in the reconstruction; not an official determination on unreviewed pitches.',
 'full_propensity':'Saved model probability of one challenge remaining, conditional on the original measured predictors.',
 'full_overlap_weight':'1-propensity with one remaining; propensity with two remaining.',
 'retained':'Membership of the reference five-field, five-opportunity/three-game support restriction.',
 'reason':'Reference support decision, including missing opposite-level support or insufficient counts/games.',
 'actor':'Batter identity for batting; receiving-catcher identity for defense. It is not always the defensive request initiator.',
 'score':'Original clipped score covariate. For reference support the three score bands are below -2, within +/-2, above +2.',
 'bases':'Three-bit base-occupancy state; outs_when_up supplies the separate outs count.',
 'influence_0':'Original estimator influence for request probability with one remaining.',
 'influence_1':'Original estimator influence for correction probability with one remaining.',
 'influence_2':'Original estimator influence for request probability with two remaining.',
 'influence_3':'Original estimator influence for correction probability with two remaining.',
 }
 pd.DataFrame([dict(field=k,definition=v) for k,v in defs.items()]).to_csv(DATA/'data_dictionary.csv',index=False)
 (DATA/'DATA_README.txt').write_text('Only previously explored outcomes are included. The 483 reserved games are not copied.\n\nThe complete audited .pkl.gz files preserve every original column. Compact .csv.gz files provide an interoperable subset of the main analysis variables. All weighted rates use the original saved overlap weights. The influence files allow independent reconstruction of the stated working confidence intervals; source fitting and covariance code is preserved in the supporting notes.\n\nEstimated geometry on an unreviewed pitch is not an official ABS ruling. Eligibility is the existing ordinary/tracked/regulation proxy and does not certify every outage or legal exception. All analyses remain exploratory.\n')
 print('Prepared evidence package:',len(INDEX),'copied/generated evidence files.')

if __name__=='__main__':main()
