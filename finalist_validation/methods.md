# Methods, reproducibility and interpretation

## Authorization and preservation

Only the existing603 training and 1,339 exploration game IDs are allowed. Input caches are asserted to contain no other games and to be disjoint from all 483 reserved IDs. Model outcomes use exploration; the review-calibration fit uses training reviews only. No new download or source-database query was required. The initial protocol,input SHA256 values and preexisting-file snapshot are under `logs/`. All source files and prior research packages remain unchanged.

Primary definitions and sensitivities were frozen in `logs/protocol.json` before these new outcome fits. Existing preliminary results were known; these are exploratory validations, not fresh confirmations. The protocol's scope is exactly #19,#29 and the pre-model #46 gate. Numerical/identification repairs are described below; no exposure or hypothesis was selected because of a p-value.

## Input population

The augmented opportunity cache has293,591 ordinary calls over 1,942 allowed games, including exhausted-bank rows. Positive-bank exploration has58,503 batting and 129,786 defensive opportunities. The older canonical cache supplies actual initiating IDs and roles, joined uniquely by game/PA/pitch. It has a slightly different eligible population; its full totals are not used as the new modeling denominator.

Ordinary-call/positive-bank eligibility remains a proxy. All technical outages and legal exclusions cannot be independently authenticated. A receiving catcher is the actor for defensive **team-request** models; a pitcher-initiated request is not relabeled as the catcher's individual action. #46 explicitly uses true initiating identity and audits the exposure-attribution distinction.

Coordinates,bounds,speeds,movement,count,score,outs,bases,hands,inventories and sequence order are pre-decision measurements. Won/lost requests are official selected outcomes and zero on nonrequests for correction-per-opportunity accounting. Unreviewed geometric correctness is an estimate and is never relabeled as an official ruling.

## Geometry and comparison targets

The primary uses exact two-dimensional signed distance to a rectangle expanded by a1.45 in disk, as implemented in the reused `analysis/trajectory_features.py`. Corners are curved arc sectors, not rectangular “corner boxes.” The base rectangle has width17 in and batter-specific recorded bounds. The primary common distance domain[−1.25,+3]in avoids impossible deep interior arc comparisons, with a±0.5 in exclusion and adjacent face segments of tangential length3 in. Other definitions were specified separately and are not treated as the same intervention.

The official current CSV documentation places2026 plate coordinates at mid-plate. The analysis does not import older front-plane coordinates as though they were identical. It still depends on public measurements, modeled radius and the fidelity of recorded zone bounds. Reconstructing the geometric rule is not observing a player's visual information or every unchallenged official decision.

The probability comparison fits `LogisticRegression(C=1)` with signed adverse margin clipped to±4 in on training selected defensive reviews. It is a review-calibrated distance score. Exact shared-cell comparisons require at least5 rows and 3 games in each group per cell, with harmonic counts `n0*n1/(n0+n1)` as target weights. Reported intervals condition on fitted calibration, realized support and weights; they omit full calibration/support-estimation uncertainty. Matching score deciles does not control all spatial/player information in the primary FE model, and it does not certify unreviewed truth.

## Sequence construction and estimand

The prior delivery must share game,PA,pitcher and batter and have a smaller pitch number/event order. Its original result can be a swing,foul or called pitch. Only fastball,breaking and offspeed pairs enter. No nearest prior called-pitch substitution or across-PA transition is used.

The pooled switch coefficient is a working conditional linear association over the selected called-opportunity population. It is not an average causal effect of pitch mixing, an individual probability forecast, or a test of sequencing effects on all pitches. Holding current location/physics fixed can remove part of a total sequencing pathway; the no-physics sensitivity is a less-conditioned association, not a total causal estimate. Selection into taking a pitch or receiving an adverse call can also change the observed population.

## Controls, fixed effects and numerical checks

Primary models absorb catcher,pitcher and batter identities. Nuisance controls include pre-pitch count×stance,inning,outs,bases,score indicators clipped at±5,month,current type,both hands,both banks,team,venue,workload/square,starter status,PA pitch order,zone height,speed/square,signed-distance hinges,estimated inside/outside indicator,quadrant and quadratic/cubic position terms. Sequence models add prior family and current/prior speed and movement. Missing speeds are filled at90 mph; missing movement is flagged and filled at zero. The few missing rows are disclosed in `results/project29_physics_missingness.csv`(current/prior speed7/6 batting and 19/18 defense). No imputation uses outcomes.

