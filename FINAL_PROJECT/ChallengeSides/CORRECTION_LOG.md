# Correction log — exact consequences

**Audit-corrected release — December 8, 2026.** Supersedes the pre-audit presentation; original files are preserved in `releases/pre_audit_corrections_2026-12-08.zip`. Technical review material, not submitted course prose.

## Preservation and scope

All100 pre-correction files are in `releases/pre_audit_corrections_2026-12-08.zip`; hashes are in `verification/pre_corrections_manifest.json`. The original frozen methods remain there; the original specification hash remains recorded. `sources/corrections_analysis_plan.md` fixed the correction comparisons before their fits. No protected outcomes, new game outcomes, additional hypothesis screen, or poster work occurred. External files, including IndependentAudit, were left unchanged.

## Numerical changes and retained results

|Item|Pre-audit presentation|Corrected result/status|
|---|---|---|
|Primary conditional OR ratio|0.643458 [0.522724,0.792078]|Unchanged|
|Raw batting|Text-only 4.41%→4.56%|Exact counts/rates and interval prominent in Figures1–2/report; RR 1.033602 [0.943894,1.131835]|
|Within-role21%/40%,~1 pp each|Adjusted label present but visually isolated|Explicitly adjustment-dependent; raw RDs+0.148/−0.550 pp shown alongside adjusted−1.017/−1.112 pp|
|Adjustment explanation|No quantitative main decomposition|Seven fixed stages; batting RR 0.997 geometry/count→0.791+inning→0.788 full; exact−1.081+1.229=+0.148 pp decomposition|
|Historical empirical H1|“Less conclusive” method|Designated primary H1 p=0.144291, Holm=0.865748 explicitly nonsignificant, unchanged|
|Smoother point|0.823480|Unchanged mask/bandwidth/point; original H1 and fixed-target envelope retained|
|Smoother width explanation|Repeated teams widen uncertainty|Withdrawn; product weights add intersection noise. Fixed-target two-way SE 0.078001, CI 0.823 [0.702, 0.966]; new crossed SE 0.131613, CI 0.823 [0.629, 1.078]. Post-audit sensitivities, not new H1 decision|
|Prior-review target|Not reported with uncertainty|RR ratio 0.764 [0.664, 0.879];101,078 calls/3,252 requests. Not an OR ratio or proof of fully feasible histories|
|Low-speed screen|320 calls/2 requests, potential false positives|240 identified position-player calls/0 requests;80 real-pitcher calls/2 requests. Added exclusion OR 0.639626 [0.521416,0.784635]|
|Count anomalies|Three-row exclusion|Unchanged0.643457776 versus primary0.643457742; plausible source error distinguished from certified repair|
|Wild p/Holm|0.00025/0.00175 at MC floor|Same plus-one statistics,0/3,999exceedances; not deterministic bounds. One-sided95%MC tail bound0.000748840, sevenfold0.005241879|
|Bayesian0.622|Approximate but framed with method agreement|Numerically unchanged; same-data related-regression summary, not independent confirmation|
|Contextual extensions|Both inconclusive|Unchanged p=0.588/0.752; Holm=1|

## Figure replacement map

1. Four adjusted probabilities → raw and adjusted probabilities, denominators and intervals.
2. Positive adjusted reductions → signed raw/adjusted RD and RR plus direct between-role contrasts.
3. Method comparison → same marginal scale, raw reference, explicit Bayesian overlap and both empirical intervals/H1 status.
4. Geometry main figure → fixed adjustment ladder. Corrected geometry is SupplementS2.
5. Historical sensitivities → all ten retained plus240-call identified exclusion; low-speed screen clarified.
6. Incorrect team-dependence explanation → game/team/two-way/crossed uncertainty comparison.
S1 remains exploratory with scale distinction; S2 has separate axes, shared-target population and historical-band label. PNG300 dpi/SVG retained.

## Execution corrections and reproducibility

The first variance script failed while formatting simulation coverage (`abs` on a Python list); corrected array conversion and reran the entire fixed script. The exact finite-G product-variance expression was also checked algebraically before the successful rerun. A first eligibility phase stopped at an over-restrictive assertion that the authorized parent cache contained only exploration games; the cache also contains permitted training games. Corrected to gate reserved IDs and explicitly filter exploration before calculation, then resumed the completed ladder outputs and completed the remaining fits. These are recorded implementation fixes, not model-selection changes. Reproduction without resume runs the complete fixed script.

A strict cross-release metadata check initially failed on the root `.DS_Store`. Its current metadata exactly match the correction-start snapshot, proving the Finder metadata change predates this correction task. The historical metadata check records that drift and uses the correction-start baseline only for that known nonresearch file; all research files retain the original check, and every external file is also checked against the correction-start snapshot.

Figures were regenerated from machine-readable tables. Numerical, backup, source-preservation, protected-game, figure/table and document-link checks are in [verification/final_checks.json](verification/final_checks.json); rendering inspection is in [verification/visual_inspection.json](verification/visual_inspection.json). Passing them does not remove the scientific limits below.
