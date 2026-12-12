# Five realistic ABS research proposals

December 1, 2026. Every proposal below is observational and bounded for STC220. Required columns are locally available unless an explicit future data gate is stated. New results are exploratory; none establishes perception, irrationality, coaching benefit, or an optimal policy. The [full ledger](full_ranking.md) preserves the original100 questions; the narrowed questions below are intentional.

## 1. #19 — Does defensive challenge selection differ at corners?

**Precise question.** Among ordinary exploration called-ball opportunities with positive defensive inventory and measured location within three inches of the ABS boundary, does defensive request probability differ between rounded-corner and single-face regions at comparable boundary distance and observed baseball context? A subsequent, separate diagnostic would ask whether any deficit concerns estimated wrong calls or correct-call restraint.

**Hypothesis.** Corner membership is associated with a different request probability after distance/context adjustment. The original suggestion of *greater* disagreement is not supported by the current defensive estimate: requests are less frequent. A missed-correction hypothesis remains untested and must not be substituted for this observation.

**Data and unit.** Called pitches, original call, receiver/pitcher/batter IDs, positive pre-pitch bank, count, score, inning, bases, outs, handedness, type, speed, park and radius-adjusted public geometry. Unit: adverse-call opportunity. Near-boundary defense n29,921, including5,698 corners/170 corner requests. The half-inch-buffered estimated-error corner stratum has209 opportunities/33 requests. Official review outcomes are available only when a review occurred; unreviewed error labels are estimated.

