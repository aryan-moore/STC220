# Frozen draft final-analysis protocol

**STC 220 · version 3 · Final evaluation has not been executed**

This document resolves the draft to exact training-selected models. The machine-readable [protocol](frozen_final_protocol.json) contains all rules and artifact hashes. Changes require a new version before any final-record access.

## Primary question and endpoint

Does the frozen physical boundary-relative approach variable improve challenge-attempt prediction beyond the frozen conventional baseline? Separate batter/defense models contribute to **one combined, pitch-weighted mean paired log-loss difference**, `Delta = mean(logloss_B − logloss_C)`, in nats/opportunity. Positive favors approach. Test zero difference using a two-sided **0.05** criterion; describe improvement only when the interval lies above zero. Brier, AUC, average precision and role-specific results are secondary.

The practical planning threshold is **0.001 nats/opportunity**, fixed in the development design before the new CV results: one nat per 1,000 opportunities. This is a transparent research yardstick, not a validated run/win valuation. Practical improvement requires the interval's lower bound to exceed it. An upper bound below it rules out that magnitude at the achieved precision. Otherwise materiality is uncertain.

## Frozen training and model specification

| Role | Baseline family | α | Movement multiplier | Training n | Events | Games |
| --- | --- | --- | --- | --- | --- | --- |
| Batter | spline | 0.01 | 10.0 | 3,949 | 389 | 600 |
| Defense | linear | 0.01 | 10.0 | 3,623 | 570 | 599 |

Only the original 603 training games fit these artifacts. Final selection uses the fixed three-fold group-CV procedure and grid in [development_design.json](development_design.json). Neither outer-CV scores nor exploration outcomes select the final specification. A baseline family named `surrogate` includes the cross-fitted quadratic conventional-only approximation to direction; its prediction on a new pitch uses conventional inputs, not that pitch's actual approach. All final transforms and auxiliary models are serialized in [frozen_training_models.pkl](frozen_training_models.pkl); [frozen_model_parameters.json](frozen_model_parameters.json) lists exact B/C coefficients, penalties, support and physical residualization.

C adds the original physical approach after projecting it on the full B training design and standardizing the residual with its training SD. B's columns and penalties are identical in C. The added column receives the selected conventional-block penalty. No penalty or calibration is retuned on final games, and no exploration games are added to fitting.

## Population, sample and missingness

Use the original regular-season called-pitch opportunity proxy: delivered takes in innings 1–9, initial adverse human call restored from the raw challenge log, and relevant pre-pitch inventory ≥1. Reconstruct inventory with successful challenges retained and current-pitch failure losses applied afterward. Keep original finite trajectory/release/location/valid-zone requirements, reconstruction discrepancy ≤0.25 inch, plate time 0.1–1.2 seconds, forward velocity and release y 45–61 ft. Keep the original 17/24-ft middle plane, 17-inch zone rectangle, saved ABS height bounds and modeled 1.45-inch ball radius. Exclude known catcher mismatches, corner/ambiguous normals and rows outside the **frozen 20–80% human-call region**. Retain complete original controls and only the saved training-supported geometry/handedness cells. There are no final-game cell-count, outcome-rate or local-quartile filters.

Apply serialized training medians, clipping, scaling and indicators to conventional missing measurements. B/C use identical keys. Because reliable per-pitch legal-status flags are unavailable, claims concern inventory-supported opportunities. Do not invent a position-player/outage classifier after reading final data. Duplicate/unmatched/inconsistent logs stop the run for a documented data-integrity decision; they do not justify silently removing unfavorable games.

## Uncertainty and reporting

The primary **conditional** 95% interval resamples whole final games **10,000 times**, seed 2202026, retaining both roles together and recomputing the pitch-weighted ratio each time. A separate **1,000-replicate training-refit sensitivity** resamples the original training games, rebuilds transforms and refits at the **frozen architecture and penalties**, with independent paired final-game resampling. Report it separately so model-fitting uncertainty is visible; it does not replace the primary endpoint or trigger a new winning specification.

Report opportunities, events, games, calibration and all prespecified secondary metrics even if results are unfavorable. Frozen within/outside-half-inch diagnostics reuse primary fitted predictions. Actual-direction-after-surrogate comparisons are secondary checks on representation, not alternate primary tests. Do not promote a role, boundary region, model or metric after inspecting results. No confirmatory physical-quartile or causal effect is proposed because multivariate observed support is inadequate.

A positive primary interval establishes conditional predictive evidence only. It cannot establish that players perceive direction independently: the variables share tracking provenance and nonlinear geometry. A small or zero result is informative. The 483 reserved games had informed older full-season aggregate summaries before reservation; disclose that historical limitation.

## Lock and execution status

The split, development design, models, parameters and training-data fingerprints are recorded in [frozen_final_protocol.json](frozen_final_protocol.json). **No reserved pitch, challenge or feature records were accessed; no final evaluation was run.** Development scripts accept training-only stages. A future explicit instruction can authorize a separate final evaluation against this lock.
