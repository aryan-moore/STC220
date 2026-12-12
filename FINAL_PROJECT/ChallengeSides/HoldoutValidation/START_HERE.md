# One-time 483-game reserved validation

**REPRODUCED under the frozen criterion.** Holdout conditional defensive/batting inventory odds-ratio ratio **0.665698**, two-sided **95% game-clustered interval [0.501669, 0.883360]**, **p=0.00490432**; **67,743 opportunities / 2,099 requests / 483 games / 30 teams**.

The entire interval is below 1. Its magnitude is descriptively compatible with the pre-access, matched-development estimate **0.639626 [0.537613, 0.760995]**, under the rule fixed in advance. This is not an equivalence or causal result.

## Read first

1. [TA_INTERPRETATION.md](TA_INTERPRETATION.md): concise result, all role/bank counts, development comparison and limitations.
2. [Standalone comparison figure](figures/development_vs_holdout.png), [SVG](figures/development_vs_holdout.svg), and [figure guide](FIGURE_GUIDE.md).
3. [Frozen protocol](pre_analysis/PROTOCOL.md), [sealed manifest](pre_analysis/FREEZE.json), [SHA-256](pre_analysis/FREEZE.sha256), and [development consistency check](pre_analysis/development_consistency.json).
4. [Primary numerical result](tables/holdout_primary.csv), [role-by-inventory counts](tables/holdout_role_inventory_counts.csv), [eligibility funnel](tables/holdout_funnel.csv), [comparison values](tables/development_holdout_comparison.csv).
5. [Verification](audit/final_verification.json), [query ledger](audit/query_ledger.json), [UTC hash-chained events](audit/events.jsonl), [single-use unlock marker](audit/UNLOCK_STARTED.json) and [fit marker](audit/PRIMARY_FIT_STARTED.json).

## Freeze, scope and preservation

The protocol/code/transforms/ID manifests were sealed at **2026-12-08 20:37:38 EST (2026-12-09 01:37:38 UTC)** before the first reserved query. The primary was fit exactly once on holdout rows alone. No retuning, alternative holdout test, newly selected exclusion, pooled primary fit, Bayesian/smoother validation, poster or slide work was performed.

The frozen policy retained the historical same-game fielder proxy, added the 30 development-verified position-player IDs at any velocity, and removed only the three exact known anomalous development keys. This removed 33 additional holdout calls and no requests; none of the three development anomaly keys occurred in the holdout. Of 2,100 regulation reviews, 2,099 met the frozen ordinary-call/position proxy; the other was already outside that stage of the frozen pipeline. Missing geometry removed 60 otherwise-ordinary calls and no further requests. No exclusion was changed after access.

All 155 pre-existing corrected-release files match their original content hashes. Their earlier statements that reserved games were closed describe their pre-validation release state; this folder records the later explicit authorization and consumed reserve. The original corrected-release historical primary remains untouched; the matched development comparator was computed separately before access with the same cleaned eligibility/game-cluster convention.

## Independence and remaining limitations

The split's own earlier report says these games appeared in aggregate/full-season summaries before reservation. They were excluded from the targeted development fits and were accessed here only after freezing, but this is not a historically never-observed or external new-season sample. The reserve is now spent and must not be reused to select other confirmatory hypotheses.

Game-clustered inference does not fully cover repeated-team/player dependence between games. Model form, penalty, differing role populations, prior-failure endogeneity, structural history feasibility, imperfect position-player/outage eligibility and source errors remain. This test does not validate adjusted 21%/40% probability reductions, equal absolute differences, a scarcity mechanism, or strategic value. Historical empirical H1 remains historically nonsignificant.

## Reproducibility without another primary test

The frozen executable files and numerical preprocessing are in `code/` and `pre_analysis/`; source provenance and environment versions are included. The complete before-access allow/protect lists, original all-game split, and after-access primary allow/prohibit lists are preserved there. The query ledger contains exact SQL/IDs and returned-value hashes; the analytical rows, fitted coefficients and game scores are in `audit/` and `tables/`.

**Do not rerun `code/execute_once.py`.** Its exclusive markers intentionally refuse a second unlock/fit. `code/verify_once.py` checks saved artifacts and arithmetic without querying the database or refitting. The successful existing verification passed 61 checks. A pre-freeze JSON array-serialization bug was fixed before sealing/access; the failed log and successful preflight log are both retained. No post-freeze code modification or execution failure occurred.
