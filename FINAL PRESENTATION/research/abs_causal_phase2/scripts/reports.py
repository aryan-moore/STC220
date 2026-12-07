from common import *
e=json.loads((OUT/'results/extra_summary.json').read_text());s=json.loads((OUT/'results/sequential_summary.json').read_text());r=json.loads((PRE/'logs/rd_gate.json').read_text())
account=pd.read_csv(OUT/'results/extra_known_zero_accounting.csv');windows=pd.read_csv(OUT/'results/extra_windows_by_end9_inventory.csv');thresholds=pd.read_csv(OUT/'results/extra_availability_thresholds.csv');context=pd.read_csv(OUT/'results/extra_first_pitch_context.csv')
def md(df):return df.to_markdown(index=False,floatfmt='.3f')
weights=dict(identification=.30,originality=.25,data_power=.20,baseball=.15,poster=.10)
ratings=[dict(design='B: Extra-inning replenishment',identification=1,originality=3,data_power=3,baseball=4,poster=3),dict(design='A: Borderline-review RD',identification=1,originality=4,data_power=2,baseball=3,poster=2),dict(design='C: Sequential policy inference',identification=1,originality=2,data_power=2,baseball=5,poster=1)]
ranking=pd.DataFrame(ratings);ranking['weighted_score_100']=[100*sum(weights[k]*d[k]/5 for k in weights) for d in ratings];ranking['behavior_identification_gate']='FAIL';ranking['replacement_go']=False;ranking['rank']=range(1,4);save('results/design_ranking.csv',ranking)
ivs=[
 dict(candidate='Borderline first-review outcome',relevance='Count bank changes 2 vs1; immediate any-availability stays1 on both sides',exclusion='Fails: changed ruling, count/PA termination and feedback',independence='Only possible locally with valid assignment measurement and continuity; not established',monotonicity='Mechanical bank-count shift immediately; later inventory not necessarily monotone',estimand_if_valid='Local effect of one inventory unit for threshold compliers, not identified here',power='879 proxy-band anchors at half-inch; weak local outcome precision',decision='NO-GO; no 2SLS'),
 dict(candidate='2024 initial allowance IL vs PCL',relevance='Initial count3 vs2; both retain positive availability',exclusion='No isolate for later remaining-bank IV: allocation, learning and future play all affected',independence='One treated/one control league; uncertain counterfactual trends and simultaneous changes',monotonicity='Initial allowance monotone; downstream realized inventories need not be',estimand_if_valid='Initial allowance policy ATT under DiD assumptions; not pure remaining-bank LATE',power='Prior168-game pilot; assignment-level uncertainty unresolved',decision='NO-GO IV; historical pilot preserved'),
 dict(candidate='Umpire call tendency',relevance='Could alter review losses and bank; no first stage established',exclusion='Fails: directly changes adverse calls, quality, count and run environment',independence='Umpire/player/game scheduling may confound; local umpire field deprecated/missing',monotonicity='No reason every team bank moves in same direction',estimand_if_valid='No defensible complier inventory effect defined',power='No validated broad umpire identity/first-stage pilot; not fit',decision='NO-GO'),
 dict(candidate='Extra-inning replenishment',relevance='Verified 0 to 1 for 112 tenth-inning recipient team-games',exclusion='Time/exhaustion instruments carry runner, leverage, history and access changes',independence='All exhausted entrants replenished; endogenous exhaustion and extra-entry selection',monotonicity='Immediate grant cannot lower bank; later bank/behavior not monotone by necessity',estimand_if_valid='Withheld-grant own-review count effect has known-zero baseline and needs no IV',power='112 recipient team-games in 92 games; 36 tenth-inning requests',decision='NO-GO scarcity IV; narrow count accounting possible'),
 dict(candidate='No-ABS special-event parks',relevance='Institutionally changes review access; inventory count itself may be undefined',exclusion='Fails: location, event, opponents and no-review environment can affect outcomes directly',independence='Special events not random; differing treatment versions',monotonicity='Access weakly reduced; no comparable count-bank monotonicity established',estimand_if_valid='Would concern review-system access, not a pure inventory unit',power='Very few scheduled exceptions; no new protected or event games downloaded',decision='NO-GO')]
