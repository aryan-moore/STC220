# Five realistic proposal briefs

These are five bounded research proposals, not five established discoveries. The December 6 deadline leaves three days. All originality claims remain provisional. The first three can use already built observational contrasts; the last two are lower-priority warning/measurement studies. No current evidence justifies a new causal claim or automatic poster switch.

## #29: Separating pitch surprise from execution

**Question:** Does sequence-based pitch-type surprise add information about whiffs after current pitch shape/location and a pre-pitch glove-target execution proxy?

**Motivation:** Pitch callers need to distinguish benefits of surprising a hitter from simply throwing a better pitch.

**Gap:** Distinct proposed extension: sequence information evaluated with a public pre-pitch target proxy, rather than treating endpoint location as command. Exact priority unverified.

**Data:** 2025 OpenCommand/Savant matched pilot: 19,537 swung pitches, 180 games, 477 pitchers, 445 batters. Historical trajectory geometry is kept separate from 2026.

**Hypothesis:** More surprising types have a positive incremental association and improve chronological loss; a precise null is also useful.

**Methods:** Fit past-only smoothed type-transition probabilities; compare current-quality models with or without surprise and glove miss. Use clustered intervals and a fixed chronological logistic baseline with both player identities held out.

**Evidence:** Raw whiff association +1.482 percentage points per surprise bit; adjusted −0.163pp [−0.892,+0.566]; with glove miss −0.172pp [−0.899,+0.554]. The glove proxy changes little.

**Precision:** Both-player-held evaluation: 803 swings in 97 pitchers/86 batters; Brier0.149616→0.149562, improvement0.0000547 [−0.000277,+0.000363]. Known-player evaluation slightly worsens. Association CI is nominal; global q and all comparisons are supplied.

**Use:** Helps analysts avoid attributing current-pitch quality to sequence surprise. Does not prescribe a universal sequence or establish that tunneling is ineffective.

**Limits:** Sorted late-season prefix, camera/target selection, raw glove is imperfect intent, coarse surprise probabilities, unmeasured strategic information, reused exploratory endpoint, no causal claim. Conventional linear adjustment may miss nonlinear surprise effects.

**Figs:** 1 population/coverage flow;2 raw-to-adjusted association with uncertainty;3 chronological incremental prediction;4 glove-miss versus location-dispersion diagnostic.

**Decision:** CONDITIONAL GO for a narrow observational/validation poster. Best development candidate, not a verified original discovery or automatic replacement.

