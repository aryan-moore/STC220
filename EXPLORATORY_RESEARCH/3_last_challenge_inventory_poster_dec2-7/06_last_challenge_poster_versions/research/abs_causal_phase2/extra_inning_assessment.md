# B. Extra-inning replenishment

**Question:** Does a new challenge at entry to extras change subsequent review behavior? **Verdict:** NO-GO for an inventory-scarcity quasi-experiment; limited GO for explicitly defined access/count accounting. No poster change is recommended.

## Rule and population

[MLB’s detailed explainer](https://www.mlb.com/news/abs-challenge-system-mlb-2026) specifies: exhausted entrants receive one; nonexhausted entrants receive none; the condition repeats each extra inning. This resolves the less precise Savant shorthand. The rule was replayed, not assumed to mean everyone receives an additional unit. The existing reconstruction deliberately left extra-inning inventories missing, so this is a new extension of the raw review sequence, not imputation from its missing states.

The 1,942 permitted regular-season games contain **171 games entering the tenth**, or 342 team-game entries. End-of-ninth inventories are **112 zero, 157 one and 73 two**. The 112 recipients occur in 92 games: twenty games have two recipients, seventy-two one, and seventy-nine none. These counts do not create 112 independent policy experiments. Across all extra innings, the replay produces 126 team-inning replenishments and no negative-bank/illegal-review or regulation-cache disagreement flags.

Inventory is shared across batting and defense. Failure is deducted after the reviewed pitch; success retains the bank. At the start of an extra inning, zero becomes one and positive inventory carries forward. Replayed grants are inferred from verified rules and recorded review outcomes; there is no separate observed per-pitch grant log. The legal-opportunity counts below are proxies: positive bank plus an original adverse ordinary take. Historical outages and reliable position-player exclusions remain incompletely observed. Five extra-inning adverse takes have the existing low-speed pitcher flag, which is not a legal position classification.

## Opportunity availability and events

|   end9_inventory |   window |   team_innings |   adverse_takes |   available_take_proxy |   requests |   corrections |
|-----------------:|---------:|---------------:|----------------:|-----------------------:|-----------:|--------------:|
|                0 |       10 |            112 |             846 |                    790 |         36 |            17 |
|                0 |        9 |            112 |             999 |                    190 |         38 |             5 |
|                1 |       10 |            157 |            1112 |                   1000 |         55 |            24 |
|                1 |        9 |            157 |            1305 |                   1305 |         61 |            33 |
|                2 |       10 |             73 |             506 |                    500 |         34 |            11 |
|                2 |        9 |             73 |             559 |                    559 |         20 |            20 |

The recipient group has **846 adverse takes, 790 bank-supported takes, 36 requests and 17 successful corrections** in the tenth. Two recipient team-games have zero adverse takes and remain included. At least one, five and ten bank-supported takes are available for 110, 86 and 24 recipient team-games, respectively, spanning 90, 69 and 23 games. These are availability diagnostics, not filters defining the main sample. The small number of requests limits precision on strategic responses, even before identification concerns.

## Why the proposed quasi-experiments fail

| Proposed comparison | Intended causal contrast | Identification problem |
|---|---|---|
| RD in time at ninth→tenth | Restoration versus no restoration | Runner, score/leverage, game survival and inventory rules change together. Innings do not supply a smooth local assignment score isolating restoration |
| Difference-in-discontinuities by end9 bank | Exhausted 0→1 versus nonexhausted changes | Requires equal effects of entering extras absent replenishment across groups with different histories; no credible justification is established |
| Exhausted versus nonexhausted entrants | Review use with versus without receipt | Prior exhaustion depends on decisions and failures; no un-replenished exhausted entrant is observed. End9=1 controls also start10=1, so receipt does not create a distinct current-bank dose between those groups |
| Within-team before/after | Same team response after a top-up | Time-varying stakes, opportunity creation and exhaustion history remain; fixed effects cannot separate them |

The automatic-runner rule is verified in the [official glossary](https://www.mlb.com/glossary/rules/designated-runner). The permitted-data audit shows a runner at second on **all 342 first-pitch tenth-inning half-innings**, versus 0/342 in the ninth for these same extra-inning games. These are the first complete pitch records, preserving null baserunners; the audit does not take the first non-null runner from later in an inning. This is a measured state discontinuity, not a smooth background condition. Different groups can react differently to it.

There is also mechanical selection in pre-period comparisons: teams retaining two at the end of nine can have had **no failed review** in regulation. Their 20 ninth-inning requests all succeeded by construction. Comparing their pre-review accuracy with that of exhausted teams would manufacture a selectivity contrast from the grouping definition. Neither statistical adjustment nor a significant before/after coefficient would remove this problem automatically.

## A narrower quantity with a known-zero counterfactual

Let E=1 denote actual end9 exhaustion. Define an intervention at entry to the tenth: grant the focal team normal request eligibility (G=1), or keep it ineligible throughout that inning (G=0), with other baseball rules unchanged. Let R(G) and C(G) be the focal team’s total tenth-inning ABS requests and successful ABS review corrections, including an absorbing game-end state.

Under the verified eligibility rule and no alternative within-inning restoration, **R(0)=C(0)=0**. Therefore, for the actual eligible entrants, the total own-review count effect equals the observed mean under receipt. This narrow identity does not require exchangeability with nonexhausted teams. Counterfactual game trajectories could differ, but an ineligible team’s own ABS request count remains zero. This is not an effect of anticipatorily removing the rule for the entire season.

| outcome     |   total |   recipient_team_games |   mean_enabled_per_recipient |   working_ci_low |   working_ci_high |
|:------------|--------:|-----------------------:|-----------------------------:|-----------------:|------------------:|
| requests    |      36 |                    112 |                        0.321 |            0.206 |             0.437 |
| corrections |      17 |                    112 |                        0.152 |            0.058 |             0.245 |

Thus the observed cohort has **0.321 enabled requests and 0.152 enabled successful ABS corrections per recipient team-game**. Working 95% sampling intervals are [0.206, 0.437] and [0.058, 0.245]. They use repeated-game/team cluster candidates, t(29), and retain zero outcomes. The intervals approximate sampling variation among eligible cases; they do not represent random policy-assignment uncertainty or resolve log error. No significance test is needed for a known-zero accounting comparison.

The count interpretation requires accurate logs, rule compliance, consistency and no other within-inning restoration. It identifies **review-mediated counts**, not net umpire correctness, run/win value or strategic demand at a common pitch mix. A causal request-rate difference per *legal* opportunity is undefined because the no-grant arm has zero legal opportunities; conditional success is similarly undefined when no review is possible. We therefore do not report either as a causal rate effect.

**Novelty and usefulness:** the exact recipient/event counts are a new audit result in this repository; the access identity is elementary and replenishment is already represented in existing policy research. It may serve as a separate descriptive/limited-accounting appendix. It does not justify replacing the inventory/selectivity poster with a claim that scarcity causally changes player judgment.