save('results/iv_candidate_matrix.csv',pd.DataFrame(ivs))

write('README.md',f'''# Final ABS quasi-experimental feasibility study

**Retain the current poster unchanged. No new design passes the identification gate for a causal strategic-response replacement.** A narrow extra-inning access/count effect is available by a known-zero counterfactual; it is mechanical accounting, not a new scarcity or optimal-policy result.

The new replay finds **171 extra-inning games**, **112 exhausted team-games in 92 games** receiving a tenth-inning challenge, and **36 own-team requests / 17 successful corrections** in that inning. RD provenance is improved but the exact operational signed margin remains unverified. Sequential policy methods still lack credible exchangeability and verified outcomes for actions not chosen. No IV passes the audit.

Read `final_decision.md` and `method_comparison.md` first. The three detailed design assessments, IV matrix, identification diagrams and verified literature comparison are the remaining Markdown files. Numerical outputs are under `results/`; diagnostic plots are under `figures/` (SVG/PDF/300-dpi PNG); two bounded provenance downloads are under `sources/`.

## Reproduce

The original `scripts/common.py` freeze ran once; do not overwrite it. Use the existing environment:

```sh
analysis/.venv/bin/python abs_causal_phase2/scripts/fetch_provenance.py
analysis/.venv/bin/python abs_causal_phase2/scripts/audit_extra_sequential.py
analysis/.venv/bin/python abs_causal_phase2/scripts/provenance_context.py
analysis/.venv/bin/python abs_causal_phase2/scripts/accounting_effect.py
analysis/.venv/bin/python abs_causal_phase2/scripts/reports.py
XDG_CACHE_HOME=/private/tmp/stc220_phase2_cache MPLCONFIGDIR=/private/tmp/stc220_phase2_mpl analysis/.venv/bin/python abs_causal_phase2/scripts/figures.py
analysis/.venv/bin/python abs_causal_phase2/scripts/verify.py
```

Network access is unnecessary with supplied caches. The only new MLB download is permitted game 825000; the other download is static official UI code located from a saved 2025 Triple-A page. No season-wide 2026 leaderboard outcome data were requested. The old RD bandwidth/balance tests are reused and traced, not presented as new confirmation.

There are no causal outcome regressions, 2SLS, IPW fits, dynamic programming or reinforcement learning fits. The only new effect calculation is the explicitly limited known-zero review-count accounting, with working repeated-game/team cluster uncertainty. All 483 protected games are excluded. All {preserve():,} pre-existing snapshot files, including `abs_poster_final/`, remain unchanged.
''')

