# Oral presentation and hostile defense

## Approximately 90-second presentation

In 2026, teams can ask ABS to review a ball or strike. They start with two challenges. A successful review preserves one; a failed review uses one up. I asked whether teams act differently with their last challenge.

In our adjusted comparison, defensive teams with one left request fewer reviews. Their requested reviews succeed more often, but that increase does not offset the lower frequency. We observe about 10.9 corrections per thousand called-ball opportunities, compared with 16.3 with two challenges.

The surprising finding concerns how we make that comparison. Our strict rule keeps only situations with enough pitches and games at both challenge levels. It retains 88.5% of defensive opportunities, but only 11% of successful reviews.

We checked the raw joins, pitch counts and challenge histories independently. The explanation is sparse comparison groups: overturn-favoring called balls are rare, and splitting them by location, count and inning removes most of them. Pooling geometry bands alone restores 98% of corrections while leaving location adjustment in the model.

Keeping the original fitted weights but changing the studied pitches moves the estimated gap from 5.41 fewer corrections to 0.44 fewer. That does not prove either estimate is causal or correct. Our contribution is an explainable warning: retaining most pitches can hide the loss of the very situations an ABS analysis is meant to study.

## Professor questions

### 1. What is the research question in one sentence?

When comparing one versus two remaining ABS challenges, does retaining most eligible pitches also preserve the situations in which successful corrections occur, and how does changing that comparison population alter the association?

This makes the methodological audit the central contribution. The behavioral comparison motivates why the target matters; it is not a second unrelated novelty claim.

### 2. What did you find that was not already known?

Not challenge conservation, not overlap weighting, and not the general principle that restriction changes a target. Our contribution is the measured and explained ABS case: fine support cells retain 114,908/129,786 defensive pitches but only 198/1,799 corrections. The raw reconstruction reproduces it; the cell audit and systematic pooling identify rare overturn-favoring geometry interacting with count and inning as the source. I did not locate this exact case in the inspected literature, but cannot establish publication priority.

### 3. Why does this matter to baseball?

A researcher could accept 88.5% pitch retention as good coverage while almost eliminating the correction situations needed to interpret challenge behavior. Here a full adjusted correction gap and a near-zero restricted gap describe markedly different baseball samples. Analysts should inspect eligible calls, requests, official corrections and their count/geometry coverage separately before treating a matched comparison as broadly informative. This is a research-design implication, not a new coaching policy.

### 4. Why choose one versus two, and why this comparison methodology?

Both groups can legally request a review, unlike zero challenges, and regulation avoids extra-inning replenishment. Overlap weights emphasize measured situations represented at both challenge levels, reducing observed imbalance. The fine-cell rule is a stringent support stress test, not a proven optimal design. Its thresholds were chosen in earlier exploratory work; the nine-rule audit was frozen after the reference result was known, and this mechanism protocol was frozen after those results. I would not defend five opportunities as a uniquely correct baseball constant.

### 5. Why do nine counts have no retained corrections?

They retain no overturn-favoring opportunities under the fine rule. That region contains all observed defensive corrections. Only 4.36% of called balls lie in it, and its 5,657 pitches occupy 1,416 nonempty groups, with just 40 groups surviving. The 0–0 count has 1,980 such pitches before restriction, leaving more chances to meet the local minima. Count, inning, stance, score and margin jointly fragment later-count support. It is a sample-design result, not proof of different first-pitch review skill.

### 6. How do you know it is not a coding error?

I independently queried only the 1,339 authorized exploration games, joined raw pitch/review records one-to-one, recovered original calls, replayed the shared challenge state before each review, computed rounded-zone distance without importing the old geometry function, and rebuilt the cells from separate balls/strikes/stance fields. All analysis keys, labels, availability and masks agree. I checked 294,091 adjacent PA count transitions and disclosed the single pre-existing anomaly. This rules out the suspected local implementation mistakes; it does not prove the upstream tracking feed or every legal-eligibility flag is error-free.

### 7. Why trust the weights?

The saved coefficient vector and feature order recover the original weights to machine precision. In defense, maximum standardized imbalance on fitted features falls from 0.664 to 0.0156; overlap weights are bounded and denominator ESS is substantial. Those are favorable measured diagnostics. They do not validate unmeasured history, every joint covariate distribution, player perceptions or causal exchangeability. After restriction, outcome-event ESS drops to roughly 50 and 100 corrections across groups despite large pitch ESS.

