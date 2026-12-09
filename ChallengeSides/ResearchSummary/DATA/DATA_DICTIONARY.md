# Numerical data dictionary and provenance

These are consolidated **saved estimates**, not pitch-level analysis data. Original sources remain outside this folder. Source paths in the CSVs are relative to /Users/aryanmoore/Documents/Classes/STC220/. Readers need only this package to understand results; exact statistical reproduction also needs those source files and the existing Python environment.

## Samples and scales

| sample_id | Definition | Opportunities / requests / games |
|---|---|---|
| development_historical | Corrected historical cohort, before additional identified-position/key cleanup | 188,289 / 5,707 / 1,339 |
| development_matched | Same games, remove 240 identified position-player calls and 3 exact known anomaly keys | 188,046 / 5,707 / 1,339 |
| holdout_frozen | Reserved 483 IDs, frozen identity/key policy | 67,743 / 2,099 / 483 |

Historical robustness rows carry development_historical as their **parent** sample ID. If fit_opportunities differs, that row fits a changed subset, such as the 188,049-row position-player sensitivity. Read fit_opportunities and eligibility/analysis labels together. The matched development is a subset of historical development. Never sum these sample totals. Repeated sample totals on each group row are metadata, not additive quantities.

Batting and Fielding are display labels for source roles Batter and Defense. Inventory 1 means one remaining; 2 means two. All contrasts are one versus two. Request counts include successful and unsuccessful requests.

- Probability: 0–1 units; multiply by 100 to obtain percent.
- Percent: already multiplied by 100. A probability of 0.047867 becomes 4.7867 percent.
- Percentage points: 100×(p_one−p_two). A −0.01017 probability change is −1.017 percentage points.
- Risk ratio: p_one/p_two; no change is 1.
- Relative reduction, percent: 100×(1−RR). Its interval reverses the source RR endpoints: [100(1−RR_high), 100(1−RR_low)]. A negative reduction represents an increase.
- Inventory odds ratio: [p_one/(1−p_one)]/[p_two/(1−p_two)].
- Conditional odds-ratio ratio: fielding inventory OR divided by batting inventory OR, exp(γ) in the fitted interaction model.
- Marginal ratios use standardized probabilities; they are not the conditional coefficient.
- Log-odds interaction: a coefficient before exponentiation; no change is 0.

Confidence and credible intervals are explicitly distinguished. A blank numeric field means not reported, not applicable, or not computed; it **never means zero**. In particular, deletion rows have no intervals, Bayesian rows have no frequentist p-values, probability levels have no probability-zero tests, and the joint distance extension has a p-value without a single scalar effect estimate.

## The four main tables

### summary_statistics.csv — 12 observed group rows

There are four rows per sample. opportunities and requests are the cell denominator/numerator. request_probability=requests/opportunities; request_rate_percent is 100 times that value. sample_games and sample_teams refer to the entire named sample, not the number represented in a particular inventory cell. sample_total_opportunities and sample_total_requests are repeated sample metadata. eligibility_policy, independent_audit_status, source_file, and source_selector identify construction and provenance. No raw holdout uncertainty test is added.

### primary_results.csv — 31 typed result rows

result_id uniquely identifies a result. sample_id and analysis distinguish raw, full-role adjusted, historical conditional, and frozen comparison estimates. role and challenges_remaining identify a probability cell when applicable.

metric states the contrast; estimate, ci_low, and ci_high are on the **unit** and **effect_scale** recorded in that same row. For example, probability levels here use percent, while relative contrasts use ratios. Never combine unlike rows into a single common-scale column chart.

confidence_level is 0.95 when an interval is available. interval_type distinguishes working confidence intervals from other intervals. p_value_definition identifies the tested null. Historical p-values are working, pointwise values, not corrections for the entire historical search. The holdout primary's two-sided p is the frozen test. A coefficient odds-ratio row must not be interpreted as a probability risk ratio.

fit_opportunities, fit_requests, and fit_games describe the estimation sample. target_population describes the distribution used for prediction averaging. Optional target_opportunities and target_requests identify a restricted target when provided; a blank is not a claim of an empty target. eligibility_policy names the parent policy. inference_method describes clustering/reference distribution. independent_audit_status separates independently reproduced headlines from analyst checks.

source_file and source_selector locate the original row and columns. conversion records any arithmetic unit conversion. Source probability rows contain direct clustered intervals. Ratios are copied from saved log-scale calculations; this assembly does not fit or recompute statistical intervals.