write('rd_final_assessment.md',f'''# A. Borderline ABS review outcomes

**Question:** Does narrowly winning instead of losing a first own-team review change subsequent requests or waiting time? **Decision: NO-GO for outcome RD now.** The potential identified quantity would be a local total effect of the review outcome, including inventory, ruling and feedback. It would not isolate inventory scarcity.

## What was reused and what is new

The existing 3,547 first regulation reviews span 1,922 permitted games and all start with two challenges. Existing independent geometry gives 427 anchors within ±0.25 inch, 879 within ±0.5 and 1,684 within ±1. Batting/defense half-inch counts are 344/535. No future-survival filter was used. Results and prior covariate diagnostics are copied with source hashes under `results/`.

The sign is constructed from tracked geometry and challenging-team identity relative to the batting team, never from success. The source distance is strictly positive across 8,414 raw reviews. Exact signed ABS assignment distance, its derivation and operational precision were not verified in the local database, which contains only four data tables and no ingestion-provenance table. Relevant ingestion code was not found in this repository; this is a statement about available provenance, not proof that no such code exists elsewhere.

The [official Statcast CSV documentation](https://baseballsavant.mlb.com/csv-docs), fields `plate_x`, `plate_z`, `sz_top` and `sz_bot`, explicitly aligns 2026 location and zone definitions with ABS. That strengthens the proxy’s substantive basis. It does not certify that the derived floating-point boundary equals the exact review assignment variable. Rounding, the ball model and source differences still matter.

We additionally inspected official leaderboard JavaScript. The displayed edge field is named `edge_dist_calc`, its formatter takes absolute magnitude, and the graphic uses `plate_X`, `plate_Z`, zone bounds and a 2.9-inch displayed ball diameter. This supports the 1.45-inch display-radius convention. Client code does **not** reveal the server-side calculation or establish that a raw field is signed and identical to the operational ABS ruler. We did not request an all-season 2026 endpoint to look for it, because that could expose protected outcomes. Source snippets and a hash are in `rd_source_trace.json`.

## Targeted outlier trace

For permitted game 825000, PA 31, pitch 3, the newly fetched official live feed independently confirms the frozen **unsuccessful** review label. This is not resolved as a local transcription error. Local 2026 Statcast geometry gives +0.767 inch; the stored unsigned source distance is 0.763 inch. Applying the same geometry formula to live-feed `pX/pZ` and its zone bounds gives −0.415 inch. The public coordinate inputs differ. The live-feed coordinate plane was not independently certified here, and choosing the version that agrees with the verdict would be outcome-driven calibration. No official signed margin was recovered.

This audit does not require a variable to have an “official” label in principle. A reconstructed running variable could support RD if its relationship to the actual assignment score and its error were independently validated. That validation remains missing. There is no defensible data-driven choice of ruler based merely on which one matches review success.

## Remaining diagnostics and power

At half-inch support, pooled left/right counts are 436/443. The earlier histograms show no obvious coarse heaping; numerical uniqueness is not physical precision. The source unsigned and reconstructed absolute distances differ by median 0.000331 inch, maximum 0.006 inch. One first-review classification disagrees with the independent proxy at +0.767 inch. Changing modeled radius by ±0.05 inch moves 43/48 anchors across zero. The previous seven pooled pre-review covariate intervals include zero but are broad and multiplicity-unadjusted. Their local-linear calculations condition on an unverified ruler and do not establish randomization.

No formal density-continuity test for the true running variable can be certified without that variable. Symmetric bin-count p-values from the prior pilot are not a McCrary/rddensity test. Selection into requesting review, mixture of edges and roles, and whether player information changes smoothly also require investigation. A half-inch local-linear binary benchmark at baseline risk 0.5 needs about a 20.5-point pooled discontinuity for 80% power before cluster, bias and measurement uncertainty; role-specific benchmarks are worse. These are screening calculations, not evidence of adequate power.

## Estimand and stopping rule

With a valid ruler and continuity, the target would be the discontinuity in total subsequent requests/corrections or time-to-next-review for selected first-review team-games at the threshold. Winning changes the count, possible PA/inning termination, feedback and inventory. Those are components of that total effect, not covariates to control away to produce an inventory IV.

If later justified, follow every index case for the next 30 delivered game pitches, with termination an absorbing state, and report realized own-team adverse-call availability as another outcome. Keep zero availability; do not require surviving K future opportunities. A review-success effect on future opportunity availability was not estimated because the measurement gate failed. No outcome RD or 2SLS was fit.

**Novelty:** potentially a different empirical local-feedback question, with established methods and overlap with Lee’s feedback research. Priority is unverified. It does not currently provide a stronger demonstrated contribution than the existing poster.
''')

