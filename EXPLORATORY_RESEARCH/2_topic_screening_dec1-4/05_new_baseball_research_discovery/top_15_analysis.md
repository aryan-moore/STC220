# Top15 research priorities

These are the first 15 in the final gate-aware ranking. Ratings are judgments, not measured truth. No publication-priority claim is verified. The original preferred15 were all audited; some fall below this list because of direct overlap or missing decision data. Detailed source scope/access is centralized in `literature_screen.md` to avoid presenting abstract-only reads as full-paper verification.

|   rank |   id | name                                                     |   weighted_score_10 | novelty_gate               | feasibility   | empirical_test_executed   |
|-------:|-----:|:---------------------------------------------------------|--------------------:|:---------------------------|:--------------|:--------------------------|
|      1 |   29 | Predictability versus command quality                    |                7.6  | CONDITIONAL_DOCUMENTED_GAP | GREEN         | True                      |
|      2 |   73 | Strikeouts with runners on and future swing mechanics    |                7.5  | CONDITIONAL_DOCUMENTED_GAP | GREEN         | True                      |
|      3 |    3 | Strike-zone recalibration from prior pitch locations     |                7.45 | CONDITIONAL_DOCUMENTED_GAP | GREEN         | True                      |
|      4 |   17 | Mechanical variability predicting offensive slumps       |                7.2  | CONDITIONAL_DOCUMENTED_GAP | GREEN         | True                      |
|      5 |   32 | Release-point drift before command deterioration         |                7.1  | CONDITIONAL_DOCUMENTED_GAP | GREEN         | True                      |
|      6 |   16 | Swing-path consistency against breaking pitches          |                6.6  | UNRESOLVED                 | GREEN         | True                      |
|      7 |   19 | Pitch-location-specific swing adaptation                 |                6.6  | UNRESOLVED                 | GREEN         | True                      |
|      8 |   79 | Long-at-bat strikeouts and subsequent aggression         |                6.45 | UNRESOLVED                 | GREEN         | True                      |
|      9 |    1 | Prior high-pitch anchoring                               |                6.3  | UNRESOLVED                 | GREEN         | True                      |
|     10 |    4 | Inside-pitch effects on subsequent outside-pitch chasing |                6.3  | UNRESOLVED                 | GREEN         | True                      |
|     11 |    6 | Whiff versus foul feedback                               |                6.3  | UNRESOLVED                 | GREEN         | True                      |
|     12 |    8 | Favorable called-ball feedback                           |                6.3  | UNRESOLVED                 | GREEN         | True                      |
|     13 |    9 | Plate discipline during long at-bats                     |                6.3  | UNRESOLVED                 | GREEN         | True                      |
|     14 |   18 | Mechanical adjustments after whiffs                      |                6.3  | UNRESOLVED                 | GREEN         | True                      |
|     15 |   31 | Velocity decline and subsequent command                  |                6.3  | UNRESOLVED                 | GREEN         | True                      |

## 1. #29 — Predictability versus command quality

