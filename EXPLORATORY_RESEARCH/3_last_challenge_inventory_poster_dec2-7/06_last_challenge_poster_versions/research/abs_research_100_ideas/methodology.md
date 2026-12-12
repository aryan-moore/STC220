# Decision-screen methodology

## Purpose and stopping rule

This package selects a research project. It does not execute100 separate studies or search for a significant association for every question. The frozen initial registry preceded the missing screens. Existing code/results were reused; six limited families were recorded in `logs/decision_screen_plan.json`, and a corner family was added under a separate `logs/finalist_gate_plan.json` after the first screens. This adaptive order and extensive earlier exploration mean every result remains exploratory. No protected confirmation was performed.

The100-row evidence ledger distinguishes43 existing-result assessments,11 IDs informed by new limited screens,35 support/measurement-only assessments and11 blocked original questions. Eleven IDs share seven screen families; these are not11 independent discoveries. Support-only rows explicitly do not claim an effect estimate. Reasons include absent measurement, sparse individual data, direct prior art that makes another replication a poor decision investment, or unidentified psychological/policy wording. This completes feasibility screening, not empirical resolution of every idea.

## Samples and measurements

The allowed split contains603 training and1,339 exploration MLB2026 games. All 483 reserved IDs are excluded by positive whitelist and an explicit disjointness assertion. Model screens use exploration outcomes; training contributes already-authorized history/support and prior work. No new historical or minor-league data were successfully fetched for these decision screens.

Canonical older cache:273,270 positive-bank opportunities,8,246 requests and4,462 overturns over1,942 permitted games. The newer ordinary-call/geometry construction contains293,591 opportunities including exhausted inventories,147-plus augmented fields, and a somewhat different eligible population. New positive-bank exploration samples are58,503 batting/2,604 requests and129,786 defensive/3,103 requests. Counts from different constructions are not silently combined. Historical studies retain their original denominators.

An opportunity is an adverse ordinary called pitch with positive pre-pitch inventory in the analysis proxy. Complete legal eligibility (including technical availability) is not authenticated. Official outcome is used for an actual review. Unreviewed correctness is reconstructed from public pitch locations, batter-specific bounds and rounded baseball/rectangle intersection. Boundary buffers reduce, but do not eliminate, measurement uncertainty. Geometry is not a direct measure of player eyesight or private confidence.

## New working associations

Linear probability associations absorb decision-actor and role-defined other-participant effects, after controlling pre-pitch count×stance, inning, outs, occupied bases, own-team score clipped at±5, month, current pitch type/hand, own/opposing inventory, team, park, starter status, workload and its square, PA pitch order, zone height, and current speed/square. Boundary-distance hinges and location terms are included. For request models, margin is signed in the adverse-call direction; selected-success models use absolute distance and are not interpreted as pure skill.

Actor is the hitter on offense and receiving catcher on defense; ordinary defensive opportunities include team reviews initiated by a pitcher. Actual individual-initiator studies explicitly join the initiating ID and exclude inappropriate roles. The default other-participant effect is pitcher for batting and opposing batter for defense. Thus default defensive screens do **not** contain individual pitcher effects; that is a disclosed missing robustness gate for the shortlisted corner and sequence questions. Current pitch type/speed, hand and starter/workload are not substitutes for pitcher identity.

The paired-role screen uses actual initiating-player and current-pitcher effects in both roles. Its first two attempted fits used the default role-dependent counterpart, which nested role and made the exposure unidentified. Those diagnostic rows remain, with no estimated coefficient; the repaired fits were not chosen by their significance. The pooled feedback model also includes role adjustment. Cross-actor age/trait effects would be absorbed by player effects; support-only trait proposals do not claim such an unidentified coefficient was fitted.

The corner family restricts absolute boundary distance≤3in, omits sector indicators that define the exposure, and adds cubic spatial terms. Its companion initial-error model remaps both original-call directions to the same batter/pitcher identity, batting-team score/inventory convention and physical signed distance, avoiding outcome-defined role controls. Fixed≤0.5in exclusion is the sole corner boundary sensitivity. Corner status is a deterministic function of position, so a conditional model contrast is not an independently manipulable treatment.

Sequence uses previous **delivered** pitch in the same game, PA and pitcher group, with strictly smaller pitch number. Feedback uses a strictly earlier actual own-player review in the same game; equal current/post-review bank1 does not equalize earlier histories. Recent performance uses a strictly earlier own completed PA within the same game, excluding a prior PA with any review. Across-game recent histories or exact experience are not fabricated across protected gaps. Event-slot gaps are not seconds.

## Uncertainty, multiplicity and power

Working OLS coefficients use absorbed effects, rank checks and a pseudoinverse. Unidentified contrasts are suppressed. The reported standard error is the largest of game-cluster, actor-cluster, two-way game/actor, and team-cluster estimates, with residual-degrees correction; t degrees of freedom are the smallest number of games, actors or teams minus1. This is a cautious working approximation, not a finite-sample guarantee with30 teams. It cannot cure confounding, selection or geometric misspecification.

All26 valid new scalar p-values, including sensitivities and secondary success outcomes, receive one Holm correction. Pointwise95% intervals are labeled as such; they are not simultaneous intervals. The120 team-specific coefficient rows are descriptive profile estimates, not a list of120 tested discoveries. Their two role-specific chronological correlations are reported without claiming significance or reliability-corrected latent persistence. Fisher correlation intervals condition on estimated noisy profiles and independent-team approximation; teams share games and estimates. Treat them as descriptive feasibility diagnostics.

Approximate80%-power detectable contrasts are `(t_.975 + .84) × SE`, conditional on the current model/sample. They are planning information, not observed-power evidence or a guarantee for new data. An interval crossing zero is not equivalence. The proposed±1pp/±0.5pp sequence bounds and10pp paired-role target require justification and a frozen future test. LPM contrasts are working summaries; individual predictions are not calibrated probabilities and can fall outside[0,1]. No alternative link or hidden tuning search is implied.

## Ranking and fair comparison

Every ID receives six1–10 judgments: originality, contribution, statistics, data readiness, baseball usefulness and scope. Weights are20/25/20/15/10/10%. Higher scope means more manageable. Data readiness rewards available measurements, not time already invested. A favorable p-value is not a scoring dimension; null questions can rank highly when a meaningful effect is estimable. Some contributions are theoretical prospects and receive explicit gates rather than empirical endorsement.

RED original questions sort below usable bounded projects. GREEN concerns an observable/narrowed project, not validation of original causal or psychological wording. Direct prior-art overlap is independently checked where identified. Failure to locate an exact match is only provisional novelty. The CSV includes novelty-heavy and feasibility-heavy rank sensitivity; these are alternative judgments, not uncertainty distributions. Close scores should be treated as ties.

## Reproduction

Inputs and preparation are recorded in `scripts/audit_prepare.py` and the query ledger. Do not rerun `scripts/registry.py` over final outputs: its job was to freeze the initial registry. Screening order:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python abs_research_100_ideas/scripts/decision_screens.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 analysis/.venv/bin/python abs_research_100_ideas/scripts/finalist_gate.py
analysis/.venv/bin/python abs_research_100_ideas/scripts/build_decision_package.py
OPENBLAS_NUM_THREADS=1 analysis/.venv/bin/python abs_research_100_ideas/scripts/verify_decision_package.py
```

The saved field/corner support files are descriptive input summaries used by the report builder; their reconstruction is included in the verifier. No output requires querying protected outcomes or fetching a public full-season MLB2026 data file.