write('extra_inning_assessment.md',f'''# B. Extra-inning replenishment

**Question:** Does a new challenge at entry to extras change subsequent review behavior? **Verdict:** NO-GO for an inventory-scarcity quasi-experiment; limited GO for explicitly defined access/count accounting. No poster change is recommended.

## Rule and population

[MLB’s detailed explainer](https://www.mlb.com/news/abs-challenge-system-mlb-2026) specifies: exhausted entrants receive one; nonexhausted entrants receive none; the condition repeats each extra inning. This resolves the less precise Savant shorthand. The rule was replayed, not assumed to mean everyone receives an additional unit. The existing reconstruction deliberately left extra-inning inventories missing, so this is a new extension of the raw review sequence, not imputation from its missing states.

The 1,942 permitted regular-season games contain **171 games entering the tenth**, or 342 team-game entries. End-of-ninth inventories are **112 zero, 157 one and 73 two**. The 112 recipients occur in 92 games: twenty games have two recipients, seventy-two one, and seventy-nine none. These counts do not create 112 independent policy experiments. Across all extra innings, the replay produces 126 team-inning replenishments and no negative-bank/illegal-review or regulation-cache disagreement flags.

Inventory is shared across batting and defense. Failure is deducted after the reviewed pitch; success retains the bank. At the start of an extra inning, zero becomes one and positive inventory carries forward. Replayed grants are inferred from verified rules and recorded review outcomes; there is no separate observed per-pitch grant log. The legal-opportunity counts below are proxies: positive bank plus an original adverse ordinary take. Historical outages and reliable position-player exclusions remain incompletely observed. Five extra-inning adverse takes have the existing low-speed pitcher flag, which is not a legal position classification.

## Opportunity availability and events

{md(windows[windows.window.isin(['9','10'])][['end9_inventory','window','team_innings','adverse_takes','available_take_proxy','requests','corrections']])}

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

{md(account[['outcome','total','recipient_team_games','mean_enabled_per_recipient','working_ci_low','working_ci_high']])}

Thus the observed cohort has **0.321 enabled requests and 0.152 enabled successful ABS corrections per recipient team-game**. Working 95% sampling intervals are [0.206, 0.437] and [0.058, 0.245]. They use repeated-game/team cluster candidates, t(29), and retain zero outcomes. The intervals approximate sampling variation among eligible cases; they do not represent random policy-assignment uncertainty or resolve log error. No significance test is needed for a known-zero accounting comparison.

The count interpretation requires accurate logs, rule compliance, consistency and no other within-inning restoration. It identifies **review-mediated counts**, not net umpire correctness, run/win value or strategic demand at a common pitch mix. A causal request-rate difference per *legal* opportunity is undefined because the no-grant arm has zero legal opportunities; conditional success is similarly undefined when no review is possible. We therefore do not report either as a causal rate effect.

**Novelty and usefulness:** the exact recipient/event counts are a new audit result in this repository; the access identity is elementary and replenishment is already represented in existing policy research. It may serve as a separate descriptive/limited-accounting appendix. It does not justify replacing the inventory/selectivity poster with a claim that scarcity causally changes player judgment.
''')

