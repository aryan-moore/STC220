# Verification and quantitative provenance

All automated numerical, preservation and export checks passed. Visual inspection is recorded separately in `logs/visual_review.json`; no real human-reader timing study is claimed.

## Major claim ledger

| claim                                   |    value | unit                               |    ci_low |   ci_high | source                                                          | selector                                    |
|:----------------------------------------|---------:|:-----------------------------------|----------:|----------:|:----------------------------------------------------------------|:--------------------------------------------|
| Defensive opportunity retention         | 88.53651 | percent                            | nan       | nan       | results/raw_audit.json / results/retained_excluded_profiles.csv | 114908/129786                               |
| Defensive request retention             | 25.68482 | percent                            | nan       | nan       | results/raw_audit.json / results/retained_excluded_profiles.csv | 797/3103                                    |
| Defensive correction retention          | 11.00611 | percent                            | nan       | nan       | results/raw_audit.json / results/retained_excluded_profiles.csv | 198/1799                                    |
| Point magnitude reduction               | 91.87010 | percent                            | nan       | nan       | abs_poster_final/tables/bridge_results.csv                      | 100*(1-|restricted gap|/|full gap|)         |
| Paired population shift                 |  4.97005 | corrections per 1000 opportunities |   3.66203 |   6.27808 | abs_methods_extension/results/selection_bridge_changes.csv      | Defense; overlap_full to fixed_fit_selected |
| Overturn-favoring opportunity retention | 14.97260 | percent                            | nan       | nan       | results/retained_excluded_profiles.csv                          | Defense; geometry_side; 847/(847+4810)      |

The complete machine-readable ledger has 115 entries in `results/numerical_claims.csv`. It includes all 18 adjusted absolute/difference values, before/after/refit/cell yield estimates, relative-rate results, each declared relaxation, all 12 count-specific pitch/correction percentages and frequency/accuracy components. Retention bars are observed proportions, not estimates with hidden missing CIs. The 91.9% is point magnitude only. Additional denominators/cell counts are independently reconstructed in `cells_Defense.csv`, `count_retention.csv` and `raw_audit.json`.

## Checks that matter

- Requeried source pitches/reviews from only 1,339 explicitly whitelisted exploration IDs; unique, nonmissing keys, no unmatched reviews, and game totals match. All 188,289 cohort keys, state values and event labels agree with the saved study.
- Independently rebuilt signed geometry and cells without importing old reconstruction functions. Reference masks agree exactly; 5,657 overturn-favoring defensive opportunities, 1,416 populated cells, 40 retained cells, 847 retained opportunities; all 1,799 observed corrections are in that region.
- Verified all 12 count denominators and both retention/composition denominators. Nine zero-correction counts exactly match nine counts with no retained overturn-favoring opportunities. The known count transition anomaly is disclosed and has no defensive review.
- Independently recalculated original compatible rates, the symmetric decomposition and every nonratio original interval from row-level joint influences. Paired full/restricted estimates and intervals reproduce the existing bridge. No inference is made from adding individual CI endpoints.
- Recovered original propensity coefficients and weight ordering; measured every model feature's balance, bank-specific ESS and all cluster-variance candidates. No newly selected or fitted propensity/outcome model.
- Every declared relaxation and every one of 32 partition subsets is published for both roles; subsets concern retention only. Every bootstrap replicate is retained. Bootstrap coefficients are fixed; full-pipeline or arbitrary-dependence coverage is not claimed.
- Verified 6,554 earlier file size/mtime records and 84 prior poster/figure content hashes unchanged. All 483 protected outcome games remain excluded. Database metadata is unchanged after read-only queries.
- PDF is one vector page, 40×30 inches, with embedded Arial fonts. SVG dimensions and text agree with the layout records. Six main figures and four supporting figures exist as vector PDF/SVG and PNG. The 200-dpi poster preview is 8,000×6,000. No recorded text boxes overlap and all extracted text stays within the page. SVG is the editable source; no native editing-application validation is claimed.

## Limits of verification

These checks verify arithmetic, implementation consistency and preservation. They cannot authenticate every upstream pitch/outage record, prove causal identification, establish publication priority, give selection-adjusted confidence coverage or certify actual reader comprehension. Those limitations remain explicit in the poster and reports.