**Existing literature:** [S05: Baseball Prospectus (2025), New Arsenal Metrics](https://www.baseballprospectus.com/news/article/96026/introducing-new-arsenal-metrics/), [S17: DiGiovanni and Kurland (2026), Visual deception](https://arxiv.org/abs/2610.35714), [S20: Tom Kim, OpenCommand README](https://github.com/tomdoyo/open-command/blob/main/README.md), [S21: Tom Kim, target_inference.py](https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py).

## #73: Swing mechanics after a runners-on strikeout

**Question:** Among hitters whose preceding same-game PA ended in a strikeout, does having runners aboard at that strikeout predict shortening of the next tracked swing?

**Motivation:** Coaches often distinguish the response to a missed run-scoring chance from ordinary strikeout feedback.

**Gap:** Distinct proposed endpoint: measured next-PA swing length after a runners-on strikeout, rather than the already studied next-PA swing choice. Exact priority unverified.

**Data:** 35,314 subsequent tracked swings in 1,648 permitted2026 games, 610 batters and 747 pitchers. Runners are measured on the prior PA terminal pitch; current swing metrics are substantially complete.

**Hypothesis:** If hitters deliberately shorten their next swings after the runners-on failure, measured next-swing length should decline relative to bases-empty strikeouts.

**Methods:** A single registered runners-on contrast among prior strikeouts; adjust current count, pitch shape/location, handedness, player identities and month; cluster by game/batter/pitcher. Keep swing choice distinct from mechanics conditional on swinging.

**Evidence:** Adjusted measured-length difference −0.001225ft, 95%CI [−0.02105,+0.01860]ft: approximately −0.015in [−0.253,+0.223]in.

**Precision:** The nominal interval rules out a 0.5-inch mean measured-length difference in this conditional linear comparison. It does not establish equivalence of intended mechanics or cover all selected subgroups; multiplicity and exploration remain.

**Use:** A bounded null can constrain claims of large immediate measured shortening after runners-on failure.

**Limits:** Conditioning on swinging; intended mechanics versus contact timing; runners on any base rather than exclusively scoring position; contextual confounding; many swings per preceding episode; no causal psychological interpretation.

**Figs:** 1 prior-strikeout→next-swing timeline;2 coverage/group context;3 raw and adjusted mean contrast;4 uncertainty against an explicitly post-pilot meaningful-length yardstick.

**Decision:** CONDITIONAL GO as the simpler alternative. Its exact mechanical endpoint has a plausible gap, but broad strikeout feedback is established.

**Existing literature:** [S01: Powers and Yurko (2025), Swinging, Fast and Slow](https://arxiv.org/html/2507.01238v1), [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S24: Savant swing-path documentation](https://baseballsavant.mlb.com/leaderboard/bat-tracking/swing-path-attack-angle).

## #3: Does recent pitch-height history add beyond the last pitch?

**Question:** On a subsequent out-of-zone pitch, does the mean height of the previous three same-PA pitches add association beyond the immediately previous height and current pitch quality?

**Motivation:** Distinguishes a longer recent-history summary from a one-pitch contextual association.

**Gap:** Continuous multi-pitch height history beyond the immediately preceding location, rather than repeated binary call counts. Nearby sequence research remains relevant.

**Data:** 98,446 complete-case out-of-zone follow-up pitches in permitted2026 games, with game/batter/pitcher clustering; source fields and models are already built.

**Hypothesis:** A continuous multi-pitch summary carries incremental information about chasing after current location and prior-pitch height are held fixed.

**Methods:** One fixed three-pitch mean, no window search; partial linear model with flexible current location, type/speed/movement/count/context and players, plus previous pitch location/speed. A final held-period loss comparison would still be needed for a predictive claim.

**Evidence:** Coefficient -0.545pp per full normalized-height unit, 95%CI [-1.442,0.353]pp.

**Precision:** Adequate for bounding the stated linear contrast, not for rejecting every perceptual-memory mechanism. Report the residual exposure SD and evaluate a practical standardized contrast rather than choosing favorable height groups.

**Use:** Can establish whether this simple recent-history feature deserves inclusion in swing models.

**Limits:** Within-PA continuation/selection, endogenous sequence locations, count mediation, private hitter perception, no causal zone-recalibration claim, no independently untouched evaluation yet.

**Figs:** 1 pitch-history definition;2 support of residualized history;3 one-pitch versus three-pitch conditional contrasts;4 future locked-period predictive increment.

**Decision:** CONDITIONAL GO as a feasible second alternative; broader calibration/sequence concepts are prior art.

**Existing literature:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S07: Yee and Deshpande (2023), Bayesian plate discipline](https://arxiv.org/abs/2305.05752).

## #17: Does swing variability warn about declining contact quality?

**Question:** Does recent pitch-context-adjusted swing-length variability improve prediction of the next50-swing block’s in-play exit velocity beyond recent exit velocity/contact and swing levels?

**Motivation:** An early warning would be useful only if it adds information beyond a player already hitting poorly.

**Gap:** Temporal incremental forecast of residual variability, not discovery of bat speed or count-dependent swings.

**Data:** 911 training blocks in 278 batters and 123 chronological evaluation blocks in 62 held batters; separate known-player comparison has377 blocks.

**Hypothesis:** Higher recent residual variability predicts lower future contact quality and improves held-player loss.

**Methods:** Training-only pitch-context residualization; nonoverlapping50-swing blocks; strong recent-performance baseline; fixed ridge, both chronological and player-held evaluation; no slump-threshold optimization.

**Evidence:** Held-player exit-velocity RMSE3.61360→3.62142mph, a slight worsening. Working paired MSE-gain interval [−0.17158,+0.05485]mph² crosses zero; known-player gain is also small.

**Precision:** Training association +0.5809mph per foot residual SD, 95%CI [−1.184,+2.346]. Current pilot supports no useful incremental gain from this specific feature, not absence of all mechanical warning signals.

**Use:** A transparent negative incremental-feature pilot can prevent overinterpreting raw variability as an actionable slump indicator.

**Limits:** Recording/timing versus intent, contact-selected exit velocity, changing pitch mix, forward-block availability, substantial direct prior bat-tracking literature, exploratory model class.

**Figs:** 1 raw versus residual swing variability;2 baseline feature definition;3 held-player loss comparison;4 calibration/coverage.

**Decision:** NO-GO for an early-warning success claim; conditional rigorous-null poster if its limited originality is acceptable.

**Existing literature:** [S01: Powers and Yurko (2025), Swinging, Fast and Slow](https://arxiv.org/html/2507.01238v1), [S19: Ben Clemens (2024), Hitting is Reacting](https://blogs.fangraphs.com/bat-tracking-shows-that-hitting-is-reacting/), [S40: BP, Understanding Swing Processes (2025)](https://www.baseballprospectus.com/news/article/103703/best-of-bp-2025-understanding-swing-processes-through-bat-and-pitch-tracking/).

## #32: Do release changes warn about later misses?

**Question:** Does earlier release-centroid drift improve prediction of the next fastball block’s location dispersion, and does that extend to a pre-pitch glove-miss endpoint?

**Motivation:** Realized pitch spread and accuracy to an intended target are different coaching problems.

**Gap:** A forward prediction and target-proxy validation, not a new claim that release consistency relates to control.

**Data:** 7,184 complete ten-FF starter blocks in 2026;629 training blocks across 104 pitchers and 78 held-player evaluation blocks across 19 pitchers. A separate2025 target pilot supplies361 complete consecutive-target block pairs.

**Hypothesis:** Release drift adds forward information beyond recent velocity, recent miss/dispersion and workload.

**Methods:** Nonoverlapping blocks; first block baseline; fixed ridge and prior-only features; chronological held pitchers; report continuing-outing selection and all missing-target exclusions.

**Evidence:** 2026 held-pitcher RMSE0.192579→0.192350ft, roughly0.12% reduction; working MSE-gain interval crosses zero. The 2025 target-miss held test has only 19 pairs/10 pitchers and RMSE3.03170→3.02994in.

**Precision:** Too few target-held cases to establish practical warning ability. The fitted-model loss intervals do not include full training/model-selection uncertainty or identify physiological fatigue.

**Use:** Could validate or reject a specific mechanical-warning feature with actual execution measurements.

**Limits:** Target proxy error, complete-window survivor selection, unknown intent, low held target sample, full target calibration cannot use same-season exported inference.

**Figs:** 1 block timing/attrition;2 location spread versus raw glove miss;3 baseline versus augmented held loss;4 target coverage and sensitivity.

**Decision:** NO-GO for a strong predictive claim by Sunday; conditional measurement/negative-pilot proposal only.

**Existing literature:** [S02: Kelly (2021), Release point standard deviation](https://community.fangraphs.com/studying-release-point-standard-deviation-from-center/), [S03: Josh Kalk (2008), How fatigue affects a pitcher’s fastball](https://tht.fangraphs.com/how-fatigue-affects-a-pitchers-fastball/), [S20: Tom Kim, OpenCommand README](https://github.com/tomdoyo/open-command/blob/main/README.md), [S21: Tom Kim, target_inference.py](https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py), [S37: Kirby Index (2024)](https://blogs.fangraphs.com/introducing-the-kirby-index-a-new-way-to-quantify-command/).