write('sequential_causal_assessment.md',f'''# C. Sequential challenge-use policies

**Question:** How would alternative review-use policies change successful corrections and their value over a game? **Decision: NO-GO for an identified causal policy value with current information.** An illustrative simulation is possible, but overlaps directly with existing policy work and cannot be presented as an empirical causal effect.

## An actual intervention

Let A_t indicate a request at an original adverse call and I_t be pre-decision inventory. Let H_t contain observable pre-decision count, inning, outs/bases, score, role, player identities, inventory and past reviews. Numeric current-pitch ABS geometry and private confidence are excluded from the *policy input*, because players do not receive the completed ABS verdict before choosing to challenge. Geometry could be used as an adjustment proxy only with its measurement limitations stated.

Define e_t(H_t)=P(A_t=1|H_t,I_t>0). A concrete randomized policy is

`g_delta(1|H_t) = delta(H_t)*e_t(H_t) / [1-e_t(H_t)+delta(H_t)*e_t(H_t)]`, with request probability zero where the rules make review unavailable.

Compare δ=1 with δ=2 (double request odds), or δ(H)=0.5 when I=1 and 1 otherwise (conserve the last challenge). A coach could implement this using a frozen measured-history probability table and a randomized recommendation; no unobserved confidence threshold is an input. These are [established incremental interventions](https://arxiv.org/abs/1704.00211), not a new method. They preserve zero/one action support and need not impose the same positivity assumptions as deterministic “always challenge” policies. They still require causal exchangeability and consistency.

The target is `V(delta)=E[sum_t A_t^delta*S_t^delta(1)]` through game end under the entire intervention-generated history. A run-value target could weight by an explicitly defined state-dependent gain. Expected run gain, actual runs and wins are different outcomes. None of these values was estimated here.

## Empirical observation and support audit

There are **294,182 regulation original adverse takes**, including **273,270 with positive inventory**, 8,246 requests and 4,462 observed successful corrections. The **265,024 available calls not reviewed** have no official counterfactual review verdict. Geometry-based classifications are estimates, not ABS ground truth. In the fixed coarse history partition (role × count × inning phase × bank × own-score sign), 18/432 cells have zero requests, containing 1,724 opportunities; none has all requests. These are finite-sample diagnostics, not proof of structural positivity failure at every finer history.

Inventory itself is exactly `2 − prior own failures` in regulation; every row passes that identity. Treating remaining inventory as a freely assigned longitudinal treatment would therefore face deterministic transition support given full review history. This does **not** mean action-policy interventions are automatically nonidentified by deterministic bank transitions. It means policy analysis must intervene on A, propagate inventory/game states and check action support, rather than pretend I was randomized.

## Why no causal model was fitted

| Requirement | Assessment |
|---|---|
| Sequential exchangeability | Private pitch perception, confidence, communications and strategy are not observed; their relation to true pitch quality and later choices is not adequately captured |
| Time-varying confounding | Counts, prior feedback and bank both respond to earlier actions and influence future decisions; ordinary regression control is insufficient |
| Positivity | Coarse cells mostly mix actions; private/fine history may not. Incremental interventions improve support, but do not repair unmeasured confounding |
| Unchosen-action outcomes | Official success under a hypothetical request is missing for 265,024 available unreviewed calls. G-methods could infer it under suitable exchangeability/support; those assumptions are the missing justification |
| Future history | Reversing a call can change PA termination, baserunners, pitches, score and later reviews. Holding the recorded future fixed estimates a simulation quantity |
| Policy consistency and implementation | Measured-history randomized policies can be specified. Latent-confidence policies cannot be implemented from the supplied measurements alone |
| Reliable value endpoint | Successful-review indicators are observed only for actual requests. Run/win policy values require additional models and counterfactual game evolution |

[Longitudinal g-methods](https://miguelhernan.org/whatifbook) address measured time-varying confounding under identifying assumptions; they do not supply unobserved confidence or missing truth automatically. No propensity fit, inverse weights, weight ESS, balance-after-weighting or stability/sensitivity estimates were generated after that gate failed. The support tables are genuine data audits, not fitted causal weight diagnostics. We do not reuse the earlier bank-overlap ESS as if it were an action-policy ESS.

A defensible causal analysis would need much stronger decision-information measurement, validated potential-verdict inference and a credible model or experiment for future histories. A fixed-trajectory replay can be labeled as such, but [Pipping-Gamón et al.](https://arxiv.org/html/2610.39452) already provide a richer dynamic-policy application. Model sophistication here would not establish originality or identification.
''')

write('iv_candidate_audit.md','''# Candidate instruments

**No defensible IV for challenge inventory is currently established. No 2SLS was run.** Relevance alone is insufficient; the outcome must not be changed through another route, and instrument assignment must satisfy an independence assumption. The precise treatment also matters: inventory count and any-review eligibility are different variables.

'''+md(pd.DataFrame(ivs))+'''

For a first review starting with two, winning versus losing changes count inventory by one, but both arms still have positive availability immediately afterward. Thus there is no immediate first stage for a binary “can challenge” treatment. For an inventory-count treatment, the ruling and feedback violate the proposed exclusion restriction even if a valid local RD were later established. A total review-outcome RD needs no inventory IV interpretation.

The 2024 allowance contrast is a direct policy intervention, not a clean instrument for later observed remaining inventory. Its previously reported DiD is descriptive, with one treated and one control league and unresolved measurement/trend assumptions. We did not rerun it or promote it into a first-stage experiment.

Exhaustion-conditioned replenishment creates no observed untreated exhausted entrants in the tenth. The narrow known-zero review-count identity is identified by the eligibility rule, so it does not require an IV. It cannot be converted into an effect on voluntary selection among legal opportunities or run value.

Official special-event no-ABS exceptions are objectively described in MLB documentation, but are sparse and confounded by parks/events and differing treatment versions. We did not acquire any new event or protected games to pursue this invalid instrument. Umpire identities/tendencies would need separate measurement and a first-stage study, but the direct-call exclusion problem already defeats the instrument here.
''')