**Question:** Does sequence-based pitch-type surprise add whiff information after current pitch quality and a pre-pitch glove-target execution proxy?
**Closest research:** [S05: Baseball Prospectus (2025), New Arsenal Metrics](https://www.baseballprospectus.com/news/article/96026/introducing-new-arsenal-metrics/), [S17: DiGiovanni and Kurland (2026), Visual deception](https://arxiv.org/abs/2610.35714), [S20: Tom Kim, OpenCommand README](https://github.com/tomdoyo/open-command/blob/main/README.md), [S21: Tom Kim, target_inference.py](https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py).
**Gap status:** Partially studied with a useful unanswered extension. Distinct proposed extension: sequence information evaluated with a public pre-pitch target proxy, rather than treating endpoint location as command. Exact priority unverified.
**Verified support:** -0.00162733 [-0.00891909, 0.00566443] (Whiff probability /bit surprise) / -0.00172389 [-0.00898768, 0.0055399] (Whiff probability /bit surprise) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 180 games; 477 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Separate target error from realized location, plus trained surprise model
**Poster/scope:** Best conditional candidate; no automatic switch from ABS. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 2. #73 — Strikeouts with runners on and future swing mechanics

**Question:** A runners-on strikeout predicts tracked swing changes in the next same-game PA.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S14: Hitting Is Contagious (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3520861/), [S34: Wharton, Streakiness and Consistency (2024)](https://wsb.wharton.upenn.edu/a-holistic-examination-of-streakiness-and-consistency-in-major-league-baseball/).
**Gap status:** Partially studied with a useful unanswered extension. Distinct proposed endpoint: measured next-PA swing length after a runners-on strikeout, rather than the already studied next-PA swing choice. Exact priority unverified.
**Verified support:** -0.00122495 [-0.0210453, 0.0185954] (Next tracked swing length feet: preceding strikeout with runners minus bases empty) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1648 games; 747 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Alternative: conditional observational/null poster. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 3. #3 — Strike-zone recalibration from prior pitch locations

**Question:** Mean height of last three same-PA pitches predicts current chase beyond previous pitch alone.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S41: ISB2005 preceding-course batting experiment](https://media.isbweb.org/images/conf/2005/abstracts/0388.pdf), [S43: Gray, Markov at the Bat (2002)](https://journals.sagepub.com/doi/10.1111/1467-9280.00495).
**Gap status:** Partially studied with a useful unanswered extension. Continuous multi-pitch height history beyond the immediately preceding location, rather than repeated binary call counts. Nearby sequence research remains relevant.
**Verified support:** -0.00544659 [-0.0144248, 0.00353167] (Chase probability / prior3 mean zone-height unit) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 770 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Alternative: conditional short-memory observational poster. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 4. #17 — Mechanical variability predicting offensive slumps

**Question:** Recent context-adjusted swing-length variability predicts next block contact quality beyond recent contact quality.
**Closest research:** [S01: Powers and Yurko (2025), Swinging, Fast and Slow](https://arxiv.org/html/2507.01238v1), [S19: Ben Clemens (2024), Hitting is Reacting](https://blogs.fangraphs.com/bat-tracking-shows-that-hitting-is-reacting/), [S40: BP, Understanding Swing Processes (2025)](https://www.baseballprospectus.com/news/article/103703/best-of-bp-2025-understanding-swing-processes-through-bat-and-pitch-tracking/).
**Gap status:** Partially studied with a useful unanswered extension. Temporal incremental forecast of residual variability, not discovery of bat speed or count-dependent swings.
**Verified support:** Player-held chronological pilot RMSE 3.6136→3.62142; MSE gain -0.0565642 [-0.171577,0.0548509] Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 278 training players; 123 evaluation blocks in 62 held players. Feasibility-only rows retain upper bounds of 230,178 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Conditional proposal, lower priority by Sunday. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 5. #32 — Release-point drift before command deterioration

**Question:** Prior release-centroid drift predicts future location dispersion beyond recent velocity and dispersion; validate target-miss separately.
**Closest research:** [S02: Kelly (2021), Release point standard deviation](https://community.fangraphs.com/studying-release-point-standard-deviation-from-center/), [S37: Kirby Index (2024)](https://blogs.fangraphs.com/introducing-the-kirby-index-a-new-way-to-quantify-command/), [S20: Tom Kim, OpenCommand README](https://github.com/tomdoyo/open-command/blob/main/README.md), [S21: Tom Kim, target_inference.py](https://github.com/tomdoyo/open-command/blob/main/src/target_inference.py).
**Gap status:** Partially studied with a useful unanswered extension. A forward prediction and target-proxy validation, not a new claim that release consistency relates to control.
**Verified support:** Player-held chronological pilot RMSE 0.192579→0.19235; MSE gain 8.7868e-05 [-8.2538e-05,0.000254002] Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 104 training players; 78 evaluation blocks in 19 held players. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Conditional proposal, lower priority by Sunday. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 6. #16 — Swing-path consistency against breaking pitches

**Question:** Pitch-adjusted swing-path-tilt variability predicts contact against breaking pitches.
**Closest research:** [S01: Powers and Yurko (2025), Swinging, Fast and Slow](https://arxiv.org/html/2507.01238v1), [S19: Ben Clemens (2024), Hitting is Reacting](https://blogs.fangraphs.com/bat-tracking-shows-that-hitting-is-reacting/), [S24: Savant swing-path documentation](https://baseballsavant.mlb.com/leaderboard/bat-tracking/swing-path-attack-angle), [S40: BP, Understanding Swing Processes (2025)](https://www.baseballprospectus.com/news/article/103703/best-of-bp-2025-understanding-swing-processes-through-bat-and-pitch-tracking/).
**Gap status:** Partially studied with a useful unanswered extension. Narrow temporal/incremental validation extension
**Verified support:** 0.00526353 [-0.0173711, 0.0278981] (Contact probability on breaking swings /foot prior swing-length residual SD) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1590 games; 737 player clusters. Feasibility-only rows retain upper bounds of 230,178 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 7. #19 — Pitch-location-specific swing adaptation

**Question:** Prior location predicts current swing-length adjustment at the same current location.
**Closest research:** [S01: Powers and Yurko (2025), Swinging, Fast and Slow](https://arxiv.org/html/2507.01238v1), [S19: Ben Clemens (2024), Hitting is Reacting](https://blogs.fangraphs.com/bat-tracking-shows-that-hitting-is-reacting/), [S24: Savant swing-path documentation](https://baseballsavant.mlb.com/leaderboard/bat-tracking/swing-path-attack-angle), [S40: BP, Understanding Swing Processes (2025)](https://www.baseballprospectus.com/news/article/103703/best-of-bp-2025-understanding-swing-processes-through-bat-and-pitch-tracking/), [S41: ISB2005 preceding-course batting experiment](https://media.isbweb.org/images/conf/2005/abstracts/0388.pdf), [S43: Gray, Markov at the Bat (2002)](https://journals.sagepub.com/doi/10.1111/1467-9280.00495).
**Gap status:** Partially studied with a useful unanswered extension. Narrow temporal/incremental validation extension
**Verified support:** -0.014877 [-0.0202195, -0.00953449] (Swing length feet / previous height) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1648 games; 768 player clusters. Feasibility-only rows retain upper bounds of 230,178 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 8. #79 — Long-at-bat strikeouts and subsequent aggression

**Question:** A long-PA strikeout predicts next-PA aggression within hitter and game.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S14: Hitting Is Contagious (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3520861/), [S34: Wharton, Streakiness and Consistency (2024)](https://wsb.wharton.upenn.edu/a-holistic-examination-of-streakiness-and-consistency-in-major-league-baseball/).
**Gap status:** Partially studied with a useful unanswered extension. Narrow temporal/incremental validation extension
**Verified support:** 0.00691169 [-0.00293907, 0.0167624] (Swing probability after ≥7pitch strikeout vs other prior PA) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 770 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 9. #1 — Prior high-pitch anchoring

**Question:** Previous pitch normalized height predicts next out-of-zone swing, within same PA.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S07: Yee and Deshpande (2023), Bayesian plate discipline](https://arxiv.org/abs/2305.05752), [S41: ISB2005 preceding-course batting experiment](https://media.isbweb.org/images/conf/2005/abstracts/0388.pdf), [S43: Gray, Markov at the Bat (2002)](https://journals.sagepub.com/doi/10.1111/1467-9280.00495).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** -0.00509358 [-0.00846106, -0.0017261] (Swing probability / previous zone-height unit) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 770 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 10. #4 — Inside-pitch effects on subsequent outside-pitch chasing

**Question:** Prior arm-side pitch predicts swing at next opposite-side out-of-zone pitch.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S07: Yee and Deshpande (2023), Bayesian plate discipline](https://arxiv.org/abs/2305.05752), [S41: ISB2005 preceding-course batting experiment](https://media.isbweb.org/images/conf/2005/abstracts/0388.pdf), [S43: Gray, Markov at the Bat (2002)](https://journals.sagepub.com/doi/10.1111/1467-9280.00495).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** -0.00769637 [-0.0110673, -0.00432541] (Outside chase / foot of previous inside location) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 768 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 11. #6 — Whiff versus foul feedback

**Question:** Previous whiff versus foul predicts next swing at comparable current pitches/counts.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S07: Yee and Deshpande (2023), Bayesian plate discipline](https://arxiv.org/abs/2305.05752).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** -0.00443798 [-0.0108815, 0.00200553] (Next swing: previous whiff minus foul) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 770 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 12. #8 — Favorable called-ball feedback

**Question:** Prior original ball call on an in-zone take predicts next chase at comparable counts.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S07: Yee and Deshpande (2023), Bayesian plate discipline](https://arxiv.org/abs/2305.05752).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** 0.011686 [-0.0167604, 0.0401324] (Next swing: prior original ball in-zone minus outside-zone ball) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 770 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 13. #9 — Plate discipline during long at-bats

**Question:** PA pitch number predicts chase conditional on two-strike survival and pitch selection.
**Closest research:** [S06: Leonard (2024), Behavioral Baseball](https://ecommons.cornell.edu/entities/publication/6c575940-d78e-4b57-9c82-4c823982f814), [S04: Clay (2023), Strategic Pitch Location](https://sabr.org/journal/article/strategic-pitch-location-the-role-of-two-pitch-sequences-in-pitching-success/), [S07: Yee and Deshpande (2023), Bayesian plate discipline](https://arxiv.org/abs/2305.05752).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** 0.0699955 [0.0527226, 0.0872685] (Chase probability /5 additional PA pitches) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1654 games; 770 player clusters. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 14. #18 — Mechanical adjustments after whiffs

**Question:** Prior whiff predicts next tracked swing length within hitter and PA.
**Closest research:** [S01: Powers and Yurko (2025), Swinging, Fast and Slow](https://arxiv.org/html/2507.01238v1), [S19: Ben Clemens (2024), Hitting is Reacting](https://blogs.fangraphs.com/bat-tracking-shows-that-hitting-is-reacting/), [S24: Savant swing-path documentation](https://baseballsavant.mlb.com/leaderboard/bat-tracking/swing-path-attack-angle), [S40: BP, Understanding Swing Processes (2025)](https://www.baseballprospectus.com/news/article/103703/best-of-bp-2025-understanding-swing-processes-through-bat-and-pitch-tracking/).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** 0.00383496 [-0.0088739, 0.0165438] (Tracked swing length after whiff vs foul) Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 1648 games; 762 player clusters. Feasibility-only rows retain upper bounds of 230,178 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## 15. #31 — Velocity decline and subsequent command

**Question:** Earlier velocity decline predicts later location dispersion beyond prior location dispersion.
**Closest research:** [S02: Kelly (2021), Release point standard deviation](https://community.fangraphs.com/studying-release-point-standard-deviation-from-center/), [S03: Josh Kalk (2008), How fatigue affects a pitcher’s fastball](https://tht.fangraphs.com/how-fatigue-affects-a-pitchers-fastball/), [S28: Fatigue and sensorimotor acuity (2007)](https://pmc.ncbi.nlm.nih.gov/articles/PMC1896072/), [S37: Kirby Index (2024)](https://blogs.fangraphs.com/introducing-the-kirby-index-a-new-way-to-quantify-command/).
**Gap status:** Not yet verified. Replication or descriptive extension unless a distinct gap is substantiated
**Verified support:** Player-held chronological pilot RMSE 0.192665→0.192579; MSE gain 3.32372e-05 [8.81906e-08,7.07589e-05] Nominal95% working clustered intervals; all-scalar BH q in results/all_scalar_tests.csv
**Independent units:** 104 training players; 78 evaluation blocks in 19 held players. Feasibility-only rows retain upper bounds of 488,027 family observations and 1654 games; exact target N is unestablished.
**Context/limitations:** Current location, count, pitch selection and repeated-player dependence; observational target only
**Poster/scope:** Defer: unresolved novelty/data or endpoint work. Three to five figures would need a measurement/population diagram, a main effect or forecast comparison, and validation/precision diagnostics. An unbuilt endpoint is not a demonstrated result.

## Disposition of the original15

- **#85 New pitch introduction and the value of existing pitches:** Defer: unresolved novelty/data or endpoint work. 75 candidate labels in 66 pitchers;0 verified innovations; no spillover effect estimated Literature: S05;S35.
- **#32 Release-point drift before command deterioration:** Conditional proposal, lower priority by Sunday. Player-held chronological pilot RMSE 0.192579→0.19235; MSE gain 8.7868e-05 [-8.2538e-05,0.000254002] Literature: S02;S37;S20;S21.
- **#15 Attack-angle and pitch-trajectory alignment:** NO-GO as an original project: generic question overlaps prior art. -5.53929 [-5.86188, -5.2167] (In-play exit velocity mph /10deg angle-mismatch proxy) Literature: S23;S24;S40.
- **#3 Strike-zone recalibration from prior pitch locations:** Alternative: conditional short-memory observational poster. -0.00544659 [-0.0144248, 0.00353167] (Chase probability / prior3 mean zone-height unit) Literature: S06;S04;S41;S43.
- **#81 Bat tracking for early prediction of offensive deterioration:** NO-GO as an original project: generic question overlaps prior art. Player-held chronological pilot RMSE 0.0647972→0.0648269; MSE gain -3.85683e-06 [-4.21003e-05,3.31846e-05] Literature: S19;S01.
- **#59 Catcher throwing deterrence:** NO-GO as an original project: generic question overlaps prior art. 92,123 first-only-base runner pitch snapshots, 109 catchers;0 terminal steal-labelled events. Complete attempt universe absent; no deterrence estimate. Literature: S10;S11.
- **#28 Pitch repetition penalty within plate appearances:** NO-GO as an original project: generic question overlaps prior art. 0.0132484 [0.00908369, 0.0174131] (Whiff probability: repeated minus changed type) / 0.0141058 [-7.26044e-05, 0.0282843] (Whiff probability: repetition minus change) / 0.0143835 [0.000281364, 0.0284855] (Whiff probability: repetition minus change) Literature: S04;S05;S38.
- **#17 Mechanical variability predicting offensive slumps:** Conditional proposal, lower priority by Sunday. Player-held chronological pilot RMSE 3.6136→3.62142; MSE gain -0.0565642 [-0.171577,0.0548509] Literature: S01;S19;S40.
- **#5 Previous-pitch velocity contrast and subsequent chasing:** Defer: unresolved novelty/data or endpoint work. -0.00666831 [-0.00861615, -0.00472046] (Chase probability /5mph previous-minus-current contrast) Literature: S04;S05.
- **#34 Movement decline before velocity decline:** NO-GO as an original project: generic question overlaps prior art. Player-held chronological pilot RMSE 0.561026→0.561557; MSE gain -0.000596368 [-0.00763064,0.00448823] Literature: S03.
- **#25 Pitch tunneling and whiff generation:** NO-GO as an original project: generic question overlaps prior art. Feasibility only; no effect estimated Literature: S17.
- **#11 Two-strike swing shortening:** NO-GO as an original project: generic question overlaps prior art. -0.130847 [-0.144254, -0.117439] (Swing length feet: two strikes minus earlier) Literature: S01.
- **#22 Sequence unpredictability and whiffs:** NO-GO as an original project: generic question overlaps prior art. Shared type-surprise contrast with 29; not an independent second discovery Literature: S05;S04.
- **#53 Lead-distance optimization:** NO-GO as an original project: generic question overlaps prior art. Essential lead-distance fields absent; definitions and prior papers do not verify a usable public opportunity dataset. Literature: S08;S09.
- **#72 Drawing a walk and subsequent patience:** NO-GO as an original project: generic question overlaps prior art. -0.0173921 [-0.0226895, -0.0120947] (Swing probability after walk vs other completed prior PA) / 0.0885265 [0.0815166, 0.0955363] (Swing probability after walk minus other preceding PA) / -0.00230263 [-0.00986436, 0.00525911] (Swing probability after walk minus other preceding PA) Literature: S06;S07.
