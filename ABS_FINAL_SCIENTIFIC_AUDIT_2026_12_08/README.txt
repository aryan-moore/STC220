ABS FINAL SCIENTIFIC AUDIT - December 8, 2026

START: audit_report.html for the complete readable audit; 01_scientific_assessment.txt
for the concise decision; final_scientific_audit.pdf for the paginated report.

Requested deliverables:
1. Honest assessment: 01_scientific_assessment.txt.
2. Simple methodology: protocol.txt; 02_methods_results_and_course_correction.txt.
3. Reproducible results: scripts/; results/five_model_comparison.csv,
   model_estimates.csv, cv_metrics.csv, cv_calibration.csv, cv_region_inventory.csv,
   overlap_cv_*.csv and verification.json.
4. Sensitivities: results/sensitivity_consolidated.csv; historical_sensitivity_ledger.csv
   preserves the earlier 653-row provenance ledger; value_scenarios.csv is separate.
5. Literature/originality: results/literature_comparison.csv and report section 6.
6. Findings/claim strength: evidence_table.html and results/final_evidence_table.csv.
7. Six scientific figure families in figures/, each vector PDF/SVG and 300 dpi PNG.
8. Poster narrative: recommended_poster_narrative.txt. No existing poster changed.
9. Remove claims: claims_to_remove.txt.
10. Baseball operations: baseball_operations_takeaway.txt.

All data are existing permitted caches. No raw database or reserved outcomes are read.
Python environment: analysis/.venv/bin/python. From the STC220 repository root:

PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/baseline.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/support_value.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/overlap_cv.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/figures.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/reports.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/build_pdf.py
PYTHONDONTWRITEBYTECODE=1 analysis/.venv/bin/python ABS_FINAL_SCIENTIFIC_AUDIT_2026_12_08/scripts/verify.py

Do not rerun/freeze the protocol. Its original hash and timestamp are in sources/.
All new outputs stay in this folder. Source caches are not redistributed or standalone.
No uncertainty calculation addresses the whole historical project-selection process.
Grouped validation is internal, not independent confirmation. Sources/ contains the
prior-file inventory, freeze record and explicit extra original-model validation plan.
