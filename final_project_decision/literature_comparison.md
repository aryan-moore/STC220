# Precise literature contribution

Primary methods reviewed November 17, 2026. This comparison uses the papers' model and evaluation sections, not just abstracts or earlier project summaries. The two October papers are public preprints; peer review and priority beyond the sources reviewed here are not established. Absence of an identical formula is not evidence of a new substantive discovery.

## Closest policy studies: actual methods

| Feature | Pathak, October 2026 | Pipping-Gamón, Sissman, Dodson & Wyner, October 29, 2026 |
|---|---|---|
| Research question / estimand | Optimal policy, modeled behavior-to-optimum win shortfall, and rule design. | Dynamic challenge policy; modeled correction runs along recorded opportunities. |
| Values | 2026 run distributions over 576 half/base/out/count states; Markov win probabilities; stake WP(ball) − WP(strike), negative estimates clipped. | Historical 2023–25 RE288, shrunk toward base/out means; ball-versus-strike correction gain. |
| Behavior / uncertainty model | Separate batting/fielding attention-gated signal detection: P(challenge)=cΦ((margin−threshold)/noise). Threshold uses log stake and its square, last challenge, inning, and count indicators; noise uses edge, velocity, pitch family, and stakes. | Count/role margin priors and Gaussian impressions. Appendix A.4 uses separate-role probit GAMs: linear margin, nonlinear correction gain/inning/own-score margin, contextual categories, participant/team Gaussian intercepts. Defense participant is pitcher–catcher pair. |
| Evaluation / result | Dynamic programming and game replay; headline modeled shortfall 1.20 wins/team [1.05, 1.31]. Section 7.2 Shapley swaps behavioral parameter groups against a projected-optimal benchmark. | Bellman thresholds trade gains against future inventory cost across both roles. 1,442 development games, 983 post-break games without refitting. Gain 0.084 modeled runs/game [0.065, 0.103]; lower overturn rate despite greater value. Fixed-fit paired game bootstrap. |
| Reading anchors | Sections 3–4, 5–7, 7.2, 10, 12, 14; behavioral equation (4), Table 1, Table 6. | Sections 2.3, 3–5, 6.2; Appendix A.4 equation (A.3), Tables 1–2. |

Sources: [Pathak, *Spending a Scarce Option Under Perceptual Noise* (actual 28-page PDF)](https://www.alphaxiv.org/abs/2610.baseball-abs-challenge.pdf); [*Challenge or Pass?* v1, full text and appendices](https://arxiv.org/html/2610.39452v1). Results above are each study's model-based quantities, not experimentally observed improvements in final wins or scores. They are not directly comparable to our risk differences.

## What differs from our score/role project?

Our question is descriptive: how does a matched leading-versus-trailing **challenge probability** gap change between early and late phases, and how does that change differ across role-specific targets? Our logistic models standardize over the same within-role opportunity composition, equally weight margins 1–3, and report a probability-scale triple contrast. We do not solve for an optimal policy or estimate a behavior-to-optimum loss.

This is a different estimand from both policy objectives. Nevertheless, their conditioning structures already include the central substantive ingredients behind our question. Demonstrating an additional role-specific pattern might add a useful empirical description; it would not establish that the literature overlooked score, progression, or role. Our +2.32 pp contrast also has a structural-support defect, detailed in the [audit](phase2_critical_audit.md). It cannot presently supply a clean new numerical benchmark.

The success accounting asks another descriptive question: how much of the observed early/late difference among **selected, actually reviewed pitches** is represented by measured selected-pitch composition under a pre-May working success model? Four predictor blocks are allocated by Shapley averaging across refitted subset models, with a residual. This is distinct from a decomposition of policy shortfall into behavioral parameters. Its all-opportunity request-rate descriptions provide denominator context; the official-success decomposition itself remains **challenge-conditioned**, not an all-opportunity success estimand with observed labels for unchallenged pitches.

That distinction is a meaningful descriptive extension in principle: a selected-outcome gap can be accounted for without asserting a behavioral mechanism. Its present empirical strength is limited by 204/261 training challenges, correlated blocks, seasonal calibration, and a nonzero fielding residual. The general point that success rate does not measure strategic quality is already established; repeating it is not our contribution. The two analyses do not identify a mechanism connecting Ψ to the selected-success decline.

**Judgment on B:** potentially useful new descriptive summaries, but neither an established conceptual first nor a strong enough supported empirical result to headline this final paper. The reason is the combination of overlap, target validity, and attribution uncertainty, rather than the absence of a matching interaction term in print.

## Direct precedents for the equity/boundary project

Christopher Merry's [*The Challenge Threshold: What Makes a Hitter Ask ABS?*](https://www.pascalinitiative.com/insights/the-challenge-threshold/) and its [methods appendix](https://www.pascalinitiative.com/insights/the-challenge-threshold/methodology/) directly examine legal called-strike opportunities and a reconstructed-incorrect subset. Geometry, count, game state, score, inning, inventory, and late/close interactions enter the decision analysis. It reports a lower-versus-upper difference at equal modeled miss distance; this is a direct precedent for our vertical correction comparison, not merely adjacent literature. Its [*One in Five* recognition-gap study](https://www.pascalinitiative.com/insights/one-in-five-inside-the-abs-recognition-gap/) also precedes our denominator-based correction funnel.

Thus, our lower-versus-upper association is a replication, and unchallenged estimated errors are not a new research population invented here. The surviving addition is the **specific group-gap accounting**: zone-profile groups encounter different boundary mixes, and a symmetric decomposition separates their raw correction-share difference into composition and within-boundary terms. Finer shared cells reveal how much precision and population retention that comparison costs. This is an application of established decomposition algebra to a different ABS measurement question, not a new statistical method.

Broader umpire-zone work, including [Lee et al., *The ABS Effect*](https://arxiv.org/html/2609.25525v1), is relevant context for initial-call geometry; it is not the basis for a claim that our group comparison identifies height bias. The policy papers' edge modeling also means that “location matters” cannot be our novelty claim.

**Judgment on A:** a modest, substantive undergraduate extension if framed as measurement and descriptive accounting. The reviewed primary works do not supply this exact empirical group-gap accounting, but that alone is insufficient to assert universal first publication. Its contribution is a useful answer to a particular analyst's question, with transparent data and support limits.

## Claim ledger

| Proposed claim | Judgment |
|---|---|
| We first discovered different batting/fielding score or inning responses. | Not established; too broad. |
| An unreported triple-interaction formula makes the study novel. | Invalid originality argument. |
| Independent historical win stakes introduce win value to ABS research. | Incorrect; value chronology differs, but the concept is prior. |
| Our success decomposition estimates how perception deteriorates late. | Unsupported; selection and model error remain. |
| Lower-boundary errors are corrected more often than upper errors. | Existing direct finding replicated here. |
| A group correction gap can be concretely decomposed by error-boundary mix, with a less certain finer comparison. | Supported descriptive extension in these explored data. |
| Boundary composition causally explains inequity. | Unsupported. |

The literature narrows the paper rather than eliminating all class-project value. Independent research can contribute a careful empirical comparison and an honest qualification without discovering a wholly new mechanism.
