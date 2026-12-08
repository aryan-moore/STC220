# Frozen final robustness protocol

This protocol is written before computing any alternative-mask outcomes. The existing original-rule results and earlier exploratory findings are already known. This is a bounded robustness audit, not preregistered confirmatory research. It uses the original 188,289 exploration opportunities from 1,339 games. All 483 protected games and all previous research outputs remain untouched.

## Fixed questions

Does disproportionate correction-event exclusion persist under reasonable changes to cell support? Does restricting the target attenuate the one-minus-two correction association with the original fitted function held fixed? Are these quantities concentrated in a few recorded games or participants? How does the fitted reweighting change the raw comparisons?

## Nine support rules

All rules require at least three distinct games in each bank. All preserve exact balls-strikes by batting stance. Score bands are below -2, -2 through +2, and above +2. Signed pitch margin is in inches and uses right-closed pandas cut intervals, matching the original code. Negative and positive margin remain separate.

| Rule | Minimum rows per bank | Margin cutpoints between infinite endpoints | Inning | Score |
| --- | --- | --- | --- | --- |
| F5 reference | 5 | -3, -1, -0.5, 0, 0.5, 1, 3 | exact 1-9 | three bands |
| F3 | 3 | original fine grid | exact | three bands |
| F10 | 10 | original fine grid | exact | three bands |
| M3 | 3 | -3, -1, 0, 1, 3 | exact | three bands |
| M5 | 5 | -3, -1, 0, 1, 3 | exact | three bands |
| M10 | 10 | -3, -1, 0, 1, 3 | exact | three bands |
| I5 | 5 | original fine grid | 1-3, 4-6, 7-9 | three bands |
| S5 | 5 | original fine grid | exact | pooled score |
| IM5 | 5 | medium grid | 1-3, 4-6, 7-9 | three bands |

Minimum counts 3 and 10 probe finite-cell support around the original 5. The medium grid merges adjacent half-inch bins while retaining the zero boundary and outer bands. Inning bands borrow within broad game phases. Pooling score examines one contextual dimension of sparsity. The joint IM5 rule is deliberately coarser and checks the limit of generalizing the fine-cell result. No additional definitions, favorable subsets, thresholds or outcomes will be chosen after viewing results. Both roles and every rule are reported.

## Primary sensitivity estimand and uncertainty

Recover the original C=1 ridge bank-propensity coefficients and feature basis exactly, without refitting. The poster's primary overlap estimator has no fitted outcome regression to hold fixed: it weights observed requests and corrections. Hold that fitted weighting function, outcomes, preprocessing and specification fixed for point estimates. For each mask, renormalize original weights within bank, calculate the correction contrast, and compare it with full overlap using paired row influences. The influence calculation retains uncertainty in the original fitted coefficients and empirical target. The mask and preprocessing are conditional. Use the existing largest game/player/team/crossed-cluster candidate variance and t(29), reproducing the original F5 bridge within numerical tolerance.

Report raw opportunity/request/correction counts and retention; retained/excluded correction rates and their ratio; same-fit restricted contrast and paired change with 95% working intervals; bank-specific opportunity and correction-weight ESS; and full-design balance with the original pooled within-bank SD held fixed. Theoretical common targets require a correctly specified propensity. Finite-sample ridge balance remains approximate and must be measured.

No significance-based pass rule is used. Report whether each mask retains a majority of opportunities, excludes a majority of corrections, and has correction retention below opportunity retention. Compare contrast magnitudes and paired intervals without treating a CI containing zero as equivalence. If coarser definitions change the conclusion, narrow the claim explicitly. Raw retention is a descriptive sample fact, rather than a causal effect or population parameter with a required sampling CI.

The prior bridge uses analytic, fit-aware paired influence intervals, not a paired bootstrap. The prior 500-game bootstrap concerns the separate survival supplement. No full-pipeline refitting bootstrap is claimed here.

## Influence audit

Use all observations for the main estimates. Group separately by game, pitcher, recorded catcher and eligible team. Report both signed point contributions, which sum to each contrast, and centered fitted-estimator influences, which concern sensitivity and uncertainty. Concentration uses shares of absolute contributions and squared one-way cluster influences, not a misleading fraction of a near-zero signed sum. Report all clusters and fixed-weight, fixed-mask leave-one-cluster-out point diagnostics. These deletion calculations do not refit the propensity or rebuild support and are not independent validation. Fit-aware first-order deletion approximations are labeled separately. Never remove observations to improve results.

## Raw versus adjusted explanation

Use the original fitted weights to tabulate raw and weighted covariate distributions by bank, including inning, count/stance, margin, geometry side, score, pitch type and team. Use exact symmetric composition/within-group decompositions separately for each partition. For each bank, weighted minus raw mean equals the change in group shares times average group means, plus the change in within-group means times average shares. Subtract bank-two from bank-one changes. Conditional success uses the request denominator, while request/correction means use opportunities. Each partition is a separate descriptive view: components must not be added across covariates and do not identify unique causal contributions or model-coefficient effects. Compare already fitted context-only and rich weighting results separately, recognizing that their targets differ.

## Outputs and stopping

Produce all requested reports, reproducible scripts/tables and no more than four diagnostic figures. Use scientific results to choose the poster claim. If warranted, create new 40 by 30 inch PDF/PPTX/preview files only in this audit folder. Preserve the original poster and all prior research. Verify authorship from user-supplied details before treating any revision as print-ready. No new broad search, outcome models, causal design, or protected-data analysis is permitted.