### 8. Are you measuring player behavior or a changing population?

The initial weighted rates describe observed requests and official corrections in a fitted comparison population. Conditional success describes only the reviews players selected. The main bridge deliberately changes the studied population, holding the original weighting function fixed for point estimates. It measures sensitivity to that target change. I do not attribute the difference between the two targets to a causal change in behavior.

### 9. Why does the estimated gap change so much?

Most corrections are removed while ordinary balls remain, and the retained geometry/count mix changes. Adjusted two-challenge correction yield falls from 16.32 to 2.16 per thousand. Absolute differences naturally shrink when events become much rarer, so the 91.9% point-magnitude reduction is not a percentage of bias removed. The yield ratio also changes, from 0.669 to 0.796, but with a much wider interval. Pooling geometry alone restores 98.1% of corrections and yields a gap of −5.32, which directly connects the fine grouping choice to the changed comparison.

### 10. What do the confidence intervals establish?

They quantify conditional first-order uncertainty under the saved ridge weighting model and a stated game/player/team clustering convention. The full defensive gap is −5.41 [−6.78, −4.04]; the restricted gap is −0.44 [−1.07, +0.19]. The paired shift is +4.97 [3.66, 6.28]. The restricted interval includes zero but also nonzero associations, so it is not an equivalence result. The intervals omit prior hypothesis search, data-dependent rule choice, preprocessing uncertainty and penalty bias. Taking the maximum of several marginal variance candidates does not guarantee arbitrary multiway coverage.

### 11. What alternative explanations did you investigate?

Joins, duplicates, count encoding, current-review timing, original-versus-final calls, missing geometry, game totals, role definitions and independent support construction. The seven one-variable relaxations show that geometry, count and inning granularity matter most, while lowering the game minimum alone changes nothing here. All 32 dimension subsets characterize interactions for retention without searching estimate significance. The old nine-rule family shows a strong defensive retention–gap relationship, but the batting relationship is weak. Game resampling with rebuilt support preserves severe event loss. Single-cluster fixed-weight deletions do not reverse the full-gap or paired-shift signs.

### 12. What is the most important limitation?

Challenge availability is endogenous to review history. In regulation, one left necessarily means one previous failure; two means none. We cannot hold that entire history fixed while comparing states, and private perceptions/coaching/umpire differences are unobserved. Therefore a causal scarcity effect is unidentified. The next limitation is extensive exploration of these same data: our working intervals are not independent confirmation or protection against that search.

### 13. What should researchers do differently, and what would you do with another week?

Predefine the intended baseball population, examine opportunity AND event support before choosing a rule, report absolute rates and relevant relative measures, and distinguish changed targets from altered estimators. With another week, I would authenticate exceptional eligibility and location sources, lock an event-coverage validation plan and target before fresh data, and assess that fixed mechanism in an actually unexamined sample. I would not spend the 483 protected games searching for a better story or add arbitrary covariates until a p-value improved.

### 14. Explain this without statistics.

Imagine studying whether teams save their last review. Most called balls are ordinary balls that never get corrected. The unusual calls that do get corrected are much rarer. If you insist on finding several nearly identical pitches with both one and two challenges left, it is easy to keep lots of ordinary balls while throwing out most unusual ones. You still have a large dataset, but it no longer contains the important part of the original question. Our study found exactly that and checked why it happened.

## Additional traps to avoid

- “We proved scarcity causes restraint”: availability was not randomized.
- “Matching removed 92% of the bias”: only an absolute point gap changed between different populations.
- “The restricted effect is zero”: the interval includes zero; no equivalence test or causal effect is established.
- “Our successful-review count captures every umpire mistake”: it captures observed corrections; unreviewed mistakes are not officially labeled.
- “Nine models confirm it independently”: masks share the same data and much of their construction.
- “The 500 bootstraps include everything”: coefficients, preprocessing, previous research selection and across-game dependence remain outside that diagnostic.
- “98% retention means the pooled rule is correct”: it restores event coverage; it does not identify the optimal target or eliminate confounding.

## A concrete observed example if asked how a group is removed

Seventh inning, right-handed batter, score within two, reconstructed defensive margin (0, 0.5] inches: at 0–0, there are 12 pitches in each challenge group, from 12 games each, so the group passes. At 3–2, there is one pitch with one challenge left and none with two, so it cannot pass. This example is illustrative, selected by a fixed context and count, not a representative estimate of every cell. The full cell ledger supplies every group.
