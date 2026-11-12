# Implementation findings recorded before new model fits

Audit date: November 12, 2026. Original source and results remain unchanged.

Source inspected: `abs_inventory.py`, `prepare_trajectory_data.py`,
`trajectory_features.py`, `trajectory_models.py`, `analyze_trajectory.py`,
`verify_trajectory_research.py`, the frozen location-model/split code, the revised
proposal, and saved trajectory results. No reserved pitch or challenge records
were read.

1. The original primary baseline includes pitch type and speed, but not joint
   conventional movement/release controls. The one-at-a-time `Reported_pfx_*`
   variants replace approach direction; they do not establish incremental value
   beyond movement. New A/B/C comparisons are needed.
2. Prediction support and within-type contrast support require exploration
   feature counts. This is disclosed, outcome-independent transductive support,
   not a wholly training-defined evaluation sample. Keep it frozen for exact
   reproduction; add a separately labeled training-only support diagnostic.
3. `Correct_initial_calls` uses `wrong_reference`, which incorporates official
   review results on challenged pitches. It is an outcome-conditioned descriptive
   sensitivity and cannot define a deployable prediction population.
4. `Catcher_attempts_only` removes pitcher-initiated positive outcomes from the
   opportunity denominator. This changes the target using the realized outcome;
   it cannot establish robustness for all defensive challenge attempts. Report
   it as such rather than silently rerunning it as an eligibility restriction.
5. The half-inch exclusion refits the model AND rebuilds support/quartiles AND
   changes the evaluation population. Its sign reversal does not isolate a
   tracking-error mechanism. Decompose these changes before interpreting it.
6. Inning is represented by three-inning phases; the model does not include
   exact inning effects. The documented baseline is otherwise consistent with
   the implementation. Keep Model A exact, and label exact inning as additional.
7. Position-player pitching, technical outages, denied/late requests and replay
   sequencing cannot be identified reliably from the available schema. Existing
   `eligible` means inventory-supported ordinary takes, not verified legal
   opportunities. The training speed heuristic is a sensitivity, not ground truth.
8. The primary kinematics and rounded boundary equations appear internally
   consistent. The 0.048-inch reconstruction error shares fitted tracking inputs
   and is not independent physical validation; 1.45-inch radius remains a model
   approximation. Independent numerical checks are still required.
9. Initial calls and pre-pitch inventories are recovered correctly in source;
   current-pitch losses are subtracted only after that pitch. Raw whitelist-only
   reconciliation and future-state perturbation checks will verify this.
10. Existing intervals cluster by game. Effect intervals condition on learned
    transforms, support and quartiles, and ignore ridge bias; predictive
    intervals resample exploration games with fitted training models fixed.
    These restrictions must remain explicit.

New choices are fixed before new outcome-model fits in `audit_design.json`.
Original effects and performance will first be reproduced using the existing
observation keys. No original analysis file or saved result will be overwritten.