**Existing literature and novelty.** [Lee et al.](https://arxiv.org/html/2609.25525v1), [Pascal methodology](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/), and [Pathak](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf) are adjacent spatial/decision prior art. Corner-aware measurement is established. No exact role-specific corner-selection/coverage analysis was located; originality of that precise extension is provisional.

**Preliminary evidence.** Adjusted request difference−2.42pp [−3.66,−1.18], Holm .010; excluding |margin|≤0.5in:−1.95pp [−3.07,−0.82], Holm .034. Batter contrast+.54pp [−3.11,+4.18] is uncertain. The companion initial-error comparison (#64) does not show robust excess corner disagreement. Raw request differences do not have the same estimand as adjusted differences.

**Method and limitations.** A fixed request LPM controls boundary-distance hinges, cubic position terms, measured context, and receiver/opposing-batter effects; clustered uncertainty allows game, actor and team dependence. Individual pitcher effects are a missing robustness gate before commitment. Sector indicators are omitted because they define the exposure. Corner status is determined by location, so exact location matching cannot create an independent corner treatment. Residual shape dependence, near-collinearity, public location measurement, umpire selection, legal-availability proxies, and the small error-capture stratum are central limitations. No causal corner effect is identified.

**Expected contribution and scope.** One role, one geometric contrast, one buffered sensitivity, and a coverage-versus-restraint diagnostic could improve how challenge performance is interpreted spatially. It does not yet justify corner training or a claim of recoverable runs. Pass only if common support and baseball relevance survive; otherwise retain an informative descriptive association or reject this as the final project.

## 2. #29 — Does switching pitch family precede different challenge behavior?

**Precise question.** For a called pitch with a prior delivered pitch in the same plate appearance by the same pitcher, does a change among fastball/breaking/offspeed families predict requesting a review, at fixed current pitch and context?

**Hypothesis.** A family switch changes request probability. The primary analysis is two-sided, with planning equivalence bounds of±1pp for batting and±0.5pp for defense proposed for a future frozen test. These bounds are baseball judgments to justify before a commitment; they were not selected to create a positive finding.

**Data and unit.** Complete ordered delivered pitches within permitted games, PA number, pitch number, pitcher/batter, family, current original call, bank, geometry and context. Unit: current called opportunity with a strictly earlier same-PA delivered pitch. Exploration n31,279 batting/94,025 defense; switch shares46.7%/55.3%. First pitches and absent prior families are excluded. It does not use the previous *called* pitch or a previous PA's last pitch.

**Existing literature and novelty.** [Pascal's pitch-characteristic block](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) is adjacent; a prior-current family transition is a different exposure. [Curveball visual-illusion research](https://doi.org/10.1371/journal.pone.0013296) motivates visual questions but does not establish a challenge-decision effect. No exact opportunity-based sequence study was located. This is a provisional gap, not a first-ever claim.

**Preliminary evidence.** Request contrasts: batting−.19pp [−.77,+.40]; defense+.12pp [−.09,+.32]. Half-inch-buffer sensitivities−.35pp [−.93,+.23] and+.07pp [−.13,+.26]. Official selected-success contrasts−.87pp [−7.29,+5.54] and−1.61pp [−6.43,+3.21] are imprecise. Request precision is considerably stronger than accuracy precision. Approximate detectable request differences are.82pp/.29pp under the present working model.

**Method and limitations.** Separate role models control current type/speed, count, phase, score, outs, bases, inventory and measured geometry. Fixed effects are hitter/pitcher for batting and receiver/opposing-batter for defense; adding individual pitcher control to the defensive comparison is a remaining robustness gate. Validate the join and common current-type/count support; use one bounded-link check if developed. A broad family switch is not perceived surprise, tunneling, velocity change or pitch unpredictability. Conditioning on a called pitch and on location selects the population; this does not estimate a total sequence effect on every pitch or pure perception. Family coding can hide substantial within-family changes.

**Expected contribution and scope.** A precise, reproducible limit on this specific sequential association is a legitimate final result. This is the safest new bounded question among the finalists. Abandon it if the course requires a positive effect or a strong mechanism claim; do not add dozens of sequence features to rescue it.

## 3. #46 — Is the same player's selected success different behind the plate?

**Precise question.** Among actual initiating players who challenged in both roles, is official overturn probability different when initiating as catcher rather than batter, conditional on measured request difficulty and context?

**Hypothesis.** The same player has greater selected success as catcher. A difference need not imply visual superiority: the original-call populations and incentives differ. The meaningful-effect planning target is10pp; current precision falls short.

**Data and unit.** Official initiating player ID and role joined by game/PA/pitch, official success, geometry, count, score, bank, current pitcher, park and other context. Receiver attribution alone is insufficient; pitcher-initiated defensive reviews are excluded. Unit: actual selected review. There are73 paired initiators,293 batter and2,548 catcher requests across1,159 exploration games. Many players have very few batting reviews.

**Existing literature and novelty.** [CalledThird's role comparison](https://calledthird.com/analysis/catchers-are-better-challengers/) already adjusts the broad role gap; [its reliability analysis](https://calledthird.com/analysis/the-best-seat-in-the-house/) also discusses different call populations. The proposed same-individual comparison is a narrower extension not located in the inspected material. It does not make the general catcher advantage a new discovery.

**Preliminary evidence.** Raw paired-player rates143/293=48.8% batting and1,479/2,548=58.0% catching. With initiating-player and current-pitcher effects, selected-success contrast+5.59pp [−3.45,+14.64]; within three inches+4.80pp [−4.50,+14.11]. Approximate detectable difference12.8pp. The first specification used a role-dependent opponent identity that nested role, making the exposure unidentified; that failed fit is retained, and the corrected model uses pitcher identity for both roles.

**Method and limitations.** Within-initiator comparison with fixed context and absolute boundary distance; signed adverse margin would almost determine the official ruling and answer a different question. Use equal-player and volume-weighted summaries if developed, disclose influential players, and assess overlap rather than select a favorable minimum-request cutoff. Self-selection into requests, differing call direction, pitcher familiarity, sparse batting trials, and unobserved confidence remain. No model turns this into a randomized change of viewpoint.

**Expected contribution and scope.** A transparent same-player test can check how much between-person composition contributes to the familiar role gap. Scientifically interesting, but a single season may support only a wide-interval descriptive result. Stop at the precision gate if a decisive10pp comparison is required.

## 4. #98 — Does a previous strikeout predict a hitter's next challenge decision?

**Precise question.** During a hitter's later same-game PA, does adverse-call request probability differ after their previous PA ended in a strikeout versus another ordinary out, excluding previous PAs containing ABS reviews?

**Hypothesis.** A previous strikeout increases subsequent challenging. The observed estimate does not support that direction. This is a short-horizon association, not a claim about season-long form or measured frustration.

**Data and unit.** Strictly earlier completed PA result, batter and pitcher IDs, review flags, and current called-pitch opportunity/context. Unit: current adverse called strike with positive batting bank. n25,040,1,249 requests,632 hitters in1,339 exploration games;7,386 opportunities follow strikeouts. Same-game construction avoids inventing continuous recent histories across protected games.

**Existing literature and novelty.** [Lee et al.](https://arxiv.org/html/2609.25525v1) supplies adjacent context/decision methods; [Flannagan et al.](https://doi.org/10.1038/s41598-024-52402-y) supplies adjacent judgment research rather than a direct hitter-feedback test. No exact prior-PA-result challenge study was located; novelty remains unverified.

**Preliminary evidence.** Strikeout-minus-other-out request contrast−.26pp [−.84,+.33]; same-pitcher subset n12,959:+.06pp [−.75,+.87]. Approximate detectable difference.82pp. These results constrain a large positive carryover more than they establish a negative effect.

**Method and limitations.** Fixed within-hitter/current-pitcher opportunity model with measured geometry and context; a single predeclared prior-result contrast. Pitcher quality, count histories, officiating, order through lineup and unmeasured emotions can affect both prior result and current behavior. Excluding reviews prevents direct prior-review contamination but does not solve confounding. Current called-pitch selection also remains.

**Expected contribution and scope.** A modest short-term behavior study that can report a null clearly. Lower practical importance than the first three, and no basis for a coaching intervention recommendation. Reserve proposal rather than a priority for more testing now.

## 5. #3 — Does one's own successful review predict another request at the same current bank?

**Precise question.** Among subsequent adverse-call opportunities within40 raw event slots of an initiating player's own previous review, with bank1 immediately after that review and currently bank1, is request probability associated with whether that prior review won or lost?

**Hypothesis.** A prior win increases subsequent request probability. Primary window40 event slots;20 is a fixed sensitivity, not an alternative headline. These slots are ordered events, not clock seconds. #53 asks a stronger learning question; the current design does not answer that.

**Data and unit.** Actual initiating player IDs, strictly prior review result/order, pre-pitch inventories and current opportunities. Unit: current opportunity after an own-player review. n9,214,214 requests,220 actors,959 exploration games;2,614 opportunities follow wins and6,600 follow losses. The shared cached prior-team-review variable was not treated as own-player feedback.

**Existing literature and novelty.** [Lee et al.](https://arxiv.org/html/2609.25525v1) studies feedback to umpires, an adjacent different actor; [Challenge or Pass?](https://arxiv.org/abs/2610.39452) covers the scarcity setting. An exact own-player equal-current-bank follow-up analysis was not located. This gap is provisional.

**Preliminary evidence.** Forty-event contrast−.09pp [−1.05,+.88];20-event contrast+1.38pp [+.00,+2.75], with no multiplicity-adjusted support. Approximate primary detectable difference1.36pp. Window dependence argues against a stable effect.

**Method and limitations.** Initiator/opponent effects, role and game-context controls. A prior win at bank1 and a prior loss from bank2 both leave bank1 but arise from different selected histories. Current bank equality does not make the outcomes exchangeable. Repeated post-review opportunities and natural stopping need clustered uncertainty. No causal confidence boost, punishment response or lasting learning is identified.

**Expected contribution and scope.** A useful measurement improvement over treating team feedback or bank changes as individual psychology. Current evidence is too unstable to favor this over #19/#29/#46. Keep it as a feasible reserve, with no broader feedback-feature search.