write('identification_diagrams.md','''# Identification diagrams

The arrows state substantive assumptions or known mechanisms. A diagram is not evidence that exchangeability or measurement validity holds.

## Review-outcome RD and the exclusion problem

```mermaid
flowchart LR
 X[True signed ABS margin] --> W[Win review]
 W --> I[Retained inventory]
 I --> Y[Future requests and corrections]
 W --> C[Changed ruling and game state]
 C --> O[Future opportunity availability]
 O --> Y
 W --> F[Feedback and confidence]
 F --> Y
 U[Player perception and context] --> S[Review requested: sample selected]
 X --> S
 U --> Y
```

The path through inventory is only one pathway. The count and feedback pathways invalidate an inventory-only exclusion restriction. The reviewed-pitch sample also requires continuity of selection; a signed proxy built using W would not be a legitimate assignment variable.

## Extra innings

```mermaid
flowchart LR
 H[Prior decisions and private information] --> E[End-nine exhaustion]
 H --> Y[Next-inning review behavior]
 E --> G[Replenishment]
 T[Entry into extras] --> G
 T --> C[Runner and leverage changes]
 C --> O[Opportunities and game survival]
 O --> Y
 G --> I[Inventory and legal eligibility]
 I --> Y
```

Every observed exhausted entrant is replenished. Nonexhausted entrants are not a randomized counterfactual. The narrow count exception is `own requests under ineligibility = 0`; it does not delete the confounding paths for strategic-rate comparisons.

## Sequential policy evaluation

```mermaid
flowchart LR
 H[Measured history] --> A[Request now]
 H --> Q[Potential review success]
 P[True pitch trajectory and context] --> Q
 P --> U[Unmeasured perception and confidence]
 U --> A
 A --> I[Next inventory]
 A --> C[Corrected ruling and next game state]
 Q --> C
 I --> B[Next request]
 C --> B
 U --> B
 A --> R[Whether official review truth is observed]
```

Current geometry can proxy some of Q and U, but is not a verified counterfactual official ruling. G-methods propagate measured histories under assumptions; they do not close unmeasured paths by fitting more flexible regressions.
''')

write('literature_gap.md','''# Literature and originality

| Directly inspected source | Closest established contribution | Implication for this project |
|---|---|---|
| [Lee et al., When the Strike Zone Becomes Algorithmic](https://arxiv.org/html/2609.25525v1), RQ1/RQ3 and §§4–6 | Post-review umpire responses and player challenge associations, including remaining inventory | Review feedback and conservation are prior art. A valid threshold design for later player choices could be a new empirical identification approach, but is not established here |
| [Pipping-Gamón et al., Challenge or Pass?](https://arxiv.org/html/2610.39452), §§2–4 and discussion | Reconstructs opportunities, missing unreviewed verdicts and extra-inning bank restoration; models uncertain impressions and dynamic policy value along recorded play | Direct overlap with sequential policy objectives. Its modeled policy gains do not validate an empirical scarcity effect or our reconstructed assignment score |
| [Savant CSV definitions](https://baseballsavant.mlb.com/csv-docs) and [ABS methodology](https://baseballsavant.mlb.com/abs-metrics-documentation) | Documents 2026 middle-of-plate geometry and zone bounds, and opportunity eligibility beyond merely recording a called pitch | Useful source alignment, not certification of an exact assignment margin or complete historical legal-opportunity reconstruction |
| [Abramitzky, Einav, Kolkowitz and Mill (2012)](https://web.stanford.edu/~leinav/pubs/IER2012.pdf), abstract and introduction | Tennis review allocation trades immediate correction against future review value and is analyzed with a dynamic decision model | Scarce-review choice and dynamic thresholds predate MLB ABS. A more elaborate allocation model is not itself an original contribution |
| [Kennedy, incremental interventions](https://arxiv.org/abs/1704.00211), abstract | Defines propensity-odds shifts with identifying conditions that relax conventional positivity requirements | Offers a valid policy definition; does not remove the need for causal exchangeability in this setting |
| [Hernán and Robins, What If](https://miguelhernan.org/whatifbook), longitudinal framework | Sequential methods identify intervention values under consistency, exchangeability and appropriate support conditions | Time-varying adjustment is a method, not an independent identification argument |

The key primary sources were checked directly. Existing prior reviews of the 2024 Triple-A reform and KBO adoption remain available in the first feasibility package and were not restarted. A bounded additional search did not establish publication priority for an ABS review-outcome RD or the exact replenishment audit. We do not claim to be first; club/unpublished research is not observable here.

**New statistical technique:** none. **New empirical comparisons:** exact authorized-game replenishment counts, availability profiles and a public-source margin discrepancy are additions to this repository. **New causal identification:** the own-review count under withheld eligibility has a known structural zero; that elementary identity is not a new quasi-experimental method. **New baseball insight:** the audit quantifies which tenth-inning reviews replenishment enabled, while showing why end-nine bank groups mechanically differ. It does not establish improved judgment, optimal conservation or net run/win benefit.

The strongest remaining theoretical opportunity is a valid review-outcome threshold study with independently validated measurement and enough local information. A new empirical opportunity is not an achieved causal result. None of the present analyses offers a stronger verified strategic contribution than the existing replication-and-selection-audit poster.
''')

