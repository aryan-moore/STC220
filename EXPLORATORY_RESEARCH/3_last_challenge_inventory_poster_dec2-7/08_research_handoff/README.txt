STC 220 ABS RESEARCH HANDOFF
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
