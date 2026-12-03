# Methods, estimands and audit record

## Reuse and scope

The 100-idea screen and focused finalist work were already complete. The newest package, `idea29_final_validation/`, had already changed the recommendation to return to inventory. Its 144-check record, source inputs and deliverable hashes were checked before reuse. This addition freezes only missing inventory/inning interactions and standardized risk differences. Four joint association models and two exact recoveries of existing extended forecast fits were run. Baselines were not refit, hyperparameters were not changed, and the completed bootstrap was not repeated.

The whitelist is 603 training plus 1,339 exploration games. The split file contains reserved IDs for exclusion checking only. New analyses open the existing whitelisted analysis/prediction caches; no full-season cache, reserved outcome or new data download is used. Every older file is covered by a size/mtime preservation snapshot; critical inputs and the previous package's published artifacts are additionally SHA256 checked.

## Ten requested design checks

|Check|Evidence and conclusion|
|---|---|
|Consecutive pitches within PA|Prior audit rebuilt immediate delivered predecessors on the complete permitted stream before requiring the same pitcher/batter; exact cohort keys match the original validation. Current verification checks predecessor IDs, ordering and family-switch coding.|
|Chronology|Current delivery follows the predecessor; no PA crossing. Forecast fitting dates strictly precede evaluation dates; no shared game. All current data were previously explored.|
|Eligibility|Ordinary tracked adverse called pitches, positive pre-pitch bank and regulation play. This is a proxy; technical outages and all exceptional position-player/legal exclusions are not completely authenticated.|
|Inventory timing|Prior independent imperative replay gives zero discrepancies. A losing review decrements the shared team bank after the current decision; a successful review retains it.|
|Unique reviewed pitches|Prior raw and review keys unique; unique key is game_pk/at_bat_number/pitch_number. Current analysis and paired predictions have no duplicate study pitches.|
|Predecision predictors|Original call, pre-pitch count/score/banks and delivered pitch characteristics; no current review result or future count/score. Exact physics is analyst information, not assumed exact player knowledge.|
|Classification|Fastball FF/SI/FC; Breaking SL/ST/CU/KC/CS/SV; Offspeed CH/FS/FO/SC. Unknown/Other excluded. FA remains Other as in the actual #29 source, despite another older project's broader map.|
|Linkage|Same pitcher and batter across immediate deliveries; receiver linked to current pitch. Defensive requests are team actions, not presumed catcher-only initiations.|
|Repeated observations|Existing participant FE and game/player/team clustered score methods retained. New standardized contrasts use joint training/target influences including shared player/team clusters. Cluster approximations are not exact finite-sample guarantees.|
|Sizes/results|31,246 batting/2,122 requests and93,900 defensive/2,313 exploration. Forecast fit24,156/72,173; evaluate14,574/44,062. Saved metrics and prediction differences independently recomputed.|

The known count anomaly and whole-PA sensitivity are retained in results. Source audits are reused with matching hashes, not misrepresented as another independent data collection or a new exhaustive legal audit.

## Association and prediction models

The original association model is an additive LPM with exact catcher/pitcher/batter fixed effects, current type, prior family, current/prior physics, signed rounded-zone geometry with hinges/cubic location, count, inning, outs, bases, score, banks, hands, workload, team and park. Its switch coefficient is a working adjusted association. Because the flag is determined by the two actual families, holding both fixed and treating the flag as a physical intervention is impossible. Identification uses cross-family structure and model restrictions; causality is not claimed.

The chronological forecast baseline is a fixed C=1 ridge logistic model with current type, rich geometry, current velocity/movement, count×stance, inning, score, outs, bases, banks, hands, workload, PA order and penalized participant/team/park intercepts. Medians, one-hot categories and scales are fit on early data only. The extension adds exactly one standardized switch column. A reused sensitivity gives both models prior-family/physics inputs. Existing 1,000 paired evaluation-game resamples and 100 paired train/evaluation game-refits per role remain the uncertainty sensitivity; fixed preprocessing and shared actors across periods are limitations. Calibration diagnostics never recalibrate the scored predictions on evaluation outcomes.

## New standardized risk contrast

For each role, recover the unchanged early-fitted current-pitch extended ridge model. Its later predictions exactly reproduce saved probabilities. Let h be the switch flag and X the current-only predictors. Compute mean_i[p(h=1,X_i)−p(h=0,X_i)] over that role's identical later evaluation rows. This summarizes the fitted model across a common covariate distribution, rather than comparing two differently composed observed groups. Current-only X avoids pretending a switch can change while both actual families remain fixed. Even so, it is a model-based descriptive contrast; it requires support/model assumptions and is not an identified causal intervention.

Use a first-order joint fitting/target sandwich. For augmented sparse design Z including an unpenalized intercept, H=Z'WZ+diag(1,…,1,0), corresponding to fixed C=1. Let g be the gradient of the standardized contrast. Training contributions are (y−p)Z H⁻¹g, centered to remove the nonzero mean penalized score; target contributions are (individual contrast−mean)/N_target. Combine them before clustering so shared participants/teams across time contribute covariance. Take the largest candidate variance among game, actor, pitcher, batter, team and selected crossed-cluster estimates, with t(29). Numerical gradients and saved predictions are checked. Evaluation-target-only uncertainty is explicitly insufficient: it omits the fitted switch coefficient's uncertainty.

This is an approximate, model-specific interval. Preprocessing is held fixed; regularization bias, hyperparameter/model selection and future drift are not included. Centering penalized scores does not remove ridge bias. These intervals supplement the original LPM inference and cannot be used to replace it merely because a tighter equivalence test passes.

## New interactions and multiplicity

Per role, fit the original full-exploration model with switch and switch×I(ownbank=1), retaining bank main effects. Separately restrict to innings1–3 or7–9 and add switch×late, retaining inning main effects. Four coefficient-difference tests are combined with the five existing role, Fastball/Offspeed direction and late-close tests in one Holm family of nine. The prior five-test adjusted p-values are superseded for this expanded family. Subgroup intervals are pointwise; nonsignificant differences do not establish subgroup equivalence. No additional transitions or cutpoints were searched.

TOST retains the original ±1 point batting and ±0.5 defense and reports ±0.5/±0.25 sensitivities. Statistical equivalence refers to the declared working estimand and margin. No forecast-score equivalence margin was invented. All selection and analysis remain exploratory despite frozen local code and chronological separation.