write('method_comparison.md','''# Method comparison and weighted ranking

Ratings are editorial judgments on a 0–5 scale for the stated **strategic-response/policy-value research objectives**, not statistical measurements or verified novelty. Weights are the user’s: identification 30%, originality/contribution 25%, data/power 20%, baseball usefulness 15%, poster feasibility 10%. Scores equal `100 × sum(weight × rating/5)`. Identification is a separate hard gate; the largest weighted score cannot rescue a failed gate.

'''+md(ranking[['rank','design','identification','originality','data_power','baseball','poster','weighted_score_100','behavior_identification_gate']])+'''

| Design | Treatment/outcome and target | Current empirical support | What is actually identified? | Decision |
|---|---|---|---|---|
| Extra replenishment | Tenth-inning grant; requests, selected success and corrections | 171 extra games; 112 recipients in 92 games; 36 requests/17 corrections | No strategic-rate quasi-experiment. A narrow focal ineligibility-versus-grant count effect has known-zero baseline | Separate accounting appendix is feasible; no causal poster replacement |
| Borderline review RD | Narrow win vs loss; subsequent requests/time | 3,547 anchors; 879 at half-inch; exact signed assignment measure unverified | No local outcome effect presently; a valid future RD would estimate a ruling/inventory/feedback bundle | NO-GO now |
| Sequential policies | Measured-history randomized request policies; whole-game correction/value | 273,270 available adverse takes; 265,024 unchosen review verdicts unknown; latent decision information | No empirically identified policy value under current assumptions; fixed-trajectory simulation is a different target | NO-GO causal; duplicative simulation not recommended |

The higher data score for extra innings reflects a newly replayed institutional rule and complete recipient counting. Its narrow accounting quantity is credible under the stated rule; the rating of one for identification concerns the strategic behavior question, where access creates an undefined no-grant legal-opportunity rate. The ranking does not conceal that distinction.

The current inventory/selectivity poster makes an explicitly observational claim, uses verified rates/uncertainty and explains a measured support-selection discrepancy. Its limited conceptual novelty remains a real drawback. None of these new designs earns a causal strategic interpretation simply by using a more advanced estimator. The 2024 policy pilot remains potentially interesting, but its prior NO-GO identification judgment and protected files are unchanged.

A three-minute causal pitch would spend most of its time explaining missing identification. The current poster’s baseball-plus-selection story is clearer. The extra access accounting can be explained briefly in discussion, with the original poster left untouched.
''')

