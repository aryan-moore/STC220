# Reproducible methods and audit

## Data and preservation

The positive whitelist is the existing 603 training plus1,339 exploration games. The 483 reserved IDs are checked for disjointness but their outcomes are not accessed. All earlier packages are preserved by a pre-run size/mtime snapshot; important inputs are additionally checked by SHA256. No new pitch data download or source-database query was needed.

The new protocol was frozen before these model comparisons and interaction tests. #29 itself and its thresholds came from extensive exploratory screening. Thus every result here—including chronological evaluation—is exploratory. A later date split is not a never-seen independent test.

## Transition and timing audit

Use the complete permitted delivered stream, sort within game, then obtain the immediately preceding delivered pitch in the **same PA before requiring the same pitcher/batter**. This checks that a within-pitcher shift cannot skip an intervening different-pitcher delivery. No transition crosses a PA or uses a future delivery. First pitches and unknown/Other families are excluded.

The exact source family map is fastball FF/SI/FC; breaking SL/ST/CU/KC/CS/SV; offspeed CH/FS/FO/SC. FA is Other in this source and remains excluded. Another old project used a broader FA-inclusive map; that is not silently substituted here. The audit validates consistency with the actual #29 source definition and saves counts by code. It does not claim all conceivable family definitions are equivalent.

All raw keys and review joins are unique. Inventory starts at2 for each team, remains after a successful review, and decrements **after** the current unsuccessful review, shared across offense and defense. An independent imperative replay checks every regulation event. Extras are outside this paper's population. Pre-pitch counts are checked against the preceding final reviewed/unreviewed result within each PA; replayable anomalous current rows are quarantined. The summary discloses the single raw foul-row inconsistency and confirms it is outside the called-opportunity cohort.

The resulting original exploration set exactly matches the validated125,146-row #29 set:31,246 batting opportunities/2,122 requests and 93,900 defensive/2,313 requests. The single anomalous foul row itself is outside this cohort, but its PA has three later defensive nonrequests in the earlier fitting period. A separate audit-safety sensitivity excludes that whole PA(refit association n93,897;forecast fit n72,170;evaluation unchanged44,062). Its rounded association and forecasting results are unchanged;all original results remain visible. Current pre-pitch counts, score, outs, bases and banks are predictors; no current review outcome, future count or eventual winner enters prediction. Pitch location/physics refer to the delivered pitch and are available to the analyst at the request time, not necessarily known exactly to the player.

Eligibility remains ordinary tracked adverse calls with positive inventory and the source's regulation/position-pitching exclusions. Complete technical-outage and legal availability cannot be independently authenticated from these caches. Treat this as a legal-opportunity proxy. Receiver identity is a participant effect; pitcher-initiated defensive requests are team actions, not relabeled catcher initiatives.

## Chronological model comparison—the new primary test

Fit all permitted observations dated beforeJuly 1,2026:24,156 batting opportunities/1,594 requests and 72,173 defensive/1,647 requests across 1,025 games. Evaluate only exploration observations July 1–September27:14,574/995 batting and 44,062/1,180 defense across 632 games. Late training-labeled games are not used in fitting or evaluation. The latest fitting date precedes the earliest evaluation date. Baseline and extension have identical rows, labels, weights, missingness handling and preprocessing.

Separate role-specific ridge-logistic models use fixed C=1, no class reweighting, no hyperparameter search and penalized hitter, pitcher, receiver, team/park intercepts. Categorical predictors include current type, count×stance, inning, outs, bases, banks, hands and clipped score. Numeric predictors include signed boundary margin and fixed hinges, inside/outside indicator, cubic location terms, current speed and movement, workload, PA pitch order, starter and zone height. Geometry is inherited from the existing rounded ABS reconstruction. Calendar-month categories and game IDs are excluded because future periods/games have no learned effects.

All one-hot categories, medians and scales are fit on the earlier sample only. Numeric missingness indicators are shared across both models. Unseen identities map to the penalized baseline; coverage is reported. The extension adds only the training-standardized family-change indicator. A fixed sensitivity adds prior family/speed/movement to **both** baselines before again testing that single flag. In that sensitivity the flag is a deterministic interaction of family inputs already present; it tests representation beyond additive main effects, not new raw information.

Optimization convergence is checked. The two models are not retuned independently. Rich spatial controls help make the baseline meaningful, but a null increment is specific to these logistic feature sets; it does not establish that every nonlinear predictor would ignore sequence information.

## Metrics, calibration and uncertainty

Compute log loss and Brier score per observation and paired **baseline-minus-extended** differences. Positive gain favors the extension. AUC/accuracy are not substituted for proper scoring rules. Report absolute gains, relative baseline-score gains and 95% limits on plausible improvement; no loss-score gain is translated into runs or optimal policy value.

Calibration reports mean prediction versus event rate, fixed probability-bin reliability, and a diagnostic evaluation regression of outcome on intercept plus logit(prediction), with clustered intercept/slope intervals. That regression is a diagnostic only; evaluation labels are never used to recalibrate either forecast before scoring.

For paired losses, use reused clustered score covariance over game, actor, pitcher, batter and team, including selected two-/three-way combinations; retain the largest candidate variance and use t df 29. Also report1,000 paired evaluation-game bootstrap resamples. These condition on fitted models. For primary models,100 paired bootstrap replicates resample early training games, refit both coefficient sets, and resample later evaluation games. Preprocessing is fixed from the full original fit set; training/evaluation game resamples do not fully represent cross-period actor dependence, preprocessing variation, algorithm selection or future-season drift. Both uncertainty views are shown, not merged into a false exact guarantee.

## Equivalence and interactions

Reuse the previously audited main LPM coefficients and influence records on the unchanged exploration cohort. TOST retains original±1 pp batting/±0.5 defense and reports±0.5/±0.25 sensitivities. The 90% interval is used for equivalence and 95% for effect uncertainty. Margins are translated to additional requests per 1,000 opportunities and relative observed role-specific rates. Equivalence only concerns the stated working coefficient and margin; a nonsignificant test is not equivalence, and equivalence is not proof of practical irrelevance.

The role interaction is a defense-minus-batting contrast using saved row influences on shared games/players, with each fit's residual-df correction. It is not inferred from comparing two separate p-values. Two direction models per role cover FF/FO/OF/OO only, using indicators for each cross-family direction and repeated-current-family references. Prior-family main effects are omitted because they encode these restricted exposures; prior physics, current type and player/context controls remain. The formal difference between direction coefficients is the interaction test.

The pressure model includes a late-close main effect, switch main effect and their product; late-close is inning≥ 7 and |score|≤2. We report a **proxy** interaction and cannot claim a validated leverage-index comparison. Five formal interaction tests receive one Holm correction. Subgroup estimates receive pointwise95% intervals and a separate multiplicity summary. No other transitions or context cutpoints were searched.

## Reproduction

From the repository root, use `analysis/.venv`. Scripts operate only in this output package:

```sh
# Fresh package only; refuses to overwrite frozen protocol.
analysis/.venv/bin/python idea29_final_validation/scripts/freeze.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/audit_prepare.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/predict.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/interactions_equivalence.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/audit_sensitivity.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/build_reports.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/figures.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python idea29_final_validation/scripts/verify.py
```

No code automatically starts a full paper, new research branch, or protected-game confirmation after the decision report.
