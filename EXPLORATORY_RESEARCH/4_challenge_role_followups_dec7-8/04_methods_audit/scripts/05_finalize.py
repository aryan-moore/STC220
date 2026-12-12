"""Indexes, preservation checks, original-review linkage and final artifact QA.

This is a verification step, not an additional scientific specification.
"""
from common import *
import shutil,subprocess,platform
from importlib.metadata import version
import pymupdf
from PIL import Image,ImageDraw

EV=ROOT/'ABS_EXPECTED_VALUE_EXTENSION_2026_12_08'
NEW={OUT.name,EV.name}

def main():
    ledger=pd.read_csv(R/'sensitivity_consolidated.csv')
    cols=['family','source','source_csv_row','rule','label','method','target','opportunities','requests','corrections','opportunity_pct','request_pct','correction_pct','estimate','se','ci_low','ci_high']
    ledger.loc[ledger.family.eq('core_restrictions'),cols].to_csv(R/'primary_sensitivity_summary.csv',index=False)
    claimrows=[]
    def group(key,topic,script,files,status):
        for f in files:
            claimrows.append(dict(source_key=key,claims=topic,script=script,table=f,status=status))
    group('A1','Raw and overlap means/contrasts; frequency-success accounting; dependence and ESS','scripts/01_reproduce.py',['results/primary_results.csv','results/raw_counts.csv','results/effective_sample_sizes.csv','results/dependence_sensitivity.csv'],'Reproduced from original saved fits/influences')
    group('A2','Data lineage; restored calls; pre-pitch inventory; exclusions','scripts/02_audit_existing.py; scripts/05_finalize.py',['results/sample_construction.csv','results/original_call_restoration.csv','results/inventory_replay_by_game.csv','results/missingness_primary.csv','results/original_review_linkage_check.json'],'Independent permitted-cache checks; original SQL extraction not fully repeated')
    group('A3','Full availability feature order/scaling/coefficients; fit and balance','scripts/02_audit_existing.py',['results/full_model_specification.csv','results/availability_model_diagnostics.csv','results/balance_all_features.csv','results/data_model_audit.json'],'Recovered fit and newly calculated diagnostics')
    group('A4','88.5/25.7/11.0 retention and 0-0 event composition','scripts/02_audit_existing.py',['results/weighted_and_raw_retention.csv','results/retention_by_context.csv','results/comparison_cells.csv'],'Rebuilt support mask independently; verified counts')
    group('A5','All saved sensitivities and narrow radius-mask diagnostic','scripts/02_audit_existing.py',['results/sensitivity_consolidated.csv','results/radius_support_diagnostic.csv'],'Consolidated prior studies; narrow radius diagnostic newly calculated')
    group('A6','Paired fixed-fit target change versus refitting','scripts/01_reproduce.py; original abs_methods_extension/scripts/selection.py',['results/paired_target_changes.csv','sources/paired_selection_refit.csv','sources/bridge_variants.csv'],'Paired target bridge reproduced; refit tables reused')
    group('A7','Spatial request models, adjusted regions, interactions, CV and support','original abs_spatial_challenge_extension/scripts/',['sources/spatial_adjusted_rates_Batter.csv','sources/spatial_adjusted_rates_Defense.csv','sources/spatial_focal_contrasts_Batter.csv','sources/spatial_focal_contrasts_Defense.csv','sources/spatial_cv_aggregate.csv','sources/spatial_display_coverage.csv'],'Audited/reused; not fresh validation')
    group('A8','Actual Feduccia pitch, geometry and worked weight','scripts/02_audit_existing.py; companion EV scripts/06_diagnostics.py',['results/worked_pitch_weight.json','sources/spatial_catcher_case_totals.csv','sources/spatial_catcher_case_rates.csv'],'Fixed actual case; not an individual effect')
    pd.DataFrame(claimrows).to_csv(R/'claim_source_index.csv',index=False)
    er=[]
    for key,topic,script,files in [
        ('E1','Permitted cohort and single new-evaluation exclusion','01_prepare.py;06_diagnostics.py',['data_gate.json','cohort.csv','policy_sample_exclusions.csv']),
        ('E2','Official-success labels, calibration, folds and support','02_probability.py;08_calibration_sensitivity.py',['overturn_model_metrics.csv','overturn_calibration.csv','calibrated_overturn_metrics.csv','monotone_calibration_parameters.json','overturn_support.csv']),
        ('E3','Rejected WP local stakes and all run transitions','06_diagnostics.py',['all_288_run_transitions.csv','win_value_fitness.csv','state_transition_fixtures.json']),
        ('E4','Future inventory values, donor process, integration/compression','03_future.py;08_calibration_sensitivity.py;12_numerical_verification.py',['calibrated_future_values.csv','future_process_diagnostics.csv','future_mark_compression_check.csv','final_numerical_verification.json']),
        ('E5','Sequential policies and joint uncertainty','04_decisions.py;05_joint_uncertainty.py;08_calibration_sensitivity.py;09_calibrated_joint_uncertainty.py',['calibrated_policy_comparison.csv','calibrated_joint_intervals.csv','policy_comparison.csv']),
        ('E6','Four observed-request/local-EV categories and magnitudes','08_calibration_sensitivity.py',['calibrated_decision_summary.csv','calibrated_primary_decisions.csv.gz']),
        ('E7','Fixed actual catcher cases and official identities','06_diagnostics.py;08_calibration_sensitivity.py',['calibrated_case_comparison.csv','case_names.csv','worked_cases_with_states.json','case_query_ledger.json']),
        ('E8','Calibration revision and paired change','08_calibration_sensitivity.py;09_calibrated_joint_uncertainty.py',['calibration_revision.json','paired_calibration_change.csv']),
        ('E9','Exploratory protocol and uncertainty scope','01_prepare.py;05_joint_uncertainty.py;09_calibrated_joint_uncertainty.py',['protocol.json','joint_uncertainty_scope.json'])]:
        for f in files:er.append(dict(source_key=key,claims=topic,script='scripts/'+script,table='results/'+f,status='Exploratory; conditional on stated models and data'))
    pd.DataFrame(er).to_csv(EV/'results'/'claim_source_index.csv',index=False)

    # The whitelisted original review export is independent of the pitch cache.
    reviews=pd.read_csv(ROOT/'results/four_new_candidates_2026_11_29/authorized_challenges.csv')
    auth(reviews,False)
    assert not reviews.duplicated(KEY).any()
    raw=pd.read_pickle(ROOT/'results/abs_inventory_discovery_2026_12_01/authorized_pitches.pkl.gz')
    auth(raw,False)
    merged=reviews.merge(raw[KEY+['human_call','is_overturned']],on=KEY,how='left',validate='one_to_one',suffixes=('_review','_cache'),indicator=True)
    found=merged._merge.eq('both')
    callbad=int((merged.loc[found,'original_call']!=merged.loc[found,'human_call']).sum())
    labelbad=int((merged.loc[found,'is_overturned_review']!=merged.loc[found,'is_overturned_cache']).sum())
    check=dict(exported_reviews=len(reviews),linked_pitch_keys=int(found.sum()),missing_pitch_keys=int((~found).sum()),original_call_mismatches=callbad,official_success_mismatches=labelbad,protected_games_excluded=483,scope='Original permitted review CSV to permitted source cache; not a complete re-extraction from the database.')
    dump('original_review_linkage_check',check)
    assert callbad==0 and labelbad==0,check

    # Package only already-existing spatial exhibits; originals are untouched.
    spatial=F/'reused_spatial';spatial.mkdir(exist_ok=True)
    for p in (ROOT/'abs_spatial_challenge_extension/figures').glob('*'):
        if p.suffix in ['.pdf','.png','.svg']:shutil.copy2(p,spatial/p.name)
    packages=['numpy','pandas','scipy','scikit-learn','statsmodels','patsy','matplotlib','reportlab','PyMuPDF','Pillow']
    req='# Executed dependency snapshot, not a full platform-independent lock.\n# Python '+platform.python_version()+'; '+platform.platform()+'\n'+'\n'.join(p+'=='+version(p) for p in packages)+'\n'
    for folder in [OUT,EV]:(folder/'requirements_snapshot.txt').write_text(req)

    # Verify pre-existing file metadata from both before-snapshots.
    changed=[];checked=0
    before=json.loads((EV/'results/preservation_before.json').read_text())
    initial=json.loads((R/'preservation_before.json').read_text())
    initial.update(before)
    for rel,old in initial.items():
        if Path(rel).parts[0] in NEW:continue
        p=ROOT/rel;checked+=1
        now=[p.stat().st_size,p.stat().st_mtime_ns] if p.exists() else None
        if now!=old:changed.append(dict(path=rel,before=old,after=now))
    hashed=json.loads((R/'protected_document_hashes.json').read_text())
    hashed.update(json.loads((EV/'results/poster_hashes_before.json').read_text()))
    hashbad=[rel for rel,digest in hashed.items() if not (ROOT/rel).exists() or sha(ROOT/rel)!=digest]
    expectedpages={'01_Comprehensive_Methods_Audit.pdf':12,'02_Presentation_Reference_and_Defense.pdf':6,'01_Research_Summary.pdf':2,'02_Detailed_Statistical_Methods.pdf':8}
    pdfqa=[]
    for folder in [OUT,EV]:
        for pdf in sorted(folder.glob('*.pdf')):
            d=pymupdf.open(pdf);bad=[]
            for i,page in enumerate(d):
                for x0,y0,x1,y1,txt,*rest in page.get_text('blocks'):
                    if x0<0 or y0<0 or x1>page.rect.width+.2 or y1>page.rect.height+.2:bad.append(i+1)
            fonts=subprocess.run(['/opt/homebrew/bin/pdffonts',str(pdf)],capture_output=True,text=True,check=True).stdout
            (folder/'build'/(pdf.stem+'_fonts.txt')).write_text(fonts)
            dest=folder/'build'/'poppler'/pdf.stem;dest.mkdir(parents=True,exist_ok=True)
            subprocess.run(['/opt/homebrew/bin/pdftoppm','-r','80','-png',str(pdf),str(dest/'page')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            pages=sorted(dest.glob('page-*.png'))
            for start in range(0,len(pages),4):
                sheet=Image.new('RGB',(1020,1390),'#dedede');draw=ImageDraw.Draw(sheet)
                for j,f in enumerate(pages[start:start+4]):
                    im=Image.open(f).convert('RGB');im.thumbnail((495,660));x=10+j%2*510;y=25+j//2*695;sheet.paste(im,(x,y));draw.text((x,y-15),pdf.stem+' | '+f.stem,fill='black')
                sheet.save(dest/f'contact_{start//4+1}.jpg',quality=90)
            pdfqa.append(dict(path=str(pdf.relative_to(ROOT)),pages=len(d),expected_pages=expectedpages[pdf.name],out_of_page_text_pages=sorted(set(bad)),fonts_report=str((folder/'build'/(pdf.stem+'_fonts.txt')).relative_to(ROOT)),rendered_by='Poppler 80 dpi'))
            assert len(d)==expectedpages[pdf.name] and not bad
    numerical=json.loads((EV/'results/final_numerical_verification.json').read_text())
    verification=dict(passed=not changed and not hashbad,preexisting_files_checked=checked,changed_preexisting_files=changed,protected_document_hashes_checked=len(hashed),protected_document_hash_mismatches=hashbad,original_review_linkage=check,reserved_games=483,reserved_outcomes_used=False,primary_reproduction=json.loads((R/'reproduction.json').read_text()),ev_numerical=numerical,pdfs=pdfqa,scope='Preservation uses metadata for all original files and SHA256 for protected documents; input caches and split gates are checked separately. No claim that filesystem metadata proves causal identification or completeness of source records.')
    dump('final_verification',verification)
    (EV/'results/final_verification.json').write_text(json.dumps(verification,indent=2)+'\n')
    assert not changed and not hashbad,json.dumps(dict(changed=changed,hashbad=hashbad))
    print(json.dumps(dict(passed=True,preexisting_files_checked=checked,protected_document_hashes_checked=len(hashed),review_linkage=check,pdf_pages=[r['pages'] for r in pdfqa]),indent=2))
if __name__=='__main__':main()