write('final_decision.md','''# Final research decision

**Retain the existing poster unchanged.** No new design passes the hard gate for a credible causal scarcity or strategic-policy finding. A limited extra-inning access/count result is identified by the eligibility rule and can be kept as a separate appendix; it is not sufficiently original or behaviorally informative to replace the poster.

1. **Defensible IV for inventory? No.** Review outcomes change rulings and feedback; extra-inning/exhaustion instruments carry history and game-state changes; umpire tendencies directly affect calls; the historical allowance comparison has its previously documented assignment/trend limitations. No 2SLS is warranted.
2. **Valid borderline-review RD now? No.** Independent geometry is available, but exact assignment measurement remains unverified. The new official-feed outlier trace confirms the recorded failed review and shows conflicting public coordinate classifications. No outcome model was fit or outcome-signed distance used. If later valid, the effect would concern the bundled review outcome, not pure scarcity.
3. **Extra-inning quasi-experiment? Not for strategic request rates.** Every exhausted entrant receives a challenge, and runner/leverage/selection changes prevent the proposed controls from supplying an established counterfactual. The no-grant arm has zero legal opportunities. However, its own-review count is known to be zero: the observed112 recipients in 92 games had36 tenth-inning requests and17 successful review corrections enabled by access. Mean enabled counts are0.321 and0.152 per recipient team-game, with working sampling intervals [0.206,0.437] and [0.058,0.245]. This is narrow causal accounting under correct rule/log assumptions, not a new behavioral quasi-experiment or net-accuracy/run effect.
4. **Sequential causal policy effect identified? No.** Measured-history policies can be defined without latent confidence inputs. Private decision information, unknown unchosen review verdicts and changed future play still prevent a credible identified value with current data. Incremental policies can address some support problems but not those exchangeability issues. No IPW or policy-value model was fit.
5. **Stronger contribution than the current poster? None demonstrated.** New empirical audit results are useful. The elementary access effect and sophisticated potential methods do not establish a more original strategic finding. Priority for the exact comparisons remains unverified.
6. **Switch, supplement or retain? Retain.** Keep the optional replenishment appendix outside the poster for instructor questions. Do not launch additional model searches or rework the poster around a causal headline.

The audit covered1,942 permitted games and preserved all483 protected games. It added a new extra-inning replay and source tracing, reusing the existing RD diagnostics. Reused MLB observations remain exploratory, not independent confirmation. All earlier reports, figures, data and the completed poster remain unchanged.
'''.replace('observed112','observed 112').replace('games36','games 36').replace('games and17','games and 17').replace('had36','had 36').replace('and17','and 17').replace('are0.321','are 0.321').replace('and0.152','and 0.152').replace('covered1,942','covered 1,942').replace('all483','all 483'))
dump('results/source_registry.json',dict(verified_sources=[
 dict(url='https://www.mlb.com/news/abs-challenge-system-mlb-2026',section='Extra innings questions',verified='Conditional replenishment; no bonus for positive-bank entrants'),
 dict(url='https://www.mlb.com/glossary/rules/designated-runner',section='Definition',verified='Regular-season automatic runner'),
 dict(url='https://baseballsavant.mlb.com/csv-docs',section='plate_x/plate_z/sz_top/sz_bot',verified='2026 ABS-aligned definitions'),
 dict(url='https://arxiv.org/html/2609.25525v1',section='RQ1/RQ3 and4.2',verified='Feedback and challenge-choice scope'),
 dict(url='https://arxiv.org/html/2610.39452',section='2.1/2.2 and3/4',verified='Reconstruction, unreviewed uncertainty, extra restoration and policy simulation scope'),
 dict(url='https://web.stanford.edu/~leinav/pubs/IER2012.pdf',section='Abstract/introduction',verified='Earlier scarce-review dynamic modeling'),
 dict(url='https://arxiv.org/abs/1704.00211',section='Abstract',verified='Incremental interventions and identifying conditions'),
 dict(url='https://miguelhernan.org/whatifbook',section='Author page and longitudinal framework',verified='Book provenance; consistency/exchangeability/support framework')],priority_verified=False))
print('Wrote nine requested reports; weighted ranking',ranking[['design','weighted_score_100']].to_dict('records'));print('Preserved',preserve(),'prior files')