### holdout_results.csv — 10 rows, two record types

Two frozen_model_result rows give the matched development and reserved primary model estimates. Their opportunities, requests, and games are sample totals; estimate is a conditional odds-ratio ratio, and the interval uses game sandwich/t(G−1).

Eight observed_role_inventory_counts rows give the four cells in each sample. Their opportunities and requests are group counts, estimate is raw probability, and confidence/p fields are blank. These rows are descriptive, not additional frozen endpoints. The held-out development-adjusted 21% and 40% reductions are not claimed here.

### robustness_results.csv — 100 saved comparisons/diagnostics

Uses the primary-results schema. It contains:

| Row family | Interpretation |
|---|---|
| fixed_specification | All ten documented historical specifications, with changed fit n where relevant |
| identified_position_exclusion | Remove 240 additional identified position-player calls, retaining genuine-pitcher low-speed calls |
| ladder_OR / ladder_RR | Seven fixed adjustment stages; conditional cross-role OR ratio and two role-specific RRs |
| standardization_target | Full-role, common-mask-role, shared-grid averaging targets using the fitted full model |
| prior_review_prediction_target | Prior-review averaging target, not a fully feasible-history sample or a new conditional coefficient |
| empirical_fixed_historical_envelope | Saved fixed-target smoother envelope, distinct from original resampled-target H1 |
| smoothing | All 20 post-audit target/variance-procedure comparisons; original H1 decision unchanged |
| historical_H1_original | Original empirical H1 estimate/interval/p, explicitly preserved |
| bayesian_hierarchy / bayesian_completion | Same-outcome approximate posterior summaries; credible intervals, no p-values |
| delete | All 30 teams, 3 games, 2 catchers; point diagnostics without intervals |
| holdout_auditor | Post hoc uncertainty sensitivity and separate-design implementation check; neither replaces frozen primary |
| extension | Two inconclusive contextual tests; separate two-test Holm values are 1 |

For deletion rows, fit_opportunities counts nonzero-weight observations. Remaining game counts are blank where not saved; deleting one game necessarily leaves 1,338. The unchanged design was retained while deleted rows received zero weight.

Pointwise p-values for exploratory sensitivities are not a new family of validated discoveries. The holdout auditor's separate design reported nuisance nonconvergence. Independent audit coverage is incomplete for several historical supporting rows; read independent_audit_status. The table does not contain 100 independent studies.

## Small supporting files

- figure_manifest.csv: each summary image's filename, original location, and SHA-256. PNG and SVG were copied unchanged; no new chart was rendered.
- figure_values.csv: original numeric plot ledger, mapped to the new figure names. estimate/low/high remain in original source units. axis_multiplier converts displayed units: Figure 1 probabilities, Figure 2 RDs (including its between-role annotation), and Figure 6 retention bars use ×100; ratios use ×1. Figure 4 includes all 30 team-deletion points. Plot values are not additional observations.
- explanatory_details.csv: numeric fields from saved inning decomposition, history composition, support retention, prior-review target retention, variance components, historical testing, and diagnostics. Each has category, original zero-based source_row, identifying labels, metric, value, and source_file. Units follow metric: shares/rates use 0–1; n/requests/clusters/B/replicates are counts; innings are inning numbers; log-scale SE/variance fields are on the named log scale; p/coverage fields use 0–1; ratio fields are dimensionless. This is an auxiliary long-form transcription, not another inferential endpoint.
- source_manifest.csv: exact source paths, byte sizes, and SHA-256 hashes for the results, narratives, figures, and executable/protocol records used. External literature URLs are cited directly in the findings report.
- assemble_and_verify.py: copies selected figures and consolidates saved outputs with explicit conversions. It has no model fit or raw database call.
- assembly_verification.json: assembly checks and before/after digest of all original files under ChallengeSides and IndependentAudit, excluding this new ResearchSummary folder.
- verify_summary.py and final_verification.json: final readable-file/link checks, original-source hash checks, plot/table agreement, denominator/scale checks, and preservation after report writing. Verification reads saved results only.
- assembly.log: short successful assembly record.

The archive under ChallengeSides/releases is retained as source history and was not selected as an authoritative figure source. The completed independent HoldoutReview, corrected release, and frozen primary tables take precedence over earlier prose. Old “reserve remains closed” statements are not current.