The three-/four-way FE projection is computed exactly by eliminating the largest one-hot block and solving the remaining Schur system; all absorbed group means must be below1e−7. The original full-dummy Gram implementation was algebraically equivalent but its pitcher-game solve stalled. Completed fits were reused, the stalled solve was interrupted, and the remaining identical specifications used the faster solver. No scientific specification changed for that optimization. Predictor columns are scaled after absorption; rank-deficient contrasts are suppressed, with retained failed diagnostics.

Two scientific/numerical gates are retained explicitly:

- #19 estimated-error stratum:986 observations,855 FE rank and 119 nuisance/exposure rank leave12 residual df. The declared adjusted model is not estimated; no reduced/shrunken replacement was invented.
- #29 restricted directional contrasts: prior-family dummies exactly encode switching after fixing the current family. Initial fits are unidentified. The repaired two declared contrasts omit that redundant prior-family main effect while retaining prior physics/current type/context. This changes no exposure definition and does not select a preferred p-value; both the failure and repair remain visible.

Uncertainty uses cluster score crossproducts for game,actor,pitcher,batter and team; game/actor and game/team two-way combinations; and game/actor/pitcher three-way inclusion-exclusion. The largest diagonal variance among these candidates is used with an OLS residual-df correction. Reference t df is the minimum number of observed clustering units minus1(29 in main fits). This is a cautious working approximation, not a finite-sample guarantee against every dependence structure. Confidence limits cannot remove unmeasured confounding or geometric misspecification. Raw within-team/catcher consistency summaries cluster by game and are not adjusted player skill estimates.

Information concentration uses squared contrast-linear weights: group shares sum to1 and their reciprocal squared sum gives a Kish-style effective count. These report where identification comes from; they are not iid observation counts. The maximum contribution is also saved. Nominal row count alone is not used as power evidence.

## Multiplicity, equivalence and practical scale

All inferential scalar difference tests within each project receive a Holm summary, including sensitivities; pointwise95% intervals are labeled separately. Failed fits have no p-value. Four-corner and directional rows are disclosed without choosing a positive subgroup. Request,official correction and failed request are different outcomes/denominators.

TOST uses `max[P(T >= (b+delta)/SE), P(T <= (b−delta)/SE)]`, evaluated with clustered t df, and the matching90% interval. Prior proposed margins are±1 pp batting and±0.5 pp defense; the stricter batting±0.5 pp sensitivity is reported and fails. Both role-specific tests must pass for the joint coarse two-role claim, so an intersection-union claim does not gain significance by choosing one passing role. Equivalence at one margin does not establish exact zero or equivalence for individual directions. The margins have documented provenance before validation and practical request-rate/season-scale translations; they are judgments, not universally negligible baseball values.

The estimates and confidence intervals concern a conditional association. Neither statistical equivalence nor a non-significant coefficient validates a pitch strategy, private-perception theory or expected-wins improvement. The TOST conclusions remain exploratory because the data were already examined in earlier work.

## Reproduction

Use the existing `analysis/.venv` environment. From the repository root:

```sh
# Only on a new output directory: freezes protocol and preservation snapshot.
analysis/.venv/bin/python finalist_validation/scripts/freeze_protocol.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python finalist_validation/scripts/prepare_and_gate46.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python finalist_validation/scripts/analyze19.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python finalist_validation/scripts/analyze29.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python finalist_validation/scripts/figures.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python finalist_validation/scripts/build_reports.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python finalist_validation/scripts/verify.py
```

The freeze script refuses to overwrite an existing protocol. Analysis scripts resume completed identical fit labels; for a full model refit, remove only the two generated model CSVs inside a copied validation directory before running. They never alter previous research. Failed diagnostic rows from repaired fits are historical execution records; a clean optimized run produces the valid fitted comparisons directly. Output values,not gzip container bytes or fit timestamps,define numerical reproduction.
